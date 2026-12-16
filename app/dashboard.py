from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

st.set_page_config(page_title="Olist E-Commerce Analytics", page_icon="📊", layout="wide")

@st.cache_data
def load_data():
    orders_path = DATA / "orders_enriched.csv"
    items_path = DATA / "order_items_enriched.csv"
    if not orders_path.exists() or not items_path.exists():
        return None, None
    orders = pd.read_csv(orders_path, low_memory=False)
    items = pd.read_csv(items_path, low_memory=False)
    for col in ["order_purchase_timestamp", "order_delivered_customer_date",
                "order_estimated_delivery_date"]:
        if col in orders:
            orders[col] = pd.to_datetime(orders[col], errors="coerce")
    if "order_purchase_timestamp" in items:
        items["order_purchase_timestamp"] = pd.to_datetime(
            items["order_purchase_timestamp"], errors="coerce"
        )
    return orders, items

orders, items = load_data()
st.title("Olist | E-Commerce Analytics")
st.caption("Commercial performance · Customer behavior · Product & seller performance · Delivery experience")

if orders is None:
    st.warning("Processed data not found. Add the Olist CSV files to data/raw/ and run: python python/build_dataset.py")
    st.stop()

required = {"order_id", "order_status", "order_purchase_timestamp"}
if not required.issubset(orders.columns):
    st.error(f"Orders extract is missing required columns: {sorted(required - set(orders.columns))}")
    st.stop()

min_date = orders["order_purchase_timestamp"].min()
max_date = orders["order_purchase_timestamp"].max()
if pd.isna(min_date) or pd.isna(max_date):
    st.error("No valid purchase timestamps were found.")
    st.stop()

with st.sidebar:
    st.header("Report filters")
    start, end = st.date_input(
        "Purchase date range",
        value=(min_date.date(), max_date.date()),
        min_value=min_date.date(),
        max_value=max_date.date()
    )
    statuses = sorted(orders["order_status"].dropna().unique().tolist())
    chosen_status = st.multiselect("Order status", statuses, default=statuses)
    page = st.radio("Dashboard page", [
        "Executive Overview", "Customer Analytics",
        "Product & Seller Performance", "Delivery & Reviews"
    ])

filtered_orders = orders[
    orders["order_purchase_timestamp"].dt.date.between(start, end)
    & orders["order_status"].isin(chosen_status)
].copy()
filtered_items = items[
    items["order_id"].isin(filtered_orders["order_id"])
].copy()

# The order-item table is the sales grain; aggregate it before combining with order-grain KPIs.
merchandise_sales = pd.to_numeric(filtered_items["price"], errors="coerce").sum()
freight = pd.to_numeric(filtered_items["freight_value"], errors="coerce").sum()
order_count = filtered_orders["order_id"].nunique()
aov = merchandise_sales / order_count if order_count else 0

def money(value):
    return f"R$ {value:,.2f}"

def kpis():
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Orders", f"{order_count:,}")
    c2.metric("Merchandise sales", money(merchandise_sales))
    c3.metric("Freight", money(freight))
    c4.metric("Merchandise AOV", money(aov))

if page == "Executive Overview":
    st.subheader("Executive Overview")
    kpis()
    monthly = filtered_items.dropna(subset=["order_purchase_timestamp"]).copy()
    monthly["month"] = monthly["order_purchase_timestamp"].dt.to_period("M").astype(str)
    trend = monthly.groupby("month", as_index=False).agg(
        merchandise_sales=("price", "sum"), order_lines=("order_id", "count")
    )
    left, right = st.columns(2)
    with left:
        st.plotly_chart(px.line(trend, x="month", y="merchandise_sales",
                                title="Monthly merchandise sales", markers=True),
                        use_container_width=True)
    with right:
        status_df = filtered_orders["order_status"].value_counts().rename_axis("status").reset_index(name="orders")
        st.plotly_chart(px.pie(status_df, names="status", values="orders",
                               title="Order status mix"), use_container_width=True)
    st.caption("Merchandise sales are item price only; freight is shown separately. Payment value is not used as GMV.")

elif page == "Customer Analytics":
    st.subheader("Customer Analytics")
    kpis()
    if "customer_unique_id" in filtered_orders:
        customer_orders = filtered_orders.groupby("customer_unique_id")["order_id"].nunique()
        repeat_customers = int((customer_orders > 1).sum())
        total_customers = int(customer_orders.index.nunique())
        c1, c2 = st.columns(2)
        c1.metric("Distinct customers", f"{total_customers:,}")
        c2.metric("Customers with 2+ orders", f"{repeat_customers:,}",
                  help="Counted within the selected date range.")
        state_col = "customer_state"
        if state_col in filtered_orders:
            geo = filtered_orders.groupby(state_col, as_index=False).agg(
                orders=("order_id", "nunique"), customers=("customer_unique_id", "nunique")
            ).sort_values("orders", ascending=False).head(15)
            st.plotly_chart(px.bar(geo, x="customer_state", y="orders",
                                   title="Top customer states by orders"),
                            use_container_width=True)
    else:
        st.info("Customer unique ID is unavailable in this extract.")

elif page == "Product & Seller Performance":
    st.subheader("Product & Seller Performance")
    kpis()
    if "category" in filtered_items:
        cat = filtered_items.groupby("category", dropna=False, as_index=False).agg(
            merchandise_sales=("price", "sum"), order_lines=("order_id", "count")
        ).sort_values("merchandise_sales", ascending=False).head(15)
        st.plotly_chart(px.bar(cat, x="merchandise_sales", y="category", orientation="h",
                               title="Top product categories by merchandise sales"),
                        use_container_width=True)
    if "seller_id" in filtered_items:
        seller = filtered_items.groupby("seller_id", as_index=False).agg(
            merchandise_sales=("price", "sum"), order_lines=("order_id", "count")
        ).sort_values("merchandise_sales", ascending=False).head(15)
        st.plotly_chart(px.bar(seller, x="seller_id", y="merchandise_sales",
                               title="Top sellers by merchandise sales"),
                        use_container_width=True)
    st.caption("Seller and category rankings are based on item price, excluding freight.")

else:
    st.subheader("Delivery & Reviews")
    delivered = filtered_orders[filtered_orders["order_status"].eq("delivered")].copy()
    if {"order_delivered_customer_date", "order_estimated_delivery_date"}.issubset(delivered.columns):
        delivered["actual_delivery"] = pd.to_datetime(delivered["order_delivered_customer_date"], errors="coerce")
        delivered["estimated_delivery"] = pd.to_datetime(delivered["order_estimated_delivery_date"], errors="coerce")
        valid = delivered.dropna(subset=["actual_delivery", "estimated_delivery"]).copy()
        valid["delay_days"] = (valid["actual_delivery"] - valid["estimated_delivery"]).dt.total_seconds() / 86400
        late_rate = (valid["delay_days"] > 0).mean() * 100 if len(valid) else 0
        avg_days = (
            (valid["actual_delivery"] - valid["order_purchase_timestamp"]).dt.total_seconds().div(86400).mean()
            if len(valid) else 0
        )
        c1, c2, c3 = st.columns(3)
        c1.metric("Delivered orders", f"{delivered['order_id'].nunique():,}")
        c2.metric("Late delivery rate", f"{late_rate:.1f}%",
                  help="Denominator: delivered orders with both actual and estimated delivery timestamps.")
        c3.metric("Average delivery days", f"{avg_days:.1f}")
    else:
        st.info("Delivery timestamp fields are unavailable.")
    if "review_score" in filtered_orders:
        scores = pd.to_numeric(filtered_orders["review_score"], errors="coerce").dropna()
        st.metric("Average review score", f"{scores.mean():.2f}" if len(scores) else "N/A")
        st.plotly_chart(px.histogram(scores, nbins=5, title="Review score distribution"),
                        use_container_width=True)
    else:
        st.info("Review score field is unavailable.")

st.divider()
st.caption("Source: Olist Brazilian E-Commerce Public Dataset. Metrics are calculated from locally supplied source data.")
