-- Healthcare Claims Analytics: SQL queries (SQLite style)
-- Demo project with synthetic (made-up) data only.
-- There is no real patient, payer or company data here.
--
-- There are two tables:
--   claims = one row for every claim
--   payers = one row for every fictional payer
--
-- analysis.py runs these queries automatically and saves
-- each result as a CSV file in the outputs folder.


-- @query: denial_reasons
-- Question: What are the most common denial reasons?
-- We count denied and rejected claims for each reason.
-- RANK() is a window function: it numbers the reasons
-- from most common (rank 1) to least common.
SELECT denial_reason,
       COUNT(*) AS problem_claims,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_pct,
       RANK() OVER (ORDER BY COUNT(*) DESC) AS reason_rank
FROM claims
WHERE status IN ('denied', 'rejected')
GROUP BY denial_reason
ORDER BY problem_claims DESC;


-- @query: monthly_rejection_trend
-- Question: Is the rejection rate getting better each month?
-- The WITH part (called a CTE) first makes a small table
-- with one row per month. This keeps the main query simple.
-- LAG() is a window function: it looks at the previous
-- row, so we can compare this month with last month.
WITH monthly AS (
    SELECT claim_month,
           COUNT(*) AS total_claims,
           SUM(CASE WHEN status = 'rejected' THEN 1 ELSE 0 END) AS rejected_claims,
           SUM(CASE WHEN status = 'denied' THEN 1 ELSE 0 END) AS denied_claims,
           SUM(CASE WHEN status = 'paid' THEN 1 ELSE 0 END) AS paid_claims
    FROM claims
    GROUP BY claim_month
)
SELECT claim_month,
       total_claims,
       paid_claims,
       denied_claims,
       rejected_claims,
       ROUND(100.0 * rejected_claims / total_claims, 2) AS rejection_rate_pct,
       ROUND(100.0 * denied_claims / total_claims, 2) AS denial_rate_pct,
       ROUND(100.0 * rejected_claims / total_claims
             - LAG(100.0 * rejected_claims / total_claims)
               OVER (ORDER BY claim_month), 2) AS rejection_change_points
FROM monthly
ORDER BY claim_month;


-- @query: payer_performance
-- Question: Which payer pays the most, and which denies the most?
-- JOIN connects each claim to the payers table, so we can also
-- show the payer group. GROUP BY then makes one row per payer.
SELECT c.payer,
       p.payer_group,
       COUNT(*) AS total_claims,
       ROUND(100.0 * SUM(CASE WHEN c.status = 'paid' THEN 1 ELSE 0 END)
             / COUNT(*), 2) AS paid_rate_pct,
       ROUND(100.0 * SUM(CASE WHEN c.status IN ('denied', 'rejected')
                              THEN 1 ELSE 0 END)
             / COUNT(*), 2) AS problem_rate_pct,
       ROUND(SUM(c.claim_amount_usd), 2) AS billed_usd,
       ROUND(SUM(c.recovered_amount_usd), 2) AS recovered_usd,
       ROUND(AVG(c.turnaround_days), 1) AS avg_turnaround_days,
       RANK() OVER (
           ORDER BY 1.0 * SUM(CASE WHEN c.status IN ('denied', 'rejected')
                                   THEN 1 ELSE 0 END) / COUNT(*) DESC
       ) AS problem_rank
FROM claims c
JOIN payers p ON p.payer = c.payer
GROUP BY c.payer, p.payer_group
ORDER BY problem_rate_pct DESC;


-- @query: turnaround_by_status
-- Question: How long does each claim status take to close?
-- AVG gives the average days. We also count how many claims
-- closed within a simple 30-day target.
SELECT status,
       COUNT(*) AS claims,
       ROUND(AVG(turnaround_days), 1) AS avg_turnaround_days,
       MIN(turnaround_days) AS fastest_days,
       MAX(turnaround_days) AS slowest_days,
       ROUND(100.0 * SUM(CASE WHEN turnaround_days <= 30 THEN 1 ELSE 0 END)
             / COUNT(*), 2) AS closed_within_30_days_pct
FROM claims
GROUP BY status
ORDER BY avg_turnaround_days;


-- @query: analyst_productivity
-- Question: How many claims did each team member handle,
-- and how many of those claims were paid?
-- The WITH part (CTE) first counts claims per analyst.
-- RANK() then numbers analysts from most claims to fewest.
WITH per_analyst AS (
    SELECT analyst_id,
           COUNT(*) AS claims_handled,
           SUM(CASE WHEN status = 'paid' THEN 1 ELSE 0 END) AS paid_claims,
           ROUND(SUM(recovered_amount_usd), 2) AS recovered_usd,
           ROUND(AVG(turnaround_days), 1) AS avg_turnaround_days
    FROM claims
    GROUP BY analyst_id
)
SELECT analyst_id,
       claims_handled,
       paid_claims,
       ROUND(100.0 * paid_claims / claims_handled, 2) AS paid_rate_pct,
       recovered_usd,
       avg_turnaround_days,
       RANK() OVER (ORDER BY claims_handled DESC) AS volume_rank
FROM per_analyst
ORDER BY claims_handled DESC;
