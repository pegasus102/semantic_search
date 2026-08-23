# app/core/embeddings.py
from sentence_transformers import SentenceTransformer
from functools import lru_cache
from typing import List
import numpy as np
from app.config import get_settings


class EmbeddingModel:
    """
    Singleton wrapper around SentenceTransformer.
    Loading the model is expensive (~100-300ms+ disk/CPU work) —
    we load it exactly once per process, not per-request.
    """

    def __init__(self, model_name: str):
        self.model = SentenceTransformer(model_name)

    def encode(self, texts: List[str], batch_size: int = 1) -> np.ndarray:
        return self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=False,
            normalize_embeddings=True,  # critical for cosine similarity
        )

    def encode_single(self, text: str) -> List[float]:
        return self.encode([text])[0].tolist()


@lru_cache
def get_embedding_model() -> EmbeddingModel:
    settings = get_settings()
    return EmbeddingModel(settings.EMBEDDING_MODEL_NAME)