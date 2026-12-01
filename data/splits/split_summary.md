# Chronological Train/Test Split Report

## Selection Method

A chronological temporal split was selected to simulate a future recommendation period and prevent future information from influencing training.

The first 80% of records after stable timestamp and booking-ID sorting was assigned to training; the newest 20% was assigned to testing. No random shuffle was performed.

## Exact Cutoff

The exact test-period cutoff, and minimum test timestamp, is `2026-07-10T19:59:00Z`.

- Training: 8000 records (80.0%)
- Testing: 2000 records (20.0%)
- Total: 10000 records

## Data Leakage Prevention

- Maximum training timestamp: `2026-07-10T17:59:00Z`
- Minimum testing timestamp: `2026-07-10T19:59:00Z`
- Booking-ID overlap: 0
- Rows lost: 0
- Test records were never moved backward into training.

## Coverage and Cold-Starts

- Users in training: 987
- Users in test: 799
- Test-only users: 6
- Items in training: 195
- Items in test: 190
- Test-only items: 2

Cold-start cases are retained and documented rather than removed.

## Rating Distribution

```json
{
  "1": {
    "train": 43,
    "test": 8
  },
  "2": {
    "train": 232,
    "test": 74
  },
  "3": {
    "train": 1534,
    "test": 336
  },
  "4": {
    "train": 4096,
    "test": 1045
  },
  "5": {
    "train": 2095,
    "test": 537
  }
}
```

## Limitations

- The split is conservative for repeated user-item prediction because recent records are entirely held out.
- Users or items with only recent appearances become cold-start cases.
- Chronological data can have less coverage than a stratified or random split.
- Equal timestamps are ordered deterministically by booking ID, but the time boundary remains exact.
