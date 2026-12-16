# Power BI model and report layout

## Data model (star schema)
```
dim_date (date) 1 ──* fact_sales *── 1 dim_geography (state_code)
                         *
                         └── 1 dim_product (product_id)
```
| Relationship | Cardinality | Filter direction |
|---|---|---|
| dim_date[date] -> fact_sales[order_date] | one to many | single |
| dim_geography[state_code] -> fact_sales[state_code] | one to many | single |
| dim_product[product_id] -> fact_sales[product_id] | one to many | single |

Steps: load the five Power Query scripts, mark `dim_date` as a date table, sort `month_name` by `month_no`, set `dim_geography[region]` data category as appropriate, create the `_Measures` table and paste `dax_measures.dax`, then hide the raw numeric columns of `fact_sales`.

## Page 1: Executive Overview
- Cards: Total Revenue, Orders, Average Order Value, Margin After Freight %, Customers, Revenue YoY %
- Line chart: monthly revenue (`dim_date[year_month]`) with `Revenue 3M Moving Avg` as a second line
- Bar chart: top 10 categories by revenue
- Region donut or bar with `Revenue Share %`
- Slicers: Year, Region, Category

## Page 2: Regional Performance (the "12% drop" story)
- Matrix: rows = region, columns = `dim_date[year_quarter]`, values = `Total Revenue` and `Revenue QoQ %`; conditional formatting on QoQ with the `QoQ Color` measure
- Callout card: `Decline Callout Text` (shows "North: -11.5% vs prior quarter" when the quarter slicer is 2018-Q2)
- Drill-through or bar chart by state inside the selected region (explains the decline: Para, Amazonas, Amapa)
- Set the report filter to quarters 2017-Q1 to 2018-Q2; Q3 2018 contains only Jul-Aug

## Page 3: Delivery and Operations
- Cards: Late Delivery %, Avg Delivery Days, Cancellation Rate %
- Bar chart: Avg Delivery Days by state (sorted descending)
- Column chart: Late Delivery % by region
- Table: seller or category with highest late rate

## Design notes
- Use one accent colour for revenue and red only for declines.
- Put slicers on a left rail and keep them synced across pages.
- Add a footnote: "Margin after freight is a proxy; the dataset has no product cost."
