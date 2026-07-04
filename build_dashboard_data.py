"""
Computes all dashboard aggregates from the real, cleaned client weekly-sales
data (data/Sales.csv, data/Stores.csv, data/Features.csv) and writes
dashboard_data.json for the HTML/Chart.js version. Mirrors the same DAX logic
used in the Power BI version.

Figures are real historical weekly sales (converted USD -> GBP, see
prep_client_data.py) across 45 real store numbers and 81 real department
numbers - no synthetic/simulated data.
"""

import json
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent / "data"

sales = pd.read_csv(BASE / "Sales.csv", parse_dates=["Date"])
stores = pd.read_csv(BASE / "Stores.csv")
features = pd.read_csv(BASE / "Features.csv", parse_dates=["Date"])
sales["IsHoliday"] = sales["IsHoliday"].astype(str).str.upper() == "TRUE"
features["IsHoliday"] = features["IsHoliday"].astype(str).str.upper() == "TRUE"

STORE_LIST = sorted(stores["Store"].unique().tolist())
out = {"stores": [str(s) for s in STORE_LIST], "data": {}}

# --- Company-wide KPIs ---
total_sales = sales["Weekly_Sales_GBP"].sum()
weeks = sorted(sales["Date"].unique())
n_weeks = len(weeks)
holiday_avg = sales[sales.IsHoliday]["Weekly_Sales_GBP"].sum() / sales[sales.IsHoliday]["Date"].nunique()
normal_avg = sales[~sales.IsHoliday]["Weekly_Sales_GBP"].sum() / sales[~sales.IsHoliday]["Date"].nunique()
holiday_uplift = round((holiday_avg / normal_avg - 1) * 100, 1)

store_totals = sales.groupby("Store")["Weekly_Sales_GBP"].sum().sort_values(ascending=False)
top_store = int(store_totals.index[0])

out["kpi"] = {
    "totalSales": round(total_sales, 0),
    "storeCount": len(STORE_LIST),
    "weekCount": n_weeks,
    "avgWeeklyPerStore": round(total_sales / n_weeks / len(STORE_LIST), 0),
    "holidayUplift": holiday_uplift,
    "topStore": top_store,
    "dateRange": [str(pd.Timestamp(weeks[0]).date()), str(pd.Timestamp(weeks[-1]).date())],
}

# --- Company-wide weekly sales trend ---
weekly_trend = sales.groupby("Date")["Weekly_Sales_GBP"].sum().reset_index().sort_values("Date")
out["salesTrend"] = {
    "dates": weekly_trend["Date"].dt.strftime("%Y-%m-%d").tolist(),
    "sales": weekly_trend["Weekly_Sales_GBP"].round(0).tolist(),
}

# --- Store leaderboard ---
leaderboard = []
for store in STORE_LIST:
    s = sales[sales.Store == store]
    meta = stores.loc[stores.Store == store].iloc[0]
    leaderboard.append({
        "Store": str(store),
        "Type": meta["Type"],
        "Size": int(meta["Size"]),
        "TotalSales": round(s["Weekly_Sales_GBP"].sum(), 0),
        "AvgWeeklySales": round(s["Weekly_Sales_GBP"].sum() / s["Date"].nunique(), 0),
    })
leaderboard.sort(key=lambda r: r["TotalSales"], reverse=True)
for i, r in enumerate(leaderboard):
    r["Rank"] = i + 1
out["leaderboard"] = leaderboard

# --- Top 10 stores horizontal bar ---
top10 = leaderboard[:10]
out["top10"] = {"stores": [r["Store"] for r in top10], "sales": [r["TotalSales"] for r in top10]}

# --- Company-wide department mix (top 5 real depts + Other) ---
dept_mix = sales.groupby("DeptGroup")["Weekly_Sales_GBP"].sum().sort_values(ascending=False)
out["deptMix"] = {"labels": dept_mix.index.tolist(), "values": dept_mix.round(0).tolist()}

# --- Store x Quarter heatmap (total sales) ---
sales["Quarter"] = sales["Date"].dt.to_period("Q").astype(str)
quarters = sorted(sales["Quarter"].unique().tolist())
heat = sales.groupby(["Store", "Quarter"])["Weekly_Sales_GBP"].sum().unstack(fill_value=0)
heatmap = {"quarters": quarters, "stores": [str(s) for s in STORE_LIST],
           "matrix": [[round(heat.loc[s, q], 0) if s in heat.index and q in heat.columns else 0
                       for q in quarters] for s in STORE_LIST]}
out["heatmap"] = heatmap

# --- Holiday vs non-holiday avg weekly sales (company-wide) ---
out["holidayCompare"] = {"labels": ["Non-Holiday Week", "Holiday Week"],
                          "values": [round(normal_avg, 0), round(holiday_avg, 0)]}

# --- Real external factors vs weekly sales (company-wide, from Features.csv) ---
feat_wk = features.groupby("Date").agg(Temperature=("Temperature", "mean"),
                                        FuelPrice=("Fuel_Price", "mean"),
                                        CPI=("CPI", "mean"),
                                        Unemployment=("Unemployment", "mean")).reset_index().sort_values("Date")
merged = pd.merge(weekly_trend, feat_wk, on="Date", how="inner")
out["externalFactors"] = {
    "dates": merged["Date"].dt.strftime("%Y-%m-%d").tolist(),
    "sales": merged["Weekly_Sales_GBP"].round(0).tolist(),
    "temperature": merged["Temperature"].round(1).tolist(),
    "fuelPrice": merged["FuelPrice"].round(3).tolist(),
    "cpi": merged["CPI"].round(2).tolist(),
    "unemployment": merged["Unemployment"].round(2).tolist(),
}

# --- Per-store deep dive ---
store_detail = {}
for store in STORE_LIST:
    s = sales[sales.Store == store]
    weekly_s = s.groupby("Date")["Weekly_Sales_GBP"].sum().reset_index().sort_values("Date")

    dept_s = s.groupby("DeptGroup")["Weekly_Sales_GBP"].sum()
    dept_company_avg = sales.groupby("DeptGroup")["Weekly_Sales_GBP"].sum() / len(STORE_LIST)
    dept_labels = dept_mix.index.tolist()

    s["Quarter"] = s["Date"].dt.to_period("Q").astype(str)
    q_holiday = s.groupby(["Quarter", "IsHoliday"])["Weekly_Sales_GBP"].sum().unstack(fill_value=0)
    q_holiday = q_holiday.reindex(columns=[False, True], fill_value=0)

    store_detail[str(store)] = {
        "weeklySales": {"dates": weekly_s["Date"].dt.strftime("%Y-%m-%d").tolist(),
                        "sales": weekly_s["Weekly_Sales_GBP"].round(0).tolist()},
        "deptCompare": {"labels": dept_labels,
                        "store": [round(dept_s.get(d, 0), 0) for d in dept_labels],
                        "companyAvg": [round(dept_company_avg.get(d, 0), 0) for d in dept_labels]},
        "quarterHoliday": {"quarters": q_holiday.index.tolist(),
                            "nonHoliday": q_holiday[False].round(0).tolist(),
                            "holiday": q_holiday[True].round(0).tolist()},
    }
out["storeDetail"] = store_detail

with open(Path(__file__).resolve().parent / "dashboard_data.json", "w") as f:
    json.dump(out, f)

print(f"Wrote dashboard_data.json — total sales £{total_sales:,.0f} across {len(STORE_LIST)} real stores")
print(f"Top store: Store {top_store} (£{store_totals.iloc[0]:,.0f})")
print(f"Date range: {out['kpi']['dateRange'][0]} to {out['kpi']['dateRange'][1]} ({n_weeks} weeks)")
