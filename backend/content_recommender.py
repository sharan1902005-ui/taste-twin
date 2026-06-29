from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


BASE_DIR = Path(__file__).parent
EMBEDDINGS_DIR = BASE_DIR / "training" / "artifacts" / "embeddings"


def _split_tags(value):
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return set()
    return {item.strip() for item in str(value).split(",") if item.strip()}


@lru_cache(maxsize=1)
def load_content_artifacts():
    embeddings_path = EMBEDDINGS_DIR / "anime_embeddings.pkl"
    metadata_path = EMBEDDINGS_DIR / "content_metadata.pkl"

    missing = [str(path) for path in [embeddings_path, metadata_path] if not path.exists()]
    if missing:
        raise FileNotFoundError(
            "Missing content recommender artifacts. Run backend/training/run_content_embeddings.py first. "
            f"Missing: {', '.join(missing)}"
        )

    embeddings = joblib.load(embeddings_path).astype("float32")
    metadata = joblib.load(metadata_path)
    return embeddings, metadata


def build_user_embedding(watched, ratings, embeddings):
    watched = np.asarray(watched, dtype="int32")
    ratings = np.asarray(ratings, dtype="float32")

    if watched.ndim != 1 or ratings.ndim != 1 or len(watched) != len(ratings):
        raise ValueError("watched and ratings must be one-dimensional arrays with the same length.")
    if len(watched) == 0:
        raise ValueError("At least one watched anime is required.")
    if np.any(watched < 0) or np.any(watched >= len(embeddings)):
        raise IndexError("watched contains an anime index outside the embeddings range.")
    if np.any(ratings <= 0):
        raise ValueError("ratings must be positive numbers.")

    vectors = embeddings[watched]
    return np.sum(vectors * ratings.reshape(-1, 1), axis=0) / ratings.sum()


def recommend_from_anime(anime_index, top_n=10):
    embeddings, _ = load_content_artifacts()
    if anime_index < 0 or anime_index >= len(embeddings):
        raise IndexError("anime_index is outside the embeddings range.")

    scores = cosine_similarity([embeddings[anime_index]], embeddings).flatten()
    ids = np.argsort(scores)[::-1]
    return ids[1 : top_n + 1].tolist()


def _explain_recommendation(watched, rec_index, metadata):
    rec = metadata[rec_index]
    rec_genres = _split_tags(rec.get("Genres"))
    rec_themes = _split_tags(rec.get("Themes"))
    rec_studios = _split_tags(rec.get("Studios"))

    user_genres = set()
    user_themes = set()
    user_studios = set()
    for index in watched:
        item = metadata[int(index)]
        user_genres |= _split_tags(item.get("Genres"))
        user_themes |= _split_tags(item.get("Themes"))
        user_studios |= _split_tags(item.get("Studios"))

    return {
        "shared_genres": sorted(user_genres & rec_genres),
        "shared_themes": sorted(user_themes & rec_themes),
        "shared_studios": sorted(user_studios & rec_studios),
        "shared_studio": bool(user_studios & rec_studios),
    }


def recommend_for_user(watched, ratings, top_n=10):
    embeddings, metadata = load_content_artifacts()
    watched_array = np.asarray(watched, dtype="int32")
    user_embedding = build_user_embedding(watched_array, ratings, embeddings)

    scores = cosine_similarity([user_embedding], embeddings).flatten()
    scores[watched_array] = -1
    recommendation_ids = np.argsort(scores)[::-1][:top_n]

    recommendations = []
    for index in recommendation_ids:
        item = metadata[int(index)]
        recommendations.append(
            {
                "anime_index": int(index),
                "mal_id": item.get("MAL_ID"),
                "anime": item.get("Name"),
                "score": float(scores[index]),
                **_explain_recommendation(watched_array, int(index), metadata),
            }
        )
    return recommendations
