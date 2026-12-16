# Business Case: Olist E-Commerce Performance

## Situation

An online marketplace needs a consistent view of commercial performance and operational execution. Sales teams need to understand merchandise trends and category/seller contribution. Customer teams need to understand purchasing patterns and review feedback. Operations teams need to monitor delivery promises and delays.

## Objective

Build a reproducible analytics workflow that transforms the public Olist dataset into decision-support views for commercial and operations stakeholders.

## Stakeholders and decisions

| Stakeholder | Decision supported | Evidence |
|---|---|---|
| Head of E-commerce | Monitor order and merchandise trends | Monthly orders, merchandise sales, average order value |
| Category Manager | Prioritize category opportunities | Category merchandise sales, units, order count |
| Seller Operations | Identify seller-level performance issues | Seller sales, order volume, delivery outcomes |
| Customer Experience | Investigate service friction | Review scores, late-delivery rate |
| Logistics Manager | Focus delivery improvement | Average delivery days, delay days, late share |

## KPI definitions

- **Orders:** distinct order IDs in the selected order population.
- **Merchandise sales:** sum of item prices. Freight is excluded.
- **Freight revenue/charges:** sum of freight values, reported separately.
- **Average order value:** merchandise sales divided by distinct orders with item records.
- **Units sold:** number of order-item rows (each row is an item line, not necessarily a single physical unit if quantity is not present).
- **Delivered orders:** orders with status `delivered`.
- **Delivery days:** calendar-day difference between purchase timestamp and actual delivery timestamp.
- **Late delivered orders:** delivered orders where actual delivery timestamp is later than estimated delivery timestamp.
- **Average review score:** arithmetic mean of available review scores; state the review population and filters.

## Analytical grain and fan-out risk

The order-items table is one row per order item. Payments can have multiple installments per order and reviews can have multiple records per order. Joining both raw tables to order items can duplicate item price and freight. Aggregate each child table to order ID before joining, or keep separate fact tables in a dimensional model.

## Questions the dashboard should answer

1. Are merchandise sales and order volumes increasing or decreasing over the available period?
2. Which categories account for the largest merchandise value?
3. How concentrated are sales across sellers?
4. Which customer states/cities have meaningful order activity?
5. What share of delivered orders arrived after the estimated date?
6. Do review scores differ across on-time and late deliveries?

## Recommendations framework

Do not write recommendations before validating the actual dashboard results. For each finding, record:
- Metric and value
- Time period and filters
- Comparison baseline
- Business implication
- Action to test
- Caveat or data limitation

Example structure: "In [period], [segment] represented [share] of merchandise sales, compared with [baseline]. The category team should investigate [action]. This is descriptive evidence and does not establish causality."
