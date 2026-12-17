import sys
from pathlib import Path

import httpx
import numpy as np
from fastembed import TextEmbedding

from jobbradarn.analysis import ad_text, find_skills
from jobbradarn.chunking import chunk_text
from jobbradarn.embeddings import embed, load_model
from jobbradarn.llm import ask
from jobbradarn.search import best_chunks_for_ad, top_ads, update_chunks
from jobbradarn.storage import connect, load_ads, load_chunks

CV_PATH = Path("data") / "cv.txt"


def cv_vector(model: TextEmbedding, cv_text: str) -> np.ndarray:
    pieces = chunk_text(cv_text) or [cv_text]
    return embed(model, pieces).mean(axis=0)


def build_prompt(
    cv_text: str, ad: dict, excerpts: list[str], missing: list[str]
) -> str:
    excerpt_text = "\n\n".join(excerpts)
    missing_text = ", ".join(missing) or "inga"
    return f"""Du är en erfaren karriärcoach. Du får ett CV och utdrag ur en
jobbannons. Skriv direkt till personen med "du". Gissa aldrig personens kön.

Svara på svenska, kort och konkret, i tre delar:

1. Varför passar du för jobbet? (2-3 punkter, med stöd i CV:t)
2. Vad efterfrågar annonsen som inte syns i ditt CV? (2-3 punkter)
3. Ett konkret tips inför ansökan.

Regler:
- Läs CV:t noga. Skriv bara att något saknas om det verkligen inte står i CV:t.
- Föreslå aldrig att personen ska lyfta fram kunskaper som inte står i CV:t.
  Om något saknas, föreslå i stället hur personen kan lära sig det.
- Använd bara information från CV:t och annonsen. Hitta inte på något.

En automatisk kontroll har hittat att dessa kompetenser nämns i annonsen
men inte i CV:t: {missing_text}

CV:
{cv_text}

ANNONS: {ad["headline"]} - {ad["employer"]}
{excerpt_text}
"""


def missing_skills(cv_text: str, ad: dict) -> list[str]:
    return sorted(find_skills(ad_text(ad)) - find_skills(cv_text))


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else CV_PATH
    if not path.exists():
        print(f"Hittar inget CV i {path}.")
        print("Klistra in ditt CV som text i filen data/cv.txt och försök igen.")
        return

    cv_text = path.read_text(encoding="utf-8")

    conn = connect()
    print("Laddar AI-modellen...")
    model = load_model()
    update_chunks(conn, model)
    chunks, vectors = load_chunks(conn)
    ads_by_id = {ad["id"]: ad for ad in load_ads(conn)}
    conn.close()

    if not chunks:
        print("Databasen är tom. Hämta annonser först: uv run jobbradarn python")
        return

    query_vector = cv_vector(model, cv_text)
    matches = top_ads(query_vector, chunks, vectors, ads_by_id, k=3)

    for number, (ad, score, _) in enumerate(matches, start=1):
        print("\n" + "=" * 70)
        print(f"{number}. {ad['headline']} - {ad['employer']} - {ad['municipality']}")
        print(f"   Matchning: {score:.2f}   {ad['url']}")

        missing = missing_skills(cv_text, ad)
        print(f"   Saknas i ditt CV: {', '.join(missing) or 'inget från listan'}")

        excerpts = best_chunks_for_ad(query_vector, chunks, vectors, ad["id"])
        print("\nAI-coachen funderar (det kan ta en minut)...\n")
        try:
            print(ask(build_prompt(cv_text, ad, excerpts, missing)))
        except httpx.ConnectError:
            print("Kunde inte nå Ollama. Kontrollera att Ollama är igång")
            print("(lamaikonen nere till höger) och försök igen.")
            return
