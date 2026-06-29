import joblib
import json
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from config import EMBEDDINGS, ENCODERS, PROCESSED


TEXT_COLUMNS = ["Name", "Genres", "Themes", "Studios", "Source"]
HYBRID_CONFIG = {
    "candidate_limit": 100,
    "popularity_penalty": 0.08,
    "diversity_threshold": 0.90,
    "latent_dim": 50,
    "neighbor_count": 5,
    "liked_rating_threshold": 8,
    "neighbor_rating_threshold": 9,
}


def _column_or_empty(anime, column):
    if column in anime.columns:
        return anime[column].fillna("").astype(str)
    return pd.Series("", index=anime.index, dtype="string")


def _build_content(anime):
    parts = [_column_or_empty(anime, column) for column in TEXT_COLUMNS]
    return parts[0] + ". " + parts[1] + ". " + parts[2] + ". " + parts[3] + ". " + parts[4]


def _load_aligned_anime():
    anime = pd.read_parquet(PROCESSED / "anime.parquet")
    encoder_path = ENCODERS / "anime_encoder.pkl"
    if not encoder_path.exists():
        return anime.reset_index(drop=True)

    anime_encoder = joblib.load(encoder_path)
    encoded_anime_ids = pd.DataFrame({"MAL_ID": anime_encoder.classes_})
    return encoded_anime_ids.merge(anime, on="MAL_ID", how="left").reset_index(drop=True)


def _build_user_content_vectors(embeddings):
    ratings_path = PROCESSED / "ratings.parquet"
    if not ratings_path.exists():
        return None

    ratings = pd.read_parquet(
        ratings_path,
        columns=["user_idx", "anime_idx", "rating"],
    )
    user_count = int(ratings["user_idx"].max()) + 1
    user_vectors = np.zeros((user_count, embeddings.shape[1]), dtype="float32")
    rating_sums = np.zeros(user_count, dtype="float32")

    user_idx = ratings["user_idx"].to_numpy(dtype="int32")
    anime_idx = ratings["anime_idx"].to_numpy(dtype="int32")
    rating_values = ratings["rating"].to_numpy(dtype="float32")

    valid = anime_idx < len(embeddings)
    np.add.at(user_vectors, user_idx[valid], embeddings[anime_idx[valid]] * rating_values[valid, None])
    np.add.at(rating_sums, user_idx[valid], rating_values[valid])

    nonzero = rating_sums > 0
    user_vectors[nonzero] /= rating_sums[nonzero, None]
    return user_vectors


def _build_popularity(anime_count):
    ratings_path = PROCESSED / "ratings.parquet"
    if not ratings_path.exists():
        return np.zeros(anime_count, dtype="float32")

    ratings = pd.read_parquet(ratings_path, columns=["anime_idx"])
    counts = ratings["anime_idx"].value_counts(sort=False)
    popularity = np.zeros(anime_count, dtype="float32")
    valid_counts = counts[counts.index < anime_count]
    popularity[valid_counts.index.to_numpy(dtype="int32")] = valid_counts.to_numpy(dtype="float32")
    max_popularity = popularity.max()
    if max_popularity > 0:
        popularity /= max_popularity
    return popularity


def build_embeddings():
    print("Building content metadata...")
    EMBEDDINGS.mkdir(parents=True, exist_ok=True)
    anime = _load_aligned_anime()
    anime["content"] = _build_content(anime)

    metadata_columns = [
        column
        for column in ["MAL_ID", "Name", "Genres", "Themes", "Studios", "Source", "content"]
        if column in anime.columns
    ]
    anime[metadata_columns].to_parquet(EMBEDDINGS / "content_metadata.parquet", index=False)
    joblib.dump(anime[metadata_columns].to_dict(orient="records"), EMBEDDINGS / "content_metadata.pkl")

    print("Building TF-IDF baseline...")
    tfidf = TfidfVectorizer(stop_words="english", max_features=5000)
    tfidf_matrix = tfidf.fit_transform(anime["content"])
    joblib.dump(tfidf, EMBEDDINGS / "tfidf.pkl")
    joblib.dump(tfidf_matrix, EMBEDDINGS / "tfidf_matrix.pkl")

    print("Building semantic embeddings...")
    model = SentenceTransformer("all-MiniLM-L6-v2")
    embeddings = model.encode(
        anime["content"].tolist(),
        show_progress_bar=True,
        batch_size=64,
        convert_to_numpy=True,
        normalize_embeddings=True,
    ).astype("float32")

    joblib.dump(embeddings, EMBEDDINGS / "anime_embeddings.pkl")

    print("Building content similarity matrix...")
    content_similarity = cosine_similarity(embeddings).astype("float32")
    joblib.dump(content_similarity, EMBEDDINGS / "content_similarity.pkl")

    print("Building cached user content vectors...")
    user_vectors = _build_user_content_vectors(embeddings)
    if user_vectors is not None:
        joblib.dump(user_vectors, EMBEDDINGS / "user_content_vectors.pkl")

    print("Building popularity prior...")
    popularity = _build_popularity(len(anime))
    joblib.dump(popularity, EMBEDDINGS / "popularity.pkl")

    with (EMBEDDINGS.parent / "hybrid_config.json").open("w", encoding="utf-8") as file:
        json.dump(HYBRID_CONFIG, file, indent=2)

    print(f"Saved content artifacts for {len(anime)} anime. Embeddings: {embeddings.shape}")
