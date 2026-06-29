import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from scripts.build_taste_map import build_taste_map


if __name__ == "__main__":
    build_taste_map()
