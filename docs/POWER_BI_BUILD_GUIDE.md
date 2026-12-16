# Native Power BI Report — Build Guide

This document specifies how to build the four-page Power BI report from the validated project data. It is a build guide, not a claim that a finished PBIX is already present in the repository.

## A. Prepare the model

1. Open Power BI Desktop.
2. Select **Get data** and import the processed CSV extracts `orders_enriched.csv` and `order_items_enriched.csv`, or connect to the SQL views.
3. Rename the tables clearly:
   - `vw_order_summary` (order grain)
   - `vw_order_item_sales` (order-item grain)
   - `vw_order_review_summary` (order review summary, if imported separately)
4. In Power Query, set timestamp fields to Date/Time, monetary fields to Decimal Number, and identifiers to Text.
5. Select **Close & Apply**.
6. In Model view, create a one-to-many relationship from order summary order_id (one) to order-item sales order_id (many), single-direction filtering from order to items.
7. Do not create ambiguous bidirectional relationships.
8. Add a calendar table and relate it to the order purchase date.

Calendar table example:
```dax
DimDate =
ADDCOLUMNS (
    CALENDAR (
        MIN ( 'vw_order_summary'[order_purchase_timestamp] ),
        MAX ( 'vw_order_summary'[order_purchase_timestamp] )
    ),
    "Year", YEAR ( [Date] ),
    "Month Number", MONTH ( [Date] ),
    "Month", FORMAT ( [Date], "MMM" ),
    "Year Month", FORMAT ( [Date], "YYYY-MM" )
)
```
Sort Month by Month Number and Year Month chronologically. Mark DimDate as the date table using its Date column.

## B. Create core measures

Create measures using **Modeling > New measure**. The exact table and column names must match your imported model.

```dax
Merchandise Sales =
SUM ( 'vw_order_item_sales'[merchandise_sales] )

Freight Charges =
SUM ( 'vw_order_item_sales'[freight_value] )

Order Count =
DISTINCTCOUNT ( 'vw_order_summary'[order_id] )

Average Order Value =
DIVIDE ( [Merchandise Sales], [Order Count] )

Delivered Orders =
CALCULATE (
    [Order Count],
    'vw_order_summary'[order_status] = "delivered"
)

Payment Value =
SUM ( 'vw_order_summary'[payment_value] )
```

For late delivery, use the order-grain table:
```dax
Late Delivered Orders =
CALCULATE (
    [Order Count],
    FILTER (
        'vw_order_summary',
        'vw_order_summary'[order_status] = "delivered"
            && NOT ISBLANK ( 'vw_order_summary'[order_delivered_customer_date] )
            && NOT ISBLANK ( 'vw_order_summary'[order_estimated_delivery_date] )
            && 'vw_order_summary'[order_delivered_customer_date]
                > 'vw_order_summary'[order_estimated_delivery_date]
    )
)

Eligible Delivered Orders =
CALCULATE (
    [Order Count],
    FILTER (
        'vw_order_summary',
        'vw_order_summary'[order_status] = "delivered"
            && NOT ISBLANK ( 'vw_order_summary'[order_delivered_customer_date] )
            && NOT ISBLANK ( 'vw_order_summary'[order_estimated_delivery_date] )
    )
)

Late Delivery Rate =
DIVIDE ( [Late Delivered Orders], [Eligible Delivered Orders] )
```

Format sales, freight, AOV and payment as currency. Format Late Delivery Rate as percentage. Choose a consistent currency label and make clear that the source marketplace data is Brazilian.

## C. Build the four report pages

### Page 1 — Executive Sales Overview
- Four Card visuals: Merchandise Sales, Order Count, Average Order Value, Freight Charges.
- Line chart: DimDate[Year Month] on X-axis, Merchandise Sales on Y-axis.
- Column/bar chart: order count by order status.
- Slicers: purchase date, order status.
- Add a note: merchandise sales is item price and excludes freight.

### Page 2 — Customer Analytics
- Cards: distinct customers and repeat customers.
- Bar chart: orders by customer_state.
- Table: customer state, distinct customers, orders.
- Optional cohort analysis only after a clearly defined first-purchase date and repeat-order logic are built.
- Use customer_unique_id for customer identity across purchases.

### Page 3 — Product & Seller Performance
- Bar chart: merchandise sales by category.
- Bar chart: top sellers by merchandise sales.
- Matrix: category, item lines, distinct orders, merchandise sales.
- Slicers: category, seller state, date.
- Do not label sales as profit; the dataset does not include full product costs.

### Page 4 — Delivery & Customer Satisfaction
- Cards: delivered orders, eligible delivered orders, late delivery rate, average delivery days, average review score.
- Column chart: late vs on-time/early orders.
- Bar chart: average review score by delivery group.
- Add a note defining the late-delivery denominator and excluding missing delivery timestamps.

## D. Validate every page

1. Create a temporary table visual with order_id and relevant values.
2. Compare the merchandise sales total with `SELECT SUM(price) FROM olist_order_items_dataset` under matching filters.
3. Compare order count with `COUNT(DISTINCT order_id)` in the order source.
4. Compare late delivery rate with SQL script 03.
5. Test slicers and drill interactions.
6. Confirm no visual displays an error or missing field.
7. Save the PBIX locally and add screenshots to `powerbi/Dashboard_Screenshots/` only after the visuals are validated.

## E. Troubleshooting missing table/measure errors

If DAX says it cannot find `vw_order_item_sales`:
1. In the Data/Fields pane, copy the exact visible table name.
2. Check whether the object is a table or a measure.
3. In the measure formula, use the exact table name in single quotes, e.g. `'Exact Table Name'[column]`.
4. Confirm the table load is enabled in Power Query and refresh the model.
5. Do not repeatedly create measures with the same name; edit the existing measure or use a temporary test name.
6. Validate with a simple measure such as `COUNTROWS('Exact Table Name')` after confirming the exact name.

A measure name appearing as "already used" means an object with that name exists; it does not prove that its formula is valid. Select the existing measure and inspect its formula bar.
