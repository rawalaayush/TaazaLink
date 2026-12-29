"""Synthetic dataset for TaazaLink v1.

One perishable (tomatoes), one local market (Greater Noida / Delhi NCR).
All people, quantities and prices are invented for the prototype and are
generated deterministically from a fixed seed. No real personal data.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

# name -> (latitude, longitude) around Greater Noida / Delhi NCR
LOCATIONS = {
    "Dadri": (28.5700, 77.5530),
    "Kasna": (28.4300, 77.5200),
    "Pari Chowk": (28.4650, 77.5090),
    "Alpha 1": (28.4750, 77.5100),
    "Beta 1": (28.4900, 77.5200),
    "Knowledge Park": (28.4600, 77.4900),
    "Surajpur": (28.5200, 77.4800),
    "Bisrakh": (28.5800, 77.4700),
    "Jewar": (28.1300, 77.5600),
    "Noida Sector 62": (28.6200, 77.3600),
}

QUALITY_GRADES = {"C": 1, "B": 2, "A": 3}
GRADE_BY_VALUE = {v: k for k, v in QUALITY_GRADES.items()}

# Fictional first names, used only to make the demo readable.
FARMER_NAMES = ["Ramesh", "Suresh", "Anil", "Vijay", "Manoj", "Rajesh",
                "Sunita", "Kavita", "Deepak", "Arvind", "Pooja", "Naresh"]
BUYERS = [("Sharma Kirana", "Kirana"), ("Gupta Store", "Kirana"),
          ("FreshMart", "Kirana"), ("Hotel Sunrise", "Restaurant"),
          ("Spice Route Restaurant", "Restaurant"),
          ("Campus Canteen", "Institution"), ("City Dhaba", "Restaurant"),
          ("Green Basket", "Kirana"), ("Om Kirana", "Kirana"),
          ("Tandoor House", "Restaurant"), ("Hostel Mess", "Institution")]


@dataclass
class SupplyLot:
    lot_id: str
    seller: str
    seller_type: str            # Farmer / Aggregator
    qty_kg: float
    location: str
    harvested_hours_ago: float
    shelf_life_hours: float     # total usable life from harvest
    asking_price_per_kg: float  # INR
    quality_grade: str          # A / B / C
    qty_remaining: float = field(default=None)

    def __post_init__(self):
        if self.qty_remaining is None:
            self.qty_remaining = self.qty_kg

    @property
    def hours_left(self) -> float:
        return self.shelf_life_hours - self.harvested_hours_ago

    @property
    def expired(self) -> bool:
        return self.hours_left <= 0


@dataclass
class Demand:
    demand_id: str
    buyer: str
    buyer_type: str             # Kirana / Restaurant / Institution
    qty_kg: float
    location: str
    needed_within_hours: float  # availability window
    max_price_per_kg: float     # INR
    min_quality_grade: str      # A / B / C
    qty_remaining: float = field(default=None)

    def __post_init__(self):
        if self.qty_remaining is None:
            self.qty_remaining = self.qty_kg


def generate_dataset(seed=42, n_lots=12, n_demands=9,
                     supply_scale=1.0, demand_scale=1.0,
                     near_expiry_share=0.25, price_pressure=1.0,
                     shelf_life_hours=72.0):
    """Deterministic synthetic market day. Returns (lots, demands)."""
    rng = random.Random(seed)
    places = list(LOCATIONS)
    lots = []
    for i in range(n_lots):
        loc = rng.choice(places)
        # Some lots are already old; a couple may be stale/expired on purpose
        # so the uncertainty handling is visible in the demo.
        roll = rng.random()
        if roll < 0.08:
            age = shelf_life_hours + rng.uniform(1, 10)      # expired
        elif roll < 0.08 + near_expiry_share:
            age = shelf_life_hours - rng.uniform(4, 18)      # near expiry
        else:
            age = rng.uniform(2, 36)
        lots.append(SupplyLot(
            lot_id=f"L{i + 1:02d}",
            seller=f"{rng.choice(FARMER_NAMES)} ({loc})",
            seller_type=rng.choice(["Farmer", "Farmer", "Aggregator"]),
            qty_kg=round(rng.uniform(80, 450) * supply_scale / 10) * 10,
            location=loc,
            harvested_hours_ago=round(age, 1),
            shelf_life_hours=shelf_life_hours,
            asking_price_per_kg=round(rng.uniform(12, 26), 1),
            quality_grade=rng.choice(["A", "B", "B", "C"]),
        ))
    demands = []
    for j in range(n_demands):
        loc = rng.choice(places)
        buyer_name, buyer_type = rng.choice(BUYERS)
        demands.append(Demand(
            demand_id=f"D{j + 1:02d}",
            buyer=buyer_name,
            buyer_type=buyer_type,
            qty_kg=round(rng.uniform(60, 380) * demand_scale / 10) * 10,
            location=loc,
            needed_within_hours=rng.choice([6, 12, 18, 24, 36]),
            max_price_per_kg=round(rng.uniform(16, 32) * price_pressure, 1),
            min_quality_grade=rng.choice(["A", "B", "B", "C"]),
        ))
    return lots, demands


# Five-plus validation scenarios. Each is a parameter set + seed; the same
# generated market is given to both TaazaLink and the baseline.
SCENARIOS = [
    {"name": "1. Normal market day", "seed": 42, "kwargs": {}},
    {"name": "2. Harvest glut (supply >> demand)", "seed": 7,
     "kwargs": {"supply_scale": 1.8, "demand_scale": 0.8}},
    {"name": "3. Demand surge (festival week)", "seed": 11,
     "kwargs": {"supply_scale": 0.9, "demand_scale": 1.7}},
    {"name": "4. Many near-expiry lots", "seed": 23,
     "kwargs": {"near_expiry_share": 0.65}},
    {"name": "5. Price-sensitive buyers", "seed": 31,
     "kwargs": {"price_pressure": 0.75}},
    {"name": "6. Short shelf life (hot day)", "seed": 47,
     "kwargs": {"shelf_life_hours": 48.0, "near_expiry_share": 0.4}},
]
