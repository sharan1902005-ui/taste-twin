import json
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import scipy.sparse as sp
from sklearn.metrics.pairwise import cosine_similarity

from content_recommender import build_user_embedding, load_content_artifacts


BASE_DIR = Path(__file__).parent
ARTIFACTS_DIR = BASE_DIR / "training" / "artifacts"
EMBEDDINGS_DIR = ARTIFACTS_DIR / "embeddings"
MATRICES_DIR = ARTIFACTS_DIR / "matrices"
LOGS_DIR = BASE_DIR / "training" / "logs"
RECOMMENDATION_LOG = LOGS_DIR / "recommendation_logs.parquet"

DEFAULT_HYBRID_CONFIG = {
    "candidate_limit": 100,
    "popularity_penalty": 0.08,
    "diversity_threshold": 0.90,
    "latent_dim": 50,
    "neighbor_count": 5,
    "liked_rating_threshold": 8,
    "neighbor_rating_threshold": 9,
}


def get_weights(ratings_count):
    if ratings_count < 5:
        return 0.2, 0.8
    if ratings_count < 20:
        return 0.5, 0.5
    return 0.8, 0.2


@lru_cache(maxsize=1)
def load_hybrid_artifacts():
    embeddings, metadata = load_content_artifacts()
    config_path = ARTIFACTS_DIR / "hybrid_config.json"
    config = DEFAULT_HYBRID_CONFIG.copy()
    if config_path.exists():
        with config_path.open("r", encoding="utf-8") as file:
            config.update(json.load(file))

    popularity_path = EMBEDDINGS_DIR / "popularity.pkl"
    popularity = (
        joblib.load(popularity_path).astype("float32")
        if popularity_path.exists()
        else np.zeros(len(embeddings), dtype="float32")
    )

    similarity_path = EMBEDDINGS_DIR / "content_similarity.pkl"
    content_similarity = joblib.load(similarity_path).astype("float32") if similarity_path.exists() else None

    anime_vectors_path = MATRICES_DIR / "anime_vectors.pkl"
    sigma_path = MATRICES_DIR / "sigma.pkl"
    user_vectors_path = MATRICES_DIR / "user_vectors.pkl"
    matrix_path = MATRICES_DIR / "user_anime.npz"
    if anime_vectors_path.exists():
        anime_vectors = joblib.load(anime_vectors_path).astype("float32").T
        sigma = joblib.load(sigma_path).astype("float32") if sigma_path.exists() else None
        if sigma is not None and sigma.ndim == 2:
            anime_vectors = anime_vectors @ sigma
    else:
        anime_vectors = None
        sigma = None

    if user_vectors_path.exists():
        user_vectors = joblib.load(user_vectors_path).astype("float32")
        if sigma is not None and sigma.ndim == 2 and user_vectors.shape[1] == sigma.shape[0]:
            user_vectors = user_vectors @ sigma
    else:
        user_vectors = None

    rating_matrix = sp.load_npz(matrix_path).tocsr() if matrix_path.exists() else None

    return {
        "embeddings": embeddings,
        "metadata": metadata,
        "config": config,
        "popularity": popularity,
        "content_similarity": content_similarity,
        "anime_vectors": anime_vectors,
        "user_vectors": user_vectors,
        "rating_matrix": rating_matrix,
    }


def _validate_ratings(ratings):
    if not ratings:
        raise ValueError("At least one rating is required.")

    watched = np.asarray([item["anime"] for item in ratings], dtype="int32")
    values = np.asarray([item["rating"] for item in ratings], dtype="float32")
    if np.any(values <= 0):
        raise ValueError("ratings must be positive numbers.")
    return watched, values


def _normalize_scores(scores):
    scores = np.asarray(scores, dtype="float32")
    min_score = float(np.min(scores))
    max_score = float(np.max(scores))
    if max_score <= min_score:
        return np.zeros_like(scores, dtype="float32")
    return (scores - min_score) / (max_score - min_score)


def _content_scores(watched, rating_values, embeddings):
    user_embedding = build_user_embedding(watched, rating_values, embeddings)
    scores = cosine_similarity([user_embedding], embeddings).flatten().astype("float32")
    return (scores + 1.0) / 2.0


def _cf_scores(watched, rating_values, anime_vectors, anime_count):
    if anime_vectors is None:
        return np.zeros(anime_count, dtype="float32")

    valid = watched < len(anime_vectors)
    profile = np.sum(anime_vectors[watched[valid]] * rating_values[valid, None], axis=0)
    rating_sum = float(rating_values[valid].sum())
    if rating_sum <= 0:
        return np.zeros(anime_count, dtype="float32")

    profile /= rating_sum
    raw_scores = anime_vectors @ profile
    return _normalize_scores(raw_scores)


def _cf_profile(watched, rating_values, anime_vectors):
    if anime_vectors is None:
        return None
    valid = watched < len(anime_vectors)
    if not np.any(valid):
        return None
    rating_sum = float(rating_values[valid].sum())
    if rating_sum <= 0:
        return None
    return np.sum(anime_vectors[watched[valid]] * rating_values[valid, None], axis=0) / rating_sum


def _top_candidates(scores, watched, limit):
    scores = scores.copy()
    scores[watched] = -1
    limit = min(limit, len(scores))
    candidate_ids = np.argpartition(scores, -limit)[-limit:]
    return candidate_ids[np.argsort(scores[candidate_ids])[::-1]].tolist()


def _max_similarity(index, selected, embeddings, content_similarity):
    if not selected:
        return 0.0
    if content_similarity is not None:
        return float(np.max(content_similarity[index, selected]))
    sims = embeddings[selected] @ embeddings[index]
    return float(np.max(sims))


def _diversity_rerank(ranked, top_n, embeddings, content_similarity, threshold):
    selected = []
    deferred = []
    for index in ranked:
        if _max_similarity(index, selected, embeddings, content_similarity) < threshold:
            selected.append(index)
        else:
            deferred.append(index)
        if len(selected) == top_n:
            return selected
    return (selected + deferred)[:top_n]


def _split_tags(value):
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return set()
    return {item.strip() for item in str(value).split(",") if item.strip()}


def _titles(indices, metadata):
    return [metadata[int(index)].get("Name") for index in indices if metadata[int(index)].get("Name")]


def _metadata_overlap(watched, target_index, metadata):
    target = metadata[int(target_index)]
    target_genres = _split_tags(target.get("Genres"))
    target_themes = _split_tags(target.get("Themes"))
    target_studios = _split_tags(target.get("Studios"))

    user_genres = set()
    user_themes = set()
    user_studios = set()
    for index in watched:
        item = metadata[int(index)]
        user_genres |= _split_tags(item.get("Genres"))
        user_themes |= _split_tags(item.get("Themes"))
        user_studios |= _split_tags(item.get("Studios"))

    return {
        "genres": sorted(user_genres & target_genres),
        "themes": sorted(user_themes & target_themes),
        "studios": sorted(user_studios & target_studios),
    }


def _influential_liked(watched, rating_values, target_index, embeddings, metadata, limit=3):
    similarities = embeddings[watched] @ embeddings[int(target_index)]
    weighted = similarities * (rating_values / max(float(rating_values.max()), 1.0))
    ranked = np.argsort(weighted)[::-1][:limit]
    return [
        {
            "anime_index": int(watched[position]),
            "title": metadata[int(watched[position])].get("Name"),
            "similarity": round(float(similarities[position]), 4),
            "rating": float(rating_values[position]),
        }
        for position in ranked
    ]


def _nearest_neighbors(profile, user_vectors, n):
    if profile is None or user_vectors is None or len(user_vectors) == 0:
        return []

    profile_norm = float(np.linalg.norm(profile))
    user_norms = np.linalg.norm(user_vectors, axis=1)
    valid = (user_norms > 0) & (profile_norm > 0)
    if not np.any(valid):
        return []

    sims = np.full(len(user_vectors), -1.0, dtype="float32")
    sims[valid] = (user_vectors[valid] @ profile) / (user_norms[valid] * profile_norm)
    count = min(n, len(sims))
    ids = np.argpartition(sims, -count)[-count:]
    ids = ids[np.argsort(sims[ids])[::-1]]
    return [(int(index), float(sims[index])) for index in ids if sims[index] > 0]


def _neighbor_evidence(target_index, neighbors, rating_matrix, threshold):
    if rating_matrix is None or not neighbors:
        return {
            "similar_users": 0,
            "high_rating_count": 0,
            "average_neighbor_rating": 0.0,
            "taste_twin": None,
        }

    rows = [index for index, _ in neighbors if index < rating_matrix.shape[0]]
    if not rows or target_index >= rating_matrix.shape[1]:
        return {
            "similar_users": 0,
            "high_rating_count": 0,
            "average_neighbor_rating": 0.0,
            "taste_twin": None,
        }

    ratings = rating_matrix[rows, int(target_index)].toarray().ravel()
    rated_mask = ratings > 0
    high_mask = ratings >= threshold
    taste_twin = None
    if np.any(rated_mask):
        best_position = int(np.argmax(ratings))
        taste_twin = {
            "user_index": int(rows[best_position]),
            "rating": float(ratings[best_position]),
            "similarity": round(float(dict(neighbors).get(rows[best_position], 0.0)), 4),
        }

    return {
        "similar_users": int(np.count_nonzero(rated_mask)),
        "high_rating_count": int(np.count_nonzero(high_mask)),
        "average_neighbor_rating": round(float(ratings[rated_mask].mean()), 4) if np.any(rated_mask) else 0.0,
        "taste_twin": taste_twin,
    }


def _build_explanation(
    index,
    watched,
    rating_values,
    embeddings,
    metadata,
    neighbors,
    rating_matrix,
    cf_score,
    content_score,
    confidence,
    config,
):
    overlap = _metadata_overlap(watched, index, metadata)
    liked = _influential_liked(watched, rating_values, index, embeddings, metadata)
    neighbor_support = _neighbor_evidence(
        index,
        neighbors,
        rating_matrix,
        float(config["neighbor_rating_threshold"]),
    )

    reason = {
        "liked": [item["title"] for item in liked],
        "genres": overlap["genres"],
        "themes": overlap["themes"],
        "studios": overlap["studios"],
        "similar_users": neighbor_support["high_rating_count"],
        "neighbor_support": neighbor_support,
    }
    if neighbor_support["taste_twin"] is not None:
        reason["taste_twin"] = neighbor_support["taste_twin"]

    evidence_graph = {
        "nodes": [
            {"id": f"anime:{index}", "label": metadata[int(index)].get("Name"), "type": "recommendation"},
            {"id": "score:hybrid", "label": "Hybrid Score", "type": "score"},
        ],
        "edges": [{"from": "score:hybrid", "to": f"anime:{index}", "label": "ranks"}],
    }
    for item in liked:
        node_id = f"liked:{item['anime_index']}"
        evidence_graph["nodes"].append({"id": node_id, "label": item["title"], "type": "liked_anime"})
        evidence_graph["edges"].append({"from": node_id, "to": "score:hybrid", "label": "similar content"})
    for genre in overlap["genres"]:
        node_id = f"genre:{genre}"
        evidence_graph["nodes"].append({"id": node_id, "label": genre, "type": "genre"})
        evidence_graph["edges"].append({"from": node_id, "to": "score:hybrid", "label": "shared genre"})
    if neighbor_support["high_rating_count"] > 0:
        evidence_graph["nodes"].append(
            {"id": "neighbors:high_rating", "label": "Similar Users", "type": "collaborative"}
        )
        evidence_graph["edges"].append(
            {"from": "neighbors:high_rating", "to": "score:hybrid", "label": "rated highly"}
        )

    neighbor_score = min(neighbor_support["high_rating_count"] / max(len(neighbors), 1), 1.0)
    return {
        "match": int(round(confidence * 100)),
        "reason": reason,
        "confidence_breakdown": {
            "overall": int(round(confidence * 100)),
            "collaborative": int(round(cf_score * 100)),
            "content": int(round(content_score * 100)),
            "neighbor_support": int(round(neighbor_score * 100)),
        },
        "evidence": {
            "because_you_liked": liked,
            "metadata_overlap": overlap,
            "neighbor_support": neighbor_support,
        },
        "evidence_graph": evidence_graph,
    }


def _log_recommendations(input_ratings, recommendations):
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = pd.Timestamp.utcnow()
    user_key = ",".join(str(item["anime"]) for item in input_ratings)
    rows = [
        {
            "timestamp": timestamp,
            "user": user_key,
            "recommendation": item["anime_index"],
            "title": item["title"],
            "confidence": item["match"],
            "cf": item["trace"]["cf_score"],
            "content": item["trace"]["content_score"],
            "hybrid_score": item["trace"]["hybrid_score"],
            "popularity_penalty": item["trace"]["popularity_penalty"],
        }
        for item in recommendations
    ]
    new_logs = pd.DataFrame(rows)
    if RECOMMENDATION_LOG.exists():
        existing = pd.read_parquet(RECOMMENDATION_LOG)
        new_logs = pd.concat([existing, new_logs], ignore_index=True)
    new_logs.to_parquet(RECOMMENDATION_LOG, index=False)


def recommend_hybrid(ratings, top_n=10):
    artifacts = load_hybrid_artifacts()
    embeddings = artifacts["embeddings"]
    metadata = artifacts["metadata"]
    config = artifacts["config"]

    watched, rating_values = _validate_ratings(ratings)
    if np.any(watched < 0) or np.any(watched >= len(embeddings)):
        raise IndexError("ratings contain an anime index outside the embeddings range.")

    candidate_limit = int(config["candidate_limit"])
    cf_scores = _cf_scores(watched, rating_values, artifacts["anime_vectors"], len(embeddings))
    cf_profile = _cf_profile(watched, rating_values, artifacts["anime_vectors"])
    neighbors = _nearest_neighbors(
        cf_profile,
        artifacts["user_vectors"],
        int(config["neighbor_count"]),
    )
    content_scores = _content_scores(watched, rating_values, embeddings)

    cf_candidates = _top_candidates(cf_scores, watched, candidate_limit)
    content_candidates = _top_candidates(content_scores, watched, candidate_limit)
    candidate_pool = sorted(set(cf_candidates) | set(content_candidates))

    cf_weight, content_weight = get_weights(len(ratings))
    popularity = artifacts["popularity"]
    penalty = float(config["popularity_penalty"])

    ranked = []
    for index in candidate_pool:
        hybrid_score = (cf_weight * cf_scores[index]) + (content_weight * content_scores[index])
        score = hybrid_score - (penalty * popularity[index])
        confidence = (0.6 * cf_scores[index]) + (0.4 * content_scores[index])
        ranked.append((index, float(score), float(confidence)))

    ranked.sort(key=lambda item: item[1], reverse=True)
    ranked_ids = [index for index, _, _ in ranked]
    selected_ids = _diversity_rerank(
        ranked_ids,
        top_n,
        embeddings,
        artifacts["content_similarity"],
        float(config["diversity_threshold"]),
    )
    score_lookup = {index: (score, confidence) for index, score, confidence in ranked}

    recommendations = []
    for index in selected_ids:
        score, confidence = score_lookup[index]
        item = metadata[index]
        explanation = _build_explanation(
            index,
            watched,
            rating_values,
            embeddings,
            metadata,
            neighbors,
            artifacts["rating_matrix"],
            float(cf_scores[index]),
            float(content_scores[index]),
            confidence,
            config,
        )
        hybrid_score = (cf_weight * cf_scores[index]) + (content_weight * content_scores[index])
        recommendations.append(
            {
                "anime_id": item.get("MAL_ID"),
                "anime_index": int(index),
                "title": item.get("Name"),
                "score": round(score, 4),
                "match": explanation["match"],
                "confidence": f"{explanation['match']}%",
                "reason": explanation["reason"],
                "confidence_breakdown": explanation["confidence_breakdown"],
                "evidence": explanation["evidence"],
                "evidence_graph": explanation["evidence_graph"],
                "trace": {
                    "cf_score": round(float(cf_scores[index]), 4),
                    "content_score": round(float(content_scores[index]), 4),
                    "popularity_penalty": round(float(penalty * popularity[index]), 4),
                    "hybrid_score": round(float(hybrid_score), 4),
                    "final_score": round(score, 4),
                    "cf_weight": cf_weight,
                    "content_weight": content_weight,
                },
            }
        )
    try:
        _log_recommendations(ratings, recommendations)
    except Exception:
        pass
    return recommendations
