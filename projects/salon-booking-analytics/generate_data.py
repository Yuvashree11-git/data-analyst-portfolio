"""Deterministic synthetic salon appointment data generator.

Recreated portfolio demo: this data is synthetic, generated with a fixed
seed, and is not the original academic project data.
"""
from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

SERVICES = [
    ("Haircut & Styling", 499, 18),
    ("Hair Colour", 1499, 12),
    ("Facial", 999, 15),
    ("Manicure", 599, 11),
    ("Pedicure", 699, 10),
    ("Eyebrow Threading", 149, 14),
    ("Hair Spa", 1199, 8),
    ("Bridal Makeup Trial", 2499, 4),
]
# Three demand peaks, matching the original project's finding structure.
TIME_WINDOWS = [
    ("09:00-11:00", 10), ("11:00-13:00", 22), ("13:00-15:00", 12),
    ("15:00-17:00", 20), ("17:00-19:00", 24), ("19:00-21:00", 12),
]
CAPACITY_PER_DAY = 40  # available appointment slots per day
TARGET_BOOKING_RATE = 0.735  # leaves a ~23% capacity gap, as in the original finding


def generate(seed: int = 42, months: int = 12) -> list[dict]:
    rng = random.Random(seed)
    start = date(2025, 1, 1)
    days = months * 30
    service_names = [s[0] for s in SERVICES]
    service_weights = [s[2] for s in SERVICES]
    price = {s[0]: s[1] for s in SERVICES}
    windows = [w[0] for w in TIME_WINDOWS]
    window_weights = [w[1] for w in TIME_WINDOWS]
    rows, booking_id = [], 1
    for offset in range(days):
        day = start + timedelta(days=offset)
        weekend_boost = 1.15 if day.weekday() >= 5 else 1.0
        n_bookings = round(CAPACITY_PER_DAY * TARGET_BOOKING_RATE * weekend_boost
                           + rng.uniform(-3, 3))
        n_bookings = max(0, min(CAPACITY_PER_DAY, n_bookings))
        for _ in range(n_bookings):
            service = rng.choices(service_names, weights=service_weights)[0]
            roll = rng.random()
            status = "completed" if roll < 0.86 else ("cancelled" if roll < 0.95 else "no_show")
            rows.append({
                "booking_id": booking_id,
                "booking_date": day.isoformat(),
                "time_window": rng.choices(windows, weights=window_weights)[0],
                "service": service,
                "price_inr": price[service],
                "status": status,
                "customer_id": f"C{rng.randint(1, 900):04d}",
            })
            booking_id += 1
    return rows


def main() -> None:
    rows = generate()
    out = Path(__file__).parent / "data" / "appointments.csv"
    out.parent.mkdir(exist_ok=True)
    with out.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} synthetic appointments to {out}")


if __name__ == "__main__":
    main()
