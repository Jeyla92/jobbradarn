import numpy as np

from jobbradarn.storage import (
    ads_without_chunks,
    connect,
    count_ads,
    load_chunks,
    save_ads,
    save_chunks,
)

AD = {
    "id": "123",
    "headline": "Python-utvecklare",
    "employer": "Exempel AB",
    "municipality": "Göteborg",
    "published": "2026-12-15T09:00:00",
    "url": "https://arbetsformedlingen.se/platsbanken/annonser/123",
    "description": "Vi söker en utvecklare.",
}

CHUNK = {"ad_id": "123", "chunk_index": 0, "text": "Python-utvecklare. Vi söker"}


def test_new_database_is_empty(tmp_path):
    conn = connect(tmp_path / "test.db")

    assert count_ads(conn) == 0


def test_saves_ads(tmp_path):
    conn = connect(tmp_path / "test.db")

    save_ads(conn, [AD])

    assert count_ads(conn) == 1


def test_same_ad_is_saved_only_once(tmp_path):
    conn = connect(tmp_path / "test.db")

    save_ads(conn, [AD])
    save_ads(conn, [AD])

    assert count_ads(conn) == 1


def test_saves_and_loads_chunks(tmp_path):
    conn = connect(tmp_path / "test.db")
    vectors = np.array([[0.1, 0.2, 0.3]], dtype=np.float32)

    save_chunks(conn, [CHUNK], vectors)
    chunks, loaded = load_chunks(conn)

    assert chunks == [CHUNK]
    assert np.allclose(loaded, vectors)


def test_finds_ads_without_chunks(tmp_path):
    conn = connect(tmp_path / "test.db")
    save_ads(conn, [AD])

    assert len(ads_without_chunks(conn)) == 1

    save_chunks(conn, [CHUNK], np.array([[0.1, 0.2]]))

    assert ads_without_chunks(conn) == []
