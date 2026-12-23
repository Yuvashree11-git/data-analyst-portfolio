-- Salon Booking Analytics: SQL queries (SQLite style)
-- Recreated portfolio demo. The data is synthetic (made up).
--
-- There are two tables:
--   bookings  = one row for every booking
--   services  = the price list, one row for every service
--
-- analysis.py runs these queries automatically and saves
-- each result as a CSV file in the outputs folder.


-- @query: peak_windows
-- Question: Which time windows are the busiest?
-- GROUP BY puts bookings into one group per time window.
-- RANK() is a window function: it numbers the windows
-- from busiest (rank 1) to quietest.
SELECT time_window,
       COUNT(*) AS bookings,
       RANK() OVER (ORDER BY COUNT(*) DESC) AS demand_rank
FROM bookings
GROUP BY time_window
ORDER BY bookings DESC;


-- @query: top_services
-- Question: Which 5 services are booked the most, and how
-- much revenue did each one make?
-- JOIN connects each booking to the price list, so we can
-- also show the list price of the service.
-- SUM with CASE adds the price only for completed bookings.
SELECT b.service,
       COUNT(*) AS bookings,
       SUM(CASE WHEN b.status = 'completed' THEN b.price_inr ELSE 0 END) AS revenue_inr,
       s.list_price_inr
FROM bookings b
JOIN services s ON s.service = b.service
GROUP BY b.service, s.list_price_inr
ORDER BY bookings DESC
LIMIT 5;


-- @query: monthly_revenue_trend
-- Question: How does revenue change from month to month?
-- The WITH part (called a CTE) first makes a small table
-- with one row per month. This keeps the main query simple.
-- LAG() is a window function: it looks at the previous
-- row, so we can compare this month with last month.
WITH monthly AS (
    SELECT substr(booking_date, 1, 7) AS month,
           SUM(price_inr) AS revenue_inr,
           COUNT(*) AS completed_bookings
    FROM bookings
    WHERE status = 'completed'
    GROUP BY month
)
SELECT month,
       revenue_inr,
       completed_bookings,
       LAG(revenue_inr) OVER (ORDER BY month) AS prev_month_revenue_inr,
       ROUND(100.0 * (revenue_inr - LAG(revenue_inr) OVER (ORDER BY month))
             / LAG(revenue_inr) OVER (ORDER BY month), 2) AS mom_change_pct
FROM monthly
ORDER BY month;


-- @query: cancellation_by_service
-- Question: Which services get cancelled the most?
-- For each service we count all bookings, count only the
-- cancelled ones, then divide to get a percentage.
SELECT service,
       COUNT(*) AS bookings,
       SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancellations,
       ROUND(100.0 * SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END)
             / COUNT(*), 2) AS cancellation_rate_pct
FROM bookings
GROUP BY service
ORDER BY cancellation_rate_pct DESC;


-- @query: repeat_customers
-- Question: How many customers come back more than once?
-- The WITH part (CTE) first counts visits per customer.
-- Then the main query counts how many customers visited
-- more than once, and the average visits per customer.
WITH per_customer AS (
    SELECT customer_id, COUNT(*) AS visits
    FROM bookings
    GROUP BY customer_id
)
SELECT COUNT(*) AS customers,
       SUM(CASE WHEN visits > 1 THEN 1 ELSE 0 END) AS repeat_customers,
       ROUND(AVG(visits), 2) AS avg_visits_per_customer
FROM per_customer;
