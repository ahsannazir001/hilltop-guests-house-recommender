from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class GenerationConfig:
    seed: int = 20261201
    num_users: int = 1_000
    num_items: int = 200
    num_bookings: int = 10_000
    window_days: int = 730
    as_of_date: date = date(2026, 12, 1)


ITEM_CATEGORIES = (
    "Accommodation Upgrade",
    "Dining",
    "Room Service",
    "Spa & Wellness",
    "Beverage",
    "Transportation",
    "Guided Tours",
    "Recreation",
    "Laundry & Cleaning",
    "Concierge Services",
    "Meeting & Events",
    "Fitness",
    "Retail & Souvenirs",
    "Entertainment",
)
