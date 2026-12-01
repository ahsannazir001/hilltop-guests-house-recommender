import logging

import numpy as np
import pandas as pd
from faker import Faker

from .config import GenerationConfig, ITEM_CATEGORIES

logger = logging.getLogger(__name__)

GUEST_TYPES = ("solo", "couple", "family", "business", "group")
LOYALTY_TIERS = ("Standard", "Silver", "Gold", "Platinum")

ITEM_NAMES = {
    "Accommodation Upgrade": ("Room Upgrade", "Lake View Room", "Garden Suite", "Presidential Suite"),
    "Dining": ("Breakfast Package", "Dinner Buffet", "Afternoon Tea", "Chef's Table"),
    "Room Service": ("In-Room Dining", "Late-Night Snack", "Minibar Refresh", "Breakfast Tray"),
    "Spa & Wellness": ("Swedish Massage", "Facial Treatment", "Sauna Session", "Couples Spa"),
    "Beverage": ("Local Coffee Selection", "Mocktail Package", "Wine Tasting", "Cocktail Experience"),
    "Transportation": ("Airport Transfer", "Local Shuttle", "Private Chauffeur", "Station Transfer"),
    "Guided Tours": ("Nature Walk", "City Heritage Tour", "Village Experience", "Sunset Tour"),
    "Recreation": ("Cycling Rental", "Paddle Boat", "Hiking Equipment", "Picnic Package"),
    "Laundry & Cleaning": ("Laundry Service", "Express Ironing", "Dry Cleaning", "Shoeshine Service"),
    "Concierge Services": ("Itinerary Planning", "Ticket Assistance", "Luggage Assistance", "Special Request"),
    "Meeting & Events": ("Meeting Room", "Conference Package", "Banquet Package", "Team Workshop"),
    "Fitness": ("Gym Session", "Personal Training", "Yoga Class", "Swimming Session"),
    "Retail & Souvenirs": ("Local Craft", "Gift Basket", "Hotel Merchandise", "Souvenir Package"),
    "Entertainment": ("Live Music Night", "Movie Night", "Board Game Package", "Cultural Show"),
}


def child_generators(config: GenerationConfig):
    sequence = np.random.SeedSequence(config.seed)
    children = sequence.spawn(7)
    return tuple(np.random.default_rng(child) for child in children)


def generate_users(config: GenerationConfig):
    rng, _, _, _, _, _, fake_stream = child_generators(config)
    fake = Faker("en_US")
    fake.seed_instance(int(fake_stream.integers(0, 2**32 - 1)))

    ages = np.clip(rng.normal(43, 15, config.num_users).round().astype(int), 18, 85)
    guest_types = rng.choice(GUEST_TYPES, config.num_users, p=(0.22, 0.28, 0.25, 0.18, 0.07))
    loyalty = rng.choice(LOYALTY_TIERS, config.num_users, p=(0.48, 0.26, 0.17, 0.09))
    party_sizes = []
    for guest_type in guest_types:
        if guest_type == "solo":
            party_sizes.append(1)
        elif guest_type == "couple":
            party_sizes.append(rng.choice([2, 2, 2, 3]))
        elif guest_type == "family":
            party_sizes.append(int(rng.choice([3, 4, 4, 5, 6], p=(0.12, 0.38, 0.25, 0.18, 0.07))))
        elif guest_type == "business":
            party_sizes.append(int(rng.choice([1, 1, 2, 3], p=(0.45, 0.25, 0.20, 0.10))))
        else:
            party_sizes.append(int(rng.choice([4, 5, 6], p=(0.30, 0.40, 0.30))))

    region_codes = ("US", "GB", "DE", "FR", "CA", "AU", "JP", "AE", "IN", "PK", "SA", "SG")
    regions = rng.choice(region_codes, config.num_users,
                         p=(0.18, 0.10, 0.08, 0.07, 0.08, 0.07, 0.07, 0.07, 0.10, 0.06, 0.05, 0.07))

    users = pd.DataFrame({
        "user_id": [f"U{i:04d}" for i in range(1, config.num_users + 1)],
        "age": ages,
        "region": regions,
        "guest_type": guest_types,
        "loyalty_tier": loyalty,
        "typical_party_size": party_sizes,
        "profile_reference": [fake.uuid4() for _ in range(config.num_users)],
    })
    logger.info("Generated %d user profiles", len(users))
    return users


def generate_items(config: GenerationConfig):
    _, rng, _, _, _, _, _ = child_generators(config)
    rows = []
    items_per_category = np.full(len(ITEM_CATEGORIES), 14, dtype=int)
    items_per_category[:4] += 1

    item_number = 1
    for category_index, category in enumerate(ITEM_CATEGORIES):
        names = ITEM_NAMES[category]
        for local_index in range(items_per_category[category_index]):
            variant = names[(item_number - 1) % len(names)]
            suffix = "" if local_index == 0 else f" {chr(65 + (local_index % 26))}"
            if category == "Accommodation Upgrade":
                base_price = float(rng.choice([80, 120, 180, 260, 350], p=(0.25, 0.25, 0.22, 0.18, 0.10)))
                reservation = True
                availability = rng.choice(["available", "limited"], p=(0.75, 0.25))
            elif category in ("Spa & Wellness", "Guided Tours", "Meeting & Events"):
                base_price = float(rng.uniform(45, 240))
                reservation = True
                availability = rng.choice(["available", "limited", "seasonal"], p=(0.55, 0.25, 0.20))
            else:
                base_price = float(rng.uniform(8, 130))
                reservation = rng.choice([True, False], p=(0.35, 0.65))
                availability = rng.choice(["available", "limited"], p=(0.80, 0.20))

            popularity = float(np.clip(rng.beta(1.25, 3.2), 0.01, 0.99))
            quality = float(np.clip(rng.normal(0.78, 0.10), 0.45, 0.98))
            rows.append({
                "item_id": f"I{item_number:04d}",
                "item_name": f"{variant}{suffix}",
                "item_category": category,
                "base_price": round(base_price, 2),
                "quality_score": round(quality, 4),
                "popularity_score": round(popularity, 4),
                "availability_status": availability,
                "requires_reservation": reservation,
            })
            item_number += 1

    items = pd.DataFrame(rows)
    logger.info("Generated %d hotel items across %d categories", len(items), len(ITEM_CATEGORIES))
    return items


def age_preference_vector(ages, guest_types):
    affinities = np.zeros((len(ages), len(ITEM_CATEGORIES)))
    category_index = {name: index for index, name in enumerate(ITEM_CATEGORIES)}

    category_rules = {
        "Dining": 0.09,
        "Room Service": 0.06,
        "Spa & Wellness": 0.08,
        "Transportation": 0.05,
        "Concierge Services": 0.04,
        "Laundry & Cleaning": 0.04,
    }

    for index, (age, guest_type) in enumerate(zip(ages, guest_types)):
        for category, boost in category_rules.items():
            affinities[index, category_index[category]] += boost

        if guest_type == "family":
            for category in ("Dining", "Recreation", "Guided Tours", "Transportation", "Accommodation Upgrade"):
                affinities[index, category_index[category]] += 0.16
        elif guest_type == "business":
            for category in ("Meeting & Events", "Dining", "Laundry & Cleaning", "Transportation"):
                affinities[index, category_index[category]] += 0.16
        elif guest_type == "solo":
            for category in ("Beverage", "Entertainment", "Fitness", "Guided Tours"):
                affinities[index, category_index[category]] += 0.13
        elif guest_type == "couple":
            for category in ("Spa & Wellness", "Dining", "Entertainment", "Accommodation Upgrade"):
                affinities[index, category_index[category]] += 0.14
        else:
            for category in ("Meeting & Events", "Dining", "Recreation", "Transportation"):
                affinities[index, category_index[category]] += 0.12

        if age < 35:
            for category in ("Recreation", "Beverage", "Entertainment", "Guided Tours"):
                affinities[index, category_index[category]] += 0.13
        elif age >= 55:
            for category in ("Spa & Wellness", "Dining", "Concierge Services", "Transportation"):
                affinities[index, category_index[category]] += 0.13

        affinities[index] += 0.02
    return affinities


def generate_bookings(config: GenerationConfig, users: pd.DataFrame, items: pd.DataFrame):
    _, _, _, _, item_rng, rating_rng, timestamp_rng = child_generators(config)

    affinities = age_preference_vector(users["age"].to_numpy(), users["guest_type"].to_numpy())
    affinities /= affinities.sum(axis=1, keepdims=True)

    activity_weights = np.clip(item_rng.lognormal(mean=0.0, sigma=0.55, size=config.num_users), 0.1, None)
    activity_weights /= activity_weights.sum()
    user_counts = item_rng.multinomial(config.num_bookings, activity_weights)

    category_to_items = {
        category: items.index[items["item_category"] == category].to_numpy()
        for category in ITEM_CATEGORIES
    }

    repeat_probability = 0.24
    histories = {user_id: [] for user_id in users["user_id"]}
    records = []

    total_hours = config.window_days * 24
    hour_offsets = timestamp_rng.integers(0, total_hours, size=config.num_bookings)
    end = pd.Timestamp(config.as_of_date).normalize() + pd.Timedelta(hours=23, minutes=59)
    timestamps = end - pd.to_timedelta(total_hours - hour_offsets, unit="h")

    row_index = 0
    for user_index, user_count in enumerate(user_counts):
        user_id = users.iloc[user_index]["user_id"]
        age_affinity = affinities[user_index]

        for _ in range(int(user_count)):
            if histories[user_id] and item_rng.random() < repeat_probability:
                item_index = int(item_rng.choice(histories[user_id]))
            else:
                category_weights = age_affinity * 0.75
                item_category_weights = np.array([category_weights[category_index] for category_index in range(len(ITEM_CATEGORIES))])
                item_category_weights += 0.08
                item_category_weights /= item_category_weights.sum()

                # Convert global category weights into item-level selection weights.
                category_index = int(item_rng.choice(len(ITEM_CATEGORIES), p=item_category_weights))
                category = ITEM_CATEGORIES[category_index]
                candidate_indices = category_to_items[category]
                candidate_popularity = items.iloc[candidate_indices]["popularity_score"].to_numpy()
                item_probabilities = candidate_popularity / candidate_popularity.sum()
                item_index = int(item_rng.choice(candidate_indices, p=item_probabilities))

            item = items.iloc[item_index]
            timestamp = timestamps[row_index]

            histories[user_id].append(item_index)

            loyalty = users.iloc[user_index]["loyalty_tier"]
            tier_discount = {"Standard": 0.0, "Silver": 0.03, "Gold": 0.07, "Platinum": 0.12}[loyalty]
            party_size = users.iloc[user_index]["typical_party_size"]
            quantity = int(np.clip(item_rng.poisson(max(1.2, party_size / 3.0)), 1, 4))
            total_amount = round(float(item["base_price"] * quantity * (1 - tier_discount)), 2)

            preference = affinities[user_index, list(ITEM_CATEGORIES).index(item["item_category"])]
            price_fit = max(0.0, 1 - abs(float(item["base_price"] - 80)) / 300)
            latent_score = 2.7 + 1.25 * preference + 1.15 * float(item["quality_score"])
            latent_score += 0.45 * price_fit + rating_rng.normal(0, 0.65)
            if rating_rng.random() < 0.055:
                latent_score -= rating_rng.uniform(1.2, 2.2)
            rating = int(np.clip(round(latent_score), 1, 5))

            records.append({
                "booking_id": f"B{row_index + 1:05d}",
                "user_id": user_id,
                "item_id": item["item_id"],
                "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                "rating": rating,
                "quantity": quantity,
                "total_amount": total_amount,
                "booking_status": "completed",
            })
            row_index += 1

    bookings = pd.DataFrame(records)

    # Shuffle record order only within the same seeded stream, then sort chronologically.
    perm = item_rng.permutation(len(bookings))
    bookings = bookings.iloc[perm].copy()
    bookings["timestamp"] = pd.to_datetime(bookings["timestamp"])
    bookings = bookings.sort_values(["timestamp", "booking_id"], kind="stable").reset_index(drop=True)

    # Reassign IDs chronologically so the first and last records have stable visual ordering.
    bookings["booking_id"] = [f"B{i:05d}" for i in range(1, len(bookings) + 1)]
    bookings["timestamp"] = bookings["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")

    logger.info("Generated %d bookings with %d repeat-capable user histories", len(bookings),
                sum(len(history) > 0 for history in histories.values()))
    return bookings
