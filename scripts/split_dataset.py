import logging
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.splitting.pipeline import create_temporal_split


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        report = create_temporal_split(
            processed_dir=PROJECT_ROOT / "data" / "processed",
            split_dir=PROJECT_ROOT / "data" / "splits",
        )
        print(report)
        return 0
    except Exception:
        logging.exception("Chronological splitting failed")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
