USE ecommerce_analytics;

-- One row per order item. Merchandise value and freight remain separate.
CREATE OR REPLACE VIEW vw_order_item_sales AS
SELECT
    oi.order_id,
    oi.order_item_id,
    oi.product_id,
    oi.seller_id,
    oi.shipping_limit_date,
    oi.price AS merchandise_sales,
    oi.freight_value
FROM olist_order_items_dataset oi;

-- One row per order; aggregate payments before joining to avoid fan-out.
CREATE OR REPLACE VIEW vw_order_summary AS
SELECT
    o.order_id,
    o.customer_id,
    o.order_status,
    o.order_purchase_timestamp,
    o.order_approved_at,
    o.order_delivered_carrier_date,
    o.order_delivered_customer_date,
    o.order_estimated_delivery_date,
    COALESCE(p.payment_value, 0) AS payment_value,
    p.payment_installments
FROM olist_orders_dataset o
LEFT JOIN (
    SELECT
        order_id,
        SUM(payment_value) AS payment_value,
        MAX(payment_installments) AS payment_installments
    FROM olist_order_payments_dataset
    GROUP BY order_id
) p ON p.order_id = o.order_id;

-- One row per order for review analytics.
CREATE OR REPLACE VIEW vw_order_review_summary AS
SELECT
    order_id,
    AVG(review_score) AS average_review_score,
    COUNT(DISTINCT review_id) AS review_count
FROM olist_order_reviews_dataset
GROUP BY order_id;
