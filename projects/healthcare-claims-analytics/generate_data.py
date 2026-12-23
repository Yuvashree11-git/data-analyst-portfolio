"""Make fake (synthetic) healthcare claims data for this demo.

This project is inspired by my Accounts Receivable Analyst work,
where I analysed medical insurance claims and built KPI dashboards.
But please note: every claim in this demo is made up by this script.
There is no real patient data, no real payer data and no company
data here. A fixed seed is used, so everyone who runs the script
gets exactly the same data.
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

# We make 12 months of claims.
# About 10,500 claims a month is a similar scale to the monthly
# claim volume I worked with as an AR Analyst.
CLAIMS_PER_MONTH = 10500
MONTHS = 12

# The payers are fictional. Each payer has a name, a popularity
# weight (bigger = more claims) and a denial risk.
# A denial risk above 1.0 means that payer denies more often.
PAYERS = [
    ("Payer A", 30, 0.90),
    ("Payer B", 25, 1.05),
    ("Payer C", 20, 1.20),
    ("Payer D", 15, 0.95),
    ("Payer E", 10, 1.35),
]

# Each provider type has a name, a popularity weight and a
# typical claim amount in US dollars.
PROVIDER_TYPES = [
    ("Inpatient", 18, 4200),
    ("Outpatient", 34, 650),
    ("Emergency", 12, 1800),
    ("Laboratory", 20, 220),
    ("Radiology", 16, 540),
]

# The common reasons a claim is denied or rejected.
# A bigger weight means the reason happens more often.
DENIAL_REASONS = [
    ("Missing documentation", 28),
    ("Coding error", 22),
    ("Eligibility issue", 16),
    ("Authorization missing", 14),
    ("Duplicate claim", 11),
    ("Timely filing limit", 9),
]

# Twelve fictional team members worked on these claims.
ANALYSTS = ["Analyst 01", "Analyst 02", "Analyst 03", "Analyst 04",
            "Analyst 05", "Analyst 06", "Analyst 07", "Analyst 08",
            "Analyst 09", "Analyst 10", "Analyst 11", "Analyst 12"]


def pick_one(random_tool, choices, weights):
    """Pick one item. Items with a bigger weight are picked more often."""
    picked_list = random_tool.choices(choices, weights=weights)
    return picked_list[0]


def make_claim_amount(random_tool, typical_amount):
    """Make a claim amount near the typical amount for that provider."""
    # Most claims are near the typical amount. A few are much bigger.
    amount = random_tool.gauss(typical_amount, typical_amount * 0.45)
    if amount < 40:
        amount = 40
    return round(amount, 2)


def decide_status(random_tool, month_number, payer_risk):
    """Decide if a claim is paid, denied or rejected.

    In this demo the team slowly gets better over the year:
    rejection and denial chances fall a little every month.
    That lets us show a trend chart in the analysis.
    """
    # Month 0 is January. Month 11 is December.
    improvement = month_number * 0.004

    rejected_chance = (0.135 - improvement) * payer_risk
    denied_chance = (0.125 - improvement) * payer_risk

    random_number = random_tool.random()
    if random_number < rejected_chance:
        return "rejected"
    if random_number < rejected_chance + denied_chance:
        return "denied"
    return "paid"


def decide_turnaround_days(random_tool, status):
    """How many days did the claim take to close?

    Paid claims usually close faster. Denied and rejected claims
    need follow-up work, so they take longer.
    """
    if status == "paid":
        days = random_tool.gauss(18, 6)
    elif status == "denied":
        days = random_tool.gauss(34, 10)
    else:
        days = random_tool.gauss(27, 9)

    if days < 2:
        days = 2
    return round(days)


def generate(seed=42):
    """Create 12 months of fake claims and return them as a list."""
    # A fixed seed means the "random" data is the same every run.
    random_tool = random.Random(seed)

    # Make simple lists that are easy to pick from.
    payer_names = []
    payer_weights = []
    risk_by_payer = {}
    for payer in PAYERS:
        payer_names.append(payer[0])
        payer_weights.append(payer[1])
        risk_by_payer[payer[0]] = payer[2]

    provider_names = []
    provider_weights = []
    amount_by_provider = {}
    for provider in PROVIDER_TYPES:
        provider_names.append(provider[0])
        provider_weights.append(provider[1])
        amount_by_provider[provider[0]] = provider[2]

    reason_names = []
    reason_weights = []
    for reason in DENIAL_REASONS:
        reason_names.append(reason[0])
        reason_weights.append(reason[1])

    claims = []
    claim_id = 1

    # Step 1: go through the year, one month at a time.
    for month_number in range(MONTHS):
        # January is month 1, February is month 2, and so on.
        month_start = date(2025, month_number + 1, 1)
        month_label = month_start.strftime("%Y-%m")

        # A small random change, so months are not all the same size.
        claims_this_month = CLAIMS_PER_MONTH + random_tool.randint(-250, 250)

        # Step 2: create each claim for this month.
        for _ in range(claims_this_month):
            payer = pick_one(random_tool, payer_names, payer_weights)
            provider_type = pick_one(
                random_tool, provider_names, provider_weights
            )
            claim_amount = make_claim_amount(
                random_tool, amount_by_provider[provider_type]
            )

            status = decide_status(
                random_tool, month_number, risk_by_payer[payer]
            )

            # Only denied and rejected claims have a denial reason.
            if status == "paid":
                denial_reason = "None"
                # Payers sometimes pay a little less than billed.
                paid_share = random_tool.uniform(0.82, 1.0)
                recovered_amount = round(claim_amount * paid_share, 2)
            else:
                denial_reason = pick_one(
                    random_tool, reason_names, reason_weights
                )
                recovered_amount = 0.0

            turnaround_days = decide_turnaround_days(random_tool, status)
            analyst = random_tool.choice(ANALYSTS)
            submitted_date = month_start + timedelta(
                days=random_tool.randint(0, 29)
            )

            claim = {
                "claim_id": claim_id,
                "claim_month": month_label,
                "submitted_date": submitted_date.isoformat(),
                "payer": payer,
                "provider_type": provider_type,
                "claim_amount_usd": claim_amount,
                "status": status,
                "denial_reason": denial_reason,
                "turnaround_days": turnaround_days,
                "analyst_id": analyst,
                "recovered_amount_usd": recovered_amount,
            }
            claims.append(claim)
            claim_id = claim_id + 1

    return claims


def main():
    """Save the fake claims to a CSV file."""
    claims = generate()

    output_file = Path(__file__).parent / "data" / "claims.csv"
    output_file.parent.mkdir(exist_ok=True)

    column_names = list(claims[0].keys())
    with output_file.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=column_names)
        writer.writeheader()
        writer.writerows(claims)

    print(f"Wrote {len(claims)} synthetic claims to {output_file}")


if __name__ == "__main__":
    main()
