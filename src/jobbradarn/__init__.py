import httpx

URL = "https://jobsearch.api.jobtechdev.se/search"

def main() -> None:
    response = httpx.get(URL, params={"q": "python", "limit": 5})
    data = response.json()

    print("Antal annonser:", data["total"]["value"])

    for ad in data["hits"]:
        print(ad["headline"], "-", ad["employer"]["name"])