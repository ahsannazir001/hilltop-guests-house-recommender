# Hilltop Task 1 Quality Audit Report

## Summary
- Passed checks: 29
- Failed checks: 0
- Warnings: 2

## Passed and Failed Checks
- **PASSED** — `raw_user_count`: shape=(1000, 7), unique=1000
- **PASSED** — `raw_item_count`: shape=(200, 8), unique=200
- **PASSED** — `raw_booking_count`: shape=(10000, 8)
- **PASSED** — `booking_id_unique`: duplicate_count=0
- **PASSED** — `foreign_keys`: all booking user_id and item_id values exist in their masters
- **PASSED** — `ratings`: {1: 51, 2: 306, 3: 1870, 4: 5141, 5: 2632}
- **PASSED** — `timestamps`: range=2024-12-02 11:59:00+00:00 to 2026-12-01 22:59:00+00:00, invalid=0
- **PASSED** — `missing_values_users_raw`: missing_count=0
- **PASSED** — `missing_values_items_raw`: missing_count=0
- **PASSED** — `missing_values_raw_bookings`: missing_count=0
- **PASSED** — `missing_values_users_clean`: missing_count=0
- **PASSED** — `missing_values_items_clean`: missing_count=0
- **PASSED** — `missing_values_bookings_clean`: missing_count=0
- **PASSED** — `missing_values_train`: missing_count=0
- **PASSED** — `missing_values_test`: missing_count=0
- **PASSED** — `exact_duplicate_rows`: users=0, items=0, bookings=0
- **PASSED** — `duplicate_primary_keys`: 0 duplicate primary keys in all raw entities
- **PASSED** — `item_categories_valid`: category_count=14, categories=['Accommodation Upgrade', 'Beverage', 'Concierge Services', 'Dining', 'Entertainment', 'Fitness', 'Guided Tours', 'Laundry & Cleaning', 'Meeting & Events', 'Recreation', 'Retail & Souvenirs', 'Room Service', 'Spa & Wellness', 'Transportation']
- **PASSED** — `age_group_values`: {'Established Adult': 2556, 'Middle-aged': 2504, 'Adult': 1822, 'Mature': 1496, 'Young Adult': 869, 'Senior': 753}
- **PASSED** — `independent_user_age_group`: sampled_or_all_rows_checked=10000, mismatches=0
- **PASSED** — `independent_item_category`: all_rows_checked=10000, mismatches=0
- **PASSED** — `independent_time_of_day`: all_rows_checked=10000, mismatches=0
- **PASSED** — `time_of_day_values`: {'Night': 3375, 'Morning': 2899, 'Afternoon': 2062, 'Evening': 1664}
- **PASSED** — `temporal_split_ratio`: train=8000, test=2000, train_pct=80.00%
- **PASSED** — `temporal_cutoff`: train_max=2026-07-10 17:59:00+00:00, test_min=2026-07-10 19:59:00+00:00
- **PASSED** — `train_test_booking_overlap`: overlap_count=0
- **PASSED** — `split_record_conservation`: train=8000, test=2000, source=10000
- **PASSED** — `train_sorted`: train_min=2024-12-02 11:59:00+00:00, train_max=2026-07-10 17:59:00+00:00
- **PASSED** — `test_sorted`: test_min=2026-07-10 19:59:00+00:00, test_max=2026-12-01 22:59:00+00:00

## Warnings
- 6 test-only users remain (0.75% of test users)
- 2 test-only items remain (1.05% of test items)

## Statistical Summary

{
  "booking_distribution_per_user": {
    "mean": 10.070493454179255,
    "median": 9.0,
    "min": 1,
    "max": 48,
    "p95": 24.0,
    "p99": 30.160000000000082
  },
  "booking_distribution_per_item": {
    "mean": 50.76142131979695,
    "median": 45.0,
    "min": 1,
    "max": 175,
    "p95": 115.19999999999999,
    "p99": 145.04
  },
  "rating_distribution": {
    "1": 51,
    "2": 306,
    "3": 1870,
    "4": 5141,
    "5": 2632
  },
  "category_distribution": {
    "Dining": 1097,
    "Spa & Wellness": 920,
    "Transportation": 828,
    "Guided Tours": 734,
    "Beverage": 694,
    "Entertainment": 690,
    "Concierge Services": 689,
    "Accommodation Upgrade": 688,
    "Recreation": 684,
    "Room Service": 673,
    "Laundry & Cleaning": 660,
    "Fitness": 591,
    "Meeting & Events": 569,
    "Retail & Souvenirs": 483
  },
  "time_of_day_distribution": {
    "Night": 3375,
    "Morning": 2899,
    "Afternoon": 2062,
    "Evening": 1664
  },
  "age_group_distribution": {
    "Established Adult": 2556,
    "Middle-aged": 2504,
    "Adult": 1822,
    "Mature": 1496,
    "Young Adult": 869,
    "Senior": 753
  },
  "popularity_concentration_top20": 0.2442,
  "cold_start": {
    "users": [
      "U0135",
      "U0633",
      "U0698",
      "U0911",
      "U0928",
      "U0961"
    ],
    "items": [
      "I0011",
      "I0129"
    ],
    "cold_user_count": 6,
    "cold_item_count": 2
  }
}

## Monthly Booking Trends

{
  "2024-12": 407,
  "2025-01": 411,
  "2025-02": 410,
  "2025-03": 441,
  "2025-04": 427,
  "2025-05": 455,
  "2025-06": 369,
  "2025-07": 407,
  "2025-08": 428,
  "2025-09": 406,
  "2025-10": 409,
  "2025-11": 419,
  "2025-12": 422,
  "2026-01": 435,
  "2026-02": 372,
  "2026-03": 421,
  "2026-04": 410,
  "2026-05": 416,
  "2026-06": 408,
  "2026-07": 453,
  "2026-08": 431,
  "2026-09": 421,
  "2026-10": 429,
  "2026-11": 380,
  "2026-12": 13
}

## Train/Test Rating Comparison

{
  "train_rating_distribution": {
    "1": 43,
    "2": 232,
    "3": 1534,
    "4": 4096,
    "5": 2095
  },
  "test_rating_distribution": {
    "1": 8,
    "2": 74,
    "3": 336,
    "4": 1045,
    "5": 537
  },
  "cutoff": "2026-07-10T19:59:00Z"
}

## Figures

- `reports\figures\bookings_per_item.png`
- `reports\figures\bookings_per_user.png`
- `reports\figures\category_distribution.png`
- `reports\figures\monthly_trends.png`
- `reports\figures\popularity_concentration.png`
- `reports\figures\rating_distribution.png`
- `reports\figures\time_age_distribution.png`