# Salon Booking Analytics

An academic data analytics project examining appointment demand for a beautician booking system: when customers book, which services are in demand, how much capacity is used, and where pricing or scheduling could improve.

> **Original project vs. recreated demo:** The findings in the “Original academic project” section are from my original academic project (St. Vincent Pallotti College, Bengaluru, 2023–2024). The Python script, synthetic dataset generation and SQL queries in this folder are a **recreated portfolio demo** written so the approach can be reviewed and run. They are not the original project code or original data, and demo numbers will differ from the original findings.

## Business questions

1. When does demand peak, and are those peaks being served well?
2. Which services drive bookings and revenue?
3. How often are bookings cancelled, and what does that cost in lost capacity?
4. How large is the gap between available capacity and actual bookings?
5. What operational change would the evidence support?

## Original academic project

- **Context:** Beautician Booking System & Analytics Platform, academic project, St. Vincent Pallotti College, Bengaluru (2023–2024)
- **Data:** 12+ months of synthetic appointment data
- **Tools:** Python, SQL, Microsoft Excel, Power BI

### Original findings

- Exploratory data analysis identified **3 peak booking windows** and **5 high-demand services**.
- An Excel and Power BI dashboard tracked **8 KPIs**, including booking rate, revenue trends and cancellation rate.
- Analysis identified a **23% gap between peak capacity and actual bookings**.
- That capacity gap supported a **dynamic pricing recommendation**: encourage demand into under-used periods while protecting peak-period revenue.

## Approach

1. **Clean and validate** appointment records: consistent service names, valid dates and time slots, and clear booking statuses.
2. **Explore demand** by month, day, time window and service to find peak periods and high-demand services.
3. **Define KPIs** before building dashboards, so every chart answers a specific operational question.
4. **Compare demand with capacity** to separate genuine growth opportunities from scheduling or pricing problems.
5. **Turn findings into a recommendation** that a salon manager could act on, rather than stopping at charts.

## KPI definitions used in the recreated demo

The original dashboard tracked 8 KPIs, including booking rate, revenue trends and cancellation rate. The recreated demo tracks the following 8 KPIs, defined explicitly so the calculations can be checked:

| # | KPI | Definition |
| --- | --- | --- |
| 1 | Total bookings | Count of booked appointments, including those later cancelled |
| 2 | Booking rate | Booked appointments ÷ total available appointment slots |
| 3 | Cancellation rate | Cancelled bookings ÷ total bookings |
| 4 | Completed appointments | Bookings with status `completed` |
| 5 | Total revenue | Sum of service prices for completed appointments only |
| 6 | Average revenue per completed booking | Total revenue ÷ completed appointments |
| 7 | Peak-window share | Bookings in the three busiest time windows ÷ total bookings |
| 8 | Capacity gap | 1 − booking rate; the share of available slots that were not booked |

Monthly revenue trend, top services and busiest time windows are reported alongside these KPIs in the demo output.

## Recreated demo in this folder

| File | Purpose |
| --- | --- |
| [`generate_data.py`](generate_data.py) | Makes the fake appointment data. Same data every run (fixed seed), 12 months, 3 peak windows, about 23% capacity gap by design. |
| [`analysis.py`](analysis.py) | Calculates the 8 KPIs with pandas, runs the SQL in `queries.sql`, and saves CSV/JSON results and charts to `outputs/`. |
| [`queries.sql`](queries.sql) | SQL queries you can run: JOINs, CTEs and window functions (RANK, LAG). Each query starts with a comment saying what question it answers. |
| [`test_salon.py`](test_salon.py) | Simple checks: same data every run, KPI ranges, 3 peak windows, 5 top services, all SQL queries run. |
| [`requirements.txt`](requirements.txt) | pandas and matplotlib. |

### How to run (simple steps)

1. Open a terminal and go into this folder (`salon-booking-analytics`).
2. Install the two libraries the code needs:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the analysis. This makes the fake data, calculates the 8 KPIs, runs the SQL queries and draws the charts:

   ```bash
   python3 analysis.py
   ```

4. Run the simple checks to confirm everything works:

   ```bash
   python3 test_salon.py
   ```

5. Look in the new `outputs/` folder. You will find `summary.json` (all headline numbers), one CSV per SQL query, the synthetic appointments CSV and two chart images.

The code is written in a simple, step-by-step style with plain-English comments, so it is easy to read and explain. Start with `generate_data.py` (makes the fake data), then `analysis.py` (calculates the KPIs), then `queries.sql` (each query starts with the question it answers).

The `outputs/` folder is generated locally and is gitignored. Skills demonstrated: SQL (JOINs/CTEs/window functions), Python/pandas EDA, KPI design; the original dashboard work used Excel (PivotTables, Power Query) and Power BI, and Tableau is part of my current BI skill set.

## Limitations

- The original project used **synthetic appointment data**, so its findings demonstrate analytical method rather than describing a real salon's customers.
- The recreated demo generates its own synthetic data with assumed prices, capacity and cancellation behaviour. Its numbers are illustrative and should not be quoted as original project results.
- Revenue in the demo counts completed appointments only; it does not model refunds, discounts, product sales or staff costs.
- A real deployment would need to validate service durations, staff availability, walk-ins and no-shows before using these KPIs for pricing decisions.

## Next steps / files to add later

- Original project files, once reviewed for anything private
- Screenshots of the Excel and Power BI dashboards
- A short write-up of the dynamic pricing recommendation and how its impact could be tested
- Staff-level capacity analysis, if suitable data becomes available
