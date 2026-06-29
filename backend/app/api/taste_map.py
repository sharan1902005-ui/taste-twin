from fastapi import APIRouter, HTTPException, Query

from app.models.schemas import NearbyUser, TasteMapPoint
from app.services.taste_map import nearby_users, taste_map, user_position


router = APIRouter(tags=["taste-map"])


@router.get("/taste-map", response_model=list[TasteMapPoint], summary="Return Taste Map coordinates")
def get_map(limit: int | None = Query(default=None, ge=1, le=100000)):
    try:
        return taste_map(limit=limit)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.get("/user-position/{user_index}", response_model=TasteMapPoint, summary="Return one user's map position")
def get_user_position(user_index: int):
    try:
        return user_position(user_index)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except IndexError as exc:
        raise HTTPException(status_code=404, detail={"error": str(exc)}) from exc


@router.get("/nearby-users/{user_index}", response_model=list[NearbyUser], summary="Return nearby Taste Map users")
def get_nearby_users(user_index: int, n: int = Query(default=10, ge=1, le=100)):
    try:
        return nearby_users(user_index=user_index, n=n)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except IndexError as exc:
        raise HTTPException(status_code=404, detail={"error": str(exc)}) from exc
