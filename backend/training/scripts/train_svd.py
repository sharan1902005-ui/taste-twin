import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import joblib
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import svds
from sklearn.metrics.pairwise import cosine_similarity
from config import MATRICES


def train_svd(latent_dim=50):
    print("Loading sparse matrix...")
    matrix = sp.load_npz(MATRICES / "user_anime.npz")

    print(f"Running SVD with {latent_dim} latent dimensions...")
    U, sigma, VT = svds(matrix.astype("float32"), k=latent_dim)
    sigma_diag = np.diag(sigma)

    print("Computing anime similarity matrix...")
    anime_vectors = VT.T
    similarity = cosine_similarity(anime_vectors)

    print("Saving artifacts...")
    (MATRICES.parent / "models").mkdir(parents=True, exist_ok=True)
    model = {"U": U, "VT": VT, "sigma": sigma_diag}
    joblib.dump(model, MATRICES.parent / "models" / "svd_model.pkl")
    joblib.dump(U, MATRICES / "user_vectors.pkl")
    joblib.dump(VT, MATRICES / "anime_vectors.pkl")
    joblib.dump(sigma_diag, MATRICES / "sigma.pkl")
    joblib.dump(similarity, MATRICES / "anime_similarity.pkl")

    print(f"U: {U.shape} | VT: {VT.shape} | Similarity: {similarity.shape}")
    print("SVD training complete.")


if __name__ == "__main__":
    train_svd()
