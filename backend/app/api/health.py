from fastapi import APIRouter

from app.models.loaders import artifact_status, models_loaded
from app.models.schemas import HealthResponse


router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse, summary="Check API and artifact health")
def health():
    status = artifact_status()
    return {
        "status": "ok",
        "model_loaded": models_loaded(),
        "loaded_components": status,
    }
