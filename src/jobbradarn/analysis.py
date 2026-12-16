import re
import sys
from collections import Counter

from jobbradarn.storage import connect, load_ads

SKILLS = {
    "Python": ["python"],
    "Java": ["java"],
    "JavaScript": ["javascript"],
    "TypeScript": ["typescript"],
    "C#": ["c#"],
    "C++": ["c++"],
    "Go": ["golang"],
    "Rust": ["rust"],
    "SQL": ["sql", "postgresql", "mysql"],
    "AWS": ["aws"],
    "Azure": ["azure"],
    "GCP": ["gcp", "google cloud"],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes", "k8s"],
    "Linux": ["linux"],
    "Git": ["git", "github", "gitlab"],
    "Django": ["django"],
    "Flask": ["flask"],
    "FastAPI": ["fastapi"],
    "React": ["react"],
    "Spring": ["spring boot", "spring"],
    "Pandas": ["pandas"],
    "Spark": ["spark", "pyspark"],
    "Machine learning": ["machine learning", "maskininlärning"],
    "AI": ["ai", "artificiell intelligens"],
}


def contains_word(text: str, word: str) -> bool:
    pattern = rf"(?<!\w){re.escape(word)}(?!\w)"
    return re.search(pattern, text) is not None


def find_skills(text: str) -> set[str]:
    text = text.lower()
    found = set()

    for skill, words in SKILLS.items():
        for word in words:
            if contains_word(text, word):
                found.add(skill)
                break

    return found


def ad_text(ad: dict) -> str:
    return f"{ad['headline'] or ''} {ad['description'] or ''}"


def count_skills(ads: list[dict]) -> Counter:
    counter = Counter()
    for ad in ads:
        counter.update(find_skills(ad_text(ad)))
    return counter


def main() -> None:
    conn = connect()
    ads = load_ads(conn)
    conn.close()

    if not ads:
        print("Databasen är tom. Hämta annonser först: uv run jobbradarn python")
        return

    if len(sys.argv) > 1:
        chosen = sys.argv[1].lower()
        filtered = []
        for ad in ads:
            skills = {skill.lower() for skill in find_skills(ad_text(ad))}
            if chosen in skills:
                filtered.append(ad)
        ads = filtered
        print(f"Analyserar {len(ads)} annonser som nämner '{sys.argv[1]}'\n")
    else:
        print(f"Analyserar alla {len(ads)} annonser i databasen\n")

    if not ads:
        return

    counts = count_skills(ads)

    for skill, count in counts.most_common(15):
        if len(sys.argv) > 1 and skill.lower() == sys.argv[1].lower():
            continue
        percent = round(100 * count / len(ads))
        bar = "█" * (percent // 5)
        print(f"{skill:<18}{count:>5}{percent:>5}%  {bar}")
