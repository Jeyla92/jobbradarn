import sys

from jobbradarn.api import fetch_ads

from jobbradarn.storage import save_ads

def main() -> None:
    if len(sys.argv) > 1:
        query = sys.argv[1]
    else:
        query = "python"

    data = fetch_ads(query, limit=5)

    print(f"Antal annonser för '{query}':", data["total"]["value"])

    for ad in data["hits"]:
        print(ad["headline"], "-", ad["employer"]["name"])


    path = save_ads(data["hits"], query)
    print(f"Sparade {len(data['hits'])} annonser i {path}")