from fastapi import FastAPI

from app.api.health import router as health_router
from app.api.recommend import router as recommend_router
from app.api.taste_map import router as taste_map_router
from app.api.taste_twin import router as taste_twin_router


def create_app():
    app = FastAPI(
        title="Taste Twin API",
        version="1.0.0",
        description="Hybrid anime recommendations, Taste Map visualization, and Taste Twin matching.",
    )

    routers = [health_router, recommend_router, taste_map_router, taste_twin_router]
    for router in routers:
        app.include_router(router, prefix="/api/v1")
        app.include_router(router)

    @app.get("/", tags=["health"])
    def home():
        return {"message": "Taste Twin API Running", "docs": "/docs", "versioned_api": "/api/v1"}

    return app


app = create_app()
