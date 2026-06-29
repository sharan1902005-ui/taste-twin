import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from scripts.build_embeddings import build_embeddings


if __name__ == "__main__":
    build_embeddings()
