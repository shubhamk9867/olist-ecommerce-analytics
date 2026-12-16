# Power BI Model & DAX Measures

This is the implementation specification for the native Power BI report. Import the processed extracts or connect to the SQL views. The measures below assume tables named `vw_order_item_sales`, `vw_order_summary`, and `vw_order_review_summary`. Rename references if your model uses different table names.

## Recommended report pages

1. **Executive Sales Overview:** merchandise sales, orders, AOV, freight, monthly trend, order status.
2. **Customer Analytics:** distinct customers, repeat customers, state/city distribution, customer cohort exploration.
3. **Product & Seller Performance:** category sales, seller ranking, item-line volume, price/freight analysis.
4. **Delivery & Customer Satisfaction:** delivered orders, late delivery rate, delivery days, review score distribution.

## DAX measures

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

Average Review Score =
AVERAGE ( 'vw_order_review_summary'[average_review_score] )

Payment Value =
SUM ( 'vw_order_summary'[payment_value] )
```

For delivery measures, add calculated columns to the order-grain table or create equivalent SQL fields. Do not calculate delivery rate from an order-item table.

Example calculated column:

```dax
Delay Days =
DATEDIFF (
    'vw_order_summary'[order_estimated_delivery_date],
    'vw_order_summary'[order_delivered_customer_date],
    DAY
)
```

Late delivered orders:

```dax
Late Delivered Orders =
CALCULATE (
    [Order Count],
    'vw_order_summary'[order_status] = "delivered",
    FILTER (
        'vw_order_summary',
        NOT ISBLANK ( 'vw_order_summary'[order_delivered_customer_date] )
            && NOT ISBLANK ( 'vw_order_summary'[order_estimated_delivery_date] )
            && 'vw_order_summary'[order_delivered_customer_date]
                > 'vw_order_summary'[order_estimated_delivery_date]
    )
)

Delivered Orders With Delivery Dates =
CALCULATE (
    [Order Count],
    'vw_order_summary'[order_status] = "delivered",
    FILTER (
        'vw_order_summary',
        NOT ISBLANK ( 'vw_order_summary'[order_delivered_customer_date] )
            && NOT ISBLANK ( 'vw_order_summary'[order_estimated_delivery_date] )
    )
)

Late Delivery Rate =
DIVIDE (
    [Late Delivered Orders],
    [Delivered Orders With Delivery Dates]
)
```

## Model relationship guidance

- `vw_order_summary[order_id]` (one) → `vw_order_item_sales[order_id]` (many).
- `vw_order_summary[order_id]` (one) → `vw_order_review_summary[order_id]` (zero/one).
- Add a proper Date table and relate it to purchase date. Mark it as the date table.
- Keep payment totals on the order grain; do not join raw payment rows to item rows for sales reporting.

## Visual design

Use a clean light canvas, dark navy headings, one accent color, consistent currency formatting (BRL), and descriptive titles. Include date/status slicers and useful tooltips. Avoid 3D charts and excessive visual clutter.

## Validation checklist

- Merchandise sales equals sum of item prices, not payment value.
- Freight is displayed separately.
- Distinct order count is not inflated by item rows.
- Delivery rate denominator only includes delivered orders with both actual and estimated dates.
- Slicers affect all intended visuals.
- Compare SQL totals with Power BI totals before publishing screenshots.
