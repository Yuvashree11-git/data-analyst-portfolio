#!/usr/bin/env python3
"""Recreated portfolio demo: salon booking analytics.

This script is a portfolio recreation written to demonstrate the analysis
approach used in the original academic project. It generates its own
clearly labelled SYNTHETIC appointment data (fixed seed, so results are
reproducible), computes booking KPIs, prints a summary, and writes
outputs/summary.md next to this file.

It does not use original project data, and its numbers are illustrative.
Standard library only; no packages need to be installed.
"""

from __future__ import annotations

import random
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

# --- Synthetic data settings (assumptions for the demo, not real data) ---
SEED = 42
START_DATE = date(2024, 1, 1)
DAYS = 365  # 12 months of synthetic appointments
SLOTS_PER_WINDOW = 8  # available appointment slots per time window, per day

TIME_WINDOWS = [
    # (window label, relative demand weight)
    ("09:00-11:00", 0.75),
    ("11:00-13:00", 1.00),
    ("13:00-15:00", 0.55),
    ("15:00-17:00", 0.85),
    ("17:00-19:00", 1.15),
    ("19:00-21:00", 0.95),
]

SERVICES = [
    # (service, price in INR, relative demand weight)
    ("Haircut & Styling", 799, 1.20),
    ("Hair Colour", 2499, 0.80),
    ("Facial", 1499, 1.00),
    ("Manicure & Pedicure", 999, 0.90),
    ("Threading & Waxing", 599, 1.10),
    ("Bridal Package", 9999, 0.15),
    ("Hair Spa", 1299, 0.65),
    ("Makeup", 1999, 0.45),
]

BASE_BOOKING_PROBABILITY = 0.62
WEEKEND_MULTIPLIER = 1.25
CANCELLATION_PROBABILITY = 0.12
CUSTOMER_POOL = 600  # synthetic customer IDs, to allow repeat bookings


def generate_synthetic_bookings() -> tuple[list[dict], int]:
    """Generate synthetic bookings; return (bookings, total_capacity_slots)."""
    rng = random.Random(SEED)
    service_names = [s[0] for s in SERVICES]
    service_prices = {s[0]: s[1] for s in SERVICES}
    service_weights = [s[2] for s in SERVICES]

    bookings: list[dict] = []
    total_capacity = 0
    booking_id = 1

    for offset in range(DAYS):
        day = START_DATE + timedelta(days=offset)
        weekend = day.weekday() >= 5
        for window, demand_weight in TIME_WINDOWS:
            total_capacity += SLOTS_PER_WINDOW
            probability = BASE_BOOKING_PROBABILITY * demand_weight
            if weekend:
                probability *= WEEKEND_MULTIPLIER
            probability = min(probability, 0.97)

            for _ in range(SLOTS_PER_WINDOW):
                if rng.random() >= probability:
                    continue
                service = rng.choices(service_names, weights=service_weights, k=1)[0]
                status = (
                    "cancelled"
                    if rng.random() < CANCELLATION_PROBABILITY
                    else "completed"
                )
                bookings.append(
                    {
                        "booking_id": booking_id,
                        "booking_date": day,
                        "time_window": window,
                        "service": service,
                        "price_inr": service_prices[service],
                        "status": status,
                        "customer_id": f"C{rng.randint(1, CUSTOMER_POOL):04d}",
                    }
                )
                booking_id += 1

    return bookings, total_capacity


def compute_kpis(bookings: list[dict], total_capacity: int) -> dict:
    total_bookings = len(bookings)
    completed = [b for b in bookings if b["status"] == "completed"]
    cancelled = [b for b in bookings if b["status"] == "cancelled"]
    revenue = sum(b["price_inr"] for b in completed)

    window_counts = Counter(b["time_window"] for b in bookings)
    peak_windows = window_counts.most_common(3)
    peak_bookings = sum(count for _, count in peak_windows)

    booking_rate = total_bookings / total_capacity if total_capacity else 0.0

    return {
        "total_bookings": total_bookings,
        "total_capacity_slots": total_capacity,
        "booking_rate": booking_rate,
        "cancellation_rate": len(cancelled) / total_bookings if total_bookings else 0.0,
        "completed_appointments": len(completed),
        "total_revenue_inr": revenue,
        "avg_revenue_per_completed_inr": revenue / len(completed) if completed else 0.0,
        "peak_windows": peak_windows,
        "peak_window_share": peak_bookings / total_bookings if total_bookings else 0.0,
        "capacity_gap": 1.0 - booking_rate,
    }


def monthly_revenue(bookings: list[dict]) -> list[tuple[str, int, int]]:
    """Return (month, completed bookings, revenue) sorted by month."""
    by_month: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for b in bookings:
        if b["status"] != "completed":
            continue
        month = b["booking_date"].strftime("%Y-%m")
        by_month[month][0] += 1
        by_month[month][1] += b["price_inr"]
    return [(month, counts[0], counts[1]) for month, counts in sorted(by_month.items())]


def top_services(bookings: list[dict], limit: int = 5) -> list[tuple[str, int, int]]:
    """Return (service, completed bookings, revenue) for the top services."""
    counts: Counter = Counter()
    revenue: Counter = Counter()
    for b in bookings:
        if b["status"] != "completed":
            continue
        counts[b["service"]] += 1
        revenue[b["service"]] += b["price_inr"]
    ranked = sorted(counts, key=lambda s: counts[s], reverse=True)[:limit]
    return [(service, counts[service], revenue[service]) for service in ranked]


def format_inr(amount: float) -> str:
    return f"INR {amount:,.0f}"


def build_summary(bookings: list[dict], total_capacity: int) -> str:
    kpis = compute_kpis(bookings, total_capacity)
    lines = [
        "# Salon Booking Analytics — Recreated Demo Summary",
        "",
        "> Synthetic data generated by `analysis.py` (fixed seed). "
        "These demo numbers are illustrative and are not original project results.",
        "",
        "## KPIs",
        "",
        "| KPI | Value |",
        "| --- | --- |",
        f"| Total bookings | {kpis['total_bookings']:,} |",
        f"| Total available slots | {kpis['total_capacity_slots']:,} |",
        f"| Booking rate | {kpis['booking_rate']:.1%} |",
        f"| Cancellation rate | {kpis['cancellation_rate']:.1%} |",
        f"| Completed appointments | {kpis['completed_appointments']:,} |",
        f"| Total revenue (completed only) | {format_inr(kpis['total_revenue_inr'])} |",
        f"| Average revenue per completed booking | {format_inr(kpis['avg_revenue_per_completed_inr'])} |",
        f"| Peak-window share (top 3 windows) | {kpis['peak_window_share']:.1%} |",
        f"| Capacity gap (unbooked slots) | {kpis['capacity_gap']:.1%} |",
        "",
        "## Busiest time windows",
        "",
        "| Time window | Bookings |",
        "| --- | --- |",
    ]
    for window, count in kpis["peak_windows"]:
        lines.append(f"| {window} | {count:,} |")

    lines += [
        "",
        "## Top services by completed bookings",
        "",
        "| Service | Completed bookings | Revenue |",
        "| --- | --- | --- |",
    ]
    for service, count, revenue in top_services(bookings):
        lines.append(f"| {service} | {count:,} | {format_inr(revenue)} |")

    lines += [
        "",
        "## Monthly revenue trend (completed appointments)",
        "",
        "| Month | Completed bookings | Revenue |",
        "| --- | --- | --- |",
    ]
    for month, count, revenue in monthly_revenue(bookings):
        lines.append(f"| {month} | {count:,} | {format_inr(revenue)} |")

    lines += [
        "",
        "## Reading this demo",
        "",
        "In the original academic project, this style of analysis identified "
        "3 peak booking windows, 5 high-demand services and a 23% gap between "
        "peak capacity and actual bookings, supporting a dynamic pricing "
        "recommendation. Compare the demo capacity gap above with the peak "
        "windows: the operational question is whether pricing or scheduling "
        "could move some demand from peak windows into under-used capacity.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    bookings, total_capacity = generate_synthetic_bookings()
    summary = build_summary(bookings, total_capacity)

    output_path = Path(__file__).resolve().parent / "outputs" / "summary.md"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(summary, encoding="utf-8")

    print(summary)
    print(f"Summary written to {output_path}")


if __name__ == "__main__":
    main()
