import json
from pathlib import Path

DATA_DIR = Path("data")

def save_ads(ads: list[dict], query: str) -> Path:
    DATA_DIR.mkdir(exist_ok=True)
    path = DATA_DIR / f"{query}.json"
    path.write_text(json.dumps(ads, ensure_ascii=False, indent=2), encoding="utf-8")
    return path