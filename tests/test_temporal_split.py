import pandas as pd

from src.splitting.pipeline import create_temporal_split


def test_temporal_split(tmp_path):
    project_root = __import__("pathlib").Path(__file__).resolve().parents[1]
    report = create_temporal_split(project_root / "data" / "processed", tmp_path)

    source = pd.read_csv(project_root / "data" / "processed" / "bookings_clean.csv")
    train = pd.read_csv(tmp_path / "train.csv")
    test = pd.read_csv(tmp_path / "test.csv")

    required = {"booking_id", "user_id", "item_id", "rating", "timestamp",
                "user_age_group", "item_category", "time_of_day"}
    assert required.issubset(train.columns)
    assert required.issubset(test.columns)
    assert len(train) == report["train_count"]
    assert len(test) == report["test_count"]
    assert len(train) + len(test) == len(source)
    assert set(train.booking_id).isdisjoint(set(test.booking_id))
    assert set(train.booking_id).union(set(test.booking_id)) == set(source.booking_id)

    train_ts = pd.to_datetime(train.timestamp, utc=True)
    test_ts = pd.to_datetime(test.timestamp, utc=True)
    assert train_ts.max() <= test_ts.min()
