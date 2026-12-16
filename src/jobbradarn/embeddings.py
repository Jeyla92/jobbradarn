from pathlib import Path

import numpy as np
from fastembed import TextEmbedding

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
MODEL_DIR = Path("data") / "models"


def load_model() -> TextEmbedding:
    return TextEmbedding(MODEL_NAME, cache_dir=str(MODEL_DIR))


def embed(model: TextEmbedding, texts: list[str]) -> np.ndarray:
    return np.array(list(model.embed(texts)))
