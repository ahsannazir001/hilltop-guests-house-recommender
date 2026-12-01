import json
import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


class TemporalSplitValidationError(ValueError):
    pass


def create_temporal_split(processed_dir: Path | str, split_dir: Path | str,
                          train_fraction: float = 0.80) -> dict:
    processed_dir = Path(processed_dir)
    split_dir = Path(split_dir)

    bookings = pd.read_csv(processed_dir / "bookings_clean.csv")
    required = {"booking_id", "user_id", "item_id", "rating", "timestamp",
                "user_age_group", "item_category", "time_of_day"}
    missing = sorted(required - set(bookings.columns))
    if missing:
        raise TemporalSplitValidationError(f"Missing required columns: {missing}")

    bookings = bookings.copy()
    bookings["timestamp"] = pd.to_datetime(bookings["timestamp"], errors="coerce", utc=True)
    if bookings["timestamp"].isna().any():
        raise TemporalSplitValidationError("Processed bookings contain invalid timestamps")

    if not bookings["booking_id"].is_unique:
        raise TemporalSplitValidationError("Processed bookings contain duplicate booking_id values")

    # Stable sorting preserves deterministic order for equal timestamps.
    split_source = bookings.sort_values(["timestamp", "booking_id"], kind="stable").reset_index(drop=True)
    split_index = int(len(split_source) * train_fraction)
    train = split_source.iloc[:split_index].copy()
    test = split_source.iloc[split_index:].copy()

    if len(train) + len(test) != len(bookings):
        raise TemporalSplitValidationError("Rows were lost or duplicated during splitting")

    train_ids = set(train["booking_id"])
    test_ids = set(test["booking_id"])
    if train_ids & test_ids:
        raise TemporalSplitValidationError("Booking IDs overlap between train and test")
    if train_ids | test_ids != set(bookings["booking_id"]):
        raise TemporalSplitValidationError("Split does not preserve the complete booking ID set")

    cutoff = test["timestamp"].min()
    train_max = train["timestamp"].max()
    if train_max > cutoff:
        raise TemporalSplitValidationError("Training contains a timestamp at or beyond test cutoff")

    train_users = set(train["user_id"])
    test_users = set(test["user_id"])
    train_items = set(train["item_id"])
    test_items = set(test["item_id"])

    cold_start_users = sorted(test_users - train_users)
    cold_start_items = sorted(test_items - train_items)

    train_ratings = train["rating"].value_counts(dropna=False).sort_index()
    test_ratings = test["rating"].value_counts(dropna=False).sort_index()
    rating_distribution = {
        str(rating): {"train": int(train_ratings.get(rating, 0)),
                      "test": int(test_ratings.get(rating, 0))}
        for rating in sorted(set(train_ratings.index).union(set(test_ratings.index)))
    }

    split_dir.mkdir(parents=True, exist_ok=True)

    train_output = train.copy()
    test_output = test.copy()
    train_output["timestamp"] = train_output["timestamp"].dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    test_output["timestamp"] = test_output["timestamp"].dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    train_output.to_csv(split_dir / "train.csv", index=False)
    test_output.to_csv(split_dir / "test.csv", index=False)

    report = {
        "split_method": "chronological temporal split",
        "train_fraction": train_fraction,
        "exact_cutoff_timestamp": cutoff.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "train_count": len(train),
        "test_count": len(test),
        "total_count": len(bookings),
        "train_percentage": round(len(train) / len(bookings) * 100, 4),
        "test_percentage": round(len(test) / len(bookings) * 100, 4),
        "train_timestamp_range": [train["timestamp"].min().strftime("%Y-%m-%dT%H:%M:%SZ"),
                                  train["timestamp"].max().strftime("%Y-%m-%dT%H:%M:%SZ")],
        "test_timestamp_range": [test["timestamp"].min().strftime("%Y-%m-%dT%H:%M:%SZ"),
                                 test["timestamp"].max().strftime("%Y-%m-%dT%H:%M:%SZ")],
        "booking_id_overlap_count": len(train_ids & test_ids),
        "rows_lost": len(bookings) - len(train) - len(test),
        "training_users": len(train_users),
        "test_users": len(test_users),
        "cold_start_users_count": len(cold_start_users),
        "cold_start_users": cold_start_users,
        "training_items": len(train_items),
        "test_items": len(test_items),
        "cold_start_items_count": len(cold_start_items),
        "cold_start_items": cold_start_items,
        "rating_distribution": rating_distribution,
        "required_columns_present": True,
        "no_missing_required_values": bool(not train[list(required)].isna().any().any() and
                                            not test[list(required)].isna().any().any()),
        "sorted_ascending": bool(train["timestamp"].is_monotonic_increasing and
                                  test["timestamp"].is_monotonic_increasing),
        "random_shuffle_performed": False,
    }

    (split_dir / "split_summary.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    md = f"""# Chronological Train/Test Split Report

## Selection Method

A chronological temporal split was selected to simulate a future recommendation period and prevent future information from influencing training.

The first 80% of records after stable timestamp and booking-ID sorting was assigned to training; the newest 20% was assigned to testing. No random shuffle was performed.

## Exact Cutoff

The exact test-period cutoff, and minimum test timestamp, is `{report['exact_cutoff_timestamp']}`.

- Training: {len(train)} records ({report['train_percentage']}%)
- Testing: {len(test)} records ({report['test_percentage']}%)
- Total: {len(bookings)} records

## Data Leakage Prevention

- Maximum training timestamp: `{report['train_timestamp_range'][1]}`
- Minimum testing timestamp: `{cutoff.strftime('%Y-%m-%dT%H:%M:%SZ')}`
- Booking-ID overlap: {len(train_ids & test_ids)}
- Rows lost: 0
- Test records were never moved backward into training.

## Coverage and Cold-Starts

- Users in training: {len(train_users)}
- Users in test: {len(test_users)}
- Test-only users: {len(cold_start_users)}
- Items in training: {len(train_items)}
- Items in test: {len(test_items)}
- Test-only items: {len(cold_start_items)}

Cold-start cases are retained and documented rather than removed.

## Rating Distribution

```json
{json.dumps(rating_distribution, indent=2)}
```

## Limitations

- The split is conservative for repeated user-item prediction because recent records are entirely held out.
- Users or items with only recent appearances become cold-start cases.
- Chronological data can have less coverage than a stratified or random split.
- Equal timestamps are ordered deterministically by booking ID, but the time boundary remains exact.
"""
    (split_dir / "split_summary.md").write_text(md, encoding="utf-8")

    logger.info("Created chronological split: train=%d test=%d cutoff=%s", len(train), len(test), cutoff)
    return report
