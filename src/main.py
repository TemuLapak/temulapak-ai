import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from src.preprocessing.embedding import EmbeddingService
from src.recomendation.recomendation import (
    RecommendationRequest,
    RecommendationResponse,
    generate_recommendations,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("ml_service")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Memuat model multilingual-e5...")
    app.state.embedder = EmbeddingService.load()
    logger.info("Model siap digunakan.")
    yield


app = FastAPI(
    title="UMKM Event Recommendation ML Service",
    version="1.0.0",
    description="Rekomendasi event untuk UMKM memakai embedding multilingual-e5 dan cosine similarity.",
    lifespan=lifespan,
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"detail": "Payload tidak valid.", "errors": jsonable_encoder(exc.errors())},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Error tidak terduga pada %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"detail": "Terjadi kesalahan internal pada ML service."},
    )


@app.get("/health")
def health(request: Request):
    return {
        "status": "ok",
        "model_loaded": getattr(request.app.state, "embedder", None) is not None,
    }


@app.post("/api/recommendations", response_model=RecommendationResponse)
def recommend(payload: RecommendationRequest, request: Request) -> RecommendationResponse:
    return generate_recommendations(payload, request.app.state.embedder)
