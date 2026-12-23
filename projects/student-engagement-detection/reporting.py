"""Student engagement reporting pipeline — recreated runnable demo.

Reads synthetic session frame counts (active/passive/absent), computes
engagement rates, at-risk flags and session summaries, and writes
CSV/JSON/Markdown outputs. No real student data or images are used.
Original MCA project (Presidency University, 2025-2026) analysed 500+
annotated frames and saved about 30 minutes of manual reporting per
session; this demo recreates the reporting logic only.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from generate_data import generate

HERE = Path(__file__).parent
OUT = HERE / "outputs"
MANUAL_MINUTES_PER_SESSION = 30  # original project estimate


def build_report(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    df = df.copy()
    df["total_frames"] = df[["active_frames", "passive_frames", "absent_frames"]].sum(axis=1)
    df["active_rate"] = df["active_frames"] / df["total_frames"]
    df["passive_rate"] = df["passive_frames"] / df["total_frames"]
    df["absent_rate"] = df["absent_frames"] / df["total_frames"]
    df["engagement_score"] = (df["active_frames"] + 0.5 * df["passive_frames"]) / df["total_frames"]
    df["at_risk"] = (df["engagement_score"] < 0.50) | (df["absent_rate"] > 0.30)

    sessions = df.groupby("session_id").agg(
        students=("student_id", "nunique"),
        avg_engagement_score=("engagement_score", "mean"),
        avg_active_rate=("active_rate", "mean"),
        avg_absent_rate=("absent_rate", "mean"),
        at_risk_students=("at_risk", "sum"),
    ).round(4).reset_index()
    sessions["session_flag"] = sessions["avg_engagement_score"] < 0.55

    students = df.groupby("student_id").agg(
        sessions_attended=("session_id", "nunique"),
        avg_engagement_score=("engagement_score", "mean"),
        sessions_at_risk=("at_risk", "sum"),
    ).round(4).reset_index().sort_values("avg_engagement_score")

    summary = {
        "note": "Recreated demo on synthetic data; no real student data or images.",
        "sessions": int(df["session_id"].nunique()),
        "students": int(df["student_id"].nunique()),
        "overall_active_rate": round(float(df["active_frames"].sum() / df["total_frames"].sum()), 4),
        "overall_passive_rate": round(float(df["passive_frames"].sum() / df["total_frames"].sum()), 4),
        "overall_absent_rate": round(float(df["absent_frames"].sum() / df["total_frames"].sum()), 4),
        "students_flagged_at_risk_at_least_once": int(df[df["at_risk"]]["student_id"].nunique()),
        "estimated_manual_time_saved_minutes": int(df["session_id"].nunique() * MANUAL_MINUTES_PER_SESSION),
    }
    return sessions, students, summary


def main() -> None:
    OUT.mkdir(exist_ok=True)
    df = pd.DataFrame(generate())
    df.to_csv(OUT / "sessions.csv", index=False)
    sessions, students, summary = build_report(df)
    sessions.to_csv(OUT / "session_summary.csv", index=False)
    students.to_csv(OUT / "student_summary.csv", index=False)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    print(sessions.to_string(index=False))


if __name__ == "__main__":
    main()
