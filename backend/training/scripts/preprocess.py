import joblib
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from sklearn.preprocessing import LabelEncoder
from config import (
    RAW,
    PROCESSED,
    ENCODERS,
    MIN_USER_RATINGS,
    MIN_ANIME_RATINGS,
    RATINGS_CHUNK_SIZE,
    WRITE_MERGED,
)


RATING_DTYPES = {
    "user_id": "int32",
    "anime_id": "int32",
    "rating": "int8",
}


def _read_rating_chunks():
    return pd.read_csv(
        RAW / "rating_complete.csv",
        usecols=["user_id", "anime_id", "rating"],
        dtype=RATING_DTYPES,
        chunksize=RATINGS_CHUNK_SIZE,
    )


def _count_values(column, allowed_users=None):
    counts = None
    for chunk in _read_rating_chunks():
        chunk = chunk[chunk["rating"] != 0]
        if allowed_users is not None:
            chunk = chunk[chunk["user_id"].isin(allowed_users)]
        chunk_counts = chunk[column].value_counts(sort=False)
        counts = chunk_counts if counts is None else counts.add(chunk_counts, fill_value=0)
    return counts.astype("int32")


def _make_encoder(values):
    encoder = LabelEncoder()
    encoder.classes_ = pd.Index(sorted(values)).to_numpy()
    return encoder


def run_preprocessing():
    print("Loading raw data...")
    anime = pd.read_csv(RAW / "anime.csv")

    PROCESSED.mkdir(parents=True, exist_ok=True)
    ENCODERS.mkdir(parents=True, exist_ok=True)

    print("Counting user ratings...")
    user_counts = _count_values("user_id")
    kept_users = set(user_counts[user_counts >= MIN_USER_RATINGS].index.astype("int32"))

    print("Counting anime ratings...")
    anime_counts = _count_values("anime_id", allowed_users=kept_users)
    kept_anime = set(anime_counts[anime_counts >= MIN_ANIME_RATINGS].index.astype("int32"))

    print("Encoding IDs...")
    user_encoder = _make_encoder(kept_users)
    anime_encoder = _make_encoder(kept_anime)
    user_to_idx = {int(value): idx for idx, value in enumerate(user_encoder.classes_)}
    anime_to_idx = {int(value): idx for idx, value in enumerate(anime_encoder.classes_)}

    print("Writing filtered ratings...")
    ratings_path = PROCESSED / "ratings.parquet"
    if ratings_path.exists():
        ratings_path.unlink()

    writer = None
    total_ratings = 0
    try:
        for chunk in _read_rating_chunks():
            chunk = chunk[
                (chunk["rating"] != 0)
                & chunk["user_id"].isin(kept_users)
                & chunk["anime_id"].isin(kept_anime)
            ].copy()
            if chunk.empty:
                continue

            chunk["user_idx"] = chunk["user_id"].map(user_to_idx).astype("int32")
            chunk["anime_idx"] = chunk["anime_id"].map(anime_to_idx).astype("int32")
            chunk = chunk[["user_id", "anime_id", "rating", "user_idx", "anime_idx"]]

            table = pa.Table.from_pandas(chunk, preserve_index=False)
            if writer is None:
                writer = pq.ParquetWriter(ratings_path, table.schema, compression="snappy")
            writer.write_table(table)
            total_ratings += len(chunk)
    finally:
        if writer is not None:
            writer.close()

    if total_ratings == 0:
        raise RuntimeError("No ratings remain after preprocessing filters.")

    print("Saving encoders and processed files...")
    joblib.dump(user_encoder, ENCODERS / "user_encoder.pkl")
    joblib.dump(anime_encoder, ENCODERS / "anime_encoder.pkl")

    anime.to_parquet(PROCESSED / "anime.parquet", index=False)

    if WRITE_MERGED:
        ratings = pd.read_parquet(ratings_path)
        merged = ratings.merge(anime, left_on="anime_id", right_on="MAL_ID")
        merged.to_parquet(PROCESSED / "merged.parquet", index=False)

    print(f"Users: {len(kept_users)} | Anime: {len(kept_anime)} | Ratings: {total_ratings}")
