import json
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).parent
TASTE_MAP_DIR = BASE_DIR / "training" / "artifacts" / "taste_map"


@lru_cache(maxsize=1)
def load_taste_map_artifacts():
    taste_map_path = TASTE_MAP_DIR / "taste_map.parquet"
    nn_path = TASTE_MAP_DIR / "nearest_neighbors.pkl"
    hover_path = TASTE_MAP_DIR / "user_hover.pkl"
    cluster_path = TASTE_MAP_DIR / "cluster_labels.json"

    missing = [str(path) for path in [taste_map_path, nn_path, hover_path, cluster_path] if not path.exists()]
    if missing:
        raise FileNotFoundError(
            "Missing taste map artifacts. Run backend/training/run_taste_map.py after SVD training. "
            f"Missing: {', '.join(missing)}"
        )

    taste_map = pd.read_parquet(taste_map_path)
    nearest_neighbors = joblib.load(nn_path)
    hover_data = {item["user_index"]: item for item in joblib.load(hover_path)}
    with cluster_path.open("r", encoding="utf-8") as file:
        cluster_labels = json.load(file)
    return taste_map, nearest_neighbors, hover_data, cluster_labels


def get_taste_map(limit=None):
    taste_map, _, hover_data, _ = load_taste_map_artifacts()
    frame = taste_map if limit is None else taste_map.head(limit)
    records = []
    for row in frame.itertuples(index=False):
        hover = hover_data.get(int(row.user_index), {})
        records.append(
            {
                "user_index": int(row.user_index),
                "user_id": int(row.user_id),
                "x": float(row.x),
                "y": float(row.y),
                "cluster": int(row.cluster),
                "cluster_label": row.cluster_label,
                "favorite_anime": hover.get("favorite_anime", []),
                "average_rating": hover.get("average_rating", 0.0),
            }
        )
    return records


def get_user_position(user_index):
    taste_map, _, hover_data, _ = load_taste_map_artifacts()
    if user_index < 0 or user_index >= len(taste_map):
        raise IndexError("user_index is outside the taste map range.")

    row = taste_map.iloc[user_index]
    hover = hover_data.get(int(user_index), {})
    return {
        "user_index": int(row["user_index"]),
        "user_id": int(row["user_id"]),
        "x": float(row["x"]),
        "y": float(row["y"]),
        "cluster": int(row["cluster"]),
        "cluster_label": row["cluster_label"],
        "favorite_anime": hover.get("favorite_anime", []),
        "average_rating": hover.get("average_rating", 0.0),
    }


def get_nearby_users(user_index, n=10):
    taste_map, nearest_neighbors, hover_data, _ = load_taste_map_artifacts()
    if user_index < 0 or user_index >= len(taste_map):
        raise IndexError("user_index is outside the taste map range.")

    point = taste_map.loc[[user_index], ["x", "y"]].to_numpy(dtype=np.float32)
    distances, ids = nearest_neighbors.kneighbors(point, n_neighbors=min(n + 1, len(taste_map)))
    neighbors = []
    for distance, neighbor_id in zip(distances[0], ids[0]):
        if int(neighbor_id) == user_index:
            continue
        row = taste_map.iloc[int(neighbor_id)]
        hover = hover_data.get(int(neighbor_id), {})
        neighbors.append(
            {
                "user_index": int(row["user_index"]),
                "user_id": int(row["user_id"]),
                "distance": float(distance),
                "x": float(row["x"]),
                "y": float(row["y"]),
                "cluster": int(row["cluster"]),
                "cluster_label": row["cluster_label"],
                "favorite_anime": hover.get("favorite_anime", []),
                "average_rating": hover.get("average_rating", 0.0),
            }
        )
        if len(neighbors) == n:
            break
    return neighbors
