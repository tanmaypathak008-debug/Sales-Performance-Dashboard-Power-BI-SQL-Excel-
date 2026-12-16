# Sales Performance Dashboard (Power BI, SQL, Excel)

A retail sales analytics project: a SQL star-schema model, Power Query cleaning scripts, **28 DAX measures** for revenue, growth and delivery KPIs, a regional drop-detection view, and an Excel summary workbook.

![Dashboard content preview](images/dashboard_preview.png)
*Preview rendered in Python from the project data to show what the dashboard displays. It is not a Power BI screenshot.*

## Business questions
1. Which products, categories and regions drive revenue?
2. How are revenue, order value and margin trending month to month and year over year?
3. Is any region declining, and where is the decline coming from?
4. How reliable is delivery?

## Data
[Olist Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (CC BY-NC-SA 4.0): **112,650 order lines** (99,441 orders, Sep 2016 - Oct 2018). Brazilian states are grouped into 5 regions in `dim_geography`.

**Definitions**
- **Revenue** = item price on *delivered* orders (freight excluded).
- **Margin after freight** = (revenue - freight) / revenue. The dataset has **no product cost**, so this is a *proxy*, not true profit margin.

## Project structure
```
.
├── sql/
│   ├── 01_model_views.sql       # fact_sales, dim_date, dim_product, dim_geography
│   ├── 02_kpi_validation.sql    # SQL versions of the KPIs, to check Power BI numbers
│   └── kpi_results.txt          # output of the validation queries
├── data/                        # model tables exported from the SQL views (CSV)
├── powerbi/
│   ├── power_query/             # M scripts: load, type, clean each table
│   ├── dax_measures.dax         # 28 measures
│   └── model_and_layout.md      # relationships and 3-page report layout
├── excel/Sales_Performance_Summary.xlsx
├── scripts/build_excel.py
└── images/dashboard_preview.png
```

## How to build the dashboard
1. In Power BI Desktop, create a text parameter `DataFolder` (path to `data/`, with a trailing slash).
2. Add a blank query for each script in `powerbi/power_query/` (Home > Transform data > New source > Blank query > Advanced editor).
3. Close and apply. Mark `dim_date` as a date table, create the relationships listed in `powerbi/model_and_layout.md`.
4. Create an empty `_Measures` table and paste in `powerbi/dax_measures.dax`.
5. Build the 3 pages described in `model_and_layout.md`.
6. Check the unfiltered cards against the values at the bottom of the DAX file (revenue 13,221,498.11; orders 96,478; AOV 137.04; late delivery 8.11%).

To regenerate the model files, load the Olist data into MySQL with the [SQL Business Analysis](../sql-business-analysis) project, then run `sql/01_model_views.sql`.

## Key measures
| Group | Measures |
|---|---|
| Core | Total Revenue, Orders, Items Sold, Customers, Average Order Value, Revenue per Customer |
| Margin (proxy) | Freight Cost, Net Revenue After Freight, Margin After Freight % |
| Time intelligence | Revenue LY, YoY %, PM, MoM %, PQ, QoQ %, 3M Moving Avg, YTD |
| Regional | Revenue Share %, Region Revenue Rank |
| Alerts | Revenue Drop Flag, Largest Regional Decline %, Region With Largest Decline, Decline Callout Text, QoQ Color |
| Operations | Late Delivery %, Avg Delivery Days, Cancellation Rate %, Repeat Customer % |

## Findings
- **Scale:** 13.2M BRL delivered revenue, 96,478 orders, average order value 137 BRL. Southeast generates **65%** of revenue.
- **Growth:** monthly revenue grew from ~112K BRL (Jan 2017) to ~975K (Apr-May 2018), with a Black Friday peak in Nov 2017.
- **Regional drop:** the **North region fell 11.5% quarter over quarter in 2018-Q2** (63.8K to 56.4K BRL), the only region with a drop above 10%. Northeast dipped 2.7%. In the North, the decline came mainly from Para (-6.9K), Amazonas (-2.5K) and Amapa (-2.0K).
- **Margin proxy:** margin after freight is 83.4% overall, lowest in the North (77.3%) and Northeast (78.3%) where freight is a larger share of price.
- **Delivery:** 8.1% of orders arrive late, average delivery takes 12.5 days.

## Excel workbook
`excel/Sales_Performance_Summary.xlsx` holds monthly region data from SQL (blue inputs) and formula-driven sheets: KPI summary, monthly trend with MoM and moving average, and quarterly region view with a drop alert (threshold is an adjustable input, default 10%). The Excel sheets cover Jan 2017 - Aug 2018 only, so their totals (13.18M) are slightly below the all-time figures (13.22M).

## Limitations
- The Power BI report file (.pbix) is not included. The Power Query and DAX code was written and checked against SQL results, but not run inside Power BI Desktop, so test the measures and adjust if needed.
- No product cost in the data, so profit margin cannot be calculated.
- Quarterly views exclude 2018-Q3 because only Jul-Aug exist.
- Historical data from a single marketplace (2016-2018).

## Tech stack
SQL (MySQL), Power BI (Power Query M, DAX), Excel, Python (Pandas, openpyxl, Matplotlib).

## Credits
Data: Olist, Brazilian E-Commerce Public Dataset (CC BY-NC-SA 4.0).

## Author
Your Name · [LinkedIn](https://linkedin.com/in/your-profile) · [GitHub](https://github.com/your-username)
