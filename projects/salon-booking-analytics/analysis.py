"""Salon booking analytics - recreated, runnable portfolio demo.

Generates deterministic synthetic appointment data (see generate_data.py),
runs pandas EDA, loads data into SQLite and executes queries.sql (JOINs,
CTEs, window functions), computes 8 KPIs, writes CSV/JSON + charts.
Recreation of the original academic project approach (St. Vincent
Pallotti College, 2023-2024); demo numbers are synthetic.
"""
from __future__ import annotations
import json, sqlite3
from pathlib import Path
import pandas as pd
from generate_data import CAPACITY_PER_DAY, SERVICES, generate

HERE = Path(__file__).parent
OUT = HERE / "outputs"

def compute_kpis(df: pd.DataFrame) -> dict:
    days = df["booking_date"].nunique()
    capacity = days * CAPACITY_PER_DAY
    completed = df[df["status"] == "completed"]
    peak = df["time_window"].value_counts().head(3)
    return {
        "total_bookings": int(len(df)),
        "booking_rate": round(len(df) / capacity, 4),
        "cancellation_rate": round(float((df["status"] == "cancelled").mean()), 4),
        "completed_appointments": int(len(completed)),
        "total_revenue_inr": int(completed["price_inr"].sum()),
        "avg_revenue_per_completed_inr": round(float(completed["price_inr"].mean()), 2),
        "peak_window_share": round(float(peak.sum() / len(df)), 4),
        "capacity_gap": round(1 - len(df) / capacity, 4),
        "_peak_windows": peak.index.tolist(),
        "_top_services": df["service"].value_counts().head(5).index.tolist(),
    }

def run_sql(df: pd.DataFrame) -> dict:
    con = sqlite3.connect(":memory:")
    df.to_sql("bookings", con, index=False)
    pd.DataFrame([(s[0], s[1]) for s in SERVICES],
                 columns=["service", "list_price_inr"]).to_sql("services", con, index=False)
    queries, current, buffer = {}, None, []
    for line in (HERE / "queries.sql").read_text().splitlines():
        if line.startswith("-- @query:"):
            if current: queries[current] = "\n".join(buffer)
            current, buffer = line.split(":", 1)[1].strip(), []
        elif current:
            buffer.append(line)
    if current: queries[current] = "\n".join(buffer)
    results = {n: pd.read_sql(sql, con) for n, sql in queries.items()}
    con.close()
    return results

def make_charts(df: pd.DataFrame) -> list:
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 4))
    df["time_window"].value_counts().sort_index().plot(kind="bar", ax=ax, color="#2a7f9e")
    ax.set_title("Bookings by time window (synthetic demo data)"); ax.set_ylabel("Bookings")
    fig.tight_layout(); fig.savefig(OUT / "bookings_by_time_window.png", dpi=120); plt.close(fig)
    monthly = df[df["status"] == "completed"].groupby(df["booking_date"].str[:7])["price_inr"].sum()
    fig, ax = plt.subplots(figsize=(8, 4))
    monthly.plot(kind="line", marker="o", ax=ax, color="#2a7f9e")
    ax.set_title("Monthly completed revenue, INR (synthetic demo data)"); ax.set_ylabel("Revenue (INR)")
    fig.tight_layout(); fig.savefig(OUT / "monthly_revenue.png", dpi=120); plt.close(fig)
    return ["bookings_by_time_window.png", "monthly_revenue.png"]

def main() -> None:
    OUT.mkdir(exist_ok=True)
    df = pd.DataFrame(generate())
    df.to_csv(OUT / "appointments.csv", index=False)
    kpis = compute_kpis(df)
    peak_windows, top_services = kpis.pop("_peak_windows"), kpis.pop("_top_services")
    sql_results = run_sql(df)
    for name, frame in sql_results.items():
        frame.to_csv(OUT / f"sql_{name}.csv", index=False)
    summary = {
        "note": "Recreated demo on deterministic synthetic data; not original project data.",
        "kpis": kpis, "peak_windows": peak_windows, "top_5_services": top_services,
        "sql_queries_run": sorted(sql_results), "charts": make_charts(df),
        "recommendation": ("Capacity gap of about 23% sits outside the three peak windows; "
                           "dynamic pricing (off-peak offers, peak protection) can shift demand "
                           "into under-used slots. Validate with an A/B test before rollout."),
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
