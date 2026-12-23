"""Simple checks for the salon demo.

Run it like this:
    python3 test_salon.py

If a check fails, Python stops and shows an error message.
If all checks pass, it prints a success message.
"""

import pandas as pd

from analysis import compute_kpis, run_sql
from generate_data import generate

# Check 1: we get about 12 months of bookings.
bookings = pd.DataFrame(generate())
assert len(bookings) > 8000, "expected 12 months of bookings"

# Check 2: the fake data is the same every time we make it.
assert generate() == generate(), "generation must be deterministic"

# Check 3: the KPI numbers are in a sensible range.
kpis = compute_kpis(bookings)
assert 0.70 < kpis["booking_rate"] < 0.85, kpis
assert 0.15 < kpis["capacity_gap"] < 0.30, kpis

# Check 4: we find 3 peak windows and 5 top services.
assert len(kpis["_peak_windows"]) == 3
assert len(kpis["_top_services"]) == 5

# Check 5: all 5 SQL queries run without errors.
results = run_sql(bookings)
expected_queries = {
    "peak_windows",
    "top_services",
    "monthly_revenue_trend",
    "cancellation_by_service",
    "repeat_customers",
}
assert set(results) == expected_queries
assert len(results["top_services"]) == 5

print("All salon demo checks passed:", kpis)
