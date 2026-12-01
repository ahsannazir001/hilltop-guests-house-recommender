# Hilltop Guest House Recommender — Task 1 Final Report

## 1. Implementation Summary

Task 1 was implemented through modular Python scripts and source packages:

- Synthetic generation: `src/data_generation/` and `scripts/generate_dataset.py`
- Cleaning and engineering: `src/preprocessing/` and `scripts/process_dataset.py`
- Chronological splitting: `src/splitting/` and `scripts/split_dataset.py`
- Quality audit: `scripts/run_audit.py`
- Automated tests: `tests/`

The implementation generated 1,000 users, 200 items, and exactly 10,000 booking records. It then cleaned and validated the data, engineered three mandatory features, created chronological splits, and generated audit documentation and plots.

## 2. Implementation Approach

### Synthetic Generation

Pandas represented tabular entities. NumPy handled reproducible distributions and seeded random streams. Faker generated synthetic reference values. Independent seed streams separated user, item, timestamp, interaction, and rating behavior.

The fixed master seed was `20261201`. Item popularity was skewed instead of uniform. Booking selection combined guest affinity and popularity, with repeat behavior preserved. Ratings used preference, item quality, price fit, and random noise.

### Cleaning

Raw datasets were checked for missing required fields, exact duplicates, duplicate primary keys, invalid references, invalid ratings, invalid timestamps, and record counts. Exact duplicate rows and duplicate primary keys were not found, so no valid booking records required removal.

Missing values and invalid required records are configured to raise explicit validation errors rather than silently being corrected or deleted.

### Feature Engineering

- `user_age_group` was calculated from age using the approved bounded mappings.
- `item_category` was joined from item master data by `item_id`.
- `time_of_day` was derived from UTC timestamps using Morning, Afternoon, Evening, and Night boundaries.

### Temporal Split

Records were sorted by timestamp and then booking ID. The oldest 80% became training data and the newest 20% became test data. This avoids random leakage and is reproducible.

## 3. Technology Choices

- **Python 3.10:** selected compatible with all pinned task dependencies.
- **Pandas:** table loading, joins, validation, CSV processing, and statistics.
- **NumPy:** controlled random generation and reproducible distributions.
- **Faker:** synthetic non-personal reference data.
- **Matplotlib and Seaborn:** reproducible PNG statistical plots.
- **Pytest:** executable quality and feature verification.

## 4. Why the Features Were Engineered

- `user_age_group` provides explainable demographic segmentation and future popularity or hybrid model features.
- `item_category` provides hotel-domain structure for candidate filtering and cold-start analysis.
- `time_of_day` captures service-time patterns and can support contextual recommender features.

The features were independently recalculated and compared across all 10,000 processed bookings with zero mismatches.

## 5. Why Temporal Splitting Was Used

Temporal splitting better models future recommendation behavior. A random split could place later interactions into training and earlier interactions into testing, creating temporal leakage.

The exact cutoff was `2026-07-10T19:59:00Z`. The split was 8,000 training and 2,000 test records.

## 6. Testing Performed

Pytest tests cover:

- Dataset dimensions
- Unique identifiers
- Valid ratings
- Valid timestamps
- Independent feature correctness
- Foreign-key integrity
- Split conservation and overlap
- Chronological ordering
- Required split columns

The comprehensive audit also examined missing values, duplicate records, duplicate primary keys, category and age values, and cold-start entities.

## 7. Actual Test and Audit Results

- Pytest: 9 passed
- Quality audit: 29 passed, 0 failed, 2 warnings
- Users: 1,000 unique
- Items: 200 unique
- Raw bookings: 10,000
- Processed bookings: 10,000
- Booking primary keys: 10,000 unique
- Missing values: 0
- Foreign-key violations: 0
- Invalid ratings: 0
- Invalid timestamps: 0
- Booking-ID overlap: 0
- Lost split records: 0
- Test-only users: 6
- Test-only items: 2
- Training split: 8,000
- Testing split: 2,000

The earlier Faker NumPy scalar seeding warning was investigated and corrected by converting the seed to a native integer before calling `seed_instance`. The subsequent independent pytest run emitted no warnings.

## 8. Challenges and Solutions

- **Timestamp consistency:** timestamps were standardized through UTC parsing and ISO-8601 serialization.
- **Legitimate repeat bookings:** deduplication was restricted to exact duplicate rows; distinct user-item repeats remained valid.
- **Cold-start entities:** cold-start users and items were retained and reported instead of being silently removed or moved.
- **Rating realism:** preference, quality, value fit, and stochastic dissatisfaction were combined to avoid uniform deterministic ratings.
- **Reproducibility:** a fixed master seed and independent NumPy streams were used.
- **Accurate verification:** audit features were recomputed independently rather than trusting the generation code alone.

## 9. Alternative Approaches

### Random Split

Rejected because it permits future records in training and makes offline evaluation optimistic.

### Leave-One-Out User Split

Possible for recommendation evaluation, but it would reduce chronology and could hide global temporal drift.

### Fixed Calendar Cutoff

Not chosen because a fixed row count cut more directly represented the requested approximately 80/20 split. The resulting exact cutoff is still reported.

### Dataset Without Repeat Interactions

Rejected because repeat hotel purchases and service bookings are legitimate and informative.

## 10. Rationale for the Selected Approach

The selected approach provides a direct, defensible temporal evaluation protocol, deterministic results, explicit entity coverage, and preserved repeat behavior. It is more suitable for popularity and ALS baselines than a random split.

## 11. Known Limitations

- Synthetic data cannot establish real customer preference validity.
- Ratings are modeled and should not be interpreted as actual satisfaction measurements.
- Six test-only users and two test-only items require cold-start handling in later tasks.
- A strict global chronological split may reduce test coverage for entity-specific models.
- The top-20 items account for only 24.42% of bookings, which is not a severe concentration issue but still requires popularity checks in Task 2.
- The dataset does not include calendar events, local weather, or operational inventory constraints.

## 12. Recommendations for Task 2

- Implement a popularity baseline first.
- Implement ALS with explicit rating input or a suitable implicit/explicit formulation after the evaluator defines the objective.
- Preserve test-only users/items for separate cold-start reporting.
- Use popularity or item-category fallback strategies for unseen entities.
- Evaluate ranking and rating quality with appropriate metrics.
- Never add test ratings or future timestamps to the training matrix.
- Treat unobserved user-item pairs as unknown rather than negative ratings without an explicit implicit-feedback assumption.

Task 2 has not been implemented.
