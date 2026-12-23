"""Simple checks for the engagement reporting demo.

Run it like this:
    python3 test_reporting.py

If a check fails, Python stops and shows an error message.
If all checks pass, it prints a success message.
"""

import pandas as pd

from generate_data import generate
from reporting import build_report

# Check 1: the fake data is the same every time we make it.
data = pd.DataFrame(generate())
assert generate() == generate(), "deterministic"

# Build the report so we can check its numbers.
sessions, students, summary = build_report(data)

# Check 2: we have 12 sessions and 30 students.
assert summary["sessions"] == 12
assert summary["students"] == 30

# Check 3: active + passive + absent shares add up to 100%.
total_rate = (
    summary["overall_active_rate"]
    + summary["overall_passive_rate"]
    + summary["overall_absent_rate"]
)
assert abs(total_rate - 1.0) < 0.01, total_rate

# Check 4: time saved is 12 sessions x 30 minutes = 360.
assert summary["estimated_manual_time_saved_minutes"] == 360

# Check 5: one summary row per session and per student.
assert len(sessions) == 12
assert len(students) == 30

print("All engagement reporting checks passed:", summary)
