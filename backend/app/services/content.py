from content_recommender import recommend_for_user


def recommend_content(watched, ratings, top_n=10):
    return recommend_for_user(watched=watched, ratings=ratings, top_n=top_n)
