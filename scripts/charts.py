"""Build the chart specs (```chart JSON blocks) for the policyengine.org post from
the processed CSVs. Writes one JSON file per chart to data/charts/.

Usage: python3 -I scripts/charts.py
"""
import csv
import json
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "data", "processed")
OUT = os.path.join(ROOT, "data", "charts")
os.makedirs(OUT, exist_ok=True)

LAST_OUTTURN = "2025-26"

# Spending groups: each is the sum of DWP Table 1a benefit lines, outturn years only.
GROUPS = {
    "incapacity": [
        "Sickness Benefit",
        "Invalidity Benefit",
        "Incapacity Benefit",
        "Severe Disablement Allowance",
        "Employment and Support Allowance (total)",
    ],
    "uc_health": [
        "UC for those with health conditions (standard allowance + health element)",
    ],
    "extra_costs": [
        "Attendance Allowance",
        "Mobility Allowance",
        "Disability Living Allowance",
        "Personal Independence Payment",
    ],
    "industrial": ["Industrial injuries benefits (AME)"],
    "ssp": ["Statutory Sick Pay"],
}
GROUP_NAMES = {
    "incapacity": "Sickness, invalidity, incapacity, SDA and ESA",
    "uc_health": "UC for people with health conditions (from 2019-20)",
    "extra_costs": "Extra costs: AA, Mobility Allowance, DLA and PIP",
    "industrial": "Industrial injuries (from 1970-71)",
    "ssp": "Statutory Sick Pay paid by DWP",
}
COLORS = {
    "incapacity": "primary",
    "uc_health": "secondary",
    "extra_costs": "tertiary",
    "industrial": "quaternary",
    "ssp": "quinary",
}


def fy_key(fy):
    return int(fy[:4])


def read(name):
    with open(os.path.join(P, name)) as fh:
        return list(csv.DictReader(fh))


spending = [r for r in read("data_spending.csv") if r["is_forecast"] == "0"]
gdp = {r["fiscal_year"]: float(r["gdp_gbp_m"]) for r in read("data_gdp.csv")
       if r["series_id"].startswith("BKTL")}

cash = defaultdict(lambda: defaultdict(float))
present = defaultdict(set)
for r in spending:
    for g, benefits in GROUPS.items():
        if r["benefit"] in benefits and r["cash_gbp_m"] not in ("", None):
            cash[r["fiscal_year"]][g] += float(r["cash_gbp_m"])
            present[r["fiscal_year"]].add(g)

years = sorted(cash, key=fy_key)
rows_cash, rows_gdp = [], []
for fy in years:
    rc, rg = {"year": fy}, {"year": fy}
    for g in GROUPS:
        if g in present[fy]:
            rc[g] = round(cash[fy][g] / 1000, 3)  # £ billion
            rg[g] = round(cash[fy][g] / gdp[fy] * 100, 3)
    rows_cash.append(rc)
    rows_gdp.append(rg)

series = [{"key": g, "name": GROUP_NAMES[g], "color": COLORS[g]} for g in GROUPS]

spec_gdp = {
    "type": "bar",
    "title": "Figure 2: Spending on sickness and disability benefits as a share of GDP, 1948-49 to 2025-26",
    "subtitle": "Great Britain. Series breaks: industrial injuries shown from 1970-71, UC from 2019-20, Scotland left out for AA, DLA, PIP, SDA and IIDB from 2020-21",
    "xKey": "year",
    "series": series,
    "data": rows_gdp,
    "stacked": True,
    "valueLabels": False,
    "yLabel": "% of GDP",
    "format": {"decimals": 2, "suffix": "%"},
    "source": "DWP benefit expenditure and caseload tables, Autumn Budget 2026, Table 1a; OBR public finances databank, October 2026 (GDP, BKTL); PolicyEngine calculation",
}
spec_cash = dict(spec_gdp)
spec_cash.update({
    "title": "Figure 3: Spending on sickness and disability benefits in cash terms, 1948-49 to 2025-26",
    "subtitle": "Not adjusted for inflation. Great Britain. Series breaks: industrial injuries shown from 1970-71, UC from 2019-20, Scotland left out for AA, DLA, PIP, SDA and IIDB from 2020-21",
    "data": rows_cash,
    "yLabel": "£ billion, cash",
    "format": {"decimals": 2, "prefix": "£", "suffix": "bn"},
    "source": "DWP benefit expenditure and caseload tables, Autumn Budget 2026, Table 1a",
})

# Caseloads: one benefit at a time (DWP: caseloads cannot be summed across benefits).
CASELOADS = [
    ("sb", "Sickness Benefit", "Sickness Benefit", None),
    ("ivb", "Invalidity Benefit", "Invalidity Benefit", None),
    ("ib", "Incapacity Benefit", "Incapacity Benefit", "incl. credits-only"),
    ("sda", "Severe Disablement Allowance", "Severe Disablement Allowance", None),
    ("esa", "Employment and Support Allowance (total)", "ESA", "incl. credits-only"),
    ("uch", "UC for those with health conditions (standard allowance + health element)", "UC with health conditions (benefit units)", None),
    ("aa", "Attendance Allowance", "Attendance Allowance", "entitled"),
    ("moba", "Mobility Allowance", "Mobility Allowance", None),
    ("dla", "Disability Living Allowance", "DLA", "entitled"),
    ("pip", "Personal Independence Payment", "PIP", "entitled"),
    ("iib", "Industrial injuries benefits", "Industrial injuries benefits", None),
]
cl = [r for r in read("data_caseload.csv") if r["is_forecast"] == "0"]
by_year = defaultdict(dict)
for key, bname, _, measure in CASELOADS:
    for r in cl:
        if r["benefit"] != bname:
            continue
        m = r["measure"]
        if measure == "entitled" and "entitled" not in m:
            continue
        if measure == "incl. credits-only" and "incl. credits-only" not in m:
            continue
        by_year[r["fiscal_year"]][key] = round(float(r["caseload_thousands"]))
cl_rows = [dict(year=fy, **by_year[fy]) for fy in sorted(by_year, key=fy_key)]
spec_cl = {
    "type": "bar",
    "title": "Figure 4: Average caseload by benefit, 1973-74 to 2025-26",
    "subtitle": "Thousands, average over the financial year; choose a benefit",
    "xKey": "year",
    "series": [{"key": k, "name": label, "color": "primary"} for k, _, label, _ in CASELOADS],
    "data": cl_rows,
    "valueLabels": False,
    "legend": False,
    "yLabel": "Thousands",
    "format": {"decimals": 0, "separator": True},
    "select": {"label": "Benefit", "default": "aa"},
    "source": "DWP benefit expenditure and caseload tables, Autumn Budget 2026",
}

for name, spec in [("spending_pct_gdp", spec_gdp), ("spending_cash", spec_cash), ("caseloads", spec_cl)]:
    with open(os.path.join(OUT, f"{name}.json"), "w") as fh:
        json.dump(spec, fh, indent=2)
    print(name, len(spec["data"]), "rows")

# Figure 1: number of benefits open to new claims on 1 July each year, 1911 to 2026.
import datetime as dt

counted = read("benefits_counted.csv")
TYPES = [
    ("out_of_work", "Out-of-work sickness and incapacity", "primary"),
    ("in_work", "In-work support for disabled workers", "secondary"),
    ("extra_costs", "Extra costs of disability", "tertiary"),
    ("industrial", "Industrial injury", "quaternary"),
    ("employer", "Employer-paid sick pay", "quinary"),
]
TYPE_KEY = {name: key for key, name, _ in TYPES}
count_rows = []
for year in range(1911, 2027):
    day = dt.date(year, 7, 1)
    row = {"year": str(year)}
    for key, _, _ in TYPES:
        row[key] = 0
    for b in counted:
        start = dt.date.fromisoformat(b["open_from"])
        end = dt.date.fromisoformat(b["closed_to_new_claims"]) if b["closed_to_new_claims"] else None
        if start <= day and (end is None or day < end):
            row[TYPE_KEY[b["type"]]] += 1
    count_rows.append(row)
spec_count = {
    "type": "bar",
    "title": "Figure 1: National sickness and disability benefits open to new claims, by type, 1911 to 2026",
    "subtitle": "Number of benefits open to new claims in Great Britain on 1 July each year",
    "xKey": "year",
    "series": [{"key": k, "name": n, "color": c} for k, n, c in TYPES],
    "data": count_rows,
    "stacked": True,
    "valueLabels": False,
    "yLabel": "Benefits",
    "format": {"decimals": 0},
    "source": "Table 1; PolicyEngine count",
}
with open(os.path.join(OUT, "count.json"), "w") as fh:
    json.dump(spec_count, fh, indent=2)
tot = [sum(v for k, v in r.items() if k != "year") for r in count_rows]
changes = [(count_rows[i]["year"], tot[i]) for i in range(len(tot)) if i == 0 or tot[i] != tot[i - 1]]
print("count changes:", changes)
