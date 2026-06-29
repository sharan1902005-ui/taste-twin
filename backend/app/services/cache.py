from app.services.hybrid import _recommend_cached


def clear_recommendation_cache():
    _recommend_cached.cache_clear()
