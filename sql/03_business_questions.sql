USE ecommerce_analytics;

-- 1. Monthly merchandise sales and order volume.
SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS purchase_month,
    COUNT(DISTINCT o.order_id) AS orders,
    SUM(i.merchandise_sales) AS merchandise_sales,
    SUM(i.freight_value) AS freight_charges
FROM vw_order_summary o
JOIN vw_order_item_sales i ON i.order_id = o.order_id
GROUP BY DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m')
ORDER BY purchase_month;

-- 2. Category contribution (translation table is optional; use source category name).
SELECT
    COALESCE(t.product_category_name_english, p.product_category_name) AS category,
    SUM(i.price) AS merchandise_sales,
    COUNT(*) AS order_item_lines,
    COUNT(DISTINCT i.order_id) AS orders
FROM olist_order_items_dataset i
JOIN olist_products_dataset p ON p.product_id = i.product_id
LEFT JOIN product_category_name_translation t
    ON t.product_category_name = p.product_category_name
GROUP BY COALESCE(t.product_category_name_english, p.product_category_name)
ORDER BY merchandise_sales DESC
LIMIT 20;

-- 3. Late-delivery rate. Denominator includes delivered orders with both timestamps.
SELECT
    COUNT(*) AS delivered_orders_with_dates,
    SUM(order_delivered_customer_date > order_estimated_delivery_date) AS late_orders,
    ROUND(
        100.0 * SUM(order_delivered_customer_date > order_estimated_delivery_date) / NULLIF(COUNT(*), 0),
        2
    ) AS late_delivery_pct
FROM olist_orders_dataset
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
  AND order_estimated_delivery_date IS NOT NULL;

-- 4. Average review score by on-time/late delivery.
SELECT
    CASE
        WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 'Late'
        ELSE 'On time or early'
    END AS delivery_group,
    AVG(r.review_score) AS average_review_score,
    COUNT(DISTINCT r.review_id) AS reviews
FROM olist_orders_dataset o
JOIN olist_order_reviews_dataset r ON r.order_id = o.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
  AND o.order_estimated_delivery_date IS NOT NULL
GROUP BY delivery_group
ORDER BY delivery_group;
