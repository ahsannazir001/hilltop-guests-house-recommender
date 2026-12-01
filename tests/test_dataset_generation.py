from datetime import timedelta

import pandas as pd

from src.data_generation import generate_dataset


def test_generated_dataset(tmp_path):
    report = generate_dataset(tmp_path, seed=20261201)

    users = pd.read_csv(tmp_path / "users.csv")
    items = pd.read_csv(tmp_path / "items.csv")
    bookings = pd.read_csv(tmp_path / "bookings.csv")

    assert len(users) == 1000
    assert len(items) == 200
    assert len(bookings) == 10000
    assert bookings["booking_id"].is_unique
    assert set(bookings["user_id"]).issubset(set(users["user_id"]))
    assert set(bookings["item_id"]).issubset(set(items["item_id"]))
    assert bookings["rating"].between(1, 5).all()
    assert (bookings["rating"] % 1 == 0).all()

    timestamps = pd.to_datetime(bookings["timestamp"])
    latest = pd.Timestamp(report["as_of_date"]).normalize()
    earliest = latest - timedelta(days=730)
    assert timestamps.min() >= earliest
    assert timestamps.max() <= latest + timedelta(days=1)


def test_regeneration_is_reproducible(tmp_path):
    first = tmp_path / "first"
    second = tmp_path / "second"
    generate_dataset(first, seed=20261201)
    generate_dataset(second, seed=20261201)

    for filename in ("users.csv", "items.csv", "bookings.csv"):
        left = pd.read_csv(first / filename)
        right = pd.read_csv(second / filename)
        pd.testing.assert_frame_equal(left, right)
