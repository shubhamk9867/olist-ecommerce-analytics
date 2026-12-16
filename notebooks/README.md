# Notebook workflow

Use this folder for exploratory analysis after the reproducible pipeline runs.

Suggested notebook: `01_olist_exploratory_analysis.ipynb`

1. Load the raw CSVs and inspect shape, data types, nulls, and duplicate keys.
2. Profile order status and timestamp completeness.
3. Examine item-price and freight distributions, including outliers.
4. Review category and seller concentration.
5. Explore customer repeat purchasing using `customer_unique_id`.
6. Compare delivery delay groups with review scores.
7. Record only findings reproduced from the data, including date filters and denominators.

The pipeline in `python/build_dataset.py` already produces order-grain and order-item-grain analytical extracts. Do not join raw payments and reviews to order items without aggregating them first.
