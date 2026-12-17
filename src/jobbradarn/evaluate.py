import re

from jobbradarn.analysis import ad_text
from jobbradarn.embeddings import embed, load_model
from jobbradarn.search import top_ads, update_chunks
from jobbradarn.storage import connect, load_ads, load_chunks

K = 5

STOP_WORDS = {"och", "med", "jag", "kan", "vill", "som", "för", "att", "ett", "en"}

EVAL_SET = [
    {
        "query": "jag vill jobba med data och analys",
        "relevant": ["data", "analy", "business intelligence"],
    },
    {
        "query": "bygga hemsidor och webbappar",
        "relevant": ["webb", "web", "frontend", "front-end", "fullstack", "react"],
    },
    {
        "query": "jobba med molnet och servrar",
        "relevant": ["cloud", "moln", "platform", "infrastru", "devops", "drift"],
    },
    {
        "query": "testa mjukvara och hitta buggar",
        "relevant": ["test", "qa", "verifi", "kvalitet"],
    },
    {
        "query": "artificiell intelligens och maskininlärning",
        "relevant": ["ai", "machine learning", "ml", "maskininlärning", "data scien"],
    },
    {
        "query": "java backend",
        "relevant": ["java", "backend"],
    },
    {
        "query": "leda ett team av utvecklare",
        "relevant": ["lead", "chef", "ledare", "manager", "head"],
    },
]


def is_relevant(headline: str, words: list[str]) -> bool:
    text = headline.lower()
    for word in words:
        if re.search(rf"(?<!\w){re.escape(word)}", text):
            return True
    return False


def precision(ads: list[dict], words: list[str], k: int = K) -> float:
    hits = 0
    for ad in ads[:k]:
        if is_relevant(ad["headline"], words):
            hits += 1
    return hits / k


def keyword_search(query: str, ads: list[dict], k: int = K) -> list[dict]:
    words = [word for word in query.lower().split() if word not in STOP_WORDS]

    scored = []
    for ad in ads:
        text = ad_text(ad).lower()
        score = 0
        for word in words:
            if word in text:
                score += 1
        scored.append((score, ad))

    scored.sort(key=lambda item: item[0], reverse=True)

    results = []
    shown = set()
    for score, ad in scored:
        if score == 0:
            break
        key = (ad["headline"], ad["employer"])
        if key in shown:
            continue
        shown.add(key)
        results.append(ad)
        if len(results) == k:
            break
    return results


def main() -> None:
    conn = connect()
    print("Laddar AI-modellen...")
    model = load_model()
    update_chunks(conn, model)
    chunks, vectors = load_chunks(conn)
    ads = load_ads(conn)
    conn.close()

    if not ads:
        print("Databasen är tom. Hämta annonser först: uv run jobbradarn python")
        return

    ads_by_id = {ad["id"]: ad for ad in ads}

    print(f"\nAndel relevanta annonser bland topp {K}:\n")
    print(f"{'Fråga':<46}{'AI-sökning':>11}{'Nyckelord':>11}")
    print("-" * 68)

    ai_total = 0.0
    keyword_total = 0.0
    for case in EVAL_SET:
        query_vector = embed(model, [case["query"]])[0]
        results = top_ads(query_vector, chunks, vectors, ads_by_id, k=K)
        ai_ads = [ad for ad, _, _ in results]
        keyword_ads = keyword_search(case["query"], ads)

        ai_score = precision(ai_ads, case["relevant"])
        keyword_score = precision(keyword_ads, case["relevant"])
        ai_total += ai_score
        keyword_total += keyword_score

        print(f"{case['query']:<46}{ai_score:>11.0%}{keyword_score:>11.0%}")

    count = len(EVAL_SET)
    print("-" * 68)
    print(f"{'Genomsnitt':<46}{ai_total / count:>11.0%}{keyword_total / count:>11.0%}")
