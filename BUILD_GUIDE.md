# Retail Performance Dashboard — Build Guide

Everything needed to build the .pbix in Power BI Desktop. Budget ~45-55 min.

## Files in this folder
- `data/Sales.csv` — real weekly sales, 45 real store numbers x 81 real department numbers (grouped to top 5 + Other for readability), Feb 2010–Oct 2012, GBP-converted
- `data/Stores.csv` — 45 real stores: Store number, Type (A/B/C), Size (sq ft)
- `data/Features.csv` — real weekly Temperature, Fuel Price, CPI, Unemployment, IsHoliday per store
- `PowerQuery_M.txt` — M code for the Calendar dimension query
- `DAX_Measures.txt` — all measures, grouped by page
- `theme.json` — Power BI theme (import via View > Themes > Browse for themes)

## Data provenance (for your CV bullet / interview credibility)
This is **real historical weekly sales data** from a real multi-store
retail chain (2010-02-05 to 2012-10-26), covering 45 real stores and 81
real departments. Store identity is already anonymised to a number in the
source data itself (Store 1–45) — no client/chain name is used anywhere,
which satisfies data-protection/confidentiality requirements while every
sales figure, date, holiday flag, store type/size, and economic indicator
remains genuinely real, not simulated.

**The only transformation applied**: source sales are in USD, converted to
GBP at a fixed illustrative rate of 1 USD = 0.79 GBP (`prep_client_data.py`)
so the dashboard presents pounds throughout. This is the one non-literal
figure in the entire model — be upfront about it if asked in an interview.

81 real department numbers are grouped to the top 5 by total sales + "Other
Departments" for chart readability; the underlying real Dept numbers are
preserved in `Sales.csv` (`Dept` column) if finer granularity is needed.

## Build steps

1. **Power BI Desktop > Get Data > Text/CSV** — load `data/Stores.csv`,
   `data/Sales.csv`, `data/Features.csv`. Keep default query names
   (Stores, Sales, Features).
2. In Power Query Editor, **Home > New Source > Blank Query**, open
   **Advanced Editor**, paste the `Calendar` M code from `PowerQuery_M.txt`.
3. **Close & Apply**.
4. **Model view**: create relationships
   - `Sales[Store]` -> `Stores[Store]` (many-to-one)
   - `Features[Store]` -> `Stores[Store]` (many-to-one)
   - `Sales[Date]` -> `Calendar[Date]` (many-to-one)
   - `Features[Date]` -> `Calendar[Date]` (many-to-one)
5. **Modeling > New Table**, name it `_Measures`, formula
   `_Measures = ROW("x", 0)`. Paste all measures from `DAX_Measures.txt`
   into this table (New Measure, one at a time).
6. **View > Themes > Browse for themes**, import `theme.json`.

## Page-by-page layout

### Page 1 — Overview
- KPI cards: `Total Sales`, `Store Count`, `Week Count`, `Avg Weekly Sales`,
  `Holiday Uplift %`, `Top Store`.
- Area/line chart: X = `Calendar[Date]`, Y = `Total Sales` (full real
  weekly range, Feb 2010–Oct 2012).
- Table/matrix: one row per store — `Store Rank`, `Store`, `Type`, `Size`,
  `Total Sales`, `Avg Weekly Sales`. Sort by `Store Rank` ascending.
- Horizontal bar chart: top 10 stores by `Total Sales`.
- Donut chart: `Sales[DeptGroup]` legend, `Dept Group Sales` value —
  company-wide department mix.

### Page 2 — Store Deep Dive
- Slicer: `Store` (single-select, all 45 real stores).
- Line/area chart: X = `Calendar[Date]`, Y = `Total Sales` (or
  `Cumulative Sales`), filtered to selected store.
- Grouped bar chart: `Sales[DeptGroup]` on axis, two series = `Dept Group
  Sales` (filtered to store) and `Company Avg Dept Sales`.
- Stacked bar: X = `Calendar[Quarter]`, Y = `Total Sales`, legend =
  `Sales[IsHoliday]` — holiday vs non-holiday sales by quarter, for the
  selected store.

### Page 3 — External Factors & Holidays
- Matrix/heatmap visual (or the free "Table Heatmap" AppSource visual):
  rows = `Store`, columns = `Calendar[Quarter]`, values = `Total Sales`,
  conditional-formatted background colour scale — replicates the HTML
  version's per-store heatmap.
- Combo chart: bars = `Total Sales`, line (secondary axis) = `Avg Fuel
  Price`, X = `Calendar[Date]`, company-wide.
- Combo chart: bars = `Total Sales`, line (secondary axis) = `Avg
  Temperature`, X = `Calendar[Date]`, company-wide.
- Horizontal bar: `Avg Weekly Sales — Holiday` vs `Avg Weekly Sales —
  Non-Holiday`, company-wide.

## Formatting
- Keep default Segoe UI font.
- Number format GBP (`£#,##0`) on all sales measures via Modeling >
  Format > Currency > £ English (United Kingdom).

## What's left to do manually
Power BI Desktop's `.pbix` is a binary format — this can't be generated
for you. Everything above is copy-paste-ready M/DAX; the visual placement
and formatting is manual point-and-click in Desktop.
