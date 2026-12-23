-- Salon Booking Analytics: runnable SQL (SQLite dialect)
-- Recreated portfolio demo queries. Tables: bookings, services.
-- Executed automatically by analysis.py; results written to outputs/.

-- @query: peak_windows
SELECT time_window,
       COUNT(*) AS bookings,
       RANK() OVER (ORDER BY COUNT(*) DESC) AS demand_rank
FROM bookings
GROUP BY time_window
ORDER BY bookings DESC;

-- @query: top_services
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
WITH monthly AS (
    SELECT substr(booking_date, 1, 7) AS month,
           SUM(price_inr) AS revenue_inr,
           COUNT(*) AS completed_bookings
    FROM bookings
    WHERE status = 'completed'
    GROUP BY month
)
SELECT month, revenue_inr, completed_bookings,
       LAG(revenue_inr) OVER (ORDER BY month) AS prev_month_revenue_inr,
       ROUND(100.0 * (revenue_inr - LAG(revenue_inr) OVER (ORDER BY month))
             / LAG(revenue_inr) OVER (ORDER BY month), 2) AS mom_change_pct
FROM monthly
ORDER BY month;

-- @query: cancellation_by_service
SELECT service,
       COUNT(*) AS bookings,
       SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancellations,
       ROUND(100.0 * SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END)
             / COUNT(*), 2) AS cancellation_rate_pct
FROM bookings
GROUP BY service
ORDER BY cancellation_rate_pct DESC;

-- @query: repeat_customers
WITH per_customer AS (
    SELECT customer_id, COUNT(*) AS visits
    FROM bookings
    GROUP BY customer_id
)
SELECT COUNT(*) AS customers,
       SUM(CASE WHEN visits > 1 THEN 1 ELSE 0 END) AS repeat_customers,
       ROUND(AVG(visits), 2) AS avg_visits_per_customer
FROM per_customer;
