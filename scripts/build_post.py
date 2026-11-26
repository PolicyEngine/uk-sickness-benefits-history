"""Fill post/template.md with Tables 1 and 2 and the chart specs, and write the
article markdown.

Usage: python3 -I scripts/build_post.py <output.md>
"""
import csv
import datetime as dt
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "data", "processed")
C = os.path.join(ROOT, "data", "charts")


def read(name):
    with open(os.path.join(P, name)) as fh:
        return list(csv.DictReader(fh))


def nice_date(iso, month_only=False):
    d = dt.date.fromisoformat(iso)
    return d.strftime("%B %Y") if month_only else f"{d.day} {d.strftime('%B %Y')}"


def table1():
    rows = read("benefits_counted.csv")
    out = [
        "| Benefit | Type | Opened to new claims | Closed to new claims | Followed by | Created by |",
        "| ------- | ---- | -------------------- | -------------------- | ----------- | ---------- |",
    ]
    for r in rows:
        month_only = r["date_status"].startswith("verified (month only)")
        opened = nice_date(r["open_from"], month_only)
        if r["date_status"].startswith("derived"):
            opened = "About " + opened
        opened = f"[{opened}]({r['open_source_url']})"
        closed = (f"[{nice_date(r['closed_to_new_claims'])}]({r['close_source_url']})"
                  if r["closed_to_new_claims"] else "Open")
        out.append(f"| {r['name']} | {r['type']} | {opened} | {closed} | "
                   f"{r['followed_by'] or '–'} | {r['legislation']} |")
    return "\n".join(out)


RATES_ROWS = [
    # (label, benefit, component prefix, effective_date, price_index, source label, source url)
    ("National Health Insurance sickness benefit, man (1913)", "Sickness benefit (National Insurance Act 1911)",
     "Ordinary rate, men (first 26 weeks) [deflated from 1913 prices]", "1911", "RPI long-run (CDKO)",
     "National Insurance Act 1911, Fourth Schedule",
     "https://www.legislation.gov.uk/ukpga/Geo5/1-2/55/pdfs/ukpga_19110055_en.pdf"),
    ("National Health Insurance sickness benefit, woman (1913)", "Sickness benefit (National Insurance Act 1911)",
     "Ordinary rate, women (first 26 weeks) [deflated from 1913 prices]", "1911", "RPI long-run (CDKO)",
     "National Insurance Act 1911, Fourth Schedule",
     "https://www.legislation.gov.uk/ukpga/Geo5/1-2/55/pdfs/ukpga_19110055_en.pdf"),
    ("National Insurance sickness benefit (July 1948)", "Sickness benefit",
     "Standard rate, single person", "1948-07", "RPI", "DWP Abstract 2025, Table 28", None),
    ("Invalidity Benefit (September 1971)", "Invalidity benefit",
     "Invalidity benefit rate, single person", "1971-09", "RPI", "DWP Abstract 2025, Table 30", None),
    ("Incapacity Benefit, long-term rate (April 1995)", "Incapacity benefit",
     "Long-term rate, single person", "1995-04", "RPI", "DWP Abstract 2025, Table 26", None),
    ("ESA support group, aged 25 or over (October 2008)", "Employment and support allowance",
     "DERIVED total: single 25+, support group", "2008-10", "RPI",
     "ESA Regulations 2008, Schedule 4", "https://www.legislation.gov.uk/uksi/2008/794/schedule/4/made"),
    ("UC standard allowance and health element, aged 25 or over (April 2013)", "Universal credit",
     "DERIVED total: single 25+, standard allowance + with LCWRA (standard rate) (weekly equivalent)", "2013-04", "RPI",
     "DWP benefit rates, April 2013", "https://assets.publishing.service.gov.uk/media/5a7c72e840f0b626628ac231/benefit-rates.csv"),
    ("ESA support group, new style, aged 25 or over (2026-27)", "Employment and support allowance",
     "DERIVED total: single 25+, support group", "2026-04", "RPI",
     "DWP benefit rates 2026-27", "https://www.gov.uk/government/publications/benefit-and-pension-rates-2026-to-2027/proposed-benefit-and-pension-rates-2026-to-2027"),
    ("UC standard allowance and health element, aged 25 or over, claim from before April 2026 (2026-27)", "Universal credit",
     "DERIVED total: single 25+, standard allowance + with LCWRA (protected rate) (weekly equivalent)", "2026-04", "RPI",
     "DWP benefit rates 2026-27", "https://www.gov.uk/government/publications/benefit-and-pension-rates-2026-to-2027/proposed-benefit-and-pension-rates-2026-to-2027"),
    ("UC standard allowance and health element, aged 25 or over, new claim (2026-27)", "Universal credit",
     "DERIVED total: single 25+, standard allowance + with LCWRA (standard rate) (weekly equivalent)", "2026-04", "RPI",
     "DWP benefit rates 2026-27", "https://www.gov.uk/government/publications/benefit-and-pension-rates-2026-to-2027/proposed-benefit-and-pension-rates-2026-to-2027"),
]
ABSTRACT = "https://assets.publishing.service.gov.uk/media/697391a9276692606c0137af/data-tables-abstract-of-dwp-benefit-rate-statistics-2025.ods"


def table2():
    rates = read("rates.csv")
    out = [
        "| Benefit and date | Cash (£ a week) | April 2025 prices, RPI (£ a week) | April 2025 prices, CPI (£ a week) | Source of cash rate |",
        "| ---------------- | --------------: | --------------------------------: | --------------------------------: | ------------------- |",
    ]
    for label, benefit, comp, date, index, src, url in RATES_ROWS:
        match = [r for r in rates if r["benefit"] == benefit and r["component"].startswith(comp)
                 and r["effective_date"] == date and r["price_index"] == index
                 and "[" not in r["component"].replace(comp, "")]
        assert len(match) == 1, (label, len(match))
        r = match[0]
        cash = float(r["weekly_rate_cash_gbp"])
        real = float(r["real_value_gbp"])
        cpi = [x for x in rates if x["benefit"] == benefit and x["component"] == r["component"]
               and x["effective_date"] == date and x["price_index"] == "CPI"]
        assert len(cpi) <= 1, label
        cpi_s = f"{float(cpi[0]['real_value_gbp']):,.2f}" if cpi else "–"
        cash_s = {0.5: "0.50 (10s)", 0.375: "0.375 (7s 6d)", 1.3: "1.30 (26s)"}.get(cash, f"{cash:,.2f}")
        out.append(f"| {label} | {cash_s} | {real:,.2f} | {cpi_s} | [{src}]({url or ABSTRACT}) |")
    return "\n".join(out)


def chart(name):
    with open(os.path.join(C, f"{name}.json")) as fh:
        return json.dumps(json.load(fh), indent=2, ensure_ascii=False)


with open(os.path.join(ROOT, "post", "template.md")) as fh:
    text = fh.read()
for key, value in {
    "{{TABLE1}}": table1(),
    "{{TABLE2}}": table2(),
    "{{COUNT}}": chart("count"),
    "{{SPENDING_PCT}}": chart("spending_pct_gdp"),
    "{{SPENDING_CASH}}": chart("spending_cash"),
    "{{CASELOADS}}": chart("caseloads"),
}.items():
    assert text.count(key) == 1, key
    text = text.replace(key, value)
with open(sys.argv[1], "w") as fh:
    fh.write(text)
print("wrote", sys.argv[1])
