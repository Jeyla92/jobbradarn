import numpy as np
import pytest

from jobbradarn.vectors import cosine_similarity, most_similar


def test_same_direction_gives_one():
    a = np.array([1.0, 2.0, 3.0])

    assert cosine_similarity(a, a * 10) == pytest.approx(1.0)


def test_unrelated_gives_zero():
    a = np.array([1.0, 0.0])
    b = np.array([0.0, 1.0])

    assert cosine_similarity(a, b) == pytest.approx(0.0)


def test_most_similar_finds_closest_first():
    # Dimensioner: [programmering, vård]
    ads = np.array(
        [
            [0.9, 0.1],  # Python-utvecklare
            [0.1, 0.9],  # Sjuksköterska
            [0.8, 0.3],  # Django-programmerare
        ]
    )
    query = np.array([1.0, 0.0])  # "Jag kan programmera"

    assert most_similar(query, ads, k=2) == [0, 2]
