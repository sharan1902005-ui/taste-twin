import pandas as pd
import joblib

from sklearn.neighbors import NearestNeighbors

from config import ARTIFACTS, MATRICES, MODELS


def _load_user_vectors():
    user_vectors = joblib.load(MATRICES / "user_vectors.pkl").astype("float32")
    sigma_path = MATRICES / "sigma.pkl"
    if sigma_path.exists():
        sigma = joblib.load(sigma_path).astype("float32")
        if sigma.ndim == 2 and user_vectors.shape[1] == sigma.shape[0]:
            user_vectors = user_vectors @ sigma
    return user_vectors


def build_taste_twins():
    print("Loading user vectors...")
    MODELS.mkdir(parents=True, exist_ok=True)
    user_vectors = _load_user_vectors()

    print("Building cosine nearest-neighbor index...")
    nn = NearestNeighbors(metric="cosine", algorithm="brute")
    nn.fit(user_vectors)
    joblib.dump(nn, MODELS / "user_nn.pkl")

    print("Finding taste twins...")
    distances, ids = nn.kneighbors(user_vectors, n_neighbors=2)
    taste_twins = pd.DataFrame(
        {
            "user": range(len(user_vectors)),
            "twin": ids[:, 1].astype("int32"),
            "similarity": ((1 - distances[:, 1]) * 100).astype("float32"),
            "updated": pd.Timestamp.utcnow(),
        }
    )
    taste_twins.to_parquet(ARTIFACTS / "taste_twins.parquet", index=False)
    print(f"Saved taste twins for {len(taste_twins)} users.")


if __name__ == "__main__":
    build_taste_twins()
