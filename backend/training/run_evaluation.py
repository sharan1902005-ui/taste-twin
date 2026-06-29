import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from scripts.evaluate_recommenders import evaluate


if __name__ == "__main__":
    evaluate()
