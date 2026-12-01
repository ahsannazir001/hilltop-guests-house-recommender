import json
import logging
import sys
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

sns.set_theme(style="whitegrid")


def expected_age_group(age):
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


def expected_time_of_day(ts):
    hour = ts.hour
    if 5 <= hour < 12:
        return "Morning"
    if 12 <= hour < 17:
        return "Afternoon"
    if 17 <= hour < 21:
        return "Evening"
    return "Night"


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    raw = PROJECT_ROOT / "data" / "raw"
    processed = PROJECT_ROOT / "data" / "processed"
    splits = PROJECT_ROOT / "data" / "splits"
    reports = PROJECT_ROOT / "reports"
    figures = reports / "figures"
    figures.mkdir(parents=True, exist_ok=True)

    users = pd.read_csv(raw / "users.csv")
    items = pd.read_csv(raw / "items.csv")
    raw_bookings = pd.read_csv(raw / "bookings.csv")
    users_clean = pd.read_csv(processed / "users_clean.csv")
    items_clean = pd.read_csv(processed / "items_clean.csv")
    bookings = pd.read_csv(processed / "bookings_clean.csv")
    train = pd.read_csv(splits / "train.csv")
    test = pd.read_csv(splits / "test.csv")

    checks = []
    warnings = []

    def check(name, passed, details):
        checks.append({"name": name, "status": "PASSED" if passed else "FAILED", "details": details})

    check("raw_user_count", len(users) == 1000 and users.user_id.nunique() == 1000,
          f"shape={users.shape}, unique={users.user_id.nunique()}")
    check("raw_item_count", len(items) == 200 and items.item_id.nunique() == 200,
          f"shape={items.shape}, unique={items.item_id.nunique()}")
    check("raw_booking_count", len(raw_bookings) == 10000,
          f"shape={raw_bookings.shape}")
    check("booking_id_unique", raw_bookings.booking_id.is_unique,
          f"duplicate_count={raw_bookings.booking_id.duplicated().sum()}")
    check("foreign_keys", set(raw_bookings.user_id).issubset(set(users.user_id)) and
          set(raw_bookings.item_id).issubset(set(items.item_id)),
          "all booking user_id and item_id values exist in their masters")

    ratings = pd.to_numeric(raw_bookings.rating, errors="coerce")
    check("ratings", ratings.notna().all() and ratings.between(1, 5).all() and
          ((ratings % 1) == 0).all(),
          raw_bookings.rating.value_counts().sort_index().to_dict())

    timestamps = pd.to_datetime(raw_bookings.timestamp, errors="coerce", utc=True)
    earliest = pd.Timestamp("2024-12-01", tz="UTC")
    latest = pd.Timestamp("2026-12-02", tz="UTC")
    check("timestamps", timestamps.notna().all() and timestamps.between(earliest, latest, inclusive="left").all(),
          f"range={timestamps.min()} to {timestamps.max()}, invalid={timestamps.isna().sum()}")

    for name, df in (("users_raw", users), ("items_raw", items), ("raw_bookings", raw_bookings),
                     ("users_clean", users_clean), ("items_clean", items_clean), ("bookings_clean", bookings),
                     ("train", train), ("test", test)):
        missing = int(df.isna().sum().sum())
        check(f"missing_values_{name}", missing == 0, f"missing_count={missing}")

    check("exact_duplicate_rows", users.duplicated().sum() + items.duplicated().sum() + raw_bookings.duplicated().sum() == 0,
          f"users={users.duplicated().sum()}, items={items.duplicated().sum()}, bookings={raw_bookings.duplicated().sum()}")
    check("duplicate_primary_keys", users.user_id.duplicated().sum() == 0 and
          items.item_id.duplicated().sum() == 0 and raw_bookings.booking_id.duplicated().sum() == 0,
          "0 duplicate primary keys in all raw entities")

    valid_categories = set(items_clean.item_category)
    check("item_categories_valid", bookings.item_category.isin(valid_categories).all(),
          f"category_count={bookings.item_category.nunique()}, categories={sorted(bookings.item_category.unique())}")

    valid_age_groups = {"Young Adult", "Adult", "Established Adult", "Middle-aged", "Mature", "Senior"}
    check("age_group_values", bookings.user_age_group.isin(valid_age_groups).all(),
          bookings.user_age_group.value_counts().to_dict())

    recalculated_age = users_clean.set_index("user_id")["age"]
    age_matches = bookings.merge(users_clean[["user_id", "age", "user_age_group"]], on="user_id", suffixes=("", "_source"))
    age_matches["recalculated"] = age_matches["age"].map(expected_age_group)
    age_feature_correct = (age_matches["recalculated"] == age_matches["user_age_group_source"]).all()
    check("independent_user_age_group", age_feature_correct,
          f"sampled_or_all_rows_checked={len(age_matches)}, mismatches={(age_matches.recalculated != age_matches.user_age_group_source).sum()}")

    item_category_lookup = items_clean.set_index("item_id")["item_category"]
    category_matches = bookings["item_category"] == bookings["item_id"].map(item_category_lookup)
    check("independent_item_category", category_matches.all(),
          f"all_rows_checked={len(bookings)}, mismatches={(~category_matches).sum()}")

    booking_ts = pd.to_datetime(bookings.timestamp, errors="coerce", utc=True)
    recalculated_time = booking_ts.map(expected_time_of_day)
    check("independent_time_of_day", (recalculated_time == bookings.time_of_day).all(),
          f"all_rows_checked={len(bookings)}, mismatches={(recalculated_time != bookings.time_of_day).sum()}")

    valid_time = {"Morning", "Afternoon", "Evening", "Night"}
    check("time_of_day_values", bookings.time_of_day.isin(valid_time).all(),
          bookings.time_of_day.value_counts().to_dict())

    check("temporal_split_ratio", abs(len(train) / len(bookings) - 0.80) < 0.01,
          f"train={len(train)}, test={len(test)}, train_pct={len(train)/len(bookings):.2%}")
    train_ts = pd.to_datetime(train.timestamp, utc=True)
    test_ts = pd.to_datetime(test.timestamp, utc=True)
    cutoff = test_ts.min()
    check("temporal_cutoff", train_ts.max() < cutoff,
          f"train_max={train_ts.max()}, test_min={cutoff}")
    check("train_test_booking_overlap", set(train.booking_id).isdisjoint(set(test.booking_id)),
          f"overlap_count={len(set(train.booking_id)&set(test.booking_id))}")
    check("split_record_conservation", len(train) + len(test) == len(bookings) and
          set(train.booking_id).union(set(test.booking_id)) == set(bookings.booking_id),
          f"train={len(train)}, test={len(test)}, source={len(bookings)}")
    check("train_sorted", train_ts.is_monotonic_increasing,
          f"train_min={train_ts.min()}, train_max={train_ts.max()}")
    check("test_sorted", test_ts.is_monotonic_increasing,
          f"test_min={test_ts.min()}, test_max={test_ts.max()}")

    cold_users = sorted(set(test.user_id) - set(train.user_id))
    cold_items = sorted(set(test.item_id) - set(train.item_id))

    user_counts = bookings.groupby("user_id").size()
    item_counts = bookings.groupby("item_id").size()
    rating_counts = bookings.rating.value_counts().sort_index()
    category_counts = bookings.item_category.value_counts()
    age_counts = bookings.user_age_group.value_counts()
    time_counts = bookings.time_of_day.value_counts()

    top_20_items = item_counts.sort_values(ascending=False).head(20).sum()
    popularity_concentration = top_20_items / len(bookings)
    if popularity_concentration > 0.40:
        warnings.append(f"Top 20 items account for {popularity_concentration:.2%} of bookings; popularity bias may be high")

    cold_user_ratio = len(cold_users) / len(set(test.user_id))
    cold_item_ratio = len(cold_items) / len(set(test.item_id))
    if cold_users:
        warnings.append(f"{len(cold_users)} test-only users remain ({cold_user_ratio:.2%} of test users)")
    if cold_items:
        warnings.append(f"{len(cold_items)} test-only items remain ({cold_item_ratio:.2%} of test items)")

    stats = {
        "booking_distribution_per_user": {
            "mean": float(user_counts.mean()), "median": float(user_counts.median()),
            "min": int(user_counts.min()), "max": int(user_counts.max()),
            "p95": float(user_counts.quantile(0.95)), "p99": float(user_counts.quantile(0.99))},
        "booking_distribution_per_item": {
            "mean": float(item_counts.mean()), "median": float(item_counts.median()),
            "min": int(item_counts.min()), "max": int(item_counts.max()),
            "p95": float(item_counts.quantile(0.95)), "p99": float(item_counts.quantile(0.99))},
        "rating_distribution": rating_counts.to_dict(),
        "category_distribution": category_counts.to_dict(),
        "time_of_day_distribution": time_counts.to_dict(),
        "age_group_distribution": age_counts.to_dict(),
        "popularity_concentration_top20": float(popularity_concentration),
        "cold_start": {"users": cold_users, "items": cold_items,
                       "cold_user_count": len(cold_users), "cold_item_count": len(cold_items)},
    }

    bookings["timestamp_dt"] = pd.to_datetime(bookings.timestamp, utc=True)
    monthly = bookings.set_index("timestamp_dt").resample("MS").size()

    fig, ax = plt.subplots(figsize=(9, 5))
    sns.histplot(user_counts, bins=20, ax=ax)
    ax.set_title("Bookings per User")
    ax.set_xlabel("Bookings")
    fig.tight_layout(); fig.savefig(figures / "bookings_per_user.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    sns.histplot(item_counts, bins=30, ax=ax)
    ax.set_title("Bookings per Item")
    ax.set_xlabel("Bookings")
    fig.tight_layout(); fig.savefig(figures / "bookings_per_item.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 5))
    sns.countplot(data=bookings, x="rating", order=sorted(bookings.rating.unique()), ax=ax)
    ax.set_title("Rating Distribution")
    fig.tight_layout(); fig.savefig(figures / "rating_distribution.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(12, 5))
    sns.barplot(x=category_counts.index, y=category_counts.values, ax=ax)
    ax.set_title("Booking Category Distribution")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout(); fig.savefig(figures / "category_distribution.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(monthly.index, monthly.values, marker="o")
    ax.set_title("Monthly Booking Trends")
    ax.set_ylabel("Bookings")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout(); fig.savefig(figures / "monthly_trends.png", dpi=150); plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    sns.countplot(data=bookings, x="time_of_day", order=["Morning", "Afternoon", "Evening", "Night"], ax=axes[0])
    axes[0].set_title("Time of Day")
    sns.countplot(data=bookings, x="user_age_group", order=["Young Adult", "Adult", "Established Adult", "Middle-aged", "Mature", "Senior"], ax=axes[1])
    axes[1].set_title("User Age Groups")
    axes[1].tick_params(axis="x", rotation=45)
    fig.tight_layout(); fig.savefig(figures / "time_age_distribution.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 5))
    popularity = item_counts.sort_values(ascending=False).cumsum() / len(bookings)
    ax.plot(range(1, len(popularity) + 1), popularity.values)
    ax.axhline(0.8, color="red", linestyle="--", label="80% threshold")
    ax.set_title("Item Popularity Concentration")
    ax.set_xlabel("Items ranked by popularity")
    ax.set_ylabel("Cumulative share of bookings")
    ax.legend()
    fig.tight_layout(); fig.savefig(figures / "popularity_concentration.png", dpi=150); plt.close(fig)

    train_ratings = train.rating.value_counts().sort_index()
    test_ratings = test.rating.value_counts().sort_index()

    failures = [c for c in checks if c["status"] == "FAILED"]
    report = {
        "summary": {"passed": len(checks) - len(failures), "failed": len(failures), "warnings": len(warnings)},
        "checks": checks,
        "warnings": warnings,
        "statistics": stats,
        "monthly_trends": {str(index.strftime("%Y-%m")): int(value) for index, value in monthly.items()},
        "split_comparison": {
            "train_rating_distribution": train_ratings.to_dict(),
            "test_rating_distribution": test_ratings.to_dict(),
            "cutoff": cutoff.strftime("%Y-%m-%dT%H:%M:%SZ")},
        "figures": sorted(str(path.relative_to(PROJECT_ROOT)) for path in figures.glob("*.png")),
    }

    (reports / "task1_quality_audit.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    lines = ["# Hilltop Task 1 Quality Audit Report", "", "## Summary"]
    lines.append(f"- Passed checks: {len(checks)-len(failures)}")
    lines.append(f"- Failed checks: {len(failures)}")
    lines.append(f"- Warnings: {len(warnings)}")
    lines += ["", "## Passed and Failed Checks"]
    for item in checks:
        lines.append(f"- **{item['status']}** — `{item['name']}`: {item['details']}")

    lines += ["", "## Warnings"]
    lines += ([f"- {warning}" for warning in warnings] if warnings else ["- No warnings identified."])

    lines += ["", "## Statistical Summary", ""]
    lines.append(json.dumps(stats, indent=2))
    lines += ["", "## Monthly Booking Trends", ""]
    lines.append(json.dumps(report["monthly_trends"], indent=2))
    lines += ["", "## Train/Test Rating Comparison", ""]
    lines.append(json.dumps(report["split_comparison"], indent=2))
    lines += ["", "## Figures", ""]
    lines += [f"- `{figure}`" for figure in report["figures"]]

    (reports / "task1_quality_audit.md").write_text("\n".join(lines), encoding="utf-8")

    print(json.dumps({"summary": report["summary"], "cutoff": report["split_comparison"]["cutoff"],
                      "cold_start": stats["cold_start"]}, indent=2))


if __name__ == "__main__":
    main()
