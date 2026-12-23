"""Simple checks for the healthcare claims demo.

Run it like this:
    python3 test_claims.py

If a check fails, Python stops and shows an error message.
If all checks pass, it prints a success message.
"""

import pandas as pd

from analysis import compute_kpis, make_dashboard_table, run_sql
from generate_data import generate

# Check 1: we get 12 months of claims, at a similar scale
# to 10,000+ claims a month.
claims = pd.DataFrame(generate())
assert claims["claim_month"].nunique() == 12, "expected 12 months"
assert len(claims) > 120000, "expected 10,000+ claims a month"

# Check 2: the fake data is the same every time we make it.
assert generate() == generate(), "generation must be deterministic"

# Check 3: every claim has one of the three expected statuses,
# and only problem claims have a denial reason.
assert set(claims["status"]) == {"paid", "denied", "rejected"}
paid = claims[claims["status"] == "paid"]
assert set(paid["denial_reason"]) == {"None"}
problem = claims[claims["status"] != "paid"]
assert "None" not in set(problem["denial_reason"])

# Check 4: the KPI rates add up to 100% and look sensible.
kpis = compute_kpis(claims)
rate_total = kpis["paid_rate"] + kpis["denial_rate"] + kpis["rejection_rate"]
assert abs(rate_total - 1.0) < 0.001, kpis
assert 0.70 < kpis["paid_rate"] < 0.85, kpis
assert 0 < kpis["recovery_rate"] < 1, kpis

# Check 5: the rejection rate improves over the year,
# which is how the demo data was designed.
assert kpis["last_month_rejection_rate"] < kpis["first_month_rejection_rate"]

# Check 6: all 5 SQL queries run without errors.
results = run_sql(claims)
expected_queries = {
    "denial_reasons",
    "monthly_rejection_trend",
    "payer_performance",
    "turnaround_by_status",
    "analyst_productivity",
}
assert set(results) == expected_queries
assert len(results["monthly_rejection_trend"]) == 12
assert len(results["payer_performance"]) == 5

# Check 7: the dashboard table has one row per month and payer.
dashboard = make_dashboard_table(claims)
assert len(dashboard) == 12 * 5
assert dashboard["total_claims"].sum() == len(claims)

print("All healthcare claims demo checks passed:", kpis)
