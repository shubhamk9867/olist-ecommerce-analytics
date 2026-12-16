-- Run after importing the original Olist CSVs into ecommerce_analytics.
USE ecommerce_analytics;

SELECT 'orders' AS table_name, COUNT(*) AS row_count FROM olist_orders_dataset
UNION ALL SELECT 'order_items', COUNT(*) FROM olist_order_items_dataset
UNION ALL SELECT 'payments', COUNT(*) FROM olist_order_payments_dataset
UNION ALL SELECT 'reviews', COUNT(*) FROM olist_order_reviews_dataset
UNION ALL SELECT 'customers', COUNT(*) FROM olist_customers_dataset
UNION ALL SELECT 'products', COUNT(*) FROM olist_products_dataset
UNION ALL SELECT 'sellers', COUNT(*) FROM olist_sellers_dataset;

-- Orders should have one row per order_id.
SELECT COUNT(*) AS duplicate_order_ids
FROM (
    SELECT order_id
    FROM olist_orders_dataset
    GROUP BY order_id
    HAVING COUNT(*) > 1
) d;

-- Order item key should be unique at (order_id, order_item_id).
SELECT COUNT(*) AS duplicate_order_item_keys
FROM (
    SELECT order_id, order_item_id
    FROM olist_order_items_dataset
    GROUP BY order_id, order_item_id
    HAVING COUNT(*) > 1
) d;

-- Check unmatched order items.
SELECT COUNT(*) AS items_without_order
FROM olist_order_items_dataset i
LEFT JOIN olist_orders_dataset o ON o.order_id = i.order_id
WHERE o.order_id IS NULL;

-- Review null delivery timestamps and status distribution.
SELECT order_status, COUNT(*) AS orders
FROM olist_orders_dataset
GROUP BY order_status
ORDER BY orders DESC;

SELECT
    SUM(order_purchase_timestamp IS NULL) AS missing_purchase_timestamp,
    SUM(order_delivered_customer_date IS NULL) AS missing_actual_delivery,
    SUM(order_estimated_delivery_date IS NULL) AS missing_estimated_delivery
FROM olist_orders_dataset;
