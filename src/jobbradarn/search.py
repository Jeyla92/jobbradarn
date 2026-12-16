import sqlite3
import sys

import numpy as np
from fastembed import TextEmbedding

from jobbradarn.chunking import make_chunks
from jobbradarn.embeddings import embed, load_model
from jobbradarn.storage import (
    ads_without_chunks,
    connect,
    load_ads,
    load_chunks,
    save_chunks,
)
from jobbradarn.vectors import cosine_similarity

BATCH_SIZE = 100


def update_chunks(conn: sqlite3.Connection, model: TextEmbedding) -> None:
    new_ads = ads_without_chunks(conn)
    if not new_ads:
        return

    print(f"Delar upp och skapar vektorer för {len(new_ads)} annonser...")
    for start in range(0, len(new_ads), BATCH_SIZE):
        batch = new_ads[start : start + BATCH_SIZE]

        chunks = []
        for ad in batch:
            chunks.extend(make_chunks(ad))

        texts = [chunk["text"] for chunk in chunks]
        save_chunks(conn, chunks, embed(model, texts))
        print(f"  {start + len(batch)} av {len(new_ads)} annonser klara")


def best_ads(
    query_vector: np.ndarray, chunks: list[dict], vectors: np.ndarray
) -> list[tuple[str, float, str]]:
    best = {}
    for chunk, vector in zip(chunks, vectors, strict=True):
        score = cosine_similarity(query_vector, vector)
        ad_id = chunk["ad_id"]
        if ad_id not in best or score > best[ad_id][0]:
            best[ad_id] = (score, chunk["text"])

    ranked = []
    for ad_id, (score, text) in best.items():
        ranked.append((ad_id, score, text))

    ranked.sort(key=lambda item: item[1], reverse=True)
    return ranked


def top_ads(
    query_vector: np.ndarray,
    chunks: list[dict],
    vectors: np.ndarray,
    ads_by_id: dict[str, dict],
    k: int = 5,
) -> list[tuple[dict, float, str]]:
    results = []
    shown = set()
    for ad_id, score, text in best_ads(query_vector, chunks, vectors):
        ad = ads_by_id[ad_id]
        key = (ad["headline"], ad["employer"])
        if key in shown:
            continue
        shown.add(key)
        results.append((ad, score, text))
        if len(results) == k:
            break
    return results


def best_chunks_for_ad(
    query_vector: np.ndarray,
    chunks: list[dict],
    vectors: np.ndarray,
    ad_id: str,
    n: int = 3,
) -> list[str]:
    scored = []
    for chunk, vector in zip(chunks, vectors, strict=True):
        if chunk["ad_id"] == ad_id:
            scored.append((cosine_similarity(query_vector, vector), chunk["text"]))

    scored.sort(reverse=True)
    return [text for _, text in scored[:n]]


def main() -> None:
    if len(sys.argv) < 2:
        print("Skriv vad du söker, till exempel:")
        print('uv run jobbradarn-search "jag kan Python och vill jobba med data"')
        return

    query = " ".join(sys.argv[1:])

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

    query_vector = embed(model, [query])[0]

    print(f"\nAnnonser som bäst matchar: '{query}'\n")
    for ad, score, text in top_ads(query_vector, chunks, vectors, ads_by_id):
        print(
            f"{score:.2f}  {ad['headline']} - {ad['employer']} - {ad['municipality']}"
        )
        print(f"      Matchande del: {text[:150]}...")
        print(f"      {ad['url']}\n")
