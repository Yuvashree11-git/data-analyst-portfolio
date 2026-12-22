#!/usr/bin/env python3
"""Recreated portfolio demo: student engagement reporting.

This script demonstrates the reporting logic described in the original
MCA final-year project. It reads sample_sessions.csv (small SYNTHETIC
data; no real student data), aggregates active/passive/absent frame
counts into session-level summaries, flags sessions and students who
may need attention, prints a summary, and writes
outputs/session_summary.md next to this file.

Scoring rules (documented demo thresholds, not validated cut-offs):
  engagement score = (active + 0.5 * passive) / total frames
  student flagged  if score < 0.50 or absent share > 30%
  session flagged  if average student score < 0.55

Standard library only; no packages need to be installed.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

STUDENT_SCORE_THRESHOLD = 0.50
STUDENT_ABSENT_SHARE_THRESHOLD = 0.30
SESSION_SCORE_THRESHOLD = 0.55

BASE_DIR = Path(__file__).resolve().parent
INPUT_PATH = BASE_DIR / "sample_sessions.csv"
OUTPUT_PATH = BASE_DIR / "outputs" / "session_summary.md"


def load_rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = []
        for row in reader:
            active = int(row["active_frames"])
            passive = int(row["passive_frames"])
            absent = int(row["absent_frames"])
            total = active + passive + absent
            if total <= 0:
                continue
            score = (active + 0.5 * passive) / total
            absent_share = absent / total
            rows.append(
                {
                    "session_id": row["session_id"],
                    "session_date": row["session_date"],
                    "student_id": row["student_id"],
                    "active": active,
                    "passive": passive,
                    "absent": absent,
                    "total": total,
                    "score": score,
                    "absent_share": absent_share,
                    "flagged": (
                        score < STUDENT_SCORE_THRESHOLD
                        or absent_share > STUDENT_ABSENT_SHARE_THRESHOLD
                    ),
                }
            )
    return rows


def summarise_sessions(rows: list[dict]) -> list[dict]:
    by_session: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_session[row["session_id"]].append(row)

    summaries = []
    for session_id in sorted(by_session):
        session_rows = by_session[session_id]
        total_frames = sum(r["total"] for r in session_rows)
        active = sum(r["active"] for r in session_rows)
        passive = sum(r["passive"] for r in session_rows)
        absent = sum(r["absent"] for r in session_rows)
        average_score = sum(r["score"] for r in session_rows) / len(session_rows)
        summaries.append(
            {
                "session_id": session_id,
                "session_date": session_rows[0]["session_date"],
                "students": len(session_rows),
                "active_share": active / total_frames,
                "passive_share": passive / total_frames,
                "absent_share": absent / total_frames,
                "average_score": average_score,
                "flagged_students": [r for r in session_rows if r["flagged"]],
                "flagged": average_score < SESSION_SCORE_THRESHOLD,
            }
        )
    return summaries


def summarise_students(rows: list[dict]) -> list[dict]:
    by_student: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_student[row["student_id"]].append(row)

    summaries = []
    for student_id in sorted(by_student):
        student_rows = by_student[student_id]
        average_score = sum(r["score"] for r in student_rows) / len(student_rows)
        flagged_sessions = sum(1 for r in student_rows if r["flagged"])
        summaries.append(
            {
                "student_id": student_id,
                "sessions": len(student_rows),
                "average_score": average_score,
                "flagged_sessions": flagged_sessions,
                "needs_attention": flagged_sessions > 0,
            }
        )
    return summaries


def build_summary(rows: list[dict]) -> str:
    sessions = summarise_sessions(rows)
    students = summarise_students(rows)

    lines = [
        "# Student Engagement — Recreated Demo Session Summary",
        "",
        "> Synthetic sample data from `sample_sessions.csv`. "
        "No real student data is used in this demo.",
        "",
        "Engagement score = (active + 0.5 x passive) / total frames. "
        f"A student is flagged if their score is below {STUDENT_SCORE_THRESHOLD:.2f} "
        f"or absent frames exceed {STUDENT_ABSENT_SHARE_THRESHOLD:.0%} of their total. "
        f"A session is flagged if its average student score is below {SESSION_SCORE_THRESHOLD:.2f}.",
        "",
        "## Session summaries",
        "",
        "| Session | Date | Students | Active | Passive | Absent | Avg. score | Flag |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for s in sessions:
        lines.append(
            f"| {s['session_id']} | {s['session_date']} | {s['students']} "
            f"| {s['active_share']:.1%} | {s['passive_share']:.1%} "
            f"| {s['absent_share']:.1%} | {s['average_score']:.2f} "
            f"| {'Needs attention' if s['flagged'] else 'OK'} |"
        )

    lines += ["", "## Students flagged in each session", ""]
    for s in sessions:
        if s["flagged_students"]:
            details = ", ".join(
                f"{r['student_id']} (score {r['score']:.2f}, absent {r['absent_share']:.1%})"
                for r in s["flagged_students"]
            )
            lines.append(f"- **{s['session_id']}** ({s['session_date']}): {details}")
        else:
            lines.append(f"- **{s['session_id']}** ({s['session_date']}): none")

    lines += [
        "",
        "## Student overview across sessions",
        "",
        "| Student | Sessions | Avg. score | Flagged sessions | Follow-up suggested |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for student in students:
        lines.append(
            f"| {student['student_id']} | {student['sessions']} "
            f"| {student['average_score']:.2f} | {student['flagged_sessions']} "
            f"| {'Yes' if student['needs_attention'] else 'No'} |"
        )

    lines += [
        "",
        "## Reading this demo",
        "",
        "Flags are prompts for a supportive instructor follow-up, not judgements "
        "about a student. In the original project, session-level summaries like "
        "these supported earlier identification of at-risk students while saving "
        "around 30 minutes of manual reporting effort per session.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    rows = load_rows(INPUT_PATH)
    if not rows:
        raise SystemExit(f"No usable rows found in {INPUT_PATH}")

    summary = build_summary(rows)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(summary, encoding="utf-8")

    print(summary)
    print(f"Summary written to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
