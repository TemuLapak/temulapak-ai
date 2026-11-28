# import numpy as np


# def cosine_similarity_matrix(query_embeddings: np.ndarray, passage_embeddings: np.ndarray) -> np.ndarray:
#     if query_embeddings.ndim != 2 or passage_embeddings.ndim != 2:
#         raise ValueError("Embedding harus berbentuk matriks 2 dimensi.")
#     if query_embeddings.shape[1] != passage_embeddings.shape[1]:
#         raise ValueError("Dimensi embedding UMKM dan event tidak sama.")
#     return np.dot(query_embeddings, passage_embeddings.T)


# def top_k_indices(scores: np.ndarray, k: int) -> np.ndarray:
#     k = min(k, scores.shape[0])
#     return np.argsort(scores)[::-1][:k]



import numpy as np


def cosine_similarity_matrix(
    query_embeddings: np.ndarray,
    passage_embeddings: np.ndarray
) -> np.ndarray:

    if query_embeddings.ndim != 2 or passage_embeddings.ndim != 2:
        raise ValueError("Embedding harus berbentuk matriks 2 dimensi.")

    if query_embeddings.shape[1] != passage_embeddings.shape[1]:
        raise ValueError("Dimensi embedding UMKM dan event tidak sama.")

    if not np.isfinite(query_embeddings).all():
        raise ValueError("Embedding UMKM mengandung NaN atau Inf.")

    if not np.isfinite(passage_embeddings).all():
        raise ValueError("Embedding event mengandung NaN atau Inf.")

    return np.dot(query_embeddings, passage_embeddings.T)


def top_k_indices(scores: np.ndarray, k: int) -> np.ndarray:
    if scores.ndim != 1:
        raise ValueError("Scores harus berupa array 1 dimensi.")

    if k < 1:
        raise ValueError("k harus minimal 1.")

    k = min(k, len(scores))

    return np.argsort(scores)[::-1][:k]
