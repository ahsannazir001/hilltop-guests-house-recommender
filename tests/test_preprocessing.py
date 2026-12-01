import pandas as pd

from src.preprocessing.pipeline import process_raw_data


def test_processed_dataset(tmp_path):
    project_root = tmp_path
    raw = project_root / "raw"
    processed = project_root / "processed"

    source = project_root.parent / "unused"
    source.mkdir(parents=True, exist_ok=True)

    import shutil
    actual_project = shutil.Path if False else None

    # Tests use fixture copies populated from repository raw files.
    raw.mkdir()
    real_raw = __import__("pathlib").Path(__file__).resolve().parents[1] / "data" / "raw"
    for name in ("users.csv", "items.csv", "bookings.csv"):
        shutil.copy(real_raw / name, raw / name)

    report = process_raw_data(raw, processed)
    users = pd.read_csv(processed / "users_clean.csv")
    items = pd.read_csv(processed / "items_clean.csv")
    bookings = pd.read_csv(processed / "bookings_clean.csv")

    assert len(users) == 1000
    assert len(items) == 200
    assert len(bookings) == 10000
    assert {"booking_id", "user_id", "item_id", "rating", "timestamp",
            "user_age_group", "item_category", "time_of_day"}.issubset(bookings.columns)
    assert bookings["booking_id"].is_unique
    assert set(bookings["user_id"]).issubset(set(users["user_id"]))
    assert set(bookings["item_id"]).issubset(set(items["item_id"]))
    assert bookings["rating"].between(1, 5).all()
    assert not users.isna().any().any()
    assert not items.isna().any().any()
    assert not bookings.isna().any().any()
