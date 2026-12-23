"""Deterministic synthetic engagement-session data generator.

Recreated demo: anonymous IDs only, no real student data, no images.
"""
from __future__ import annotations

import csv
import random
from pathlib import Path


def generate(seed: int = 7, students: int = 30, sessions: int = 12) -> list[dict]:
    rng = random.Random(seed)
    rows = []
    # Each synthetic student has a baseline engagement tendency.
    baselines = {f"S{i:03d}": rng.betavariate(5, 2.5) for i in range(1, students + 1)}
    for session in range(1, sessions + 1):
        for student_id, base in baselines.items():
            frames = 60
            active_p = min(0.95, max(0.05, base + rng.uniform(-0.12, 0.12)))
            absent_p = min(0.6, max(0.0, (1 - base) * 0.45 + rng.uniform(-0.05, 0.05)))
            active = round(frames * active_p)
            absent = round(frames * absent_p)
            passive = max(0, frames - active - absent)
            rows.append({
                "session_id": f"SES{session:02d}",
                "student_id": student_id,
                "active_frames": active,
                "passive_frames": passive,
                "absent_frames": absent,
            })
    return rows


def main() -> None:
    rows = generate()
    out = Path(__file__).parent / "data" / "sessions.csv"
    out.parent.mkdir(exist_ok=True)
    with out.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    print(f"Wrote {len(rows)} synthetic session rows to {out}")


if __name__ == "__main__":
    main()
