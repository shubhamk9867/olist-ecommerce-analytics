# Olist E-Commerce Analytics

An end-to-end business intelligence portfolio project using the Brazilian Olist public e-commerce dataset. The project is designed to answer practical questions about sales, customers, products, sellers, payments, delivery performance, and customer reviews.

**Stack:** Python · SQL (MySQL) · Power BI / DAX · Streamlit

> **Data integrity note:** This repository contains code and documentation, not the original dataset. Download the public Olist dataset separately and place the CSV files in `data/raw/`. No business KPI values are fabricated in this README. Dashboard values are calculated from the files you provide.

## Business questions

1. How are orders, merchandise value, freight, and payment value changing over time?
2. Which product categories and sellers contribute most to merchandise sales?
3. How do customers behave across geography and repeat-purchase segments?
4. Where are delivery delays concentrated, and how do they relate to review scores?
5. What should an e-commerce operations team investigate first?

## Project structure

```text
olist-ecommerce-analytics/
├── app/
│   └── dashboard.py              # Interactive multi-page Streamlit dashboard
├── data/
│   ├── raw/                      # Put original Olist CSVs here (not committed)
│   └── processed/                 # Generated analytical CSVs (not committed)
├── notebooks/
│   └── README.md                 # Suggested exploration workflow
├── python/
│   └── build_dataset.py          # Data checks, joins, and analytical extracts
├── sql/
│   ├── 01_data_quality_checks.sql
│   ├── 02_business_views.sql
│   └── 03_business_questions.sql
├── powerbi/
│   └── DAX_MEASURES.md           # Measures and report-building specification
├── docs/
│   └── BUSINESS_CASE.md
├── .gitignore
├── requirements.txt
└── README.md
```

## Dataset

Use the **Brazilian E-Commerce Public Dataset by Olist** from Kaggle:  
https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Download and extract the CSV files into `data/raw/`. Expected files include:

- `olist_orders_dataset.csv`
- `olist_order_items_dataset.csv`
- `olist_order_payments_dataset.csv`
- `olist_order_reviews_dataset.csv`
- `olist_customers_dataset.csv`
- `olist_products_dataset.csv`
- `olist_sellers_dataset.csv`
- `olist_geolocation_dataset.csv`
- `product_category_name_translation.csv`

The geolocation file is large; the Python pipeline aggregates it by ZIP prefix before use.

## Run locally

### 1. Create an environment

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate
```

### 2. Install packages

```bash
pip install -r requirements.txt
```

### 3. Add source data

Place the downloaded Olist CSV files in `data/raw/`. Keep the filenames unchanged.

### 4. Build analytical extracts

```bash
python python/build_dataset.py
```

The script writes CSVs to `data/processed/` and prints row counts and validation results.

### 5. Launch the interactive dashboard

```bash
streamlit run app/dashboard.py
```

The dashboard includes Executive Overview, Customer Analytics, Product & Seller Performance, and Delivery & Reviews sections. It reads the processed extracts generated in step 4.

## SQL workflow

The SQL scripts are written for MySQL 8+. They assume the original CSV tables have been imported into a database named `ecommerce_analytics` using the original Olist column names. Run them in numerical order.

- `01_data_quality_checks.sql`: row counts, nulls, duplicate keys, and status checks.
- `02_business_views.sql`: reusable order, item-sales, and review views.
- `03_business_questions.sql`: example queries for business analysis.

If your imported table names differ, update the table references before running the scripts.

## Power BI report

See [powerbi/DAX_MEASURES.md](powerbi/DAX_MEASURES.md) for the KPI definitions, DAX examples, recommended relationships, and a four-page report layout. The repository currently contains the report specification and measures—not a validated native `.pbix` file.


## Study and interview documentation

- [Complete Study Guide](docs/STUDY_GUIDE.md) — source tables, grain, Python, SQL, KPIs, dashboard interpretation, study plan, and practice questions.
- [KPI Dictionary](docs/KPI_DICTIONARY.md) — precise definitions, denominators, SQL examples, and reconciliation rules.
- [Power BI Build Guide](docs/POWER_BI_BUILD_GUIDE.md) — step-by-step model, DAX, four report pages, and validation.
- [Interview Preparation](docs/INTERVIEW_PREP.md) — technical questions, scenarios, project walkthrough, and readiness checklist.
- [End-to-End Walkthrough](docs/PROJECT_WALKTHROUGH.md) — how to run, validate, present, and publish the project.
- [Business Case](docs/BUSINESS_CASE.md) — stakeholders, decisions, and analytical scope.

## Data model

Recommended analytical model:

- **FactOrderItems:** one row per order item; merchandise price and freight.
- **FactOrders:** one row per order; timestamps and order status.
- **FactPayments:** one row per payment installment.
- **FactReviews:** one row per review record.
- **DimCustomers, DimProducts, DimSellers, DimDate, DimGeography:** descriptive dimensions.

Use a one-to-many relationship from each dimension to its fact table where the key and grain support it. Avoid joining payments or reviews directly to order items without pre-aggregating, as this can multiply sales values.

## Important interpretation rules

- Merchandise sales (GMV proxy) = sum of item prices; freight is reported separately.
- Payment value is not the same as merchandise sales.
- Delivered orders should be filtered by `order_status = 'delivered'` for delivered-order KPIs.
- Delivery delay should compare actual delivery timestamp with estimated delivery timestamp, only when both exist.
- A late-delivery rate should use delivered orders with both timestamps as its denominator.
- Reviews are not a perfect causal measure of delivery satisfaction; describe relationships as associations, not causation.

## Limitations

- The dataset is historical and represents Olist's marketplace data, not live commerce activity.
- Some records have missing timestamps, product attributes, or geolocation matches.
- Seller and product performance should be interpreted with order volume and time period in view.
- Do not publish raw customer-level data or personal identifiers.

## Portfolio presentation

When presenting this project, explain:
1. The business problem and stakeholder questions.
2. Data quality issues and how you handled them.
3. The grain of each fact table and why it matters.
4. How SQL views and Python transforms support the dashboard.
5. Three evidence-backed findings from your own dashboard, with the filters and period stated.

**Author:** Shubham Kamble  
**Project type:** Data Analyst / Business Intelligence portfolio
