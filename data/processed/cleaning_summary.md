# Data Cleaning and Feature Engineering Report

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
