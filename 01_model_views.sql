-- Star-schema views for the Power BI model (run after the sales_db load from the SQL Business Analysis project)
USE sales_db;

CREATE TABLE IF NOT EXISTS dim_geography (
    state_code CHAR(2) PRIMARY KEY, state_name VARCHAR(30), region VARCHAR(20)
);
DELETE FROM dim_geography;
INSERT INTO dim_geography VALUES
('AC','Acre','North'),('AP','Amapa','North'),('AM','Amazonas','North'),('PA','Para','North'),('RO','Rondonia','North'),('RR','Roraima','North'),('TO','Tocantins','North'),
('AL','Alagoas','Northeast'),('BA','Bahia','Northeast'),('CE','Ceara','Northeast'),('MA','Maranhao','Northeast'),('PB','Paraiba','Northeast'),('PE','Pernambuco','Northeast'),('PI','Piaui','Northeast'),('RN','Rio Grande do Norte','Northeast'),('SE','Sergipe','Northeast'),
('DF','Distrito Federal','Central-West'),('GO','Goias','Central-West'),('MT','Mato Grosso','Central-West'),('MS','Mato Grosso do Sul','Central-West'),
('ES','Espirito Santo','Southeast'),('MG','Minas Gerais','Southeast'),('RJ','Rio de Janeiro','Southeast'),('SP','Sao Paulo','Southeast'),
('PR','Parana','South'),('RS','Rio Grande do Sul','South'),('SC','Santa Catarina','South');

-- FACT: one row per order line
CREATE OR REPLACE VIEW fact_sales AS
SELECT oi.order_id, oi.order_item_id, DATE(o.order_purchase_timestamp) AS order_date,
       o.order_status, c.customer_unique_id, c.customer_state AS state_code,
       oi.product_id, oi.seller_id, oi.price AS revenue, oi.freight_value AS freight,
       DATEDIFF(o.order_delivered_customer_date, o.order_purchase_timestamp) AS delivery_days,
       CASE WHEN o.order_delivered_customer_date IS NULL THEN NULL
            WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 1 ELSE 0 END AS is_late
FROM order_items oi
JOIN orders o    ON o.order_id = oi.order_id
JOIN customers c ON c.customer_id = o.customer_id;

CREATE OR REPLACE VIEW dim_product AS
SELECT product_id, COALESCE(product_category_name, 'unknown') AS category FROM products;

-- Date dimension (recursive CTE)
CREATE OR REPLACE VIEW dim_date AS
WITH RECURSIVE d AS (SELECT DATE('2016-09-01') AS dt UNION ALL SELECT DATE_ADD(dt, INTERVAL 1 DAY) FROM d WHERE dt < '2018-10-31')
SELECT dt AS date, YEAR(dt) AS year, QUARTER(dt) AS quarter, MONTH(dt) AS month_no,
       DATE_FORMAT(dt, '%b') AS month_name, DATE_FORMAT(dt, '%Y-%m') AS year_month_,
       DAYNAME(dt) AS weekday FROM d;
