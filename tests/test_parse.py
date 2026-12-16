from jobbradarn.parse import simplify_ad


def make_raw_ad() -> dict:
    return {
        "id": "123",
        "headline": "Python-utvecklare",
        "employer": {"name": "Exempel AB", "email": None, "url": None},
        "workplace_address": {"municipality": "Göteborg", "region": "Västra Götaland"},
        "publication_date": "2026-12-15T09:00:00",
        "webpage_url": "https://arbetsformedlingen.se/platsbanken/annonser/123",
        "description": {"text": "Vi söker en utvecklare.", "needs": None},
        "salary_type": {"label": "Fast lön"},
    }


def test_keeps_only_needed_fields():
    ad = simplify_ad(make_raw_ad())

    assert set(ad) == {
        "id",
        "headline",
        "employer",
        "municipality",
        "published",
        "url",
        "description",
    }


def test_flattens_nested_fields():
    ad = simplify_ad(make_raw_ad())

    assert ad["employer"] == "Exempel AB"
    assert ad["municipality"] == "Göteborg"
    assert ad["description"] == "Vi söker en utvecklare."
