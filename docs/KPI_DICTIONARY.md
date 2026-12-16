# KPI Dictionary

Use this dictionary consistently across SQL, Python, Streamlit, and Power BI. The denominator and grain are as important as the formula.

| KPI | Definition | Grain / denominator | Important caveat |
|---|---|---|---|
| Orders | Distinct order IDs | Order grain | Do not count item rows as orders |
| Merchandise sales | Sum of item price | Order-item grain | Excludes freight; not profit |
| Freight charges | Sum of freight_value | Order-item grain | Report separately from merchandise |
| Average order value | Merchandise sales / distinct orders with item rows | Order population represented in item fact | State status and date filters |
| Payment value | Sum of payment_value | Payment records, aggregated to order | Not interchangeable with item sales |
| Delivered orders | Distinct orders with status delivered | Order grain | Excludes cancelled/invoiced/etc. |
| Delivery duration | Actual delivery timestamp - purchase timestamp | Delivered orders with both timestamps | Use a consistent unit (days) |
| Delay days | Actual delivery timestamp - estimated delivery timestamp | Orders with both timestamps | Positive means late; zero/on-negative means on time/early |
| Late delivery rate | Late delivered orders / delivered orders with actual and estimated timestamps | Eligible delivered orders | Do not include orders with missing dates in denominator |
| Average review score | Mean of non-null review scores | Review records or order-aggregated review population | State how multiple reviews per order are handled |
| Distinct customers | Distinct customer_unique_id | Selected order population | Customer_id is not the same identity concept |
| Repeat customers | Customers with more than one distinct order | Distinct customer_unique_id in selected period | Repeat status is filter-window dependent |
| Category sales | Sum of item price grouped by category | Order-item grain | No cost/margin data; sales is not profit |
| Seller sales | Sum of item price grouped by seller | Order-item grain | Consider volume and period before comparison |

## SQL examples

### Merchandise sales
```sql
SELECT SUM(price) AS merchandise_sales
FROM olist_order_items_dataset;
```

### Distinct orders
```sql
SELECT COUNT(DISTINCT order_id) AS orders
FROM olist_orders_dataset;
```

### Late delivery rate
```sql
SELECT
  100.0 * SUM(order_delivered_customer_date > order_estimated_delivery_date)
    / NULLIF(COUNT(*), 0) AS late_delivery_pct
FROM olist_orders_dataset
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
  AND order_estimated_delivery_date IS NOT NULL;
```

## Reconciliation rules

- Compare like-for-like populations: same date window, status filter, and missing-value handling.
- Sales must come from item price and be aggregated at item grain.
- Order counts must use distinct order_id.
- Never sum an order-level measure after expanding it to item grain.
- Record the exact query and filter context used for every published insight.
