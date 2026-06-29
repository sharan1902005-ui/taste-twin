import json
from collections import Counter

import joblib
import numpy as np
import pandas as pd
import umap
from sklearn.cluster import KMeans
from sklearn.neighbors import NearestNeighbors

from config import (
    ENCODERS,
    MATRICES,
    PROCESSED,
    TASTE_MAP,
    TASTE_MAP_CLUSTERS,
    TASTE_MAP_MIN_DIST,
    TASTE_MAP_NEIGHBORS,
)


CLUSTER_NAME_HINTS = {
    "Action": "Action Fans",
    "Adventure": "Adventure Fans",
    "Comedy": "Comedy Fans",
    "Drama": "Drama Fans",
    "Fantasy": "Fantasy Fans",
    "Mystery": "Mystery Fans",
    "Psychological": "Mind Game Fans",
    "Romance": "Romance Fans",
    "Sci-Fi": "Sci-Fi Fans",
    "Slice of Life": "Slice of Life Fans",
    "Sports": "Sports Fans",
    "Supernatural": "Supernatural Fans",
}


def _split_genres(value):
    if value is None or pd.isna(value):
        return []
    return [item.strip() for item in str(value).split(",") if item.strip()]


def _load_user_ids(user_count):
    encoder_path = ENCODERS / "user_encoder.pkl"
    if not encoder_path.exists():
        return np.arange(user_count)
    encoder = joblib.load(encoder_path)
    return encoder.classes_[:user_count]


def _load_aligned_anime_metadata():
    anime = pd.read_parquet(PROCESSED / "anime.parquet")
    encoder_path = ENCODERS / "anime_encoder.pkl"
    if not encoder_path.exists():
        return anime.reset_index(drop=True)

    encoder = joblib.load(encoder_path)
    encoded_anime_ids = pd.DataFrame({"MAL_ID": encoder.classes_})
    return encoded_anime_ids.merge(anime, on="MAL_ID", how="left").reset_index(drop=True)


def _label_clusters(taste_map, ratings, anime_metadata):
    labels = {}
    summaries = {}
    for cluster_id in sorted(taste_map["cluster"].unique()):
        cluster_users = set(taste_map.loc[taste_map["cluster"] == cluster_id, "user_index"])
        cluster_ratings = ratings[
            ratings["user_idx"].isin(cluster_users)
            & (ratings["rating"] >= 8)
            & (ratings["anime_idx"] < len(anime_metadata))
        ]

        genre_counts = Counter()
        favorite_counts = Counter()
        for anime_idx, group in cluster_ratings.groupby("anime_idx"):
            anime = anime_metadata.iloc[int(anime_idx)]
            weight = len(group)
            favorite_counts[anime.get("Name", f"Anime {anime_idx}")] += weight
            for genre in _split_genres(anime.get("Genres")):
                genre_counts[genre] += weight

        top_genres = [genre for genre, _ in genre_counts.most_common(3)]
        top_anime = [name for name, _ in favorite_counts.most_common(5)]
        primary_genre = top_genres[0] if top_genres else "Anime"
        labels[int(cluster_id)] = CLUSTER_NAME_HINTS.get(primary_genre, f"{primary_genre} Fans")
        summaries[int(cluster_id)] = {
            "label": labels[int(cluster_id)],
            "top_genres": top_genres,
            "favorite_anime": top_anime,
            "users": int(len(cluster_users)),
        }
    return labels, summaries


def _user_hover_data(taste_map, ratings, anime_metadata, cluster_summaries):
    records = []
    for row in taste_map.itertuples(index=False):
        user_ratings = ratings[
            (ratings["user_idx"] == row.user_index)
            & (ratings["anime_idx"] < len(anime_metadata))
        ]
        favorites = user_ratings.sort_values("rating", ascending=False).head(3)
        favorite_titles = [
            anime_metadata.iloc[int(anime_idx)].get("Name", f"Anime {anime_idx}")
            for anime_idx in favorites["anime_idx"].tolist()
        ]
        records.append(
            {
                "user_index": int(row.user_index),
                "user_id": int(row.user_id),
                "favorite_anime": favorite_titles,
                "average_rating": round(float(user_ratings["rating"].mean()), 2)
                if len(user_ratings)
                else 0.0,
                "cluster_label": cluster_summaries[int(row.cluster)]["label"],
                "cluster_genres": cluster_summaries[int(row.cluster)]["top_genres"],
            }
        )
    return records


def build_taste_map():
    print("Loading user vectors...")
    TASTE_MAP.mkdir(parents=True, exist_ok=True)
    user_vectors = joblib.load(MATRICES / "user_vectors.pkl").astype("float32")
    sigma_path = MATRICES / "sigma.pkl"
    if sigma_path.exists():
        sigma = joblib.load(sigma_path).astype("float32")
        if sigma.ndim == 2 and user_vectors.shape[1] == sigma.shape[0]:
            user_vectors = user_vectors @ sigma

    print("Fitting UMAP...")
    reducer = umap.UMAP(
        n_neighbors=TASTE_MAP_NEIGHBORS,
        min_dist=TASTE_MAP_MIN_DIST,
        metric="cosine",
        random_state=42,
    )
    coordinates = reducer.fit_transform(user_vectors)

    print("Clustering users...")
    kmeans = KMeans(n_clusters=TASTE_MAP_CLUSTERS, random_state=42, n_init="auto")
    clusters = kmeans.fit_predict(coordinates)

    user_ids = _load_user_ids(len(user_vectors))
    taste_map = pd.DataFrame(
        {
            "user_index": np.arange(len(user_vectors), dtype="int32"),
            "user_id": user_ids.astype("int64"),
            "x": coordinates[:, 0].astype("float32"),
            "y": coordinates[:, 1].astype("float32"),
            "cluster": clusters.astype("int16"),
        }
    )

    print("Labeling clusters...")
    ratings = pd.read_parquet(PROCESSED / "ratings.parquet", columns=["user_idx", "anime_idx", "rating"])
    anime_metadata = _load_aligned_anime_metadata()
    cluster_labels, cluster_summaries = _label_clusters(taste_map, ratings, anime_metadata)
    taste_map["cluster_label"] = taste_map["cluster"].map(cluster_labels)

    print("Building nearest-neighbor index...")
    nn = NearestNeighbors(n_neighbors=min(11, len(taste_map)), metric="euclidean")
    nn.fit(coordinates)

    print("Saving taste map artifacts...")
    taste_map.to_parquet(TASTE_MAP / "taste_map.parquet", index=False)
    joblib.dump(reducer, TASTE_MAP / "umap_reducer.pkl")
    joblib.dump(kmeans, TASTE_MAP / "kmeans.pkl")
    joblib.dump(nn, TASTE_MAP / "nearest_neighbors.pkl")
    joblib.dump(coordinates.astype("float32"), TASTE_MAP / "taste_coordinates.pkl")
    joblib.dump(_user_hover_data(taste_map, ratings, anime_metadata, cluster_summaries), TASTE_MAP / "user_hover.pkl")

    with (TASTE_MAP / "cluster_labels.json").open("w", encoding="utf-8") as file:
        json.dump(cluster_summaries, file, indent=2)

    print(f"Saved taste map for {len(taste_map)} users.")


if __name__ == "__main__":
    build_taste_map()
