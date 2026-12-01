# Hilltop Guest House Product Recommender

[![Python](https://img.shields.io/badge/Python-3.10-3776AB?logo=python&logoColor=white)](https://www.python.org/downloads/release/python-3100/) [![Tests](https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white)](https://docs.pytest.org/) [![License](https://img.shields.io/badge/license-not--specified-lightgrey)](#license)

A reproducible synthetic data engineering project for building a hotel product recommendation dataset. Task 1 provides raw entities, cleaned and engineered datasets, chronological train/test splits, automated quality checks, statistical analysis, visualizations, and documentation.

> **Project status:** Task 1 complete. Task 2 — popularity baselines and ALS collaborative filtering — has not been implemented.

## Table of Contents

- [Business Problem](#business-problem)
- [Task 1 Objectives](#task-1-objectives)
- [Key Features](#key-features)
- [Technology Stack](#technology-stack)
- [Project Architecture](#project-architecture)
- [Repository Structure](#repository-structure)
- [Dataset Specifications](#dataset-specifications)
- [Data Pipeline](#data-pipeline)
- [Feature Engineering](#feature-engineering)
- [Temporal Evaluation Split](#temporal-evaluation-split)
- [Dataset Statistics](#dataset-statistics)
- [Quality Validation](#quality-validation)
- [Visualizations](#visualizations)
- [Installation](#installation)
- [Windows Setup](#windows-setup)
- [Running the Pipeline](#running-the-pipeline)
- [Running Tests](#running-tests)
- [Known Limitations](#known-limitations)
- [Project Status](#project-status)
- [Project Roadmap](#project-roadmap)
- [Reports and Documentation](#reports-and-documentation)
- [License](#license)

## Business Problem

Hilltop Guest House offers room upgrades and a broad range of hotel products and services. The project is intended to establish a reliable experimental foundation for recommending relevant products to guests, while avoiding dependence on sensitive real customer data.

The synthetic dataset supports future work in:

- Popularity-based recommendation
- Explicit-rating collaborative filtering
- ALS matrix factorization
- Cold-start handling
- Temporal recommendation evaluation

## Task 1 Objectives

- Generate 1,000 reproducible synthetic users.
- Generate 200 realistic hotel products and services.
- Generate exactly 10,000 booking interactions.
- Maintain valid identifiers and foreign-key relationships.
- Generate ratings from 1 through 5.
- Cover approximately two years ending on the configured generation date.
- Clean and validate the data without silently deleting legitimate interactions.
- Engineer explainable age, category, and time features.
- Create an 80/20 chronological train/test split.
- Produce automated tests, reports, statistics, and visualizations.

## Key Features

- Fixed master seed: `20261201`
- Independent NumPy seed streams
- Long-tail user activity and item popularity
- Preference-based item selection
- Legitimate repeat user-item bookings
- Preference-, quality-, and noise-based ratings
- UTC-standardized processed timestamps
- Explicit primary-key, foreign-key, rating, timestamp, and missing-value validation
- Deterministic chronological splitting
- Independent feature recalculation in automated tests
- Cold-start user and item reporting

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.10 | Core implementation runtime |
| Pandas | Tabular loading, transformation, joins, validation, and reporting |
| NumPy | Seeded distributions and random generation |
| Faker | Non-personal synthetic reference values |
| Matplotlib | Statistical plot generation |
| Seaborn | Styled analytical visualizations |
| Pytest | Automated data and pipeline verification |

All project dependencies are pinned in [`requirements.txt`](requirements.txt).

## Project Architecture

```text
Synthetic generation
        │
        ▼
Raw CSV datasets
        │
        ▼
Cleaning and validation
        │
        ▼
Feature engineering
        │
        ▼
Processed CSV datasets
        │
        ▼
Chronological 80/20 split
        │
        ├── Training data
        └── Testing data
        │
        ▼
Quality audit, reports, and visualizations
```

## Repository Structure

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
├── .security/
├── .gitignore
├── README.md
└── requirements.txt
```

## Dataset Specifications

### User Dataset

`data/raw/users.csv` contains 1,000 unique records.

| Field | Description |
|---|---|
| `user_id` | Unique identifier from `U0001` to `U1000` |
| `age` | Synthetic age between 18 and 85 |
| `region` | Synthetic region code |
| `guest_type` | Solo, couple, family, business, or group |
| `loyalty_tier` | Standard, Silver, Gold, or Platinum |
| `typical_party_size` | Typical party size |
| `profile_reference` | Synthetic non-personal reference |

### Item Dataset

`data/raw/items.csv` contains 200 unique records across 14 hotel product categories.

The categories include accommodation upgrades, dining, room service, spa and wellness, beverages, transportation, guided tours, recreation, laundry, concierge services, meetings and events, fitness, retail and souvenirs, and entertainment.

### Booking Dataset

`data/raw/bookings.csv` contains 10,000 unique booking interactions.

| Field | Description |
|---|---|
| `booking_id` | Unique booking identifier |
| `user_id` | Valid reference to a user |
| `item_id` | Valid reference to an item |
| `timestamp` | Booking timestamp |
| `rating` | Integer rating from 1 through 5 |
| `quantity` | Ordered quantity |
| `total_amount` | Quantity-adjusted synthetic amount |
| `booking_status` | Completed booking status |

The processed booking file adds `user_age_group`, `item_category`, and `time_of_day`.

## Data Pipeline

### Synthetic Data Generation

The generator uses the fixed master seed `20261201` and independent NumPy seed streams for reproducible user, item, interaction, timestamp, and rating generation.

The booking generation combines:

- User category affinity
- Guest type and age preference
- Item popularity
- Loyalty tier and party size
- Repeat-booking behavior
- Item quality and price fit
- Moderate stochastic rating variation

### Data Cleaning

The cleaning pipeline:

- Detects exact duplicate records.
- Validates primary keys.
- Validates user and item foreign keys.
- Rejects invalid required fields rather than silently deleting them.
- Validates integer ratings between 1 and 5.
- Parses timestamps as UTC.
- Preserves legitimate repeated user-item interactions.

No exact duplicate records or duplicate primary keys were found in the inspected raw data.

## Feature Engineering

### `user_age_group`

| Age Range | Label |
|---:|---|
| 18–24 | Young Adult |
| 25–34 | Adult |
| 35–44 | Established Adult |
| 45–54 | Middle-aged |
| 55–64 | Mature |
| 65–85 | Senior |

### `item_category`

Each booking receives the corresponding category from the item master through a validated `item_id` join.

### `time_of_day`

| UTC Time | Label |
|---|---|
| 05:00–11:59 | Morning |
| 12:00–16:59 | Afternoon |
| 17:00–20:59 | Evening |
| 21:00–04:59 | Night |

Processed timestamps use ISO-8601 UTC format, such as `2026-07-10T19:59:00Z`.

## Temporal Evaluation Split

The processed bookings are sorted deterministically by timestamp and booking ID. The oldest 80% are written to `data/splits/train.csv`; the newest 20% are written to `data/splits/test.csv`.

- Training records: 8,000
- Testing records: 2,000
- Exact cutoff: `2026-07-10T19:59:00Z`
- Training maximum: `2026-07-10T17:59:00Z`
- Testing minimum: `2026-07-10T19:59:00Z`
- Booking-ID overlap: 0
- Lost records: 0
- Random shuffle: Not performed

A chronological split prevents later interactions from leaking into training and evaluates future recommendations more realistically than a random split.

## Dataset Statistics

### Verified Counts

- Users: 1,000
- Items: 200
- Raw bookings: 10,000
- Processed bookings: 10,000
- Unique booking IDs: 10,000
- Training bookings: 8,000
- Testing bookings: 2,000

### Rating Distribution

| Rating | Count |
|---:|---:|
| 1 | 51 |
| 2 | 306 |
| 3 | 1,870 |
| 4 | 5,141 |
| 5 | 2,632 |

### Interaction Statistics

- Mean bookings per user: approximately 10.07
- Median bookings per user: 9
- Maximum bookings for one user: 48
- Mean bookings per item: approximately 50.76
- Median bookings per item: 45
- Maximum bookings for one item: 175
- Top-20 item concentration: approximately 24.42%
- Repeated user-item rows: 4,164
- Matrix sparsity: approximately 95%

### Timestamp Coverage

```text
Minimum: 2024-12-02T11:59:00Z
Maximum: 2026-12-01T22:59:00Z
Invalid timestamps: 0
```

## Quality Validation

The independent audit verified:

- 29 checks passed
- 0 checks failed
- 2 cold-start warnings
- 6 test-only users
- 2 test-only items
- 0 missing required values
- 0 foreign-key violations
- 0 duplicate primary keys
- 0 invalid ratings
- 0 invalid timestamps
- Independent recalculation matched every processed feature

The cold-start users and items are documented rather than removed or artificially moved into training.

## Visualizations

<table>
  <tr>
    <td><img src="reports/figures/bookings_per_user.png" alt="Bookings per user"></td>
    <td><img src="reports/figures/bookings_per_item.png" alt="Bookings per item"></td>
  </tr>
  <tr>
    <td><img src="reports/figures/rating_distribution.png" alt="Rating distribution"></td>
    <td><img src="reports/figures/category_distribution.png" alt="Category distribution"></td>
  </tr>
  <tr>
    <td><img src="reports/figures/monthly_trends.png" alt="Monthly booking trends"></td>
    <td><img src="reports/figures/time_age_distribution.png" alt="Time and age distributions"></td>
  </tr>
  <tr>
    <td colspan="2"><img src="reports/figures/popularity_concentration.png" alt="Popularity concentration"></td>
  </tr>
</table>

## Installation

From the project root:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Verify the project interpreter:

```powershell
python -c "import sys; print(sys.executable)"
```

The returned executable should be inside `.venv\Scripts`.

## Windows Setup

If PowerShell blocks virtual-environment activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

This changes the policy only for the current terminal process and does not change global Python configuration.

## Running the Pipeline

Generate the raw dataset:

```powershell
python scripts\generate_dataset.py
```

Clean and engineer features:

```powershell
python scripts\process_dataset.py
```

Create chronological splits:

```powershell
python scripts\split_dataset.py
```

Run the quality audit and generate plots:

```powershell
python scripts\run_audit.py
```

## Running Tests

```powershell
python -m pytest -q
```

Verified result:

```text
9 passed in 12.75 seconds
```

The suite covers dimensions, unique identifiers, valid ratings and timestamps, feature correctness, foreign keys, and train/test consistency.

## Reports and Documentation

- [Task 1 Final Report](reports/TASK_1_FINAL_REPORT.md)
- [Dataset Documentation](reports/DATASET_DOCUMENTATION.md)
- [Quality Audit Report](reports/task1_quality_audit.md)
- [Quality Audit JSON](reports/task1_quality_audit.json)
- [Generated Visualizations](reports/figures/)

## Project Status

| Component | Status |
|---|---|
| Task 1: Synthetic Dataset Generation and Preparation | Completed |
| Dataset generation | Completed |
| Data cleaning | Completed |
| Feature engineering | Completed |
| Temporal train/test split | Completed |
| Quality audit | Passed |
| Automated tests | 9 passed |

## Project Roadmap

- [x] **Task 1: Synthetic Dataset Generation and Preparation** — Completed
- [ ] **Task 2: Popularity-Based Recommendation Engine** — Pending
- [ ] **Task 3 onward** — Pending until actual requirements are implemented

## Known Limitations

- The dataset is synthetic and does not establish real customer behavior.
- Ratings are modeled outcomes rather than measured guest satisfaction.
- Seven users and three items have no recorded booking globally.
- Six test-only users and two test-only items require cold-start strategies.
- The interaction matrix is approximately 95% sparse.
- The data has a positive-rating skew, with ratings 4–5 forming most observations.
- Raw timestamps are timezone-naive, while processed and split timestamps are UTC.
- No inventory, seasonality, weather, or operational constraints are modeled in production data.

## License

No license has been specified. All rights are reserved unless a license is explicitly added in a future repository update.
