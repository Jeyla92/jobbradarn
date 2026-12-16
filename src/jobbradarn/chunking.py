CHUNK_SIZE = 60
OVERLAP = 15


def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = OVERLAP) -> list[str]:
    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        chunks.append(" ".join(words[start : start + size]))
        if start + size >= len(words):
            break
        start += size - overlap

    return chunks


def make_chunks(ad: dict) -> list[dict]:
    pieces = chunk_text(ad["description"] or "")
    if not pieces:
        pieces = [""]

    chunks = []
    for index, piece in enumerate(pieces):
        chunks.append(
            {
                "ad_id": ad["id"],
                "chunk_index": index,
                "text": f"{ad['headline']}. {piece}",
            }
        )
    return chunks
