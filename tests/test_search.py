import numpy as np

from jobbradarn.search import best_ads, top_ads


def test_ad_gets_score_from_its_best_chunk():
    chunks = [
        {"ad_id": "A", "chunk_index": 0, "text": "Om företaget"},
        {"ad_id": "A", "chunk_index": 1, "text": "Python och data"},
        {"ad_id": "B", "chunk_index": 0, "text": "Sjuksköterska"},
    ]
    vectors = np.array([[0.1, 1.0], [1.0, 0.1], [0.0, 1.0]])
    query = np.array([1.0, 0.0])

    ranked = best_ads(query, chunks, vectors)

    assert ranked[0][0] == "A"
    assert ranked[0][2] == "Python och data"
    assert [ad_id for ad_id, _, _ in ranked] == ["A", "B"]


def test_top_ads_skips_duplicates():
    chunks = [
        {"ad_id": "A", "chunk_index": 0, "text": "Python"},
        {"ad_id": "B", "chunk_index": 0, "text": "Python"},
        {"ad_id": "C", "chunk_index": 0, "text": "Vård"},
    ]
    vectors = np.array([[1.0, 0.0], [1.0, 0.0], [0.0, 1.0]])
    ads_by_id = {
        "A": {"headline": "Utvecklare", "employer": "AB"},
        "B": {"headline": "Utvecklare", "employer": "AB"},
        "C": {"headline": "Sjuksköterska", "employer": "Region"},
    }

    results = top_ads(np.array([1.0, 0.0]), chunks, vectors, ads_by_id, k=5)

    assert [ad["headline"] for ad, _, _ in results] == ["Utvecklare", "Sjuksköterska"]
