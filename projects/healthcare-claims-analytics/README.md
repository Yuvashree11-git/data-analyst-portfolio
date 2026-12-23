# Healthcare Claims Analytics

A data analytics project about medical insurance claims: how many claims are paid, denied or rejected, why problem claims happen, which payers are hardest to work with, and how long claims take to close.

> **Honest note about the data:** This project is inspired by my work as an Accounts Receivable Analyst at Omega Healthcare (Nov 2023 – Jan 2025), where I analysed 10,000+ medical insurance claims a month and built Excel KPI dashboards. The code and data in this folder are a **recreated portfolio demo using synthetic (made-up) data only**. There is no real patient data, no real payer data and no company data here, and the demo numbers below are not results from any real workplace.

## Business questions

1. What share of claims are paid, denied and rejected?
2. What are the most common denial reasons, and which one should be fixed first?
3. Is the rejection rate improving month by month?
4. Which payer has the highest problem rate?
5. How long do claims take to close, and does status change that?
6. How much billed money is actually recovered?

## Approach

1. **Generate and validate** 12 months of synthetic claims at a realistic monthly scale, with clear statuses and denial reasons.
2. **Define KPIs** before building charts, so every number answers a specific operational question.
3. **Explore patterns** by month, payer, provider type, denial reason and team member.
4. **Use SQL and Python together**: SQL for grouped reporting questions, pandas for KPI calculation and charts.
5. **Save a dashboard-ready table** so the same results can be opened in Excel, Power BI or Tableau.
6. **Turn findings into recommendations** a team lead could act on, not just charts.

## KPI definitions

| KPI | Definition |
| --- | --- |
| Paid rate | Paid claims ÷ total claims |
| Denial rate | Denied claims ÷ total claims |
| Rejection rate | Rejected claims ÷ total claims |
| Recovery rate | Recovered amount ÷ billed amount |
| Average turnaround | Average days from submission to closure |
| Closed within 30 days | Claims closed in 30 days or fewer ÷ total claims |
| Top denial reason share | Claims with the most common denial reason ÷ all denied and rejected claims |
| Problem rate (by payer) | Denied + rejected claims ÷ total claims for that payer |

## Findings from the verified demo run

These numbers come from running `analysis.py` on the synthetic demo data (fixed seed, so anyone can reproduce them):

- **126,439 synthetic claims** across 12 months — about **10,537 claims a month**, a similar scale to my AR analyst work.
- **77.5% paid**, **10.7% denied** and **11.8% rejected**.
- **Missing documentation** was the top denial reason: **27.9%** of all denied and rejected claims, followed by coding errors at 22.0%. Together, the top two reasons explain about half of all problem claims.
- The **rejection rate fell from 14.0% in January to 9.6% in December** in the demo data, showing how a monthly trend chart makes improvement (or a new problem) easy to spot.
- **Payer E** (a fictional payer) had the highest problem rate at **28.9%**, compared with 19.5% for Payer A — the kind of payer comparison that helps a team decide where to focus follow-up effort.
- Average turnaround was **20.8 days**. Paid claims closed fastest (18.0 days on average); denied claims were slowest (34.0 days), because they need rework and follow-up.
- The **recovery rate was 70.5%** of billed amount in the demo data.

## Recommendations the analysis supports

1. **Fix missing documentation first.** A simple pre-submission checklist targets the single biggest denial reason. Measure the denial rate before and after the change.
2. **Review the hardest payer separately.** Agree clearer submission rules for the payer with the highest problem rate instead of treating every payer the same.
3. **Track rejection rate weekly, not only monthly**, so a new coding or eligibility problem is spotted early.
4. **Test process changes on one team first** — a simple A/B test — before rolling a change out to everyone.

## Files in this folder

| File | Purpose |
| --- | --- |
| [`generate_data.py`](generate_data.py) | Makes the fake claims data. Same data every run (fixed seed), 12 months, about 10,500 claims a month, fictional payers. |
| [`analysis.py`](analysis.py) | Calculates the KPIs with pandas, runs the SQL in `queries.sql`, saves CSV/JSON results, a dashboard-ready table and 3 charts to `outputs/`. |
| [`queries.sql`](queries.sql) | SQL queries you can run: JOINs, CTEs and window functions (RANK, LAG). Each query starts with a comment saying what question it answers. |
| [`test_claims.py`](test_claims.py) | Simple checks: same data every run, KPI rates add up, rejection trend improves, all SQL queries run, dashboard table is complete. |
| [`requirements.txt`](requirements.txt) | pandas and matplotlib. |

### How to run (simple steps)

1. Open a terminal and go into this folder (`healthcare-claims-analytics`).
2. Install the two libraries the code needs:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the analysis. This makes the fake data, calculates the KPIs, runs the SQL queries and draws the charts:

   ```bash
   python3 analysis.py
   ```

4. Run the simple checks to confirm everything works:

   ```bash
   python3 test_claims.py
   ```

5. Look in the new `outputs/` folder. You will find `summary.json` (all headline numbers), one CSV per SQL query, three chart images, and `dashboard_monthly_by_payer.csv` — a clean monthly table ready to open in Excel, Power BI or Tableau for dashboard building.

The code is written in a simple, step-by-step style with plain-English comments, so it is easy to read and explain. Start with `generate_data.py` (makes the fake data), then `analysis.py` (calculates the KPIs), then `queries.sql` (each query starts with the question it answers).

The `outputs/` folder is generated locally and is gitignored. Skills demonstrated in this folder: SQL (JOINs, GROUP BY, CTEs, window functions), Python/pandas EDA, KPI design, data validation and dashboard-ready reporting. Excel (PivotTables, Power Query), Power BI and Tableau are part of my wider BI skill set and can read the dashboard CSV this project produces; no dashboard file is claimed here.

## Limitations

- The data is **synthetic**, with assumed payer behaviour, claim amounts and turnaround times. The findings demonstrate analytical method; they do not describe any real payer, provider or patient.
- Recovered amount is simplified: paid claims recover 82–100% of the billed amount, and denied or rejected claims recover nothing. Real AR work includes appeals, partial payments and write-offs.
- The demo does not model claim ageing buckets, appeal success, or the cost of rework, all of which matter in a real revenue-cycle dashboard.
- A real deployment would need data validation against the source billing system and compliance review before any patient-level data was used.

## Next steps

- Add an ageing-bucket analysis (0–30, 31–60, 61–90, 90+ days) for open claims
- Build the Power BI dashboard from `dashboard_monthly_by_payer.csv` and add screenshots
- Add an appeal-outcome stage so denied claims can move to paid after follow-up
