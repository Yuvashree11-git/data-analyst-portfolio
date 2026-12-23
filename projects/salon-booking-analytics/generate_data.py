"""Make fake (synthetic) salon booking data for this demo.

This is a recreated portfolio demo. The data is made up by this
script, using a fixed seed, so everyone who runs it gets the same
data. It is NOT the original academic project data.
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

# Each service has: name, price in rupees, and a popularity weight.
# A bigger weight means the service is booked more often.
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

# Each time window has a name and a popularity weight.
# The three biggest weights are the three peak (busiest) windows:
# 11:00-13:00, 15:00-17:00 and 17:00-19:00.
TIME_WINDOWS = [
    ("09:00-11:00", 10),
    ("11:00-13:00", 22),
    ("13:00-15:00", 12),
    ("15:00-17:00", 20),
    ("17:00-19:00", 24),
    ("19:00-21:00", 12),
]

CAPACITY_PER_DAY = 40  # appointment slots available each day

# We aim to fill about 73.5% of slots. That leaves a gap of about
# 23%, which matches the finding in the original project.
TARGET_BOOKING_RATE = 0.735


def pick_one(random_tool, choices, weights):
    """Pick one item. Items with a bigger weight are picked more often."""
    picked_list = random_tool.choices(choices, weights=weights)
    return picked_list[0]


def generate(seed=42, months=12):
    """Create 12 months of fake bookings and return them as a list."""
    # A fixed seed means the "random" data is the same every run.
    random_tool = random.Random(seed)
    start_date = date(2025, 1, 1)
    total_days = months * 30

    # Make simple lists that are easy to pick from.
    service_names = []
    service_weights = []
    price_by_service = {}
    for service in SERVICES:
        service_names.append(service[0])
        service_weights.append(service[2])
        price_by_service[service[0]] = service[1]

    window_names = []
    window_weights = []
    for window in TIME_WINDOWS:
        window_names.append(window[0])
        window_weights.append(window[1])

    bookings = []
    booking_id = 1

    # Step 1: go through the year, one day at a time.
    for day_number in range(total_days):
        booking_date = start_date + timedelta(days=day_number)

        # Weekends are a little busier than weekdays.
        if booking_date.weekday() >= 5:
            weekend_boost = 1.15
        else:
            weekend_boost = 1.0

        # Step 2: decide how many bookings happen on this day.
        # Add a small random change so days are not all the same.
        small_random_change = random_tool.uniform(-3, 3)
        bookings_today = round(
            CAPACITY_PER_DAY * TARGET_BOOKING_RATE * weekend_boost
            + small_random_change
        )
        # Never book more than the salon can take, and never below zero.
        if bookings_today > CAPACITY_PER_DAY:
            bookings_today = CAPACITY_PER_DAY
        if bookings_today < 0:
            bookings_today = 0

        # Step 3: create each booking for this day.
        for _ in range(bookings_today):
            service = pick_one(random_tool, service_names, service_weights)

            # Most bookings are completed. Some are cancelled,
            # and a few customers do not show up.
            random_number = random_tool.random()
            if random_number < 0.86:
                status = "completed"
            elif random_number < 0.95:
                status = "cancelled"
            else:
                status = "no_show"

            time_window = pick_one(random_tool, window_names, window_weights)
            customer_number = random_tool.randint(1, 900)

            booking = {
                "booking_id": booking_id,
                "booking_date": booking_date.isoformat(),
                "time_window": time_window,
                "service": service,
                "price_inr": price_by_service[service],
                "status": status,
                "customer_id": f"C{customer_number:04d}",
            }
            bookings.append(booking)
            booking_id = booking_id + 1

    return bookings


def main():
    """Save the fake bookings to a CSV file."""
    bookings = generate()

    output_file = Path(__file__).parent / "data" / "appointments.csv"
    output_file.parent.mkdir(exist_ok=True)

    column_names = list(bookings[0].keys())
    with output_file.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=column_names)
        writer.writeheader()
        writer.writerows(bookings)

    print(f"Wrote {len(bookings)} synthetic appointments to {output_file}")


if __name__ == "__main__":
    main()
