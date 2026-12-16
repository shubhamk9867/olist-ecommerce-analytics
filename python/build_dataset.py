from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"

FILES = {
    "orders": "olist_orders_dataset.csv",
    "items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "categories": "product_category_name_translation.csv",
}

def load_csv(key: str) -> pd.DataFrame:
    path = RAW / FILES[key]
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path.name}. Download the Olist Kaggle dataset and place it in {RAW}"
        )
    return pd.read_csv(path, low_memory=False)

def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    data = {key: load_csv(key) for key in FILES}

    orders = data["orders"].copy()
    items = data["items"].copy()
    customers = data["customers"].copy()
    products = data["products"].copy()
    sellers = data["sellers"].copy()
    categories = data["categories"].copy()
    payments = data["payments"].copy()
    reviews = data["reviews"].copy()

    # Parse timestamps consistently; invalid/missing values remain NaT.
    date_cols = [
        "order_purchase_timestamp", "order_approved_at",
        "order_delivered_carrier_date", "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for col in date_cols:
        if col in orders:
            orders[col] = pd.to_datetime(orders[col], errors="coerce")

    # Aggregate one-to-many tables to order grain before joining.
    payment_agg = payments.groupby("order_id", as_index=False).agg(
        payment_value=("payment_value", "sum"),
        payment_installments=("payment_installments", "max"),
        payment_methods=("payment_type", "nunique"),
    )
    review_agg = reviews.groupby("order_id", as_index=False).agg(
        review_score=("review_score", "mean"),
        review_count=("review_id", "nunique"),
    )

    orders_enriched = (
        orders.merge(customers, on="customer_id", how="left", validate="many_to_one")
        .merge(payment_agg, on="order_id", how="left", validate="one_to_one")
        .merge(review_agg, on="order_id", how="left", validate="one_to_one")
    )
    orders_enriched["delivery_days"] = (
        orders_enriched["order_delivered_customer_date"]
        - orders_enriched["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400
    orders_enriched["delay_days"] = (
        orders_enriched["order_delivered_customer_date"]
        - orders_enriched["order_estimated_delivery_date"]
    ).dt.total_seconds() / 86400
    orders_enriched["is_late"] = (
        orders_enriched["order_status"].eq("delivered")
        & orders_enriched["delay_days"].gt(0)
    )

    # Category translation is optional; preserve the source category if no translation exists.
    if "product_category_name" in products and "product_category_name_english" in categories:
        products = products.merge(
            categories[["product_category_name", "product_category_name_english"]],
            on="product_category_name", how="left", validate="many_to_one"
        )
        products["category"] = products["product_category_name_english"].fillna(
            products["product_category_name"]
        )
    else:
        products["category"] = products.get("product_category_name", "Unknown")

    items_enriched = (
        items.merge(orders[["order_id", "customer_id", "order_status", "order_purchase_timestamp"]],
                    on="order_id", how="left", validate="many_to_one")
        .merge(products[["product_id", "category"]], on="product_id",
               how="left", validate="many_to_one")
        .merge(sellers[["seller_id", "seller_zip_code_prefix", "seller_city", "seller_state"]],
               on="seller_id", how="left", validate="many_to_one")
    )
    items_enriched["merchandise_sales"] = items_enriched["price"]
    items_enriched["freight_value"] = pd.to_numeric(items_enriched["freight_value"], errors="coerce")
    items_enriched["price"] = pd.to_numeric(items_enriched["price"], errors="coerce")

    # Keep useful customer attributes on the order table; customer_unique_id enables repeat-customer analysis.
    orders_enriched.to_csv(OUT / "orders_enriched.csv", index=False)
    items_enriched.to_csv(OUT / "order_items_enriched.csv", index=False)

    # Compact validation report; no row-level personal identifiers are printed.
    checks = {
        "orders_rows": len(orders),
        "order_items_rows": len(items),
        "distinct_orders": orders["order_id"].nunique(),
        "duplicate_order_ids_in_orders": int(orders["order_id"].duplicated().sum()),
        "duplicate_order_item_keys": int(items.duplicated(["order_id", "order_item_id"]).sum()),
        "items_without_order_match": int((~items["order_id"].isin(orders["order_id"])).sum()),
        "orders_output_rows": len(orders_enriched),
        "items_output_rows": len(items_enriched),
    }
    print("\nDATA BUILD COMPLETE")
    for name, value in checks.items():
        print(f"{name}: {value}")
    print(f"\nProcessed files saved to: {OUT}")
    print("Review the row counts above before interpreting any dashboard KPI.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"DATA BUILD FAILED: {exc}", file=sys.stderr)
        raise
