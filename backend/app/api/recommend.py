from time import perf_counter

from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    ContentRecommendationResponse,
    ContentRecommendRequest,
    RecommendationResponse,
    RecommendRequest,
)
from app.services.content import recommend_content
from app.services.hybrid import recommend as recommend_hybrid
from app.utils.logger import log_api_event, now_ms


router = APIRouter(tags=["recommendations"])


def _ratings_payload(payload: RecommendRequest):
    return [{"anime": item.anime_id, "rating": item.rating} for item in payload.ratings]


@router.post(
    "/recommend",
    response_model=list[RecommendationResponse],
    summary="Generate hybrid anime recommendations",
)
def recommend(payload: RecommendRequest):
    started_at = perf_counter()
    request_data = payload.model_dump()
    try:
        response = recommend_hybrid(ratings=_ratings_payload(payload), top_n=payload.top_n)
        log_api_event("/recommend", request_data, response, now_ms(started_at))
        return response
    except FileNotFoundError as exc:
        log_api_event("/recommend", request_data, None, now_ms(started_at), error=str(exc))
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except (ValueError, IndexError) as exc:
        log_api_event("/recommend", request_data, None, now_ms(started_at), error=str(exc))
        raise HTTPException(status_code=400, detail={"error": str(exc)}) from exc


@router.post(
    "/content-recommend",
    response_model=list[ContentRecommendationResponse],
    summary="Generate content-only recommendations",
)
def content_recommend(payload: ContentRecommendRequest):
    try:
        return recommend_content(
            watched=payload.watched,
            ratings=payload.ratings,
            top_n=payload.top_n,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except (ValueError, IndexError) as exc:
        raise HTTPException(status_code=400, detail={"error": str(exc)}) from exc
