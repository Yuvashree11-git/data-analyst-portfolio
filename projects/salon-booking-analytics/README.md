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
| [`analysis.py`](analysis.py) | Deterministic Python demo. Generates clearly labelled synthetic appointment data, computes the KPIs above, prints a summary and writes `outputs/summary.md`. |
| [`queries.sql`](queries.sql) | Documented example SQL queries against an assumed bookings schema: peak windows, top services, cancellation rate and monthly revenue trend. These are portfolio recreation queries, not original production code. |

The demo uses only the Python standard library, so it runs without installing packages. The synthetic data is generated with a fixed random seed, so results are reproducible.

### How to run

From this folder:

```bash
python3 analysis.py
```

This prints the KPI summary to the terminal and writes a Markdown summary to `outputs/summary.md`. The `outputs/` folder is generated locally and is gitignored.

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
