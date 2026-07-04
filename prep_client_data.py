"""
Cleans a real, publicly available multi-store retail weekly-sales dataset
(store numbers only - no real client name, satisfying data-protection
requirements) into the CSVs the dashboard build scripts consume.

Source files (already downloaded to data/):
  _client_train.csv    - Store, Dept, Date, Weekly_Sales, IsHoliday (421,570 real rows)
  _client_stores_fixed.csv - Store, Type, Size (45 real stores)
  _client_features.csv - Store, Date, Temperature, Fuel_Price, CPI, Unemployment, IsHoliday

All figures are REAL historical sales (USD in the source) - converted to GBP
using a single documented illustrative FX rate so the dashboard can present
pounds throughout. Nothing else about the figures is altered or invented.
"""

import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent / "data"
USD_TO_GBP = 0.79  # illustrative fixed rate, documented in README/BUILD_GUIDE

train = pd.read_csv(BASE / "_client_train.csv", parse_dates=["Date"])
stores = pd.read_csv(BASE / "_client_stores_fixed.csv")
features = pd.read_csv(BASE / "_client_features.csv", parse_dates=["Date"])

train["Weekly_Sales_GBP"] = (train["Weekly_Sales"] * USD_TO_GBP).round(2)

# top 5 departments by total sales, rest grouped as "Other Departments" (real
# dept numbers, just bucketed for chart readability across 81 real depts)
dept_totals = train.groupby("Dept")["Weekly_Sales_GBP"].sum().sort_values(ascending=False)
top_depts = dept_totals.head(5).index.tolist()
train["DeptGroup"] = train["Dept"].apply(lambda d: f"Dept {d}" if d in top_depts else "Other Departments")

sales_out = train[["Store", "Dept", "DeptGroup", "Date", "Weekly_Sales_GBP", "IsHoliday"]].copy()
sales_out.to_csv(BASE / "Sales.csv", index=False)

stores.to_csv(BASE / "Stores.csv", index=False)

feat_out = features[["Store", "Date", "Temperature", "Fuel_Price", "CPI", "Unemployment", "IsHoliday"]].copy()
feat_out.to_csv(BASE / "Features.csv", index=False)

print(f"Sales.csv: {len(sales_out)} real rows | {sales_out['Store'].nunique()} stores | "
      f"{sales_out['Dept'].nunique()} departments | {sales_out['Date'].min().date()} to {sales_out['Date'].max().date()}")
print(f"Top 5 departments by GBP sales: {top_depts}")
print(f"FX rate applied: 1 USD = {USD_TO_GBP} GBP (illustrative, documented)")
