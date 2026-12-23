# Student Engagement Detection & Reporting

My MCA final-year project at Presidency University, Bengaluru (2025–2026): using Python and OpenCV to classify student engagement from annotated image frames, then summarising the results for instructors so that students who may need support can be identified earlier.

> **Original project vs. recreated demo:** The project description and findings below are from my original MCA final-year project. The reporting script and sample data in this folder are a **recreated portfolio demo** of the reporting logic, using small synthetic data. They are not the original project code, and no original student images or real student data are published here.

## Problem

Instructors cannot watch every student continuously during a session, and manual engagement tracking is slow and inconsistent. The aim of this project was to automate engagement capture and produce clear, session-level summaries that help instructors spot patterns and follow up with students who may be disengaging.

## Original project

- **Context:** MCA final-year project, Presidency University, Bengaluru (2025–2026)
- **Tools:** Python, OpenCV, data cleaning and reporting

### What was built

- Analysed **500+ annotated image frames** using Python and OpenCV, classifying student engagement as **active**, **passive** or **absent**.
- Automated engagement capture and reporting, saving approximately **30 minutes of manual effort per session**.
- Designed a reporting module delivering **session-level performance summaries** to instructors, supporting earlier identification of at-risk students.

No model accuracy figure is quoted here, because this portfolio only reports results that were recorded in the original project summary.

## Approach

1. **Prepare annotated frames** with consistent active / passive / absent labels.
2. **Classify engagement** for each frame using Python and OpenCV.
3. **Aggregate frame counts** by student and session, rather than reporting raw frame-level output to instructors.
4. **Summarise each session** with engagement shares and a simple attention flag, so an instructor can see at a glance where follow-up may help.
5. **Keep the output interpretable:** counts, percentages and flags that can be explained and questioned, not a single opaque score.

## Privacy note

No student photographs, video frames or real student records are included in this repository. The sample data in this folder is entirely synthetic, uses anonymous IDs such as `S001`, and exists only to demonstrate the reporting calculations. Any real deployment of engagement detection would need informed consent, a clear retention policy, and human review before acting on a flag — an automated label should start a supportive conversation, not make a judgement about a student.

## Recreated demo in this folder

| File | Purpose |
| --- | --- |
| [`generate_data.py`](generate_data.py) | Makes the fake session data: 30 anonymous students x 12 sessions. Same data every run. |
| [`reporting.py`](reporting.py) | Builds the report with pandas: active/passive/absent rates, engagement scores, at-risk flags, session and student summaries, time-saved estimate. Saves CSV/JSON to `outputs/`. |
| [`detection_scaffold.py`](detection_scaffold.py) | Outline of the OpenCV part (capture, detect, classify, count, report). Recreated outline only: not the original model, no weights, no student images/video, no accuracy claimed. |
| [`test_reporting.py`](test_reporting.py) | Simple checks: same data every run, rates add up to 100%, session/student counts, time-saved estimate. |
| [`sample_sessions.csv`](sample_sessions.csv) | Small synthetic sample dataset. Not real student data. |
| [`requirements.txt`](requirements.txt) | pandas; OpenCV optional for the scaffold. |

### How the demo scoring works

For each student in each session:

- **Engagement score** = (active frames + 0.5 × passive frames) ÷ total frames. Passive counts for half, because the student is present but not fully engaged; absent counts for zero.
- A student is flagged for attention in a session if their engagement score is **below 0.50** or absent frames make up **more than 30%** of their total.
- A session is flagged if its average student engagement score is **below 0.55**.

These thresholds are documented demo rules chosen to make the reporting logic transparent. They are illustrative, not validated cut-offs from the original project, and in a real setting they should be agreed with instructors and reviewed against outcomes.

### How to run (simple steps)

1. Open a terminal and go into this folder (`student-engagement-detection`).
2. Install the library the code needs:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the report. This makes the fake data, works out the engagement rates and scores, and flags students who may need support:

   ```bash
   python3 reporting.py
   ```

4. Run the simple checks to confirm everything works:

   ```bash
   python3 test_reporting.py
   ```

5. Look in the new `outputs/` folder. You will find `session_summary.csv` (one row per session), `student_summary.csv` (one row per student) and `summary.json` (the headline numbers).

The code is written in a simple, step-by-step style with plain-English comments, so it is easy to read and explain. Start with `generate_data.py` (makes the fake data), then `reporting.py` (rates, scores and flags). `detection_scaffold.py` only shows the outline of the OpenCV part; it is not the original model.

The `outputs/` folder is generated locally and is gitignored.

## Limitations

- Engagement labels are a simplification: a student can be listening carefully while appearing passive, and camera angle or lighting can affect classification.
- The original project summary does not record a validated accuracy figure, so none is claimed here.
- The demo thresholds are illustrative rules, not evidence-based interventions.
- Flags should always be reviewed by an instructor who knows the student and the session context.

## Next steps / files to add later

- Original project code and report, once reviewed to remove any student images or identifying data
- Screenshots of the instructor reporting output using synthetic or consented example data
- A fuller evaluation section if labelled validation results become available
- Instructor feedback on whether the session summaries were useful in practice
