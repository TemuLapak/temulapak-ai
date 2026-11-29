# from pydantic import BaseModel, Field, field_validator

# from src.preprocessing.embedding import EmbeddingService
# from src.preprocessing.preprocessing import preprocess_events, preprocess_umkm
# from src.preprocessing.similarity import cosine_similarity_matrix, top_k_indices

import numpy as np

from pydantic import BaseModel, Field, field_validator

from src.preprocessing.embedding import EmbeddingService
from src.preprocessing.preprocessing import preprocess_events, preprocess_umkm
from src.preprocessing.similarity import top_k_indices

DEFAULT_TOP_N = 3
MAX_TOP_N = 20


# ---------------------------------------------------------------------------
# Schema request
# ---------------------------------------------------------------------------

def _ensure_not_blank(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("tidak boleh kosong")
    return value


class UMKMInput(BaseModel):

    id: int | str
    msme_name: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default="", max_length=5000)

    @field_validator("msme_name", "category")
    @classmethod
    def check_not_blank(cls, value: str) -> str:
        return _ensure_not_blank(value)


class EventInput(BaseModel):

    id: int | str
    event_name: str = Field(min_length=1, max_length=200)
    theme: str | None = Field(default="", max_length=100)
    description: str | None = Field(default="", max_length=5000)

    @field_validator("event_name")
    @classmethod
    def check_not_blank(cls, value: str) -> str:
        return _ensure_not_blank(value)


class RecommendationRequest(BaseModel):
    umkm: list[UMKMInput] = Field(min_length=1)
    events: list[EventInput] = Field(min_length=1)
    top_n: int = Field(default=DEFAULT_TOP_N, ge=1, le=MAX_TOP_N)


# ---------------------------------------------------------------------------
# Schema response
# ---------------------------------------------------------------------------

class RecommendedEvent(BaseModel):
    ranking: int
    event_id: int | str
    nama_event: str
    kategori_event: str
    similarity_score: float


class UMKMRecommendation(BaseModel):
    umkm_id: int | str
    nama_umkm: str
    kategori_umkm: str
    recommendations: list[RecommendedEvent]


class RecommendationResponse(BaseModel):
    top_n: int
    total_umkm: int
    total_events: int
    results: list[UMKMRecommendation]


# ---------------------------------------------------------------------------
# Proses rekomendasi
# ---------------------------------------------------------------------------

def generate_recommendations(
    request: RecommendationRequest,
    embedder: EmbeddingService,
) -> RecommendationResponse:

    umkm_rows = preprocess_umkm(request.umkm)
    event_rows = preprocess_events(request.events)

    event_texts = [
        row["teks_model"]
        for row in event_rows
    ]

    similarity_scores = []

    for umkm in umkm_rows:

        scores = embedder.compare_query_to_passages(
            query=umkm["teks_model"],
            passages=event_texts
        )

        similarity_scores.append(scores)

    similarity = np.asarray(
        similarity_scores,
        dtype=np.float32
    )

    top_n = min(request.top_n, len(event_rows))

    results: list[UMKMRecommendation] = []

    for umkm_idx, umkm in enumerate(umkm_rows):

        scores = similarity[umkm_idx]

        recommendations = []

        for rank, event_idx in enumerate(
            top_k_indices(scores, top_n),
            start=1
        ):

            event = event_rows[int(event_idx)]

            recommendations.append(
                RecommendedEvent(
                    ranking=rank,
                    event_id=event["id"],
                    nama_event=event["nama_event_asli"],
                    kategori_event=event["kategori_asli"],
                    similarity_score=round(
                        float(scores[event_idx]), 4
                    ),
                )
            )

        results.append(
            UMKMRecommendation(
                umkm_id=umkm["id"],
                nama_umkm=umkm["nama_asli"],
                kategori_umkm=umkm["kategori_asli"],
                recommendations=recommendations,
            )
        )

    return RecommendationResponse(
        top_n=top_n,
        total_umkm=len(umkm_rows),
        total_events=len(event_rows),
        results=results,
    )
