# Sickness and disability benefits in Great Britain since 1911

Data and code behind PolicyEngine's post _Sickness and disability benefits in Great Britain since 1911_ on [policyengine.org](https://www.policyengine.org/uk/research/uk-sickness-disability-benefits-history).

## Contents

| Path | What it holds |
| ---- | ------------- |
| `data/processed/benefits_counted.csv` | The 18 benefits counted in the post (Table 1 and Figure 1): type, the dates each opened and closed to new claims, legislation, and the primary source for each date |
| `data/processed/timeline_all.csv`, `notes/timeline_sources.md` | Every benefit and reform checked, including those the count leaves out, with the source, quote or location, and status of each fact |
| `data/processed/data_spending.csv` | Spending by benefit, £ million cash and % of GDP, 1948-49 to 2031-32 (outturn to 2025-26) |
| `data/processed/data_caseload.csv` | Average caseloads by benefit, thousands |
| `data/processed/data_gdp.csv` | Nominal GDP by financial year (OBR, ONS series BKTL) and DWP's own GDP denominator |
| `data/processed/data_grouped.csv` | DWP's and the OBR's own grouped series (incapacity and disability benefits), with their definitions |
| `data/processed/rates.csv`, `notes/rates.md` | Weekly rates in cash and at April 2025 prices (CPI and RPI), from the DWP Abstract of benefit rate statistics 2025 and DWP rates tables |
| `data/processed/household_2026_27.json` | The post's household example (Table 3) |
| `data/charts/*.json` | The chart specs embedded in the post |
| `notes/spending_and_caseloads.md` | Source editions, download addresses, definitions and breaks in the spending and caseload series |
| `post/template.md` | The post text, with placeholders for the tables and charts |

## Rebuilding

```bash
uv venv .venv && uv pip install --python .venv/bin/python openpyxl pandas odfpy "policyengine-uk==2.179.2"
./scripts/download.sh                                        # DWP and OBR spreadsheets into data/raw/
.venv/bin/python -I scripts/build_spending.py data/raw data/processed
.venv/bin/python -I scripts/build_rates.py data/rates_inputs data/processed/rates.csv
.venv/bin/python -I scripts/household.py > data/processed/household_2026_27.json
.venv/bin/python -I scripts/charts.py
.venv/bin/python -I scripts/build_post.py post.md
```

`build_rates.py` reads the DWP Abstract 2025, ONS price indices (D7BT, CHAW, CDKO) and rates parsed from DWP's annual rates documents, kept in `data/rates_inputs/`; `parse_rates.py` produced `parsed_rates.json` from those documents, whose addresses are listed in `notes/rates.md`.

## Sources

- DWP, [Benefit expenditure and caseload tables 2026](https://www.gov.uk/government/publications/benefit-expenditure-and-caseload-tables-2026), Autumn Budget 2026 edition
- OBR, [Public finances databank, October 2026](https://obr.uk/download/public-finances-databank-october-2026-efo/)
- OBR, Welfare trends reports, [October 2024](https://obr.uk/download/welfare-trends-report-october-2024-charts-and-tables/) and [January 2019](https://obr.uk/download/january-2019-welfare-trends-report-charts-tables/)
- DWP, [Abstract of DWP benefit rate statistics 2025](https://www.gov.uk/government/statistics/abstract-of-dwp-benefit-rate-statistics-2025)
- legislation.gov.uk, Hansard and gov.uk, as cited row by row

Public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
