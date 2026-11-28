import logging
import os
import threading
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)

ROOT_DIR = Path(__file__).resolve().parents[2]
DEFAULT_MODEL_NAME = "intfloat/multilingual-e5-base"
DEFAULT_MODEL_DIR = ROOT_DIR / "models" / "multilingual-e5-base"

QUERY_PREFIX = "query: "
PASSAGE_PREFIX = "passage: "
BATCH_SIZE = 16


class EmbeddingService:

    def __init__(self, model: SentenceTransformer):
        self._model = model
        self._lock = threading.Lock()

    @classmethod
    def load(cls, model_name: str | None = None, model_dir: str | Path | None = None) -> "EmbeddingService":
        model_name = model_name or os.getenv("MODEL_NAME", DEFAULT_MODEL_NAME)
        model_dir = Path(model_dir or os.getenv("MODEL_DIR", DEFAULT_MODEL_DIR))

        if model_dir.exists() and any(model_dir.iterdir()):
            logger.info("Memuat model dari penyimpanan lokal: %s", model_dir)
            model = SentenceTransformer(str(model_dir))
        else:
            # Tidak menyimpan salinan model ke disk. Model diambil dari Hugging Face
            # (cache bawaan sentence-transformers dipakai ulang di start berikutnya).
            logger.info("Model lokal tidak ditemukan. Memuat %s dari Hugging Face", model_name)
            model = SentenceTransformer(model_name)

        return cls(model)

    def encode_queries(self, texts: list[str]) -> np.ndarray:
        return self._encode([QUERY_PREFIX + text for text in texts])

    def encode_passages(self, texts: list[str]) -> np.ndarray:
        return self._encode([PASSAGE_PREFIX + text for text in texts])

    def _encode(self, texts: list[str]) -> np.ndarray:
        with self._lock:
            return self._model.encode(
                texts,
                batch_size=BATCH_SIZE,
                show_progress_bar=False,
                convert_to_numpy=True,
                normalize_embeddings=True,
            )
