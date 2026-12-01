import logging
from datetime import date
from pathlib import Path

from .config import GenerationConfig
from .generators import generate_users, generate_items, generate_bookings
from .validator import validate_dataset, save_raw_data

logger = logging.getLogger(__name__)


def generate_dataset(output_dir: Path | str, seed: int = 20261201,
                     as_of_date: date = date(2026, 12, 1)) -> dict:
    try:
        config = GenerationConfig(seed=seed, as_of_date=as_of_date)
        users = generate_users(config)
        items = generate_items(config)
        bookings = generate_bookings(config, users, items)

        validate_dataset(users, items, bookings, config.as_of_date)
        save_raw_data(users, items, bookings, Path(output_dir))

        report = {
            "seed": seed,
            "as_of_date": as_of_date.isoformat(),
            "user_count": len(users),
            "item_count": len(items),
            "booking_count": len(bookings),
            "output_dir": str(Path(output_dir)),
            "rating_distribution": bookings["rating"].value_counts().sort_index().to_dict(),
            "timestamp_range": [bookings["timestamp"].min(), bookings["timestamp"].max()],
        }
        logger.info("Saved raw datasets to %s", output_dir)
        return report
    except Exception:
        logger.exception("Failed to generate synthetic booking dataset")
        raise
