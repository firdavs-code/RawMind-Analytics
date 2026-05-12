-- ============================================================
-- RawMind Analytics — Core SQL Queries
-- Database: PostgreSQL (most queries work in SQLite too)
-- ============================================================


-- ── 1. Basic data health check ─────────────────────────────

-- Row count and rough date range
SELECT
    COUNT(*)                        AS total_rows,
    MIN(created_at)                 AS earliest_record,
    MAX(created_at)                 AS latest_record,
    COUNT(DISTINCT customer_id)     AS unique_customers
FROM orders;


-- Null audit — how complete is each column?
SELECT
    COUNT(*)                                                    AS total_rows,
    SUM(CASE WHEN customer_id IS NULL THEN 1 ELSE 0 END)       AS null_customer,
    SUM(CASE WHEN order_date IS NULL THEN 1 ELSE 0 END)        AS null_date,
    SUM(CASE WHEN amount IS NULL THEN 1 ELSE 0 END)            AS null_amount,
    SUM(CASE WHEN status IS NULL THEN 1 ELSE 0 END)            AS null_status
FROM orders;


-- ── 2. Sales analysis ──────────────────────────────────────

-- Monthly revenue trend
SELECT
    DATE_TRUNC('month', order_date)     AS month,
    COUNT(*)                            AS order_count,
    ROUND(SUM(amount), 2)               AS total_revenue,
    ROUND(AVG(amount), 2)               AS avg_order_value
FROM orders
WHERE status = 'completed'
GROUP BY 1
ORDER BY 1;


-- Top 10 customers by lifetime value
SELECT
    c.customer_id,
    c.name,
    c.email,
    COUNT(o.order_id)               AS total_orders,
    ROUND(SUM(o.amount), 2)         AS lifetime_value,
    MIN(o.order_date)               AS first_order,
    MAX(o.order_date)               AS last_order,
    MAX(o.order_date) - MIN(o.order_date) AS customer_lifespan_days
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
WHERE o.status = 'completed'
GROUP BY c.customer_id, c.name, c.email
ORDER BY lifetime_value DESC
LIMIT 10;


-- Revenue by product category with % share
SELECT
    p.category,
    ROUND(SUM(oi.quantity * oi.unit_price), 2)          AS revenue,
    ROUND(
        100.0 * SUM(oi.quantity * oi.unit_price)
        / SUM(SUM(oi.quantity * oi.unit_price)) OVER (), 2
    )                                                   AS pct_of_total
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN orders o ON oi.order_id = o.order_id
WHERE o.status = 'completed'
GROUP BY p.category
ORDER BY revenue DESC;


-- ── 3. Cohort retention (monthly) ──────────────────────────

WITH first_orders AS (
    SELECT
        customer_id,
        DATE_TRUNC('month', MIN(order_date)) AS cohort_month
    FROM orders
    GROUP BY customer_id
),
monthly_activity AS (
    SELECT
        o.customer_id,
        DATE_TRUNC('month', o.order_date) AS activity_month,
        fo.cohort_month
    FROM orders o
    JOIN first_orders fo ON o.customer_id = fo.customer_id
)
SELECT
    cohort_month,
    EXTRACT(EPOCH FROM (activity_month - cohort_month)) / 2592000 AS months_since_first,
    COUNT(DISTINCT customer_id) AS active_customers
FROM monthly_activity
GROUP BY 1, 2
ORDER BY 1, 2;


-- ── 4. Running totals and window functions ─────────────────

SELECT
    order_date,
    amount,
    SUM(amount)     OVER (ORDER BY order_date)                          AS running_total,
    AVG(amount)     OVER (ORDER BY order_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)
                                                                        AS rolling_7day_avg,
    LAG(amount, 1)  OVER (ORDER BY order_date)                          AS prev_day_amount,
    ROUND(
        100.0 * (amount - LAG(amount, 1) OVER (ORDER BY order_date))
        / NULLIF(LAG(amount, 1) OVER (ORDER BY order_date), 0), 2
    )                                                                   AS day_over_day_pct
FROM daily_sales
ORDER BY order_date;


-- ── 5. Duplicate detection ─────────────────────────────────

SELECT
    email,
    COUNT(*) AS occurrences
FROM customers
GROUP BY email
HAVING COUNT(*) > 1
ORDER BY occurrences DESC;


-- ── 6. Segmentation by spend bucket ───────────────────────

SELECT
    CASE
        WHEN total_spent < 100   THEN '0–100'
        WHEN total_spent < 500   THEN '100–500'
        WHEN total_spent < 1000  THEN '500–1K'
        WHEN total_spent < 5000  THEN '1K–5K'
        ELSE '5K+'
    END AS spend_bucket,
    COUNT(*) AS customer_count
FROM (
    SELECT customer_id, SUM(amount) AS total_spent
    FROM orders
    WHERE status = 'completed'
    GROUP BY customer_id
) t
GROUP BY 1
ORDER BY MIN(total_spent);
