import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


class DatasetValidationError(ValueError):
    pass


def validate_dataset(users: pd.DataFrame, items: pd.DataFrame, bookings: pd.DataFrame,
                    as_of_date) -> None:
    if len(users) != 1000:
        raise DatasetValidationError("Expected 1000 users")
    if len(items) != 200:
        raise DatasetValidationError("Expected 200 items")
    if len(bookings) != 10000:
        raise DatasetValidationError("Expected 10000 bookings")

    if not users["user_id"].is_unique:
        raise DatasetValidationError("Duplicate user_id")
    if not items["item_id"].is_unique:
        raise DatasetValidationError("Duplicate item_id")
    if not bookings["booking_id"].is_unique:
        raise DatasetValidationError("Duplicate booking_id")

    if not set(bookings["user_id"]).issubset(set(users["user_id"])):
        raise DatasetValidationError("Booking contains unknown user_id")
    if not set(bookings["item_id"]).issubset(set(items["item_id"])):
        raise DatasetValidationError("Booking contains unknown item_id")

    ratings = bookings["rating"]
    if ratings.isna().any() or not ratings.between(1, 5).all() or not ((ratings % 1) == 0).all():
        raise DatasetValidationError("Ratings must be integers from 1 to 5")

    timestamps = pd.to_datetime(bookings["timestamp"], errors="coerce")
    if timestamps.isna().any():
        raise DatasetValidationError("Invalid booking timestamps")

    earliest = pd.Timestamp(as_of_date).normalize() - pd.Timedelta(days=730)
    latest = pd.Timestamp(as_of_date).normalize() + pd.Timedelta(days=1)
    if timestamps.min() < earliest or timestamps.max() >= latest:
        raise DatasetValidationError("Booking timestamps outside two-year window")

    if (bookings[["booking_id", "user_id", "item_id", "timestamp", "rating"]].isna()).any().any():
        raise DatasetValidationError("Required booking fields contain missing values")

    logger.info("Validation passed: users=%d items=%d bookings=%d", len(users), len(items), len(bookings))


def save_raw_data(users: pd.DataFrame, items: pd.DataFrame, bookings: pd.DataFrame,
                  output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    users.to_csv(output_dir / "users.csv", index=False)
    items.to_csv(output_dir / "items.csv", index=False)
    bookings.to_csv(output_dir / "bookings.csv", index=False)
