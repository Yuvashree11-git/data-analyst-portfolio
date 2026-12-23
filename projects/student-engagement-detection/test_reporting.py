"""Self-checks. Run: python3 test_reporting.py"""
import pandas as pd
from generate_data import generate
from reporting import build_report

df = pd.DataFrame(generate())
assert generate() == generate(), "deterministic"
sessions, students, summary = build_report(df)
assert summary["sessions"] == 12 and summary["students"] == 30
rates = summary["overall_active_rate"] + summary["overall_passive_rate"] + summary["overall_absent_rate"]
assert abs(rates - 1.0) < 0.01, rates
assert summary["estimated_manual_time_saved_minutes"] == 360
assert len(sessions) == 12 and len(students) == 30
print("All engagement reporting checks passed:", summary)
