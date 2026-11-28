
# import logging
# import os

# import numpy as np
# from huggingface_hub import InferenceClient

# logger = logging.getLogger(__name__)

# MODEL_NAME = "intfloat/multilingual-e5-base"
# BATCH_SIZE = 16

# QUERY_PREFIX = "query: "
# PASSAGE_PREFIX = "passage: "


# class EmbeddingService:

#     def __init__(self, token: str):
#         self._client = InferenceClient(
#             provider="hf-inference",
#             api_key=token
#         )

#     @classmethod
#     def load(cls):
#         token = os.getenv("HF_TOKEN")

#         if not token:
#             raise ValueError("HF_TOKEN belum dikonfigurasi")

#         logger.info("Menggunakan Hugging Face Inference API")
#         return cls(token)

#     def encode_queries(self, texts: list[str]) -> np.ndarray:
#         return self._encode(
#             [QUERY_PREFIX + text for text in texts]
#         )

#     def encode_passages(self, texts: list[str]) -> np.ndarray:
#         return self._encode(
#             [PASSAGE_PREFIX + text for text in texts]
#         )

#     def _encode(self, texts: list[str]) -> np.ndarray:
#         if not texts:
#             return np.empty((0, 768), dtype=np.float32)

#         results = []

#         for i in range(0, len(texts), BATCH_SIZE):
#             batch = texts[i:i + BATCH_SIZE]

#             embeddings = self._client.feature_extraction(
#                 batch,
#                 model=MODEL_NAME
#             )

#             embeddings = np.asarray(
#                 embeddings,
#                 dtype=np.float32
#             )

#             # Normalize embedding secara lokal
#             norms = np.linalg.norm(
#                 embeddings,
#                 axis=1,
#                 keepdims=True
#             )

#             embeddings = embeddings / np.maximum(
#                 norms, 1e-12
#             )

#             results.append(embeddings)

#         return np.vstack(results)


import logging
import os

import numpy as np
from huggingface_hub import InferenceClient

logger = logging.getLogger(__name__)

MODEL_NAME = "intfloat/multilingual-e5-base"
BATCH_SIZE = 16

QUERY_PREFIX = "query: "
PASSAGE_PREFIX = "passage: "


class EmbeddingService:

    def __init__(self, token: str):
        self._client = InferenceClient(
            provider="hf-inference",
            api_key=token,
            timeout=120,
        )

    @classmethod
    def load(cls):
        token = os.getenv("HF_TOKEN")

        if not token:
            raise ValueError("HF_TOKEN belum dikonfigurasi")

        logger.info(
            "Menginisialisasi Hugging Face Inference Client: %s",
            MODEL_NAME
        )

        return cls(token)

    def encode_queries(self, texts: list[str]) -> np.ndarray:
        prefixed = [
            QUERY_PREFIX + text for text in texts
        ]
        return self._encode(prefixed)

    def encode_passages(self, texts: list[str]) -> np.ndarray:
        prefixed = [
            PASSAGE_PREFIX + text for text in texts
        ]
        return self._encode(prefixed)

    def _encode(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.empty((0, 768), dtype=np.float32)

        results = []

        for i in range(0, len(texts), BATCH_SIZE):
            batch = texts[i:i + BATCH_SIZE]

            logger.info(
                "Meminta embedding batch %d, jumlah teks: %d",
                i // BATCH_SIZE + 1,
                len(batch)
            )

            embeddings = self._client.feature_extraction(
                batch,
                model=MODEL_NAME
            )

            embeddings = np.asarray(
                embeddings,
                dtype=np.float32
            )

            if embeddings.ndim != 2:
                raise ValueError(
                    "Hasil embedding harus 2 dimensi, "
                    f"tetapi menerima shape {embeddings.shape}"
                )

            if embeddings.shape[0] != len(batch):
                raise ValueError(
                    "Jumlah embedding tidak sesuai dengan "
                    f"jumlah teks: {embeddings.shape}"
                )

            if not np.isfinite(embeddings).all():
                raise ValueError(
                    "Embedding mengandung nilai NaN atau Inf"
                )

            # Normalize embedding
            norms = np.linalg.norm(
                embeddings,
                axis=1,
                keepdims=True
            )

            embeddings = embeddings / np.maximum(
                norms, 1e-12
            )

            results.append(embeddings)

        return np.vstack(results)
