import argparse
import logging
import sys
from datetime import date
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.data_generation import generate_dataset


def parse_args() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate Hilltop synthetic booking data")
    parser.add_argument("--seed", type=int, default=20261201)
    parser.add_argument("--as-of", type=date.fromisoformat, default=date(2026, 12, 1))
    parser.add_argument("--output-dir", type=Path, default=PROJECT_ROOT / "data" / "raw")
    return parser


def main() -> int:
    args = parse_args().parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        report = generate_dataset(output_dir=args.output_dir, seed=args.seed, as_of_date=args.as_of)
        logging.info("Generation complete: %s", report)
        return 0
    except Exception:
        logging.exception("Synthetic dataset generation failed")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
