import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from scripts.preprocess import run_preprocessing
from scripts.build_sparse_matrix import build_sparse_matrix
from scripts.build_metadata import build_metadata
from scripts.build_embeddings import build_embeddings

print("=" * 50)
print("Taste Twin Preprocessing Pipeline")
print("=" * 50)

run_preprocessing()
build_sparse_matrix()
build_metadata()
build_embeddings()

print("=" * 50)
print("Done.")
