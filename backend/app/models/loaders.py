from functools import lru_cache
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parents[2]
ARTIFACTS_DIR = BACKEND_DIR / "training" / "artifacts"


@lru_cache(maxsize=1)
def artifact_status():
    paths = {
        "content_embeddings": ARTIFACTS_DIR / "embeddings" / "anime_embeddings.pkl",
        "content_metadata": ARTIFACTS_DIR / "embeddings" / "content_metadata.pkl",
        "hybrid_config": ARTIFACTS_DIR / "hybrid_config.json",
        "user_matrix": ARTIFACTS_DIR / "matrices" / "user_anime.npz",
        "svd_user_vectors": ARTIFACTS_DIR / "matrices" / "user_vectors.pkl",
        "svd_anime_vectors": ARTIFACTS_DIR / "matrices" / "anime_vectors.pkl",
        "taste_map": ARTIFACTS_DIR / "taste_map" / "taste_map.parquet",
        "taste_twins": ARTIFACTS_DIR / "taste_twins.parquet",
        "user_nn": ARTIFACTS_DIR / "models" / "user_nn.pkl",
    }
    return {name: path.exists() for name, path in paths.items()}


def models_loaded():
    status = artifact_status()
    return status["content_embeddings"] and status["content_metadata"]
