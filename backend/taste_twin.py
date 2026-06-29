from collections import Counter
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import scipy.sparse as sp


BASE_DIR = Path(__file__).parent
ARTIFACTS_DIR = BASE_DIR / "training" / "artifacts"
MATRICES_DIR = ARTIFACTS_DIR / "matrices"
MODELS_DIR = ARTIFACTS_DIR / "models"
EMBEDDINGS_DIR = ARTIFACTS_DIR / "embeddings"
PROCESSED_DIR = BASE_DIR / "training" / "processed"
ENCODERS_DIR = ARTIFACTS_DIR / "encoders"


def _split_tags(value):
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return []
    return [item.strip() for item in str(value).split(",") if item.strip()]


def _badge(score):
    if score >= 95:
        return "Anime Soulmates"
    if score >= 90:
        return "Twin Flames"
    if score >= 80:
        return "Close Friends"
    if score >= 70:
        return "Similar Taste"
    return "Different Worlds"


def _load_user_vectors():
    user_vectors = joblib.load(MATRICES_DIR / "user_vectors.pkl").astype("float32")
    sigma_path = MATRICES_DIR / "sigma.pkl"
    if sigma_path.exists():
        sigma = joblib.load(sigma_path).astype("float32")
        if sigma.ndim == 2 and user_vectors.shape[1] == sigma.shape[0]:
            user_vectors = user_vectors @ sigma
    return user_vectors


def _load_aligned_metadata():
    content_metadata_path = EMBEDDINGS_DIR / "content_metadata.pkl"
    if content_metadata_path.exists():
        return joblib.load(content_metadata_path)

    anime_path = PROCESSED_DIR / "anime.parquet"
    encoder_path = ENCODERS_DIR / "anime_encoder.pkl"
    if not anime_path.exists() or not encoder_path.exists():
        raise FileNotFoundError(
            "Missing anime metadata artifacts. Run backend/training/run_preprocessing.py "
            "and backend/training/run_content_embeddings.py first."
        )

    anime = pd.read_parquet(anime_path)
    anime_encoder = joblib.load(encoder_path)
    aligned = pd.DataFrame({"MAL_ID": anime_encoder.classes_}).merge(anime, on="MAL_ID", how="left")
    return aligned.to_dict(orient="records")


@lru_cache(maxsize=1)
def load_taste_twin_artifacts():
    twin_cache_path = ARTIFACTS_DIR / "taste_twins.parquet"
    nn_path = MODELS_DIR / "user_nn.pkl"
    matrix_path = MATRICES_DIR / "user_anime.npz"

    missing = [str(path) for path in [twin_cache_path, nn_path, matrix_path] if not path.exists()]
    if missing:
        raise FileNotFoundError(
            "Missing Taste Twin artifacts. Run backend/training/run_taste_twins.py after SVD training. "
            f"Missing: {', '.join(missing)}"
        )

    twins = pd.read_parquet(twin_cache_path)
    nn = joblib.load(nn_path)
    user_vectors = _load_user_vectors()
    rating_matrix = sp.load_npz(matrix_path).tocsr()
    metadata = _load_aligned_metadata()
    return twins, nn, user_vectors, rating_matrix, metadata


def _top_rated(row, limit=10, threshold=8):
    if row.nnz == 0:
        return []
    anime_ids = row.indices
    ratings = row.data
    order = np.argsort(ratings)[::-1]
    result = []
    for position in order:
        if ratings[position] < threshold:
            continue
        result.append((int(anime_ids[position]), float(ratings[position])))
        if len(result) == limit:
            break
    return result


def _title(anime_index, metadata):
    if anime_index >= len(metadata):
        return f"Anime {anime_index}"
    return metadata[anime_index].get("Name") or f"Anime {anime_index}"


def _genre_counter(favorites, metadata):
    counts = Counter()
    for anime_index, rating in favorites:
        if anime_index >= len(metadata):
            continue
        for genre in _split_tags(metadata[anime_index].get("Genres")):
            counts[genre] += rating
    return counts


def _rating_correlation(user_row, twin_row):
    common = np.intersect1d(user_row.indices, twin_row.indices, assume_unique=True)
    if len(common) < 2:
        return 0.0
    user_values = user_row[:, common].toarray().ravel()
    twin_values = twin_row[:, common].toarray().ravel()
    corr = np.corrcoef(user_values, twin_values)[0, 1]
    if np.isnan(corr):
        return 0.0
    return float((corr + 1) / 2)


def _compatibility(latent_similarity, shared_favorites, user_favorites, twin_favorites, shared_genres, user_genres, twin_genres, correlation):
    favorites_score = len(shared_favorites) / max(len(set(user_favorites) | set(twin_favorites)), 1)
    genre_score = len(shared_genres) / max(len(set(user_genres) | set(twin_genres)), 1)
    latent_score = latent_similarity / 100
    score = (
        0.35 * latent_score
        + 0.30 * favorites_score
        + 0.20 * genre_score
        + 0.15 * correlation
    )
    return {
        "score": round(score * 100, 1),
        "latent_similarity": round(latent_score * 100, 1),
        "shared_favorites": round(favorites_score * 100, 1),
        "genre_overlap": round(genre_score * 100, 1),
        "rating_correlation": round(correlation * 100, 1),
    }


def get_taste_twin(user_index):
    twins, _, user_vectors, rating_matrix, metadata = load_taste_twin_artifacts()
    if user_index < 0 or user_index >= len(twins) or user_index >= rating_matrix.shape[0]:
        raise IndexError("user_index is outside the Taste Twin range.")

    twin_row = twins.iloc[user_index]
    twin_index = int(twin_row["twin"])
    latent_similarity = float(twin_row["similarity"])

    user_rating_row = rating_matrix.getrow(user_index)
    twin_rating_row = rating_matrix.getrow(twin_index)
    user_favorites = _top_rated(user_rating_row, limit=20)
    twin_favorites = _top_rated(twin_rating_row, limit=30)
    user_favorite_ids = [anime_index for anime_index, _ in user_favorites]
    twin_favorite_ids = [anime_index for anime_index, _ in twin_favorites]

    shared_ids = [anime_index for anime_index in user_favorite_ids if anime_index in set(twin_favorite_ids)]
    watched = set(user_rating_row.indices.tolist())
    twin_recommendations = [
        {
            "anime_index": anime_index,
            "anime_id": metadata[anime_index].get("MAL_ID") if anime_index < len(metadata) else None,
            "title": _title(anime_index, metadata),
            "twin_rating": rating,
        }
        for anime_index, rating in twin_favorites
        if anime_index not in watched
    ][:10]

    user_genres = _genre_counter(user_favorites, metadata)
    twin_genres = _genre_counter(twin_favorites, metadata)
    shared_genres = sorted(set(user_genres) & set(twin_genres))
    user_only_genres = [genre for genre, _ in (user_genres - twin_genres).most_common(5)]
    twin_only_genres = [genre for genre, _ in (twin_genres - user_genres).most_common(5)]
    correlation = _rating_correlation(user_rating_row, twin_rating_row)
    compatibility = _compatibility(
        latent_similarity,
        shared_ids,
        user_favorite_ids,
        twin_favorite_ids,
        shared_genres,
        user_genres,
        twin_genres,
        correlation,
    )

    return {
        "user": {"id": int(user_index)},
        "twin": {
            "id": twin_index,
            "similarity": round(latent_similarity, 1),
            "badge": _badge(compatibility["score"]),
        },
        "similarity": round(latent_similarity, 1),
        "compatibility": compatibility,
        "shared_favorites": [_title(anime_index, metadata) for anime_index in shared_ids[:10]],
        "recommended_from_twin": twin_recommendations,
        "shared_genres": shared_genres,
        "taste_difference": {
            "you_like": user_only_genres,
            "twin_likes": twin_only_genres,
        },
        "trace": {
            "user_vector_dimensions": int(user_vectors.shape[1]),
            "cosine_similarity": round(latent_similarity / 100, 4),
            "shared_favorite_count": len(shared_ids),
            "shared_genre_count": len(shared_genres),
            "rating_correlation": compatibility["rating_correlation"],
        },
    }
