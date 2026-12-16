# Olist E-Commerce Analytics — Complete Study Guide

This guide is the learning companion for the repository. Study it alongside the Python pipeline, SQL scripts, DAX notes, and dashboard. The purpose is not to memorize code: understand the business question, table grain, calculation, validation, and decision each analysis supports.

## 1. Explain the project in 60 seconds

"I built an end-to-end analytics project using the Brazilian Olist public e-commerce dataset. I used Python to inspect, clean, and prepare the data, SQL to validate the source tables and create reusable analytical views, and a dashboard layer to explore sales, customer, product/seller, delivery, and review performance. I paid particular attention to table grain and one-to-many joins so that payments and reviews do not multiply merchandise sales. The goal is to help e-commerce stakeholders understand commercial performance and operational service levels."

Only claim steps you have personally run and verified. The repository includes a Streamlit dashboard implementation and a Power BI model/DAX specification; do not say a native Power BI PBIX is finished unless you have actually built and tested that file.

## 2. Understand the business

Olist is a Brazilian online marketplace dataset. A marketplace connects customers, sellers, products, orders, payments, delivery, and reviews.

The stakeholder questions are:
- Executive: How many orders are being placed and how much merchandise value is flowing through the marketplace?
- Category manager: Which categories contribute most to merchandise sales?
- Seller operations: Which sellers have meaningful sales volume and where should performance be investigated?
- Customer team: Where do customers come from and how much repeat purchasing is visible?
- Logistics: How often do delivered orders arrive after the estimated date?
- Customer experience: How do review scores vary across delivery experiences?

Analytics supports investigation and prioritization. It does not, by itself, prove why a metric changed.

## 3. Learn the source tables and their grain

| Table | Typical grain | Important keys / fields | Why it matters |
|---|---|---|---|
| orders | One row per order | order_id, customer_id, order_status, timestamps | Order lifecycle and delivery |
| order_items | One row per order item line | order_id, order_item_id, product_id, seller_id, price, freight_value | Merchandise and freight |
| order_payments | One row per payment record/installment | order_id, payment_type, payment_value | Payment method and amount |
| order_reviews | One row per review record | review_id, order_id, review_score | Customer feedback |
| customers | One row per customer order identity | customer_id, customer_unique_id, city, state | Customer geography and repeat buyer identity |
| products | One row per product | product_id, product_category_name | Product/category analysis |
| sellers | One row per seller | seller_id, city, state | Seller analysis |
| geolocation | Many rows per ZIP prefix | ZIP prefix, latitude, longitude | Geographic enrichment; raw file is large |
| category translation | One row per source category | Portuguese and English category | Readable category labels |

**Critical distinction:** customer_id identifies the customer record used by an order; customer_unique_id identifies the underlying customer across purchases and is the better field for repeat-customer analysis.

### Table grain

Grain means what one row represents. Before joining tables, state the grain of both sides. An order can have multiple item lines, multiple payment records, and multiple reviews. A raw join of all these child tables can multiply rows.

Example: one order has 3 item lines and 2 payment rows. Joining them directly creates 6 rows. Summing item price after that join counts each item twice. This is called join fan-out.

Safe approaches:
1. Keep facts at their natural grain and relate them in a dimensional model.
2. Aggregate payments to one row per order before joining to orders.
3. Aggregate reviews to one row per order before joining to orders.
4. Keep item sales at order-item grain.

## 4. Understand the Python pipeline

File: `python/build_dataset.py`

The pipeline:
1. Locates raw CSV files in `data/raw/`.
2. Checks required files exist and loads them with pandas.
3. Converts order lifecycle timestamp fields to datetime.
4. Aggregates payment records to order grain.
5. Aggregates reviews to order grain.
6. Joins the aggregates to orders.
7. Calculates delivery duration and delay relative to estimated delivery.
8. translates product categories where a translation is available.
9. Enriches order-item rows with product category and seller attributes.
10. Writes two processed files: `orders_enriched.csv` and `order_items_enriched.csv`.
11. Prints row-count and key validation checks.

### Python concepts to know

- `Path`: creates file-system paths that work across operating systems.
- `read_csv`: loads CSV data into a pandas DataFrame.
- `to_datetime(errors="coerce")`: parses timestamps; invalid values become missing values (NaT).
- `groupby().agg()`: aggregates many child rows to a chosen grain.
- `merge(validate=...)`: joins DataFrames and checks expected key cardinality.
- `nunique()`: counts distinct identifiers.
- `duplicated()`: identifies duplicate keys.
- `to_csv()`: exports analytical extracts.

### Why validate merges?

For example, joining item rows to products should be many-to-one: many order items can reference one product. The `validate="many_to_one"` argument raises an error if the product key unexpectedly duplicates and could multiply item rows.

## 5. Understand the SQL scripts

Run scripts in order after importing original CSVs into MySQL 8+.

### 01_data_quality_checks.sql
Checks row counts, duplicate order IDs, duplicate order-item composite keys, unmatched order items, order statuses, and missing delivery timestamps.

### 02_business_views.sql
Creates reusable views:
- `vw_order_item_sales`: one row per order item.
- `vw_order_summary`: one row per order, with payments aggregated first.
- `vw_order_review_summary`: one row per order, with review records aggregated.

### 03_business_questions.sql
Demonstrates monthly merchandise sales, category contribution, late-delivery rate, and average review score by delivery group.

### SQL concepts to explain
- `GROUP BY`: produces one result row per group.
- `COUNT(DISTINCT ...)`: prevents repeated IDs from being counted multiple times.
- `LEFT JOIN`: preserves rows from the left table even if there is no matching child record.
- `COALESCE`: substitutes a fallback for NULL.
- `NULLIF`: protects division from a zero denominator.
- `DATE_FORMAT`: groups timestamps by month.
- Views: saved SQL queries that provide a reusable logical layer.

## 6. KPI definitions and common traps

- Merchandise sales: sum of order-item price. Excludes freight.
- Freight charges: sum of order-item freight_value.
- Order count: distinct order_id at order grain.
- Average order value: merchandise sales / distinct orders represented in the selected item population.
- Delivered orders: distinct orders with order_status = delivered.
- Late delivery: actual customer delivery timestamp is later than estimated delivery timestamp.
- Late delivery rate: late delivered orders / delivered orders with both actual and estimated timestamps.
- Average review score: mean of available review scores for the selected review population.

Do not use payment_value as merchandise sales. Payments can include installment records and do not have the same analytical meaning as item price. Do not add order-level payment value to every item row and then sum it. Do not count order rows after joining them to items unless using DISTINCTCOUNT.

## 7. Understand the dashboard pages

### Page 1 — Executive Overview
Purpose: a fast summary of order volume, merchandise sales, freight, average order value, monthly trend, and order status mix.
Business use: leadership can see the scale and direction of commercial activity and identify periods/statuses that need investigation.

### Page 2 — Customer Analytics
Purpose: distinct customers, repeat customers, and customer-state distribution.
Business use: identify important customer geographies and understand repeat purchasing within the selected period.
Caveat: repeat customer counts depend on the selected date range. A customer with one order inside the filter may have other orders outside it.

### Page 3 — Product & Seller Performance
Purpose: rank categories and sellers by merchandise sales and item-line volume.
Business use: category managers can investigate sales concentration and seller operations can identify high-volume partners.
Caveat: a high sales rank does not automatically mean high profitability; cost and margin data are not included.

### Page 4 — Delivery & Reviews
Purpose: delivered-order count, late-delivery share, delivery duration, and review distribution.
Business use: focus operational investigation on late deliveries and customer feedback.
Caveat: association between late delivery and lower review scores is not proof that delay caused a score.

## 8. Data quality and validation checklist

Before presenting results:
- Confirm all expected CSVs are loaded.
- Confirm order_id is unique in the orders table.
- Confirm (order_id, order_item_id) is unique in order_items.
- Check unmatched item-to-order keys.
- Compare source and processed row counts.
- Check null timestamps and order statuses.
- Confirm item price and freight totals are consistent before/after enrichment.
- Confirm payments/reviews are aggregated before joining to order grain.
- Compare important SQL totals with dashboard totals using the same filters.
- State the date range and denominator for every rate.

Never invent missing values or hide exclusions. Explain how missing timestamps affect the denominator.

## 9. Suggested study plan

| Session | Study task | Evidence you should produce |
|---|---|---|
| 1 | Business problem and source tables | Explain each table and grain without notes |
| 2 | Python pipeline | Explain each merge and validation |
| 3 | SQL scripts | Run each script and explain the output |
| 4 | KPI definitions | Recalculate sales, AOV, and late rate |
| 5 | Dashboard pages | Explain one stakeholder decision per page |
| 6 | Data quality and limitations | Describe three risks and mitigations |
| 7 | Interview practice | Deliver a 2-minute walkthrough and answer questions |

## 10. Practice questions

1. What business problem does the project solve?
2. What is the grain of the order_items table?
3. Why is customer_unique_id useful?
4. What is join fan-out? Give an example.
5. Why aggregate payment rows before joining to orders?
6. Why is merchandise sales different from payment value?
7. Why use COUNT(DISTINCT order_id)?
8. What does merge(validate="many_to_one") protect against?
9. How do you define late delivery?
10. What is the denominator of late delivery rate?
11. How do missing timestamps affect the metric?
12. What does a high category sales value tell you—and what does it not tell you?
13. How would you validate a Power BI measure against SQL?
14. What would you recommend if late delivery and low review scores appear associated?
15. What additional data would you need to calculate profit?

## 11. Interview answer framework

For any finding, answer in this order:
1. Context: stakeholder and business question.
2. Metric: precise definition.
3. Evidence: value, period, filters, and comparison.
4. Interpretation: what the evidence suggests.
5. Action: what the stakeholder could investigate.
6. Caveat: data limitation or alternative explanation.

Do not memorize a made-up finding. Use the actual result generated from your dataset and be ready to reproduce it.
