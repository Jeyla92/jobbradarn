def simplify_ad(ad: dict) -> dict:
    return {
        "id": ad["id"],
        "headline": ad["headline"],
        "employer": ad["employer"]["name"],
        "municipality": ad["workplace_address"]["municipality"],
        "published": ad["publication_date"],
        "url": ad["webpage_url"],
        "description": ad["description"]["text"],
    }
