# Data Analyst Interview Preparation — Olist Project

## 1. Project introduction

Prepare a 60–90 second explanation:
- Business context: marketplace performance across sales and operations.
- Data: public Olist multi-table e-commerce dataset.
- Tools: Python/pandas for preparation, MySQL for validation and analysis, Power BI/DAX for semantic model and reporting; repository also includes a Streamlit dashboard.
- Engineering choice: preserve grain and aggregate one-to-many payment/review tables before joining.
- Outputs: four stakeholder-focused dashboard areas.
- Value: reproducible analysis and clear metric definitions.

Be accurate about what you have run and what is only documented. Do not claim a deployed Power BI report if only the DAX/report specification exists.

## 2. Likely technical questions

### Why did you use Python?
To automate repeatable loading, timestamp parsing, aggregation, enrichment, validation, and export. It reduces manual spreadsheet work and makes the transformation process reproducible.

### Why SQL if Python can do the joins?
SQL provides a reusable relational layer, lets analysts validate source data close to the database, and expresses stakeholder questions clearly. Python is useful for file processing and repeatable data preparation; the tools complement each other.

### What is a fact table?
A fact table stores measurable events at a declared grain, such as one row per order item or one row per order. Measures and relationships must respect that grain.

### Explain join fan-out.
If an order has three item lines and two payment records, joining both child tables directly creates six joined rows. Item price is duplicated across payment records. Aggregate payment to order grain first or keep separate facts.

### Why use customer_unique_id?
customer_id identifies an order's customer record, while customer_unique_id links the same underlying customer across multiple orders. It is therefore better for repeat-buyer analysis.

### Why separate merchandise sales and freight?
Item price represents merchandise value; freight is a separate shipping charge. Combining them hides the components and can lead to inconsistent definitions.

### How do you calculate AOV?
Merchandise sales divided by distinct orders represented in the same filtered item-sales population. State the status and date filters.

### How do you define a late delivery?
For a delivered order with both timestamps, actual delivery after estimated delivery. The late rate denominator includes only delivered orders with both timestamps available.

### How would you validate a dashboard?
Reconcile key totals with SQL using the same date range, order statuses, and null handling. Validate distinct keys, inspect row counts, and test filters.

### What are the limitations?
Historical dataset, missing timestamps and attributes, no full costs/margins, observational data, and possible selection bias in reviews. The data cannot prove causation.

## 3. Scenario questions

**Sales increased but orders decreased. What would you investigate?**
Check average order value, category mix, price changes, seller mix, freight treatment, and whether the date/status filters match. Determine whether fewer orders with higher merchandise value explain the movement.

**Late delivery rate looks unusually high. What do you check?**
Confirm denominator and date completeness, order status filter, timezone/date parsing, estimated vs actual timestamp fields, and whether the metric is calculated at order grain.

**A category has the highest sales. Should the business invest more in it?**
Not from sales alone. Review margin, returns/cancellations, stock availability, customer demand, seller concentration, and growth trends. Those additional fields may not be available in this dataset.

**Reviews are lower for late orders. Can you say late delivery caused low ratings?**
No. This is an association. Product quality, seller service, customer expectations, and other factors may also influence reviews. A causal claim would need a stronger design and additional controls.

## 4. Project walkthrough template

For one dashboard page:
1. Name the stakeholder.
2. State the business question.
3. Define the primary KPI.
4. Explain the data source and grain.
5. Show the visual and filters.
6. State one verified finding.
7. Recommend one action to investigate.
8. State one limitation.

## 5. Questions to ask the interviewer

- Which business decisions should this analyst support in the first 90 days?
- What is the current analytics stack and data warehouse?
- How are metric definitions documented and governed?
- How do analysts work with business stakeholders to validate requirements?
- What does a successful dashboard or analysis look like on this team?

## 6. Final readiness checklist

- [ ] Can describe all source tables and grains.
- [ ] Can explain why payment/review fan-out occurs.
- [ ] Can run and explain the Python pipeline.
- [ ] Can explain each SQL view and validation query.
- [ ] Can define every displayed KPI and denominator.
- [ ] Can reconcile at least three dashboard metrics to SQL.
- [ ] Can state three data limitations.
- [ ] Can present one real finding with period, filters, and evidence.
- [ ] Can distinguish a working Streamlit dashboard from a native Power BI PBIX deliverable.
