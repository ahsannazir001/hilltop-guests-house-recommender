from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def age_group(age):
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
    return "INVALID"


def time_of_day(ts):
    if 5 <= ts.hour < 12:
        return "Morning"
    if 12 <= ts.hour < 17:
        return "Afternoon"
    if 17 <= ts.hour < 21:
        return "Evening"
    return "Night"


def test_dataset_dimensions():
    users = pd.read_csv(ROOT / "data/raw/users.csv")
    items = pd.read_csv(ROOT / "data/raw/items.csv")
    bookings = pd.read_csv(ROOT / "data/raw/bookings.csv")
    assert users.shape[0] == 1000
    assert items.shape[0] == 200
    assert bookings.shape[0] == 10000


def test_unique_identifiers():
    users = pd.read_csv(ROOT / "data/raw/users.csv")
    items = pd.read_csv(ROOT / "data/raw/items.csv")
    bookings = pd.read_csv(ROOT / "data/raw/bookings.csv")
    assert users.user_id.is_unique
    assert items.item_id.is_unique
    assert bookings.booking_id.is_unique


def test_ratings_and_timestamps():
    bookings = pd.read_csv(ROOT / "data/raw/bookings.csv")
    assert bookings.rating.between(1, 5).all()
    assert ((bookings.rating % 1) == 0).all()
    timestamps = pd.to_datetime(bookings.timestamp, errors="coerce", utc=True)
    assert timestamps.notna().all()
    assert timestamps.min() >= pd.Timestamp("2024-12-01", tz="UTC")
    assert timestamps.max() < pd.Timestamp("2026-12-02", tz="UTC")


def test_feature_and_foreign_key_correctness():
    users = pd.read_csv(ROOT / "data/processed/users_clean.csv")
    items = pd.read_csv(ROOT / "data/processed/items_clean.csv")
    bookings = pd.read_csv(ROOT / "data/processed/bookings_clean.csv")

    assert set(bookings.user_id).issubset(set(users.user_id))
    assert set(bookings.item_id).issubset(set(items.item_id))

    lookup_age = users.set_index("user_id").age.map(age_group)
    assert (bookings.user_id.map(lookup_age) == bookings.user_age_group).all()

    lookup_category = items.set_index("item_id").item_category
    assert (bookings.item_id.map(lookup_category) == bookings.item_category).all()

    timestamps = pd.to_datetime(bookings.timestamp, utc=True)
    assert timestamps.map(time_of_day).equals(bookings.time_of_day)


def test_train_test_consistency():
    bookings = pd.read_csv(ROOT / "data/processed/bookings_clean.csv")
    train = pd.read_csv(ROOT / "data/splits/train.csv")
    test = pd.read_csv(ROOT / "data/splits/test.csv")

    assert len(train) + len(test) == len(bookings)
    assert set(train.booking_id).isdisjoint(set(test.booking_id))
    assert set(train.booking_id).union(set(test.booking_id)) == set(bookings.booking_id)

    train_ts = pd.to_datetime(train.timestamp, utc=True)
    test_ts = pd.to_datetime(test.timestamp, utc=True)
    assert train_ts.is_monotonic_increasing
    assert test_ts.is_monotonic_increasing
    assert train_ts.max() < test_ts.min()

    assert abs(len(train) / len(bookings) - 0.80) < 0.01
