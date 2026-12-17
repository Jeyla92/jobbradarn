import numpy as np
import pytest

from jobbradarn.vectors import cosine_similarity


def test_same_direction_gives_one():
    a = np.array([1.0, 2.0, 3.0])

    assert cosine_similarity(a, a * 10) == pytest.approx(1.0)


def test_unrelated_gives_zero():
    a = np.array([1.0, 0.0])
    b = np.array([0.0, 1.0])

    assert cosine_similarity(a, b) == pytest.approx(0.0)


def test_opposite_direction_gives_minus_one():
    a = np.array([1.0, 2.0])

    assert cosine_similarity(a, -a) == pytest.approx(-1.0)
