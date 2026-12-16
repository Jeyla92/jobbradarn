import sys

from jobbradarn.api import fetch_all_ads
from jobbradarn.parse import simplify_ad
from jobbradarn.storage import connect, count_ads, save_ads


def main() -> None:
    if len(sys.argv) > 1:
        query = sys.argv[1]
    else:
        query = "python"

    print(f"Hämtar annonser för '{query}'...")
    raw_ads = fetch_all_ads(query)

    ads = []
    for ad in raw_ads:
        ads.append(simplify_ad(ad))

    print(f"Hämtade {len(ads)} annonser. De fem första:")

    for ad in ads[:5]:
        print(ad["headline"], "-", ad["employer"], "-", ad["municipality"])

    conn = connect()
    save_ads(conn, ads)
    print(f"Databasen innehåller nu {count_ads(conn)} annonser.")
    conn.close()
