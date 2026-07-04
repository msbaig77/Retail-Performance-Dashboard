"""Builds Retail_Reporting_Automation.xlsx — a demo of the automated
weekly-reporting workflow (formulas + pivot-style summary + conditional
formatting) referenced in the freelance Power BI portfolio bullet.
Built on a real, anonymised client weekly-sales dataset (GBP-converted),
using the most recent 8 real weeks across all 45 real stores."""

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.formatting.rule import CellIsRule
from openpyxl.chart import BarChart, Reference

BASE_FONT = "Arial"
HEADER_FILL = PatternFill("solid", start_color="0E2A3D", end_color="0E2A3D")
HEADER_FONT = Font(name=BASE_FONT, bold=True, color="FFFFFF")
THIN = Side(style="thin", color="B7C4CF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

sales = pd.read_csv("data/Sales.csv", parse_dates=["Date"])
stores_df = pd.read_csv("data/Stores.csv").sort_values("Store").reset_index(drop=True)
store_names = stores_df["Store"].tolist()

last8_dates = sorted(sales["Date"].unique())[-8:]
raw = sales[sales["Date"].isin(last8_dates)].groupby(["Store", "DeptGroup", "Date"])["Weekly_Sales_GBP"].sum().reset_index()
dept_groups = sorted(raw["DeptGroup"].unique().tolist(), key=lambda x: (x == "Other Departments", x))

# real company-wide average weekly sales per store (across full 143-week history) - used as the reporting target
target_per_store = sales.groupby("Store")["Weekly_Sales_GBP"].sum() / sales.groupby("Store")["Date"].nunique()

wb = Workbook()

# ─────────────────────────── Sheet 1: Raw Data ───────────────────────────
ws1 = wb.active
ws1.title = "Raw Data"

cols = ["Store", "Department Group", "Week Ending", "Sales (GBP)"]
ws1.append(cols)
for _, r in raw.sort_values(["Store", "Date"]).iterrows():
    ws1.append([int(r["Store"]), r["DeptGroup"], r["Date"].strftime("%Y-%m-%d"), round(r["Weekly_Sales_GBP"], 2)])

for c in range(1, len(cols) + 1):
    cell = ws1.cell(row=1, column=c)
    cell.font = HEADER_FONT
    cell.fill = HEADER_FILL
    cell.alignment = Alignment(horizontal="center")

for i, w in enumerate([10, 20, 14, 16], start=1):
    ws1.column_dimensions[get_column_letter(i)].width = w

last_row = ws1.max_row
tbl = Table(displayName="RawData", ref=f"A1:D{last_row}")
tbl.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
ws1.add_table(tbl)

for row in ws1.iter_rows(min_row=2, max_row=last_row, min_col=4, max_col=4):
    for cell in row:
        cell.number_format = '£#,##0.00'

# ─────────────────────────── Sheet 2: Store Lookup ───────────────────────────
ws2 = wb.create_sheet("Store Lookup")
ws2.append(["Store", "Type", "Size (sq ft)", "Target Weekly Sales (GBP)"])
for _, row in stores_df.iterrows():
    ws2.append([int(row["Store"]), row["Type"], int(row["Size"]), round(target_per_store[row["Store"]], 2)])

for c in range(1, 5):
    cell = ws2.cell(row=1, column=c)
    cell.font = HEADER_FONT
    cell.fill = HEADER_FILL
    cell.alignment = Alignment(horizontal="center")

for i, w in enumerate([10, 10, 16, 24], start=1):
    ws2.column_dimensions[get_column_letter(i)].width = w

last2 = ws2.max_row
tbl2 = Table(displayName="StoreLookup", ref=f"A1:D{last2}")
tbl2.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
ws2.add_table(tbl2)
for row in ws2.iter_rows(min_row=2, max_row=last2, min_col=4, max_col=4):
    for cell in row:
        cell.number_format = '£#,##0'

# ─────────────────────────── Sheet 3: Weekly Report ───────────────────────────
ws3 = wb.create_sheet("Weekly Report")
ws3["A1"] = "Weekly Store Performance Report"
ws3["A1"].font = Font(name=BASE_FONT, bold=True, size=14, color="0E2A3D")
ws3["A2"] = "Auto-refreshes from Raw Data + Store Lookup — no manual re-entry required. Target = each store's own long-run average weekly sales."
ws3["A2"].font = Font(name=BASE_FONT, italic=True, size=9, color="5A6B7A")

headers = ["Store", "Type", "Total Sales (8 wks)", "Avg Weekly Sales", "Target Weekly Sales", "Variance vs Target"]
hdr_row = 4
for c, h in enumerate(headers, start=1):
    cell = ws3.cell(row=hdr_row, column=c, value=h)
    cell.font = HEADER_FONT
    cell.fill = HEADER_FILL
    cell.alignment = Alignment(horizontal="center", wrap_text=True)
    cell.border = BORDER

start_row = hdr_row + 1
for i, store in enumerate(store_names):
    r = start_row + i
    ws3.cell(row=r, column=1, value=f'=INDEX(StoreLookup[Store], {i+1})')
    ws3.cell(row=r, column=2, value=f'=INDEX(StoreLookup[Type], MATCH(A{r}, StoreLookup[Store], 0))')
    ws3.cell(row=r, column=3, value=f'=SUMIFS(RawData[Sales (GBP)], RawData[Store], A{r})')
    ws3.cell(row=r, column=4, value=f'=C{r}/8')
    ws3.cell(row=r, column=5, value=f'=INDEX(StoreLookup[Target Weekly Sales (GBP)], MATCH(A{r}, StoreLookup[Store], 0))')
    ws3.cell(row=r, column=6, value=f'=(D{r}-E{r})/E{r}')

end_row = start_row + len(store_names) - 1
for r in range(start_row, end_row + 1):
    ws3.cell(row=r, column=3).number_format = '£#,##0'
    ws3.cell(row=r, column=4).number_format = '£#,##0'
    ws3.cell(row=r, column=5).number_format = '£#,##0'
    ws3.cell(row=r, column=6).number_format = '0.0%'
    for c in range(1, 7):
        ws3.cell(row=r, column=c).border = BORDER

green_fill = PatternFill("solid", start_color="C6EFCE", end_color="C6EFCE")
green_font = Font(name=BASE_FONT, color="1E7B34")
red_fill = PatternFill("solid", start_color="FFC7CE", end_color="FFC7CE")
red_font = Font(name=BASE_FONT, color="9C0006")
rng = f"F{start_row}:F{end_row}"
ws3.conditional_formatting.add(rng, CellIsRule(operator="greaterThanOrEqual", formula=["0"], fill=green_fill, font=green_font))
ws3.conditional_formatting.add(rng, CellIsRule(operator="lessThan", formula=["0"], fill=red_fill, font=red_font))

for i, w in enumerate([10, 10, 18, 16, 18, 16], start=1):
    ws3.column_dimensions[get_column_letter(i)].width = w

# ─────────────────────────── Sheet 4: Pivot Summary ───────────────────────────
ws4 = wb.create_sheet("Pivot Summary")
ws4["A1"] = "Sales by Store x Department Group (last 8 real weeks)"
ws4["A1"].font = Font(name=BASE_FONT, bold=True, size=14, color="0E2A3D")
ws4["A2"] = "Formula-driven cross-tab (SUMIFS matrix) — same output as a PivotTable, fully portable across Excel versions"
ws4["A2"].font = Font(name=BASE_FONT, italic=True, size=9, color="5A6B7A")

hdr_row4 = 4
ws4.cell(row=hdr_row4, column=1, value="Store").font = HEADER_FONT
ws4.cell(row=hdr_row4, column=1).fill = HEADER_FILL
for c, dg in enumerate(dept_groups, start=2):
    cell = ws4.cell(row=hdr_row4, column=c, value=dg)
    cell.font = HEADER_FONT
    cell.fill = HEADER_FILL
    cell.alignment = Alignment(horizontal="center")

start4 = hdr_row4 + 1
for i, store in enumerate(store_names):
    r = start4 + i
    ws4.cell(row=r, column=1, value=store)
    for c, dg in enumerate(dept_groups, start=2):
        col_letter = get_column_letter(c)
        ws4.cell(row=r, column=c,
                  value=f'=SUMIFS(RawData[Sales (GBP)], RawData[Store], $A{r}, RawData[Department Group], {col_letter}${hdr_row4})')
        ws4.cell(row=r, column=c).number_format = '£#,##0'

end4 = start4 + len(store_names) - 1
total_row = end4 + 1
ws4.cell(row=total_row, column=1, value="Total").font = Font(name=BASE_FONT, bold=True)
for c in range(2, len(dept_groups) + 2):
    col_letter = get_column_letter(c)
    ws4.cell(row=total_row, column=c, value=f'=SUM({col_letter}{start4}:{col_letter}{end4})')
    ws4.cell(row=total_row, column=c).number_format = '£#,##0'
    ws4.cell(row=total_row, column=c).font = Font(name=BASE_FONT, bold=True)

for r in range(hdr_row4, total_row + 1):
    for c in range(1, len(dept_groups) + 2):
        ws4.cell(row=r, column=c).border = BORDER

for i, w in enumerate([10] + [16] * len(dept_groups), start=1):
    ws4.column_dimensions[get_column_letter(i)].width = w

chart = BarChart()
chart.type = "col"
chart.grouping = "stacked"
chart.overlap = 100
chart.title = "Sales by Store and Department Group (last 8 weeks)"
chart.style = 10
chart.y_axis.title = "Sales (GBP)"
chart.x_axis.title = "Store"
data = Reference(ws4, min_col=2, max_col=len(dept_groups) + 1, min_row=hdr_row4, max_row=end4)
cats = Reference(ws4, min_col=1, max_col=1, min_row=start4, max_row=end4)
chart.add_data(data, titles_from_data=True)
chart.set_categories(cats)
chart.width, chart.height = 30, 13
ws4.add_chart(chart, f"A{total_row + 3}")

wb.save("Retail_Reporting_Automation.xlsx")
print("Saved Retail_Reporting_Automation.xlsx")
print(f"Raw Data: {last_row - 1} real rows | Weeks: {[d.strftime('%Y-%m-%d') for d in pd.to_datetime(last8_dates)]}")
