import logging
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.preprocessing.pipeline import process_raw_data


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        report = process_raw_data(
            raw_dir=PROJECT_ROOT / "data" / "raw",
            processed_dir=PROJECT_ROOT / "data" / "processed",
        )
        print(report)
        return 0
    except Exception:
        logging.exception("Raw data preprocessing failed")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
