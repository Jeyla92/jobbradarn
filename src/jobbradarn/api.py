import httpx

URL = "https://jobsearch.api.jobtechdev.se/search"
PAGE_SIZE = 100
MAX_OFFSET = 2000


def fetch_ads(query: str, limit: int = 10, offset: int = 0) -> dict:
    params = {"q": query, "limit": limit, "offset": offset}
    response = httpx.get(URL, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def fetch_all_ads(query: str) -> list[dict]:
    all_ads = []
    offset = 0

    while offset <= MAX_OFFSET:
        data = fetch_ads(query, limit=PAGE_SIZE, offset=offset)
        hits = data["hits"]
        all_ads.extend(hits)

        if len(hits) < PAGE_SIZE:
            break

        offset += PAGE_SIZE

    return all_ads
