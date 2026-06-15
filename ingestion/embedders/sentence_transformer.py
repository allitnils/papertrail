"""Sentence-transformer embedder for abstract semantic search."""
from __future__ import annotations
import logging
from functools import lru_cache

import numpy as np

from api.config import get_settings

logger = logging.getLogger(__name__)


class Embedder:
    def __init__(self, model_name: str):
        from sentence_transformers import SentenceTransformer
        logger.info("Loading embedding model: %s", model_name)
        self._model = SentenceTransformer(model_name)
        self._dim = self._model.get_sentence_embedding_dimension()
        logger.info("Embedding model loaded — dim=%d", self._dim)

    @property
    def dim(self) -> int:
        return self._dim

    def encode(self, text: str) -> np.ndarray:
        if not text or not text.strip():
            return np.zeros(self._dim, dtype=np.float32)
        vec = self._model.encode(text, normalize_embeddings=True, show_progress_bar=False)
        return vec.astype(np.float32)

    def encode_batch(self, texts: list[str], batch_size: int = 32) -> list[np.ndarray]:
        vectors = self._model.encode(
            texts,
            batch_size=batch_size,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return [v.astype(np.float32) for v in vectors]


@lru_cache(maxsize=1)
def get_embedder() -> Embedder:
    settings = get_settings()
    return Embedder(settings.EMBEDDING_MODEL)
