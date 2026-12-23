"""Salon booking analysis - recreated, runnable portfolio demo.

What this script does, step by step:
1. Makes fake booking data (see generate_data.py).
2. Calculates 8 KPIs (key numbers) with pandas.
3. Runs the SQL queries in queries.sql.
4. Saves results as CSV and JSON files, and makes 2 charts.

This recreates the approach of the original academic project
(St. Vincent Pallotti College, 2023-2024). The demo numbers are
synthetic (made up), not original project results.
"""

import json
import sqlite3
from pathlib import Path

import pandas as pd

from generate_data import CAPACITY_PER_DAY, SERVICES, generate

THIS_FOLDER = Path(__file__).parent
OUTPUT_FOLDER = THIS_FOLDER / "outputs"


def compute_kpis(bookings):
    """Calculate the 8 KPIs from the bookings table."""
    # How many days of data do we have?
    number_of_days = bookings["booking_date"].nunique()

    # Total slots the salon could have sold in that time.
    total_capacity = number_of_days * CAPACITY_PER_DAY

    # Keep only the bookings that were completed.
    completed = bookings[bookings["status"] == "completed"]

    # Count bookings in each time window, busiest first.
    bookings_by_window = bookings["time_window"].value_counts()
    top_3_windows = bookings_by_window.head(3)

    # Count bookings for each service, most popular first.
    bookings_by_service = bookings["service"].value_counts()
    top_5_services = bookings_by_service.head(5)

    total_bookings = len(bookings)
    booking_rate = total_bookings / total_capacity
    cancelled_bookings = bookings[bookings["status"] == "cancelled"]
    cancellation_rate = len(cancelled_bookings) / total_bookings
    total_revenue = completed["price_inr"].sum()
    average_revenue = completed["price_inr"].mean()
    peak_window_share = top_3_windows.sum() / total_bookings
    capacity_gap = 1 - booking_rate

    kpis = {
        "total_bookings": int(total_bookings),
        "booking_rate": round(booking_rate, 4),
        "cancellation_rate": round(float(cancellation_rate), 4),
        "completed_appointments": int(len(completed)),
        "total_revenue_inr": int(total_revenue),
        "avg_revenue_per_completed_inr": round(float(average_revenue), 2),
        "peak_window_share": round(float(peak_window_share), 4),
        "capacity_gap": round(capacity_gap, 4),
        # These two are used in the summary, then removed from KPIs.
        "_peak_windows": top_3_windows.index.tolist(),
        "_top_services": top_5_services.index.tolist(),
    }
    return kpis


def read_sql_queries():
    """Read queries.sql and split it into separate named queries.

    In queries.sql, each query starts with a line like:
        -- @query: peak_windows
    """
    queries = {}
    current_name = None
    current_lines = []

    sql_text = (THIS_FOLDER / "queries.sql").read_text()
    for line in sql_text.splitlines():
        if line.startswith("-- @query:"):
            # Save the query we just finished reading.
            if current_name is not None:
                queries[current_name] = "\n".join(current_lines)
            # Start reading the next query.
            current_name = line.split(":", 1)[1].strip()
            current_lines = []
        elif current_name is not None:
            current_lines.append(line)

    # Save the last query in the file.
    if current_name is not None:
        queries[current_name] = "\n".join(current_lines)

    return queries


def run_sql(bookings):
    """Put the bookings into a small SQLite database and run the SQL."""
    # Create a temporary database in memory (no file needed).
    connection = sqlite3.connect(":memory:")

    # Save the bookings as a table called "bookings".
    bookings.to_sql("bookings", connection, index=False)

    # Save the service price list as a table called "services".
    service_rows = []
    for service in SERVICES:
        service_rows.append((service[0], service[1]))
    services_table = pd.DataFrame(
        service_rows, columns=["service", "list_price_inr"]
    )
    services_table.to_sql("services", connection, index=False)

    # Run each query and keep its result table.
    queries = read_sql_queries()
    results = {}
    for query_name in queries:
        sql = queries[query_name]
        results[query_name] = pd.read_sql(sql, connection)

    connection.close()
    return results


def make_charts(bookings):
    """Make 2 simple charts and save them as PNG images."""
    import matplotlib

    matplotlib.use("Agg")  # save charts to files, do not open a window
    import matplotlib.pyplot as plt

    # Chart 1: how many bookings in each time window?
    bookings_by_window = bookings["time_window"].value_counts().sort_index()

    plt.figure(figsize=(8, 4))
    bookings_by_window.plot(kind="bar", color="#2a7f9e")
    plt.title("Bookings by time window (synthetic demo data)")
    plt.ylabel("Bookings")
    plt.tight_layout()
    plt.savefig(OUTPUT_FOLDER / "bookings_by_time_window.png", dpi=120)
    plt.close()

    # Chart 2: revenue in each month (completed bookings only).
    completed = bookings[bookings["status"] == "completed"].copy()
    # The first 7 characters of the date are the month, like "2025-01".
    completed["month"] = completed["booking_date"].str[:7]
    revenue_by_month = completed.groupby("month")["price_inr"].sum()

    plt.figure(figsize=(8, 4))
    revenue_by_month.plot(kind="line", marker="o", color="#2a7f9e")
    plt.title("Monthly completed revenue, INR (synthetic demo data)")
    plt.ylabel("Revenue (INR)")
    plt.tight_layout()
    plt.savefig(OUTPUT_FOLDER / "monthly_revenue.png", dpi=120)
    plt.close()

    return ["bookings_by_time_window.png", "monthly_revenue.png"]


def main():
    """Run the full analysis and save all outputs."""
    OUTPUT_FOLDER.mkdir(exist_ok=True)

    # Step 1: make the fake data and save a copy.
    bookings = pd.DataFrame(generate())
    bookings.to_csv(OUTPUT_FOLDER / "appointments.csv", index=False)

    # Step 2: calculate the KPIs.
    kpis = compute_kpis(bookings)
    peak_windows = kpis.pop("_peak_windows")
    top_services = kpis.pop("_top_services")

    # Step 3: run the SQL queries and save each result.
    sql_results = run_sql(bookings)
    for query_name in sql_results:
        result_table = sql_results[query_name]
        result_table.to_csv(
            OUTPUT_FOLDER / f"sql_{query_name}.csv", index=False
        )

    # Step 4: make the charts.
    chart_names = make_charts(bookings)

    # Step 5: save one summary file with everything together.
    summary = {
        "note": "Recreated demo on deterministic synthetic data; not original project data.",
        "kpis": kpis,
        "peak_windows": peak_windows,
        "top_5_services": top_services,
        "sql_queries_run": sorted(sql_results),
        "charts": chart_names,
        "recommendation": (
            "Capacity gap of about 23% sits outside the three peak windows; "
            "dynamic pricing (off-peak offers, peak protection) can shift demand "
            "into under-used slots. Validate with an A/B test before rollout."
        ),
    }
    summary_text = json.dumps(summary, indent=2)
    (OUTPUT_FOLDER / "summary.json").write_text(summary_text)
    print(summary_text)


if __name__ == "__main__":
    main()
