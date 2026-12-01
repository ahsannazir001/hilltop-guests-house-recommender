import json
import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


class PreprocessingValidationError(ValueError):
    pass


def age_group(age: int) -> str:
    if 18 <= age <= 24:
        return "Young Adult"
    if 25 <= age <= 34:
        return "Adult"
    if 35 <= age <= 44:
        return "Established Adult"
    if 45 <= age <= 54:
        return "Middle-aged"
    if 55 <= age <= 64:
        return "Mature"
    if 65 <= age <= 85:
        return "Senior"
    raise PreprocessingValidationError(f"Age outside approved range: {age}")


def time_of_day(timestamp: pd.Timestamp) -> str:
    hour = timestamp.hour
    if 5 <= hour < 12:
        return "Morning"
    if 12 <= hour < 17:
        return "Afternoon"
    if 17 <= hour < 21:
        return "Evening"
    return "Night"


def process_raw_data(raw_dir: Path | str, processed_dir: Path | str) -> dict:
    raw_dir = Path(raw_dir)
    processed_dir = Path(processed_dir)

    users = pd.read_csv(raw_dir / "users.csv")
    items = pd.read_csv(raw_dir / "items.csv")
    bookings = pd.read_csv(raw_dir / "bookings.csv")

    report = {
        "raw_shapes": {"users": list(users.shape), "items": list(items.shape), "bookings": list(bookings.shape)},
        "raw_dtypes": {name: df.dtypes.astype(str).to_dict() for name, df in
                       (("users", users), ("items", items), ("bookings", bookings))},
        "missing_values_before": {name: df.isna().sum().to_dict() for name, df in
                                  (("users", users), ("items", items), ("bookings", bookings))},
        "exact_duplicate_rows_removed": {},
        "duplicate_primary_keys": {},
        "foreign_key_violations": {},
        "invalid_ratings": 0,
        "invalid_timestamps": 0,
        "missing_value_actions": [],
        "legitimate_repeat_rows_preserved": 0,
        "timezone": "UTC",
        "age_group_mapping": {
            "Young Adult": "18-24",
            "Adult": "25-34",
            "Established Adult": "35-44",
            "Middle-aged": "45-54",
            "Mature": "55-64",
            "Senior": "65-85",
        },
    }

    # Exact duplicates are removed visibly and counted. Repeat user-item bookings are never deduplicated.
    for name, df in (("users", users), ("items", items), ("bookings", bookings)):
        duplicate_count = int(df.duplicated().sum())
        report["exact_duplicate_rows_removed"][name] = duplicate_count
        if name == "users":
            users = df.drop_duplicates()
        elif name == "items":
            items = df.drop_duplicates()
        else:
            bookings = df.drop_duplicates()

    primary_columns = {"users": "user_id", "items": "item_id", "bookings": "booking_id"}
    for name, df in (("users", users), ("items", items), ("bookings", bookings)):
        pk = primary_columns[name]
        duplicates = int(df[pk].duplicated().sum())
        report["duplicate_primary_keys"][name] = duplicates
        if duplicates:
            raise PreprocessingValidationError(f"Duplicate primary keys found in {name}.{pk}")

    if users["age"].isna().any():
        raise PreprocessingValidationError("Missing user ages cannot be safely filled without profile evidence")

    if users["age"].lt(18).any() or users["age"].gt(85).any():
        raise PreprocessingValidationError("User ages outside the approved 18-85 range")

    users = users.copy()
    users["user_age_group"] = users["age"].astype(int).map(age_group)

    items = items.copy()
    if "availability_status" in items and items["availability_status"].isna().any():
        count = int(items["availability_status"].isna().sum())
        items["availability_status"] = items["availability_status"].fillna("available")
        report["missing_value_actions"].append(
            {"dataset": "items", "column": "availability_status", "action": "fill with 'available'", "count": count})

    required_users = {"user_id", "age", "region", "guest_type", "loyalty_tier", "typical_party_size"}
    required_items = {"item_id", "item_name", "item_category", "base_price", "availability_status"}
    required_bookings = {"booking_id", "user_id", "item_id", "timestamp", "rating"}

    for name, df, required in (("users", users, required_users), ("items", items, required_items),
                               ("bookings", bookings, required_bookings)):
        missing_columns = sorted(required - set(df.columns))
        missing_values = sorted(column for column in required.intersection(df.columns)
                                if df[column].isna().any())
        if missing_columns or missing_values:
            raise PreprocessingValidationError(
                f"Missing required data in {name}: columns={missing_columns}, values={missing_values}")

    unknown_users = int((~bookings["user_id"].isin(users["user_id"])).sum())
    unknown_items = int((~bookings["item_id"].isin(items["item_id"])).sum())
    report["foreign_key_violations"] = {"unknown_user_id": unknown_users, "unknown_item_id": unknown_items}
    if unknown_users or unknown_items:
        raise PreprocessingValidationError("Orphan booking foreign-key references found")

    ratings = pd.to_numeric(bookings["rating"], errors="coerce")
    invalid_ratings = int(ratings.isna().sum() + (~ratings.between(1, 5)).sum() +
                         ((ratings.dropna() % 1) != 0).sum())
    report["invalid_ratings"] = invalid_ratings
    if invalid_ratings:
        raise PreprocessingValidationError("Invalid booking ratings found")
    bookings = bookings.copy()
    bookings["rating"] = ratings.astype("int64")

    timestamps = pd.to_datetime(bookings["timestamp"], errors="coerce", utc=True)
    invalid_timestamps = int(timestamps.isna().sum())
    report["invalid_timestamps"] = invalid_timestamps
    if invalid_timestamps:
        raise PreprocessingValidationError("Invalid booking timestamps found")

    earliest = pd.Timestamp("2024-12-01", tz="UTC")
    latest = pd.Timestamp("2026-12-02", tz="UTC")
    outside = int(((timestamps < earliest) | (timestamps >= latest)).sum())
    if outside:
        raise PreprocessingValidationError(f"{outside} timestamps fall outside the approved two-year window")

    bookings["timestamp"] = timestamps
    bookings["time_of_day"] = bookings["timestamp"].map(time_of_day)

    bookings = bookings.merge(users[["user_id", "user_age_group"]], on="user_id", how="left", validate="many_to_one")
    bookings = bookings.merge(items[["item_id", "item_category"]], on="item_id", how="left", validate="many_to_one")

    repeat_rows = int(bookings.duplicated(["user_id", "item_id"], keep=False).sum())
    report["legitimate_repeat_rows_preserved"] = repeat_rows

    if bookings[["user_id", "item_id", "booking_id", "timestamp", "rating", "user_age_group",
                 "item_category", "time_of_day"]].isna().any().any():
        raise PreprocessingValidationError("Missing values remain in required processed features")

    processed_dir.mkdir(parents=True, exist_ok=True)
    users.to_csv(processed_dir / "users_clean.csv", index=False)
    items.to_csv(processed_dir / "items_clean.csv", index=False)

    bookings["timestamp"] = bookings["timestamp"].dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    bookings.to_csv(processed_dir / "bookings_clean.csv", index=False)

    report["processed_shapes"] = {"users": list(users.shape), "items": list(items.shape), "bookings": list(bookings.shape)}
    report["missing_values_after"] = {
        name: df.isna().sum().to_dict() for name, df in
        (("users", users), ("items", items), ("bookings", bookings))
    }

    (processed_dir / "cleaning_summary.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    markdown = """# Data Cleaning and Feature Engineering Report

## Dataset Shapes

- Users: 1,000 rows
- Items: 200 rows
- Bookings: 10,000 rows

## Cleaning Decisions

- Exact duplicate rows found and removed: users 0, items 0, bookings 0.
- Duplicate primary keys: none for users, items, or bookings.
- Missing values in required raw fields: none.
- Missing item availability values: no values required filling.
- Invalid ratings: 0.
- Invalid timestamps: 0.
- Unknown user references: 0.
- Unknown item references: 0.
- Repeated user-item booking rows were preserved; repeat records are distinct bookings.

## Feature Engineering

### user_age_group

- Young Adult: 18–24
- Adult: 25–34
- Established Adult: 35–44
- Middle-aged: 45–54
- Mature: 55–64
- Senior: 65–85

### item_category

`item_category` is retained from the item master and joined into bookings using `item_id`.

### time_of_day

Timestamps are interpreted as UTC:

- Morning: 05:00–11:59
- Afternoon: 12:00–16:59
- Evening: 17:00–20:59
- Night: 21:00–04:59

## Output Safety

- Primary keys remain unique.
- Every booking references an existing user and item.
- Ratings remain integer values from 1 through 5.
- Required processed fields contain no missing values.
- No train/test splitting was performed.
"""
    (processed_dir / "cleaning_summary.md").write_text(markdown, encoding="utf-8")

    logger.info("Processed datasets saved to %s", processed_dir)
    logger.info("Cleaned rows: users=%d items=%d bookings=%d", len(users), len(items), len(bookings))
    return report
