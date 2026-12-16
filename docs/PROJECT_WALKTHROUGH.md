# End-to-End Project Walkthrough

## 1. Obtain and stage the data

Download the Olist Brazilian E-Commerce Public Dataset from Kaggle. Extract the CSV files into `data/raw/`. Do not commit the raw data or customer-level records to this public repository.

Expected source filenames are listed in the root README.

## 2. Build the analytical extracts

Create a Python environment, install `requirements.txt`, and run:

```bash
python python/build_dataset.py
```

Expected outputs:
- `data/processed/orders_enriched.csv`
- `data/processed/order_items_enriched.csv`

Read the printed validation results. Investigate errors or unexpected row counts before proceeding.

## 3. Validate with SQL

Import original source tables into MySQL 8+ database `ecommerce_analytics`. Run:
1. `sql/01_data_quality_checks.sql`
2. `sql/02_business_views.sql`
3. `sql/03_business_questions.sql`

Capture the actual query outputs in your own notes. Do not copy expected values from tutorials without reproducing them.

## 4. Run the interactive dashboard

```bash
streamlit run app/dashboard.py
```

Use the sidebar date range and status filter. Review all four pages and compare the displayed totals with SQL. The app reads the processed extracts, so run the Python pipeline first.

## 5. Build the Power BI report

Follow `docs/POWER_BI_BUILD_GUIDE.md` and `powerbi/DAX_MEASURES.md`. Save the actual PBIX file locally. Add report screenshots only after all visuals have been validated.

## 6. Write evidence-based findings

For each finding, record:
- Stakeholder question
- SQL query or dashboard visual
- Exact period and filters
- Numerator and denominator
- Observed result
- Interpretation and business action
- Caveat

## 7. Prepare a portfolio demo

Suggested five-minute sequence:
1. 30 seconds: business context and objective.
2. 60 seconds: data model, grain, and fan-out prevention.
3. 60 seconds: Python pipeline and SQL validation.
4. 120 seconds: dashboard pages and real findings.
5. 30 seconds: limitations and next steps.

## 8. Before sharing the repository

- Confirm README instructions work on a clean environment.
- Confirm no raw data, credentials, passwords, or private identifiers are committed.
- Confirm dashboard starts and displays all four pages.
- Confirm SQL scripts match actual MySQL table names.
- Confirm Power BI screenshots match the final PBIX.
- Include a short demo GIF or screenshots only if they represent the working application.
- Update README with tested environment and actual findings.
