import pandas as pd
import scipy.sparse as sp
from config import PROCESSED, MATRICES


def build_sparse_matrix():
    print("Building sparse matrix...")
    MATRICES.mkdir(parents=True, exist_ok=True)
    ratings = pd.read_parquet(
        PROCESSED / "ratings.parquet",
        columns=["user_idx", "anime_idx", "rating"],
    )
    user_count = int(ratings["user_idx"].max()) + 1
    anime_count = int(ratings["anime_idx"].max()) + 1

    matrix = sp.csr_matrix((
        ratings["rating"].astype("float32"),
        (ratings["user_idx"], ratings["anime_idx"])
    ), shape=(user_count, anime_count), dtype="float32")

    print(f"Matrix shape: {matrix.shape}")
    sp.save_npz(MATRICES / "user_anime.npz", matrix)
    print("Saved user_anime.npz")
