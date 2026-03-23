import hashlib
from typing import Iterable

import numpy as np

from config import Config

try:
    from sentence_transformers import SentenceTransformer
except Exception:
    SentenceTransformer = None


class EmbeddingService:
    def __init__(self):
        self.backend = Config.EMBEDDING_BACKEND
        self.dimension = Config.EMBEDDING_DIMENSION
        self.model = None

        if self.backend == "sentence-transformers" and SentenceTransformer is not None:
            self.model = SentenceTransformer(Config.EMBEDDING_MODEL_NAME)
            self.dimension = int(self.model.get_sentence_embedding_dimension())

    def encode(self, texts: Iterable[str]) -> list[list[float]]:
        texts = list(texts)
        if self.model is not None:
            embeddings = self.model.encode(texts, normalize_embeddings=True)
            return embeddings.tolist()

        return [self._simple_embed(text) for text in texts]

    def _simple_embed(self, text: str) -> list[float]:
        vector = np.zeros(self.dimension, dtype=np.float32)
        for token in self._tokenize(text):
            index = int(hashlib.md5(token.encode("utf-8")).hexdigest(), 16) % self.dimension
            vector[index] += 1.0

        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
        return vector.tolist()

    def _tokenize(self, text: str) -> list[str]:
        compact = text.replace("\n", " ")
        if " " in compact:
            return [token.strip().lower() for token in compact.split(" ") if token.strip()]
        return [char for char in compact if char.strip()]
