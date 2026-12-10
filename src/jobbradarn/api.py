import httpx

URL = "https://jobsearch.api.jobtechdev.se/search"

def fetch_ads(query: str, limit: int = 10) -> dict:
    response = httpx.get(URL, params={"q": query, "limit": limit}, timeout=10)
    response.raise_for_status()
    return response.json()