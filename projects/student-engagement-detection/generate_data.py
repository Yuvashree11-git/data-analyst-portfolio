"""Make fake (synthetic) student engagement data for this demo.

This is a recreated portfolio demo. Student IDs are anonymous
(like S001). There is no real student data and no images.
"""

import csv
import random
from pathlib import Path


def keep_between(value, lowest, highest):
    """Keep a number inside a range, for example between 0 and 1."""
    if value < lowest:
        return lowest
    if value > highest:
        return highest
    return value


def generate(seed=7, students=30, sessions=12):
    """Create fake engagement data and return it as a list.

    Each row is one student in one session. For every row we
    count how many video frames the student was active,
    passive or absent. Each session has 60 frames in total.
    """
    # A fixed seed means the "random" data is the same every run.
    random_tool = random.Random(seed)

    # Step 1: give each student a usual engagement level.
    # Some students are usually active, others less so.
    usual_level_by_student = {}
    for student_number in range(1, students + 1):
        student_id = f"S{student_number:03d}"
        usual_level = random_tool.betavariate(5, 2.5)
        usual_level_by_student[student_id] = usual_level

    rows = []
    frames_per_session = 60

    # Step 2: go through every session, one at a time.
    for session_number in range(1, sessions + 1):
        session_id = f"SES{session_number:02d}"

        # Step 3: for each student, split the 60 frames into
        # active, passive and absent.
        for student_id in usual_level_by_student:
            usual_level = usual_level_by_student[student_id]

            # Active share: the student's usual level, plus a
            # small random change for this session.
            active_share = usual_level + random_tool.uniform(-0.12, 0.12)
            active_share = keep_between(active_share, 0.05, 0.95)

            # Absent share: students with a low usual level are
            # absent more often.
            absent_share = (1 - usual_level) * 0.45
            absent_share = absent_share + random_tool.uniform(-0.05, 0.05)
            absent_share = keep_between(absent_share, 0.0, 0.6)

            active_frames = round(frames_per_session * active_share)
            absent_frames = round(frames_per_session * absent_share)

            # Whatever frames are left count as passive.
            passive_frames = frames_per_session - active_frames - absent_frames
            if passive_frames < 0:
                passive_frames = 0

            row = {
                "session_id": session_id,
                "student_id": student_id,
                "active_frames": active_frames,
                "passive_frames": passive_frames,
                "absent_frames": absent_frames,
            }
            rows.append(row)

    return rows


def main():
    """Save the fake data to a CSV file."""
    rows = generate()

    output_file = Path(__file__).parent / "data" / "sessions.csv"
    output_file.parent.mkdir(exist_ok=True)

    column_names = list(rows[0].keys())
    with output_file.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=column_names)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} synthetic session rows to {output_file}")


if __name__ == "__main__":
    main()
