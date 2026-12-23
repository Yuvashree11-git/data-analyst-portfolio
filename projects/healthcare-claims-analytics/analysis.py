"""Healthcare claims analysis - runnable portfolio demo.

What this script does, step by step:
1. Makes fake claims data (see generate_data.py).
2. Calculates the headline KPIs (key numbers) with pandas.
3. Runs the SQL queries in queries.sql.
4. Saves results as CSV and JSON files, and makes 3 charts.
5. Saves one dashboard-ready CSV, ready to open in Excel,
   Power BI or Tableau.

This project is inspired by my Accounts Receivable Analyst work
analysing medical insurance claims. The demo data is synthetic
(made up). It is not real patient, payer or company data, and
the demo numbers are not results from any real workplace.
"""

import json
import sqlite3
from pathlib import Path

import pandas as pd

from generate_data import PAYERS, generate

THIS_FOLDER = Path(__file__).parent
OUTPUT_FOLDER = THIS_FOLDER / "outputs"


def compute_kpis(claims):
    """Calculate the headline KPIs from the claims table."""
    total_claims = len(claims)

    # Split the claims into the three status groups.
    paid = claims[claims["status"] == "paid"]
    denied = claims[claims["status"] == "denied"]
    rejected = claims[claims["status"] == "rejected"]

    # Rates: what share of all claims ended in each status?
    paid_rate = len(paid) / total_claims
    denial_rate = len(denied) / total_claims
    rejection_rate = len(rejected) / total_claims

    # Money: how much was billed, and how much came back?
    total_billed = claims["claim_amount_usd"].sum()
    total_recovered = claims["recovered_amount_usd"].sum()
    recovery_rate = total_recovered / total_billed

    # Speed: average days to close a claim.
    avg_turnaround = claims["turnaround_days"].mean()
    closed_within_30 = claims[claims["turnaround_days"] <= 30]
    within_30_rate = len(closed_within_30) / total_claims

    # The most common denial reason, and its share of all
    # denied and rejected claims together.
    problem_claims = claims[claims["status"] != "paid"]
    reasons = problem_claims["denial_reason"].value_counts()
    top_reason = reasons.index[0]
    top_reason_share = reasons.iloc[0] / len(problem_claims)

    # Rejection trend: compare the first month with the last month.
    months = sorted(claims["claim_month"].unique())
    first_month = claims[claims["claim_month"] == months[0]]
    last_month = claims[claims["claim_month"] == months[-1]]
    first_rejection_rate = (
        len(first_month[first_month["status"] == "rejected"])
        / len(first_month)
    )
    last_rejection_rate = (
        len(last_month[last_month["status"] == "rejected"])
        / len(last_month)
    )

    kpis = {
        "total_claims": int(total_claims),
        "claims_per_month_avg": round(total_claims / len(months), 1),
        "paid_rate": round(float(paid_rate), 4),
        "denial_rate": round(float(denial_rate), 4),
        "rejection_rate": round(float(rejection_rate), 4),
        "total_billed_usd": round(float(total_billed), 2),
        "total_recovered_usd": round(float(total_recovered), 2),
        "recovery_rate": round(float(recovery_rate), 4),
        "avg_turnaround_days": round(float(avg_turnaround), 1),
        "closed_within_30_days_rate": round(float(within_30_rate), 4),
        "top_denial_reason": top_reason,
        "top_denial_reason_share": round(float(top_reason_share), 4),
        "first_month_rejection_rate": round(float(first_rejection_rate), 4),
        "last_month_rejection_rate": round(float(last_rejection_rate), 4),
    }
    return kpis


def read_sql_queries():
    """Read queries.sql and split it into separate named queries.

    In queries.sql, each query starts with a line like:
        -- @query: denial_reasons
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


def run_sql(claims):
    """Put the claims into a small SQLite database and run the SQL."""
    # Create a temporary database in memory (no file needed).
    connection = sqlite3.connect(":memory:")

    # Save the claims as a table called "claims".
    claims.to_sql("claims", connection, index=False)

    # Save the payer list as a table called "payers".
    # The first two payers are "large", the rest are "regional".
    payer_rows = []
    for payer in PAYERS:
        if payer[0] in ("Payer A", "Payer B"):
            payer_group = "Large payer"
        else:
            payer_group = "Regional payer"
        payer_rows.append((payer[0], payer_group))
    payers_table = pd.DataFrame(payer_rows, columns=["payer", "payer_group"])
    payers_table.to_sql("payers", connection, index=False)

    # Run each query and keep its result table.
    queries = read_sql_queries()
    results = {}
    for query_name in queries:
        sql = queries[query_name]
        results[query_name] = pd.read_sql(sql, connection)

    connection.close()
    return results


def make_dashboard_table(claims):
    """Make one clean monthly table for Excel, Power BI or Tableau.

    One row per month and payer, with the main KPI columns.
    A dashboard tool can read this CSV directly.
    """
    rows = []
    months = sorted(claims["claim_month"].unique())
    payers = sorted(claims["payer"].unique())

    for month in months:
        for payer in payers:
            small_table = claims[
                (claims["claim_month"] == month)
                & (claims["payer"] == payer)
            ]
            total = len(small_table)
            paid = len(small_table[small_table["status"] == "paid"])
            denied = len(small_table[small_table["status"] == "denied"])
            rejected = len(small_table[small_table["status"] == "rejected"])

            row = {
                "claim_month": month,
                "payer": payer,
                "total_claims": total,
                "paid_claims": paid,
                "denied_claims": denied,
                "rejected_claims": rejected,
                "paid_rate_pct": round(100.0 * paid / total, 2),
                "denial_rate_pct": round(100.0 * denied / total, 2),
                "rejection_rate_pct": round(100.0 * rejected / total, 2),
                "billed_usd": round(small_table["claim_amount_usd"].sum(), 2),
                "recovered_usd": round(
                    small_table["recovered_amount_usd"].sum(), 2
                ),
                "avg_turnaround_days": round(
                    small_table["turnaround_days"].mean(), 1
                ),
            }
            rows.append(row)

    return pd.DataFrame(rows)


def make_charts(claims, sql_results):
    """Make 3 simple charts and save them as PNG images."""
    import matplotlib

    matplotlib.use("Agg")  # save charts to files, do not open a window
    import matplotlib.pyplot as plt

    # Chart 1: rejection and denial rates, month by month.
    trend = sql_results["monthly_rejection_trend"]
    plt.figure(figsize=(9, 4))
    plt.plot(trend["claim_month"], trend["rejection_rate_pct"],
             marker="o", color="#b03a3a", label="Rejection rate %")
    plt.plot(trend["claim_month"], trend["denial_rate_pct"],
             marker="o", color="#e08a2e", label="Denial rate %")
    plt.title("Rejection and denial rates by month (synthetic demo data)")
    plt.ylabel("Rate (%)")
    plt.xticks(rotation=45)
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUTPUT_FOLDER / "monthly_rates.png", dpi=120)
    plt.close()

    # Chart 2: the most common denial reasons (Pareto style).
    reasons = sql_results["denial_reasons"]
    plt.figure(figsize=(9, 4))
    plt.bar(reasons["denial_reason"], reasons["problem_claims"],
            color="#2a7f9e")
    plt.title("Denied and rejected claims by reason (synthetic demo data)")
    plt.ylabel("Claims")
    plt.xticks(rotation=25, ha="right")
    plt.tight_layout()
    plt.savefig(OUTPUT_FOLDER / "denial_reasons.png", dpi=120)
    plt.close()

    # Chart 3: problem rate for each payer.
    payers = sql_results["payer_performance"]
    plt.figure(figsize=(8, 4))
    plt.bar(payers["payer"], payers["problem_rate_pct"], color="#5a6e8c")
    plt.title("Denied + rejected rate by payer (synthetic demo data)")
    plt.ylabel("Problem rate (%)")
    plt.tight_layout()
    plt.savefig(OUTPUT_FOLDER / "payer_problem_rate.png", dpi=120)
    plt.close()

    return ["monthly_rates.png", "denial_reasons.png",
            "payer_problem_rate.png"]


def main():
    """Run the full analysis and save all outputs."""
    OUTPUT_FOLDER.mkdir(exist_ok=True)

    # Step 1: make the fake data and save a copy.
    claims = pd.DataFrame(generate())
    claims.to_csv(OUTPUT_FOLDER / "claims.csv", index=False)

    # Step 2: calculate the headline KPIs.
    kpis = compute_kpis(claims)

    # Step 3: run the SQL queries and save each result.
    sql_results = run_sql(claims)
    for query_name in sql_results:
        result_table = sql_results[query_name]
        result_table.to_csv(
            OUTPUT_FOLDER / f"sql_{query_name}.csv", index=False
        )

    # Step 4: save the dashboard-ready monthly table.
    dashboard_table = make_dashboard_table(claims)
    dashboard_table.to_csv(
        OUTPUT_FOLDER / "dashboard_monthly_by_payer.csv", index=False
    )

    # Step 5: make the charts.
    chart_names = make_charts(claims, sql_results)

    # Step 6: save one summary file with everything together.
    summary = {
        "note": (
            "Synthetic demo data only, inspired by AR analyst work. "
            "Not real patient, payer or company data."
        ),
        "kpis": kpis,
        "sql_queries_run": sorted(sql_results),
        "charts": chart_names,
        "dashboard_file": "dashboard_monthly_by_payer.csv",
        "recommendations": [
            "Fix the top denial reason first with a pre-submission "
            "documentation checklist, then measure the change.",
            "Review the payer with the highest problem rate and agree "
            "clearer submission rules with that payer team.",
            "Track rejection rate weekly, not only monthly, so new "
            "problems are spotted early.",
            "Test any process change on one team first (a simple "
            "A/B test) before rolling it out to everyone.",
        ],
    }
    summary_text = json.dumps(summary, indent=2)
    (OUTPUT_FOLDER / "summary.json").write_text(summary_text)
    print(summary_text)


if __name__ == "__main__":
    main()
