# Hilltop Synthetic Dataset Documentation

## Overview

This documentation describes the raw, processed, and split datasets created for Task 1. No real guest or customer data is included.

## Raw Files

### `data/raw/users.csv`

- Rows: 1,000
- Primary key: `user_id`
- Data types: one integer age field, one integer party-size field, and categorical/text fields

Fields:

| Field | Description |
|---|---|
| `user_id` | Unique synthetic identifier `U0001`–`U1000` |
| `age` | Synthetic guest age from 18–85 |
| `region` | Synthetic region code |
| `guest_type` | Solo, couple, family, business, or group |
| `loyalty_tier` | Standard, Silver, Gold, or Platinum |
| `typical_party_size` | Typical party size |
| `profile_reference` | Synthetic Faker UUID-like reference |

### `data/raw/items.csv`

- Rows: 200
- Primary key: `item_id`
- 14 item categories

Fields include `item_id`, `item_name`, `item_category`, `base_price`, `quality_score`, `popularity_score`, `availability_status`, and `requires_reservation`.

### `data/raw/bookings.csv`

- Rows: 10,000
- Primary key: `booking_id`
- Foreign keys: `user_id`, `item_id`

Fields include `booking_id`, `user_id`, `item_id`, timestamp, rating, quantity, total amount, and booking status.

Rating values are integer 1–5. Raw timestamps cover December 2, 2024 through December 1, 2026.

## Processed Files

### `data/processed/users_clean.csv`

The raw 1,000 users remain with no missing values. It adds `user_age_group`.

### `data/processed/items_clean.csv`

The raw 200 items remain unchanged except that cleaning/validation rules were applied. All item categories are retained.

### `data/processed/bookings_clean.csv`

Contains 10,000 booking records and 11 columns. It preserves useful fields and adds:

- `user_age_group`: joined from the user master
- `item_category`: joined from the item master
- `time_of_day`: derived from UTC timestamp

The timestamp format is ISO-8601 UTC, for example `2026-07-10T19:59:00Z`.

## Feature Definitions

### Age Group

| Age | Label |
|---:|---|
| 18–24 | Young Adult |
| 25–34 | Adult |
| 35–44 | Established Adult |
| 45–54 | Middle-aged |
| 55–64 | Mature |
| 65–85 | Senior |

### Time of Day

| UTC Hour | Label |
|---|---|
| 05:00–11:59 | Morning |
| 12:00–16:59 | Afternoon |
| 17:00–20:59 | Evening |
| 21:00–04:59 | Night |

## Train/Test Files

- `data/splits/train.csv`: 8,000 rows
- `data/splits/test.csv`: 2,000 rows

The split is chronological. It uses stable sorting by timestamp and booking ID, followed by an 80/20 row split.

## Coverage

- Training users: 987
- Testing users: 799
- Test-only users: 6
- Training items: 195
- Testing items: 190
- Test-only items: 2

Test-only users and items are intentionally retained to document cold-start behavior.

## Statistics

- User booking mean: 10.07
- User booking median: 9
- User booking range: 1–48
- Item booking mean: 50.76
- Item booking median: 45
- Item booking range: 1–175
- Top-20 item booking concentration: 24.42%

Rating distribution: 51, 306, 1,870, 5,141, and 2,632 for ratings 1–5 respectively.

## Integrity Constraints

- `booking_id` must be unique.
- `user_id` must match a user master record.
- `item_id` must match an item master record.
- Ratings must be integer values from 1 through 5.
- Required fields must not be missing.
- Repeat user-item pairs are valid only when represented by separate booking IDs and timestamps.

## Assumptions and Limitations

- Timestamps are represented as UTC and do not indicate a real-world hotel timezone.
- The data is synthetic and should not be interpreted as business evidence.
- Repeated interactions are intentionally preserved.
- Low-frequency user/item behavior creates sparse and cold-start conditions.
