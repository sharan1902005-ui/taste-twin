import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import joblib
import numpy as np
import pandas as pd
import scipy.sparse as sp

from app.utils.metrics import average_precision_at_k, ndcg_at_k, precision_at_k, recall_at_k
from config import ARTIFACTS, MATRICES
from hybrid_recommender import _cf_scores, _content_scores, get_weights, load_hybrid_artifacts


def _top_k(scores, watched, k):
    scores = scores.copy()
    scores[list(watched)] = -1
    candidate_ids = np.argpartition(scores, -k)[-k:]
    return candidate_ids[np.argsort(scores[candidate_ids])[::-1]].tolist()


def _evaluate_user(user_index, matrix, artifacts, k):
    row = matrix.getrow(user_index)
    liked = row.indices[row.data >= 8]
    if len(liked) < 2:
        return None

    holdout = int(liked[-1])
    train_items = [int(item) for item in row.indices if int(item) != holdout]
    train_ratings = np.asarray([float(row[0, item]) for item in train_items], dtype="float32")
    watched = set(train_items)

    embeddings = artifacts["embeddings"]
    anime_vectors = artifacts["anime_vectors"]
    popularity = artifacts["popularity"]
    if len(train_items) == 0:
        return None

    cf_scores = _cf_scores(np.asarray(train_items, dtype="int32"), train_ratings, anime_vectors, len(embeddings))
    content_scores = _content_scores(np.asarray(train_items, dtype="int32"), train_ratings, embeddings)
    cf_weight, content_weight = get_weights(len(train_items))
    hybrid_scores = (cf_weight * cf_scores) + (content_weight * content_scores) - (0.08 * popularity)

    actual = [holdout]
    return {
        "Collaborative": _top_k(cf_scores, watched, k),
        "Content": _top_k(content_scores, watched, k),
        "Hybrid": _top_k(hybrid_scores, watched, k),
        "actual": actual,
    }


def evaluate(sample_users=500, k=10, seed=42):
    print("Loading artifacts...")
    matrix = sp.load_npz(MATRICES / "user_anime.npz").tocsr()
    artifacts = load_hybrid_artifacts()

    rng = np.random.default_rng(seed)
    users = rng.choice(matrix.shape[0], size=min(sample_users, matrix.shape[0]), replace=False)
    rows = []
    for user_index in users:
        result = _evaluate_user(int(user_index), matrix, artifacts, k)
        if result is None:
            continue
        actual = result["actual"]
        for model_name in ["Collaborative", "Content", "Hybrid"]:
            predicted = result[model_name]
            rows.append(
                {
                    "model": model_name,
                    f"precision@{k}": precision_at_k(predicted, actual, k),
                    f"recall@{k}": recall_at_k(predicted, actual, k),
                    f"map@{k}": average_precision_at_k(predicted, actual, k),
                    f"ndcg@{k}": ndcg_at_k(predicted, actual, k),
                }
            )

    if not rows:
        raise RuntimeError("No eligible users found for hold-out evaluation.")

    metrics = pd.DataFrame(rows).groupby("model", as_index=False).mean()
    output_path = ARTIFACTS / "evaluation_metrics.parquet"
    metrics.to_parquet(output_path, index=False)
    print(metrics.to_string(index=False))
    print(f"Saved {output_path}")
    return metrics


if __name__ == "__main__":
    evaluate()
