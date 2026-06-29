from fastapi import APIRouter, HTTPException

from app.models.schemas import TasteTwinResponse
from app.services.taste_twin import taste_twin


router = APIRouter(tags=["taste-twin"])


@router.get("/taste-twin/{user_index}", response_model=TasteTwinResponse, summary="Find a user's Taste Twin")
def get_taste_twin(user_index: int):
    try:
        return taste_twin(user_index)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except IndexError as exc:
        raise HTTPException(status_code=404, detail={"error": str(exc)}) from exc
