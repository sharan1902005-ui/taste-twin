import json
from pathlib import Path
from time import perf_counter
from typing import Any

import pandas as pd


BACKEND_DIR = Path(__file__).resolve().parents[2]
LOG_DIR = BACKEND_DIR / "training" / "logs"
API_LOG = LOG_DIR / "api_recommendation_logs.parquet"
API_LOG_FALLBACK = LOG_DIR / "api_recommendation_logs.jsonl"


def now_ms(started_at):
    return round((perf_counter() - started_at) * 1000, 3)


def log_api_event(endpoint: str, request: dict[str, Any], response: Any, latency_ms: float, error: str | None = None):
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    row = {
        "timestamp": pd.Timestamp.utcnow(),
        "endpoint": endpoint,
        "request": json.dumps(request, ensure_ascii=True),
        "response": json.dumps(response, ensure_ascii=True, default=str),
        "latency_ms": latency_ms,
        "error": error,
    }
    try:
        frame = pd.DataFrame([row])
        if API_LOG.exists():
            frame = pd.concat([pd.read_parquet(API_LOG), frame], ignore_index=True)
        frame.to_parquet(API_LOG, index=False)
    except Exception:
        with API_LOG_FALLBACK.open("a", encoding="utf-8") as file:
            file.write(json.dumps({**row, "timestamp": str(row["timestamp"])}, ensure_ascii=True) + "\n")
