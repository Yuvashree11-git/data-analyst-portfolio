"""Student engagement reporting - recreated, runnable demo.

What this script does, step by step:
1. Makes fake session data (see generate_data.py). Each row
   counts active, passive and absent frames for one student
   in one session.
2. Works out engagement rates and a simple engagement score.
3. Flags students who may need support ("at risk").
4. Saves a summary for each session, a summary for each
   student, and one overall summary as CSV and JSON files.

No real student data or images are used. The original MCA
project (Presidency University, 2025-2026) analysed 500+
annotated frames and saved about 30 minutes of manual
reporting per session. This demo recreates the reporting
logic only.
"""

import json
from pathlib import Path

import pandas as pd

from generate_data import generate

THIS_FOLDER = Path(__file__).parent
OUTPUT_FOLDER = THIS_FOLDER / "outputs"

# The original project saved about 30 minutes of manual
# reporting work in every session.
MANUAL_MINUTES_PER_SESSION = 30


def add_rates_and_scores(data):
    """Add rate and score columns to the data, row by row."""
    data = data.copy()

    # Total frames for each student in each session.
    data["total_frames"] = (
        data["active_frames"] + data["passive_frames"] + data["absent_frames"]
    )

    # What share of the frames was active / passive / absent?
    data["active_rate"] = data["active_frames"] / data["total_frames"]
    data["passive_rate"] = data["passive_frames"] / data["total_frames"]
    data["absent_rate"] = data["absent_frames"] / data["total_frames"]

    # Engagement score: active counts fully, passive counts
    # half (present but not fully engaged), absent counts zero.
    data["engagement_score"] = (
        data["active_frames"] + 0.5 * data["passive_frames"]
    ) / data["total_frames"]

    # Flag a student for attention if the score is low,
    # or if they were absent for a large share of frames.
    low_score = data["engagement_score"] < 0.50
    often_absent = data["absent_rate"] > 0.30
    data["at_risk"] = low_score | often_absent

    return data


def make_session_summary(data):
    """One row per session: averages and at-risk count."""
    # Group all rows by session, then take averages.
    grouped = data.groupby("session_id")
    sessions = grouped.agg(
        students=("student_id", "nunique"),
        avg_engagement_score=("engagement_score", "mean"),
        avg_active_rate=("active_rate", "mean"),
        avg_absent_rate=("absent_rate", "mean"),
        at_risk_students=("at_risk", "sum"),
    )
    sessions = sessions.round(4).reset_index()

    # Flag a whole session if its average score is low.
    sessions["session_flag"] = sessions["avg_engagement_score"] < 0.55
    return sessions


def make_student_summary(data):
    """One row per student, lowest engagement first."""
    grouped = data.groupby("student_id")
    students = grouped.agg(
        sessions_attended=("session_id", "nunique"),
        avg_engagement_score=("engagement_score", "mean"),
        sessions_at_risk=("at_risk", "sum"),
    )
    students = students.round(4).reset_index()
    students = students.sort_values("avg_engagement_score")
    return students


def make_overall_summary(data):
    """The headline numbers for the whole demo."""
    total_frames = data["total_frames"].sum()

    active_rate = data["active_frames"].sum() / total_frames
    passive_rate = data["passive_frames"].sum() / total_frames
    absent_rate = data["absent_frames"].sum() / total_frames

    # How many different students were flagged at least once?
    flagged_rows = data[data["at_risk"]]
    flagged_students = flagged_rows["student_id"].nunique()

    number_of_sessions = data["session_id"].nunique()
    time_saved = number_of_sessions * MANUAL_MINUTES_PER_SESSION

    summary = {
        "note": "Recreated demo on synthetic data; no real student data or images.",
        "sessions": int(number_of_sessions),
        "students": int(data["student_id"].nunique()),
        "overall_active_rate": round(float(active_rate), 4),
        "overall_passive_rate": round(float(passive_rate), 4),
        "overall_absent_rate": round(float(absent_rate), 4),
        "students_flagged_at_risk_at_least_once": int(flagged_students),
        "estimated_manual_time_saved_minutes": int(time_saved),
    }
    return summary


def build_report(data):
    """Build all three outputs: sessions, students, summary."""
    data_with_scores = add_rates_and_scores(data)
    sessions = make_session_summary(data_with_scores)
    students = make_student_summary(data_with_scores)
    summary = make_overall_summary(data_with_scores)
    return sessions, students, summary


def main():
    """Run the report and save all outputs."""
    OUTPUT_FOLDER.mkdir(exist_ok=True)

    # Step 1: make the fake data and save a copy.
    data = pd.DataFrame(generate())
    data.to_csv(OUTPUT_FOLDER / "sessions.csv", index=False)

    # Step 2: build the report.
    sessions, students, summary = build_report(data)

    # Step 3: save the results.
    sessions.to_csv(OUTPUT_FOLDER / "session_summary.csv", index=False)
    students.to_csv(OUTPUT_FOLDER / "student_summary.csv", index=False)
    summary_text = json.dumps(summary, indent=2)
    (OUTPUT_FOLDER / "summary.json").write_text(summary_text)

    print(summary_text)
    print(sessions.to_string(index=False))


if __name__ == "__main__":
    main()
