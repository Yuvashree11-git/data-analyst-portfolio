-- Salon Booking Analytics: example SQL queries
-- ------------------------------------------------
-- Portfolio recreation queries written to show the analysis approach.
-- They are NOT original production code from the academic project.
--
-- Assumed schema (one row per booked appointment):
--
--   bookings (
--       booking_id    INTEGER,
--       booking_date  DATE,
--       time_window   VARCHAR,   -- e.g. '17:00-19:00'
--       service       VARCHAR,   -- e.g. 'Facial'
--       price_inr     DECIMAL,   -- price charged for the service
--       status        VARCHAR,   -- 'completed' or 'cancelled'
--       customer_id   VARCHAR
--   )
--
--   daily_capacity (
--       booking_date    DATE,
--       time_window     VARCHAR,
--       available_slots INTEGER  -- slots that could have been booked
--   )
--
-- Syntax is standard SQL with minor dialect differences possible
-- (for example, date formatting functions vary by database).


-- 1. Busiest time windows: where does demand peak?
SELECT
    time_window,
    COUNT(*) AS total_bookings,
    SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS completed_bookings,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_of_all_bookings
FROM bookings
GROUP BY time_window
ORDER BY total_bookings DESC;


-- 2. Top services by completed bookings and revenue
SELECT
    service,
    COUNT(*) AS completed_bookings,
    SUM(price_inr) AS revenue_inr,
    ROUND(AVG(price_inr), 0) AS avg_price_inr
FROM bookings
WHERE status = 'completed'
GROUP BY service
ORDER BY completed_bookings DESC
LIMIT 5;


-- 3. Cancellation rate overall and by service
SELECT
    service,
    COUNT(*) AS total_bookings,
    SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled_bookings,
    ROUND(
        100.0 * SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) / COUNT(*),
        1
    ) AS cancellation_rate_pct
FROM bookings
GROUP BY service
ORDER BY cancellation_rate_pct DESC;


-- 4. Monthly revenue trend (completed appointments only)
SELECT
    DATE_TRUNC('month', booking_date) AS booking_month,
    COUNT(*) AS completed_bookings,
    SUM(price_inr) AS revenue_inr
FROM bookings
WHERE status = 'completed'
GROUP BY DATE_TRUNC('month', booking_date)
ORDER BY booking_month;


-- 5. Booking rate and capacity gap by time window
--    Compares actual bookings with the slots that were available,
--    which is the comparison behind the capacity-gap finding.
SELECT
    c.time_window,
    SUM(c.available_slots) AS available_slots,
    COUNT(b.booking_id) AS booked_slots,
    ROUND(100.0 * COUNT(b.booking_id) / SUM(c.available_slots), 1) AS booking_rate_pct,
    ROUND(100.0 - 100.0 * COUNT(b.booking_id) / SUM(c.available_slots), 1) AS capacity_gap_pct
FROM daily_capacity c
LEFT JOIN bookings b
    ON b.booking_date = c.booking_date
    AND b.time_window = c.time_window
GROUP BY c.time_window
ORDER BY booking_rate_pct DESC;


-- 6. Repeat customers: how much demand comes from returning clients?
SELECT
    customer_id,
    COUNT(*) AS completed_bookings,
    SUM(price_inr) AS total_spend_inr
FROM bookings
WHERE status = 'completed'
GROUP BY customer_id
HAVING COUNT(*) > 1
ORDER BY completed_bookings DESC, total_spend_inr DESC
LIMIT 20;
