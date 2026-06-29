from typing import Any

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, field_validator, model_validator


class AnimeRating(BaseModel):
    anime_id: int = Field(
        ...,
        ge=0,
        validation_alias=AliasChoices("anime_id", "anime"),
        description="Internal encoded anime index used by the trained artifacts.",
        examples=[90],
    )
    rating: float = Field(..., ge=1, le=10, description="User rating from 1 to 10.", examples=[9])


class RecommendRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "ratings": [
                        {"anime_id": 11, "rating": 10},
                        {"anime_id": 90, "rating": 9},
                    ],
                    "top_n": 10,
                }
            ]
        }
    )

    ratings: list[AnimeRating] = Field(..., min_length=1)
    top_n: int = Field(default=10, ge=1, le=100)

    @model_validator(mode="after")
    def validate_unique_anime(self):
        anime_ids = [item.anime_id for item in self.ratings]
        if len(anime_ids) != len(set(anime_ids)):
            raise ValueError("Duplicate anime IDs are not allowed.")
        return self


class ContentRecommendRequest(BaseModel):
    watched: list[int] = Field(..., min_length=1, examples=[[1, 42, 90]])
    ratings: list[float] = Field(..., min_length=1, examples=[[10, 8, 9]])
    top_n: int = Field(default=10, ge=1, le=100)

    @model_validator(mode="after")
    def validate_lengths_and_ratings(self):
        if len(self.watched) != len(self.ratings):
            raise ValueError("watched and ratings must have the same length.")
        if len(self.watched) != len(set(self.watched)):
            raise ValueError("Duplicate watched anime IDs are not allowed.")
        return self

    @field_validator("ratings")
    @classmethod
    def validate_rating_bounds(cls, ratings):
        if any(rating < 1 or rating > 10 for rating in ratings):
            raise ValueError("Ratings must be between 1 and 10.")
        return ratings


class NeighborSupport(BaseModel):
    similar_users: int = 0
    high_rating_count: int = 0
    average_neighbor_rating: float = 0
    taste_twin: dict[str, Any] | None = None


class RecommendationReason(BaseModel):
    liked: list[str] = []
    genres: list[str] = []
    themes: list[str] = []
    studios: list[str] = []
    similar_users: int = 0
    neighbor_support: NeighborSupport | dict[str, Any] | None = None
    taste_twin: dict[str, Any] | None = None


class ConfidenceBreakdown(BaseModel):
    overall: int
    collaborative: int
    content: int
    neighbor_support: int


class RecommendationTrace(BaseModel):
    cf_score: float
    content_score: float
    popularity_penalty: float
    hybrid_score: float
    final_score: float
    cf_weight: float
    content_weight: float


class RecommendationResponse(BaseModel):
    anime_id: int | None = None
    anime_index: int
    title: str | None = None
    score: float
    match: int
    confidence: str
    reason: RecommendationReason
    confidence_breakdown: ConfidenceBreakdown
    evidence: dict[str, Any] = {}
    evidence_graph: dict[str, Any] = {}
    trace: RecommendationTrace


class ContentRecommendationResponse(BaseModel):
    anime_index: int
    mal_id: int | None = None
    anime: str | None = None
    score: float
    shared_genres: list[str] = []
    shared_themes: list[str] = []
    shared_studios: list[str] = []
    shared_studio: bool = False


class TasteMapPoint(BaseModel):
    user_index: int
    user_id: int
    x: float
    y: float
    cluster: int
    cluster_label: str
    favorite_anime: list[str] = []
    average_rating: float = 0


class NearbyUser(TasteMapPoint):
    distance: float


class TwinRecommendation(BaseModel):
    anime_index: int
    anime_id: int | None = None
    title: str
    twin_rating: float


class CompatibilityBreakdown(BaseModel):
    score: float
    latent_similarity: float
    shared_favorites: float
    genre_overlap: float
    rating_correlation: float


class TasteTwinResponse(BaseModel):
    user: dict[str, int]
    twin: dict[str, Any]
    similarity: float
    compatibility: CompatibilityBreakdown
    shared_favorites: list[str]
    recommended_from_twin: list[TwinRecommendation]
    shared_genres: list[str]
    taste_difference: dict[str, list[str]]
    trace: dict[str, Any]


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    loaded_components: dict[str, bool]
