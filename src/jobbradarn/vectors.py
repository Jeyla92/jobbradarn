import numpy as np


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def most_similar(query: np.ndarray, vectors: np.ndarray, k: int = 5) -> list[int]:
    scores = []
    for i, vector in enumerate(vectors):
        scores.append((cosine_similarity(query, vector), i))

    scores.sort(reverse=True)

    return [i for _, i in scores[:k]]
