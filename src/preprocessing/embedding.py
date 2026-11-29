import logging
import os
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)

DEFAULT_MODEL_PATH = Path(__file__).resolve().parents[2] / "models" / "multilingual-e5-base"
BATCH_SIZE = 16

QUERY_PREFIX = "query: "
PASSAGE_PREFIX = "passage: "


class EmbeddingService:

    def __init__(self, model_path: str):
        self._model = SentenceTransformer(model_path, device="cpu")

    @classmethod
    def load(cls):
        model_path = os.getenv("MODEL_PATH", str(DEFAULT_MODEL_PATH))

        if not Path(model_path).exists():
            raise ValueError(f"Model lokal tidak ditemukan: {model_path}")

        logger.info("Memuat model lokal dari: %s", model_path)
        return cls(model_path)

    def compare_query_to_passages(
        self,
        query: str,
        passages: list[str]
    ) -> list[float]:

        if not passages:
            return []

        query_embedding = self._model.encode(
            QUERY_PREFIX + query,
            normalize_embeddings=True
        )

        passage_embeddings = self._model.encode(
            [PASSAGE_PREFIX + text for text in passages],
            batch_size=BATCH_SIZE,
            normalize_embeddings=True
        )

        scores = np.dot(passage_embeddings, query_embedding)

        return [float(score) for score in scores]
