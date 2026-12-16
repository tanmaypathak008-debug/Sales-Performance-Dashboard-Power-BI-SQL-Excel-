import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import CellIsRule
from openpyxl.chart import LineChart, Reference
from openpyxl.utils import get_column_letter as L

agg = pd.read_csv("data/region_month_agg.csv")
regions = ["Southeast", "South", "Northeast", "Central-West", "North"]
months = sorted(agg.ym.unique())
quarters = ["2017-Q1","2017-Q2","2017-Q3","2017-Q4","2018-Q1","2018-Q2"]

F = "Arial"
base = Font(name=F, size=10); bold = Font(name=F, size=10, bold=True)
blue = Font(name=F, size=10, color="0000FF"); hdr = Font(name=F, size=10, bold=True, color="FFFFFF")
hfill = PatternFill("solid", start_color="1F4E79"); yfill = PatternFill("solid", start_color="FFFF00")
tot = PatternFill("solid", start_color="DDEBF7")
thin = Side(style="thin", color="BBBBBB"); box = Border(top=thin, bottom=thin, left=thin, right=thin)
GBP = '#,##0;(#,##0);"-"'; PCT = '0.0%;(0.0%);"-"'

def header(ws, row, labels, col=1):
    for i, t in enumerate(labels):
        c = ws.cell(row=row, column=col+i, value=t); c.font = hdr; c.fill = hfill
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True); c.border = box

wb = Workbook()

# ---------------- Read Me
ws = wb.active; ws.title = "Read Me"
rows = [
 ("Sales Performance Dashboard: Excel summary", True),
 ("Source: Olist Brazilian E-Commerce dataset (CC BY-NC-SA 4.0), delivered orders only. Aggregated from the SQL view fact_sales.", False),
 ("Period: Jan 2017 - Aug 2018 (earlier and later months are too sparse). Currency: BRL. Revenue = item price, freight excluded.", False),
 ("", False),
 ("Sheets", True),
 ("Data: monthly revenue, freight and orders by Brazilian region (inputs from SQL, blue text).", False),
 ("Monthly Trend: total revenue, MoM growth and 3-month moving average (formulas).", False),
 ("Region Quarterly: revenue by quarter, QoQ % change and drop alerts (formulas).", False),
 ("KPI Summary: revenue, share, AOV and margin-after-freight by region (formulas).", False),
 ("", False),
 ("Assumptions and caveats", True),
 ("1. The dataset has no product cost, so 'Margin after freight' = (revenue - freight) / revenue is a PROXY, not true profit margin.", False),
 ("2. Drop alert threshold is an input on 'Region Quarterly' (cell B24, yellow). Default 10%.", False),
 ("3. 2018-Q3 is excluded from quarterly views because it only contains Jul-Aug.", False),
 ("", False),
 ("Colour legend: blue text = hardcoded input from SQL; black = formula; yellow fill = assumption you can change.", False),
]
for i, (t, b) in enumerate(rows, 1):
    c = ws.cell(row=i, column=1, value=t); c.font = Font(name=F, size=14 if i == 1 else 10, bold=b)
ws.column_dimensions["A"].width = 130

# ---------------- Data
wd = wb.create_sheet("Data")
header(wd, 1, ["Region", "Month", "Quarter", "Revenue (BRL)", "Freight (BRL)", "Orders"])
r = 2
for reg in regions:
    for m in months:
        row = agg[(agg.region == reg) & (agg.ym == m)].iloc[0]
        wd.cell(row=r, column=1, value=reg).font = blue
        wd.cell(row=r, column=2, value=m).font = blue
        wd.cell(row=r, column=3, value=f'=LEFT(B{r},4)&"-Q"&ROUNDUP(VALUE(RIGHT(B{r},2))/3,0)').font = base
        for col, key in [(4, "revenue"), (5, "freight"), (6, "orders")]:
            c = wd.cell(row=r, column=col, value=float(row[key]) if key != "orders" else int(row[key])); c.font = blue
            c.number_format = '#,##0.00' if key != "orders" else '#,##0'
        r += 1
last = r - 1
for col, w in zip("ABCDEF", [16, 10, 10, 16, 16, 10]): wd.column_dimensions[col].width = w
wd.freeze_panes = "A2"
R = lambda col: f"Data!${col}$2:${col}${last}"

# ---------------- Monthly Trend
wm = wb.create_sheet("Monthly Trend")
header(wm, 1, ["Month", "Revenue (BRL)", "Orders", "Avg order value (BRL)", "MoM growth %", "3-month moving avg (BRL)"])
for i, m in enumerate(months):
    rr = i + 2
    wm.cell(row=rr, column=1, value=m).font = blue
    wm.cell(row=rr, column=2, value=f"=SUMIFS({R('D')},{R('B')},A{rr})").number_format = GBP
    wm.cell(row=rr, column=3, value=f"=SUMIFS({R('F')},{R('B')},A{rr})").number_format = '#,##0'
    wm.cell(row=rr, column=4, value=f"=IF(C{rr}=0,0,B{rr}/C{rr})").number_format = '#,##0.00'
    wm.cell(row=rr, column=5, value=(f"=IF(B{rr-1}=0,\"\",B{rr}/B{rr-1}-1)" if i > 0 else "")).number_format = PCT
    wm.cell(row=rr, column=6, value=(f"=AVERAGE(B{rr-2}:B{rr})" if i >= 2 else "")).number_format = GBP
    for cc in range(2, 7): wm.cell(row=rr, column=cc).font = base
lm = len(months) + 1
for col, w in zip("ABCDEF", [12, 16, 10, 18, 14, 22]): wm.column_dimensions[col].width = w
wm.freeze_panes = "A2"
ch = LineChart(); ch.title = "Monthly revenue and 3-month moving average (BRL)"; ch.height = 8; ch.width = 20
ch.add_data(Reference(wm, min_col=2, min_row=1, max_row=lm), titles_from_data=True)
ch.add_data(Reference(wm, min_col=6, min_row=1, max_row=lm), titles_from_data=True)
ch.set_categories(Reference(wm, min_col=1, min_row=2, max_row=lm))
ch.roundedCorners = False; ch.legend.overlay = False; ch.title.overlay = False
ch.x_axis.delete = False; ch.y_axis.delete = False; ch.y_axis.numFmt = '#,##0'; ch.legend.position = "b"
wm.add_chart(ch, "H2")

# ---------------- Region Quarterly
wq = wb.create_sheet("Region Quarterly")
wq["A1"] = "Revenue by region and quarter (BRL)"; wq["A1"].font = Font(name=F, size=12, bold=True)
header(wq, 3, ["Region"] + quarters)
for i, reg in enumerate(regions):
    rr = 4 + i
    wq.cell(row=rr, column=1, value=reg).font = base
    for j, q in enumerate(quarters):
        c = wq.cell(row=rr, column=2 + j, value=f"=SUMIFS({R('D')},{R('A')},$A{rr},{R('C')},{L(2+j)}$3)")
        c.number_format = GBP; c.font = base
wq.cell(row=9, column=1, value="Total").font = bold
for j in range(len(quarters)):
    c = wq.cell(row=9, column=2 + j, value=f"=SUM({L(2+j)}4:{L(2+j)}8)"); c.number_format = GBP; c.font = bold; c.fill = tot
wq["A9"].fill = tot

wq["A11"] = "Quarter-over-quarter change %"; wq["A11"].font = Font(name=F, size=12, bold=True)
header(wq, 12, ["Region"] + quarters[1:] + ["Largest QoQ drop", "Alert"])
for i, reg in enumerate(regions + ["Total"]):
    rr = 13 + i; src = 4 + i
    wq.cell(row=rr, column=1, value=f"=A{src}").font = bold if reg == "Total" else base
    for j in range(1, len(quarters)):
        c = wq.cell(row=rr, column=1 + j, value=f'=IF({L(1+j)}{src}=0,"",{L(2+j)}{src}/{L(1+j)}{src}-1)')
        c.number_format = PCT; c.font = base
    mn = wq.cell(row=rr, column=7, value=f"=MIN(B{rr}:F{rr})"); mn.number_format = PCT; mn.font = base
    al = wq.cell(row=rr, column=8, value=f'=IF(G{rr}<=-$B$24,"DROP >= "&TEXT($B$24,"0%"),"OK")'); al.font = base
red = PatternFill("solid", start_color="F8CBAD", end_color="F8CBAD")
wq.conditional_formatting.add("B13:G18", CellIsRule(operator="lessThanOrEqual", formula=["-$B$24"], fill=red))

wq["A24"] = "Drop alert threshold"; wq["A24"].font = base
wq["B24"] = 0.10; wq["B24"].font = blue; wq["B24"].fill = yfill; wq["B24"].number_format = "0%"
wq["C24"] = "Assumption: a quarter counts as a 'drop' when revenue falls by at least this much vs the prior quarter."; wq["C24"].font = Font(name=F, size=9, italic=True)
wq["A26"] = "Note: 2018-Q3 excluded (only Jul-Aug available). Revenue = item price on delivered orders."; wq["A26"].font = Font(name=F, size=9, italic=True)
wq.column_dimensions["A"].width = 24
for c in "BCDEFGH": wq.column_dimensions[c].width = 16
ch2 = LineChart(); ch2.title = "QoQ revenue change % by region"; ch2.height = 8.5; ch2.width = 20
ch2.add_data(Reference(wq, min_col=1, max_col=6, min_row=13, max_row=17), from_rows=True, titles_from_data=True)
ch2.set_categories(Reference(wq, min_col=2, max_col=6, min_row=12))
ch2.roundedCorners = False; ch2.legend.overlay = False; ch2.title.overlay = False
ch2.x_axis.delete = False; ch2.y_axis.delete = False; ch2.y_axis.numFmt = '0%'; ch2.legend.position = "b"
wq.add_chart(ch2, "A28")

# ---------------- KPI Summary
wk = wb.create_sheet("KPI Summary")
wk["A1"] = "KPI summary by region (Jan 2017 - Aug 2018, delivered orders)"; wk["A1"].font = Font(name=F, size=12, bold=True)
header(wk, 3, ["Region", "Revenue (BRL)", "Freight (BRL)", "Orders", "Revenue share %", "Avg order value (BRL)", "Margin after freight % (proxy)"])
for i, reg in enumerate(regions):
    rr = 4 + i
    wk.cell(row=rr, column=1, value=reg).font = base
    wk.cell(row=rr, column=2, value=f"=SUMIFS({R('D')},{R('A')},$A{rr})").number_format = GBP
    wk.cell(row=rr, column=3, value=f"=SUMIFS({R('E')},{R('A')},$A{rr})").number_format = GBP
    wk.cell(row=rr, column=4, value=f"=SUMIFS({R('F')},{R('A')},$A{rr})").number_format = '#,##0'
    wk.cell(row=rr, column=5, value=f"=B{rr}/$B$9").number_format = PCT
    wk.cell(row=rr, column=6, value=f"=IF(D{rr}=0,0,B{rr}/D{rr})").number_format = '#,##0.00'
    wk.cell(row=rr, column=7, value=f"=IF(B{rr}=0,0,(B{rr}-C{rr})/B{rr})").number_format = PCT
    for cc in range(2, 8): wk.cell(row=rr, column=cc).font = base
wk.cell(row=9, column=1, value="Total").font = bold
for col, f, nf in [(2, "=SUM(B4:B8)", GBP), (3, "=SUM(C4:C8)", GBP), (4, "=SUM(D4:D8)", '#,##0'), (5, "=SUM(E4:E8)", PCT),
                   (6, "=IF(D9=0,0,B9/D9)", '#,##0.00'), (7, "=IF(B9=0,0,(B9-C9)/B9)", PCT)]:
    c = wk.cell(row=9, column=col, value=f); c.number_format = nf; c.font = bold; c.fill = tot
wk["A9"].fill = tot
wk["A11"] = "Margin after freight is a proxy: the dataset has no product cost, so true profit margin cannot be calculated."
wk["A11"].font = Font(name=F, size=9, italic=True)
wk.column_dimensions["A"].width = 16
for c in "BCDEFG": wk.column_dimensions[c].width = 20
wk.row_dimensions[3].height = 32

wb.move_sheet("KPI Summary", offset=-3)
wb.save("Sales_Performance_Summary.xlsx")
print("saved", wb.sheetnames, "data rows", last - 1)
