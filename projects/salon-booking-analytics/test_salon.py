"""Self-checks for the salon demo. Run: python3 test_salon.py"""
import pandas as pd
from analysis import compute_kpis, run_sql
from generate_data import generate

df = pd.DataFrame(generate())
assert len(df) > 8000, "expected 12 months of bookings"
assert generate() == generate(), "generation must be deterministic"
kpis = compute_kpis(df)
assert 0.70 < kpis["booking_rate"] < 0.85, kpis
assert 0.15 < kpis["capacity_gap"] < 0.30, kpis
assert len(kpis["_peak_windows"]) == 3
assert len(kpis["_top_services"]) == 5
results = run_sql(df)
assert set(results) == {"peak_windows", "top_services", "monthly_revenue_trend",
                        "cancellation_by_service", "repeat_customers"}
assert len(results["top_services"]) == 5
print("All salon demo checks passed:", kpis)
