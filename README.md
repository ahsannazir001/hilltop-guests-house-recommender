# Hilltop Guest House Product Recommender System

## Project Overview

This project develops a synthetic, reproducible dataset for a hotel product recommender system. The initial scope, Task 1, covers synthetic entity generation, cleaning, feature engineering, chronological train/test splitting, data-quality auditing, and documentation.

No real customer information is used. The data is designed for developing popularity baselines and collaborative-filtering approaches such as ALS in later tasks.

## Business Problem

Hilltop Guest House needs a system that recommends relevant guest-house products and services, including room upgrades, dining, spa treatments, transportation, tours, recreation, and entertainment.

Task 1 establishes a reliable experimental foundation:

- 1,000 synthetic users
- 200 synthetic hotel products or services
- 10,000 completed bookings
- Reproducible preparation and temporal evaluation
- Explicit cold-start handling in the held-out test period

## Task 1 Objectives

- Generate realistic synthetic hotel interactions.
- Validate identifiers, ratings, timestamps, categories, and relationships.
- Engineer explainable user, item, and time features.
- Create an 80/20 chronological train/test split.
- Produce tests, visualizations, statistics, and audit reports.
- Keep the implementation modular and extensible.

## Technical Stack

- Python 3.10
- Pandas
- NumPy
- Faker
- Matplotlib
- Seaborn
- Pytest

Pinned packages are recorded in `requirements.txt`.

## Project Architecture

```text
src/data_generation/     Synthetic users, items, bookings and pipeline
src/preprocessing/       Cleaning and feature engineering
src/splitting/           Chronological temporal splitting
scripts/                 Executable pipeline entry points
tests/                   Pytest data and pipeline tests
reports/                 Audit and final documentation
reports/figures/         Statistical plots
 data/raw/               Generated source datasets
 data/processed/         Cleaned and engineered datasets
 data/splits/            Chronological train/test datasets
```

## Directory Structure

```text
.
├── data/
│   ├── raw/
│   │   ├── users.csv
│   │   ├── items.csv
│   │   └── bookings.csv
│   ├── processed/
│   │   ├── users_clean.csv
│   │   ├── items_clean.csv
│   │   ├── bookings_clean.csv
│   │   ├── cleaning_summary.json
│   │   └── cleaning_summary.md
│   └── splits/
│       ├── train.csv
│       ├── test.csv
│       ├── split_summary.json
│       └── split_summary.md
├── src/
│   ├── data_generation/
│   ├── preprocessing/
│   └── splitting/
├── scripts/
│   ├── generate_dataset.py
│   ├── process_dataset.py
│   ├── split_dataset.py
│   └── run_audit.py
├── tests/
├── reports/
│   ├── figures/
│   ├── task1_quality_audit.md
│   ├── task1_quality_audit.json
│   ├── TASK_1_FINAL_REPORT.md
│   └── DATASET_DOCUMENTATION.md
├── requirements.txt
└── .gitignore
```

## Synthetic Data Generation

The fixed master seed is `20261201`. Independent NumPy seed streams support reproducible user, item, timestamp, interaction, and rating generation. Separate streams reduce accidental coupling between generation stages.

Users receive ages, regions, guest types, loyalty tiers, party sizes, and synthetic profile references. Items receive names, categories, prices, quality and popularity scores, availability, and reservation status. Bookings combine user affinity, item popularity, repeat behavior, and random satisfaction noise.

The timestamps span approximately December 2, 2024 through December 1, 2026. The implementation uses UTC formatting for processed data.

## Dataset Descriptions

### Users

`data/raw/users.csv` contains 1,000 unique users and these fields:

- `user_id`: unique identifier
- `age`: synthetic guest age
- `region`: region code
- `guest_type`: solo, couple, family, business, or group
- `loyalty_tier`: Standard, Silver, Gold, or Platinum
- `typical_party_size`: party size
- `profile_reference`: non-personal synthetic reference

### Items

`data/raw/items.csv` contains 200 unique items across 14 hotel product categories. Fields include item name, category, base price, quality score, popularity score, availability, and reservation status.

### Bookings

`data/raw/bookings.csv` contains 10,000 unique interactions. Fields include booking ID, user ID, item ID, UTC-compatible timestamp, integer rating, quantity, amount, and booking status.

`data/processed/bookings_clean.csv` preserves useful booking fields and adds:

- `user_age_group`
- `item_category`
- `time_of_day`

## Cleaning Methodology

The cleaning stage:

- checks exact duplicate rows
- checks duplicate primary keys
- validates foreign keys
- validates integer ratings in the range 1–5
- parses timestamps with UTC
- rejects timestamps outside the intended period
- preserves legitimate repeat user-item bookings
- fails instead of silently deleting invalid required records

No exact duplicate rows or duplicate primary keys were found in the raw data.

## Feature Engineering

### `user_age_group`

- Young Adult: 18–24
- Adult: 25–34
- Established Adult: 35–44
- Middle-aged: 45–54
- Mature: 55–64
- Senior: 65–85

### `item_category`

The category is sourced from the item master and joined to bookings through `item_id`.

### `time_of_day`

- Morning: 05:00–11:59
- Afternoon: 12:00–16:59
- Evening: 17:00–20:59
- Night: 21:00–04:59

## Temporal Split

The processed bookings were sorted by timestamp and booking ID. The oldest 80% form `train.csv`; the newest 20% form `test.csv`.

The exact test cutoff is `2026-07-10T19:59:00Z`. There is no random shuffle, and no booking appears in both splits.

## Verified Dataset Statistics

- Users: 1,000
- Items: 200
- Raw and processed bookings: 10,000
- Training bookings: 8,000
- Testing bookings: 2,000
- Booking IDs: 10,000 unique
- Missing required values: 0
- Foreign-key violations: 0
- Exact duplicates: 0
- Rating distribution: 1=51, 2=306, 3=1,870, 4=5,141, 5=2,632
- Mean bookings per user: approximately 10.07
- Median bookings per user: 9
- Mean bookings per item: approximately 50.76
- Top 20 items: approximately 24.42% of bookings
- Test-only users: 6
- Test-only items: 2

## Data Quality Validation

The quality audit verified 29 checks and found no failed checks. It identified two cold-start warnings: 6 test-only users and 2 test-only items. Independent recalculation matched every processed age group, item category, and time-of-day value.

Full details are available in:

- `reports/task1_quality_audit.md`
- `reports/task1_quality_audit.json`
- `reports/TASK_1_FINAL_REPORT.md`
- `reports/DATASET_DOCUMENTATION.md`

## Visualizations

Plots are stored in `reports/figures/`:

- `bookings_per_user.png`
- `bookings_per_item.png`
- `rating_distribution.png`
- `category_distribution.png`
- `monthly_trends.png`
- `time_age_distribution.png`
- `popularity_concentration.png`

## Installation

From the project root:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, use:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Verify the interpreter:

```powershell
python -c "import sys; print(sys.executable)"
```

The executable should be inside `.venv\Scripts`.

## Generate and Process the Dataset

```powershell
python scripts\generate_dataset.py
python scripts\process_dataset.py
python scripts\split_dataset.py
python scripts\run_audit.py
```

## Run Validation Tests

```powershell
python -m pytest -q
```

Verified result: `9 passed`.

No pytest warnings remain after converting the Faker seed to a native integer.

## Limitations and Assumptions

- Synthetic records do not represent real guests or verified hotel operations.
- Repeated bookings are generated for realism, not observed customer behavior.
- Ratings are modeled synthetic outcomes rather than measured satisfaction scores.
- The temporal split leaves cold-start users and items in the test set.
- The current task does not split repeated interactions into an additional within-user evaluation scheme.
- Hidden generation attributes are not treated as recommendation features in processed CSV files.

## Future Development Roadmap

- Implement popularity-based baseline recommendations.
- Implement and tune ALS collaborative filtering.
- Evaluate precision, recall, hit rate, and RMAP-style ranking metrics where appropriate.
- Develop cold-start strategies.
- Add candidate generation and model monitoring.
- Compare synthetic results against controlled real-world data when available.

Task 2 is not implemented by this repository state.
