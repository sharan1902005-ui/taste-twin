from functools import lru_cache

from hybrid_recommender import recommend_hybrid


def _cache_key(ratings, top_n):
    normalized = tuple(sorted((int(item["anime"]), float(item["rating"])) for item in ratings))
    return normalized, int(top_n)


@lru_cache(maxsize=1000)
def _recommend_cached(normalized_ratings, top_n):
    ratings = [{"anime": anime, "rating": rating} for anime, rating in normalized_ratings]
    return recommend_hybrid(ratings=ratings, top_n=top_n)


def recommend(ratings, top_n=10):
    normalized_ratings, normalized_top_n = _cache_key(ratings, top_n)
    return _recommend_cached(normalized_ratings, normalized_top_n)
