-- KPI queries that mirror the DAX measures (use them to validate the Power BI numbers)
USE sales_db;

-- K1. Headline KPIs (delivered orders)
SELECT ROUND(SUM(revenue), 2)                                   AS total_revenue,
       COUNT(DISTINCT order_id)                                 AS orders,
       COUNT(*)                                                 AS items_sold,
       COUNT(DISTINCT customer_unique_id)                       AS customers,
       ROUND(SUM(revenue) / COUNT(DISTINCT order_id), 2)        AS avg_order_value,
       ROUND(SUM(freight), 2)                                   AS freight_cost,
       ROUND(100 * (1 - SUM(freight) / SUM(revenue)), 2)        AS margin_after_freight_pct
FROM fact_sales WHERE order_status = 'delivered';

-- K2. Delivery KPIs
SELECT ROUND(AVG(delivery_days), 1) AS avg_delivery_days,
       ROUND(100 * AVG(is_late), 2) AS late_delivery_pct
FROM (SELECT order_id, MAX(delivery_days) delivery_days, MAX(is_late) is_late
      FROM fact_sales WHERE order_status = 'delivered' AND delivery_days IS NOT NULL GROUP BY order_id) o;

-- K3. Cancellation rate
SELECT ROUND(100 * COUNT(DISTINCT CASE WHEN order_status = 'canceled' THEN order_id END) / COUNT(DISTINCT order_id), 2) AS cancel_rate_pct
FROM fact_sales;

-- K4. Revenue by region with share of total
SELECT g.region, ROUND(SUM(f.revenue)) AS revenue,
       ROUND(100 * SUM(f.revenue) / SUM(SUM(f.revenue)) OVER (), 1) AS pct_of_total,
       ROUND(100 * (1 - SUM(f.freight) / SUM(f.revenue)), 1) AS margin_after_freight_pct
FROM fact_sales f JOIN dim_geography g ON g.state_code = f.state_code
WHERE f.order_status = 'delivered'
GROUP BY g.region ORDER BY revenue DESC;

-- K5. Quarter-over-quarter revenue change by region: finds the regional drop
WITH q AS (
    SELECT g.region, YEAR(f.order_date) AS yr, QUARTER(f.order_date) AS qtr, SUM(f.revenue) AS revenue
    FROM fact_sales f JOIN dim_geography g ON g.state_code = f.state_code
    WHERE f.order_status = 'delivered' AND f.order_date >= '2017-01-01' AND f.order_date < '2018-07-01'
    GROUP BY g.region, yr, qtr
)
SELECT region, CONCAT(yr, '-Q', qtr) AS quarter, ROUND(revenue) AS revenue,
       ROUND(100 * (revenue - LAG(revenue) OVER (PARTITION BY region ORDER BY yr, qtr))
             / LAG(revenue) OVER (PARTITION BY region ORDER BY yr, qtr), 1) AS qoq_pct
FROM q ORDER BY region, yr, qtr;

-- K6. Declines only: every region-quarter where revenue fell versus the prior quarter
WITH q AS (
    SELECT g.region, YEAR(f.order_date) AS yr, QUARTER(f.order_date) AS qtr, SUM(f.revenue) AS revenue
    FROM fact_sales f JOIN dim_geography g ON g.state_code = f.state_code
    WHERE f.order_status = 'delivered' AND f.order_date >= '2017-01-01' AND f.order_date < '2018-07-01'
    GROUP BY g.region, yr, qtr
),
chg AS (
    SELECT region, CONCAT(yr, '-Q', qtr) AS quarter, revenue,
           100 * (revenue - LAG(revenue) OVER (PARTITION BY region ORDER BY yr, qtr)) / LAG(revenue) OVER (PARTITION BY region ORDER BY yr, qtr) AS qoq_pct
    FROM q
)
SELECT region, quarter, ROUND(revenue) AS revenue, ROUND(qoq_pct, 1) AS qoq_pct FROM chg WHERE qoq_pct < 0;

-- K7. Where did the North region's Q2-2018 decline come from? Revenue by state, Q1 vs Q2 2018
SELECT f.state_code,
       ROUND(SUM(CASE WHEN f.order_date < '2018-04-01' THEN f.revenue END)) AS q1_2018,
       ROUND(SUM(CASE WHEN f.order_date >= '2018-04-01' THEN f.revenue END)) AS q2_2018,
       ROUND(SUM(CASE WHEN f.order_date >= '2018-04-01' THEN f.revenue END) - SUM(CASE WHEN f.order_date < '2018-04-01' THEN f.revenue END)) AS change_brl
FROM fact_sales f JOIN dim_geography g ON g.state_code = f.state_code
WHERE g.region = 'North' AND f.order_status = 'delivered' AND f.order_date >= '2018-01-01' AND f.order_date < '2018-07-01'
GROUP BY f.state_code ORDER BY change_brl;
