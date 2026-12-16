from jobbradarn.chunking import chunk_text, make_chunks


def test_short_text_gives_one_chunk():
    assert chunk_text("ett två tre", size=10) == ["ett två tre"]


def test_empty_text_gives_no_chunks():
    assert chunk_text("") == []


def test_long_text_is_split_with_overlap():
    text = "a b c d e f g h"

    chunks = chunk_text(text, size=4, overlap=1)

    assert chunks == ["a b c d", "d e f g", "g h"]


def test_every_chunk_starts_with_headline():
    ad = {"id": "1", "headline": "Python-utvecklare", "description": "a b c d e f"}

    chunks = make_chunks(ad)

    assert all(chunk["text"].startswith("Python-utvecklare.") for chunk in chunks)
    assert chunks[0]["ad_id"] == "1"
