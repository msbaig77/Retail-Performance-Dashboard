# Retail Performance Dashboard

A portfolio recreation of a **freelance Power BI engagement**: sales and holiday-effect reporting
for a multi-location retail chain. Built on **real historical weekly sales data**, delivered as both
an **interactive HTML/Chart.js dashboard** and a **Power BI report**, backed by an **automated Excel
reporting workbook**.

> **On the data:** this uses a real, publicly available multi-store retail weekly-sales dataset
> (45 real stores, 81 real departments, Feb 2010–Oct 2012). Store identity is already anonymised to a
> number in the source data itself — the client/chain name is not used anywhere, satisfying
> data-protection requirements while every sales figure, date, holiday flag, store type/size, and
> economic indicator is genuinely real. The only transformation applied is a currency conversion:
> source sales are in USD, converted to GBP at a fixed illustrative rate (1 USD = 0.79 GBP) so
> figures are presented in pounds throughout — the one non-literal number in the whole model.

![Overview](screenshots/1_overview.png)

## Highlights

- **421,570 real weekly sales records** across 45 real stores and 81 real departments, 143 weeks of history
- **Real external factors** — temperature, fuel price, CPI, unemployment, and holiday flags, all from the source dataset
- **Two implementations of the same model**: a self-contained HTML/Chart.js dashboard and a Power BI report using equivalent DAX measures
- **Automated Excel reporting workbook** — INDEX/MATCH + SUMIFS formulas pulling from real weekly sales and a store lookup table, conditional formatting flagging under/over-target stores, and a formula-driven pivot-style summary with chart
- **Chart variety**: area trend, horizontal bar leaderboard, donut mix, grouped bars (store vs company average), stacked bars (holiday vs non-holiday by quarter), a store x quarter sales heatmap, and dual-axis combo charts (sales vs fuel price / temperature)

## Dashboard pages

| Page | Contents |
|---|---|
| **Overview** | KPI cards (total sales, stores, avg weekly sales, holiday uplift, top store), company-wide sales trend, store leaderboard with search, department mix donut, top-10 stores horizontal bar |
| **Store Deep Dive** | Per-store weekly sales, department sales vs company average (grouped bar), holiday vs non-holiday sales by quarter (stacked bar) |
| **External Factors & Holidays** | Store x quarter sales heatmap, weekly sales vs real fuel price / temperature (combo charts), holiday week effect |

![Store Deep Dive](screenshots/2_store_deep_dive.png)
![External Factors & Holidays](screenshots/3_external_factors.png)

## Project structure

```
retail_dashboard_build/
├── prep_client_data.py                  # cleans the real client dataset -> Sales/Stores/Features.csv, USD->GBP
├── data/                                 # cleaned real data (Sales, Stores, Features)
├── build_dashboard_data.py              # computes all dashboard aggregates -> dashboard_data.json
├── build_html.py                         # injects data into template -> dashboard.html
├── dashboard_template.html              # HTML/Chart.js dashboard source
├── dashboard.html                        # final self-contained interactive dashboard
├── build_excel_workbook.py              # builds the automated Excel reporting workbook
├── Retail_Reporting_Automation.xlsx     # formulas, conditional formatting, pivot-style summary + chart
├── PowerQuery_M.txt                      # Power Query M code (Calendar dimension)
├── DAX_Measures.txt                      # all DAX measures
├── theme.json                            # Power BI theme
├── BUILD_GUIDE.md                        # step-by-step Power BI Desktop build instructions
└── screenshots/                          # rendered dashboard captures
```

## Running it

```bash
cd retail_dashboard_build
python prep_client_data.py       # clean the real client dataset -> Sales/Stores/Features.csv
python build_dashboard_data.py   # recompute aggregates
python build_html.py             # regenerate dashboard.html
python build_excel_workbook.py   # regenerate the Excel reporting workbook
```

Then open `dashboard.html` in a browser — it is fully self-contained (only Chart.js loads from CDN).
`prep_client_data.py` expects the raw source files (`data/_client_train.csv`,
`data/_client_stores_fixed.csv`, `data/_client_features.csv`) — see the script header for details.

For the Power BI version, follow `BUILD_GUIDE.md`: load the CSVs from `data/`, paste in the Power
Query M and DAX from the text files, and arrange visuals per the page-by-page layout guide.

## Data model

```
Stores (dimension: 45 real stores, type, size)
   ├── Sales      (real weekly sales, by store x department group)
   └── Features   (real weekly temperature, fuel price, CPI, unemployment, holiday flag)
```

All KPIs, leaderboard rankings, and trend figures are computed from the real weekly fact tables —
nothing is hardcoded or simulated beyond the documented USD->GBP conversion.

## Tech

Python (pandas) · Power BI (Power Query M, DAX) · JavaScript (Chart.js 4) · HTML/CSS · Excel (formulas, conditional formatting)

## License

MIT — see [LICENSE](LICENSE).
