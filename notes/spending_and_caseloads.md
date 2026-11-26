# Data notes: UK sickness and disability benefits, spending and caseloads

Compiled 26 November 2026. Every value in the CSVs comes from one of the official files listed below. Each row records its own source URL and sheet/row.

## 1. Sources and editions used

### DWP: Benefit expenditure and caseload tables (primary benefit-level source)
- Collection: https://www.gov.uk/government/collections/benefit-expenditure-and-caseload-tables. The old URL `/collections/benefit-expenditure-tables` redirects here.
- Publication: "Benefit expenditure and caseload tables 2026", https://www.gov.uk/government/publications/benefit-expenditure-and-caseload-tables-2026, updated 24 November 2026.
- **Edition used: "Outturn and forecast: Autumn Budget 2026".** This is the latest edition. Its Notes tab says the forecasts are consistent with the OBR Economic and fiscal outlook (EFO) of 28 October 2026.
  - File downloaded (xlsx): https://assets.publishing.service.gov.uk/media/6b00617707e86cba56db9779/Benefit-Expenditure-and-Caseloads-Tables-Autumn-2026..xlsx
  - The same tables are also published as ODS: https://assets.publishing.service.gov.uk/media/6b0061d507e86cba56db977a/Benefit-Expenditure-and-Caseloads-Tables-Autumn-2026..ods
  - The same publication also holds the earlier "Spring Forecast 2026" outturn and forecast tables, published 14 April 2026. They were superseded and not used: https://assets.publishing.service.gov.uk/media/69dcdc8c6b695d635c34dcc4/outturn-and-forecast-tables-spring-forecast-2026.xlsx
- **No separate "long-term trends" workbook exists in the 2026 publication.** The long-run series from 1948/49, in nominal terms (Table 1a), real terms (Table 1b, 2026/27 prices, GDP deflator) and caseloads (Table 1c), sit in the same Autumn 2026 workbook. The benefit-group tabs ("Incapacity benefits", "Disability benefits", "Industrial injuries benefits", "Universal Credit and equivalent") and Table 4 / 4(i) / 4(ii) are in it too.
- Years covered: 1948/49 to 2031/32. **Outturn runs to 2025/26 and forecast covers 2026/27 to 2031/32**, taken from each column's "Outturn"/"Forecast" header cell. The Contents tab still says "to 2029/30", but the data run to 2031/32.
- Also downloaded but not used: "Benefit expenditure by country and region: 2025 to 2026" (https://assets.publishing.service.gov.uk/media/6b047525129747e2b52cc29b/Benefit-Expenditure-by-Country-and-Region-2025-26.ods).

### OBR: Public finances databank (GDP)
- Edition: "Public finances databank, October 2026 EFO", https://obr.uk/download/public-finances-databank-october-2026-efo/ (linked from https://obr.uk/data/).
- Series: sheet "Aggregates (£bn)", column "Nominal GDP (£ billion)", **ONS code BKTL** (GDP at current market prices, UK). The glossary gives the source as the ONS Quarterly National Accounts. It is converted to £m in `data_gdp.csv`.
- Coverage is 1948-49 to 2031-32. **Forecast from 2026-27** (sheet notes: outturn fiscal data consistent with the ONS/HMT Public Sector Finances bulletin of 22 September 2026; forecast years from 2026-27 consistent with the October 2026 EFO).

### OBR: Welfare trends reports (WTR)
- **Latest WTR: June 2026** (https://obr.uk/wtr/welfare-trends-report-june-2026/; charts at https://obr.uk/download/june-2026-welfare-trends-report-charts-and-tables/). I checked it: it covers **fraud and error only** and has no long-run incapacity or disability spending series, so it is not used.
- **October 2024 WTR (incapacity benefits)**: https://obr.uk/wtr/welfare-trends-report-october-2024/. Charts and tables workbook: https://obr.uk/download/welfare-trends-report-october-2024-charts-and-tables/
  - Chart 1.1 "Incapacity benefits spending as a share of GDP", 1978-79 to 2028-29, per cent of GDP, total and seven components.
  - Chart 1.2 "Caseload prevalence of incapacity benefits", per cent of the working-age population, same years.
  - Outturn runs to 2023-24 and **2024-25 onwards is the OBR March 2024 forecast** (report text, paragraph 1.9 and footnotes).
- **January 2019 WTR (disability benefits)**: https://obr.uk/wtr/welfare-trends-report-january-2019/. Charts workbook: https://obr.uk/download/january-2019-welfare-trends-report-charts-tables/. The report PDF, https://obr.uk/download/welfare-trends-report-january-2019/, was used for the definitions.
  - Chart 3.1 "Disability benefits spending relative to GDP", 1971-72 to 2023-24, per cent of GDP. Outturn runs to 2017-18 and **2018-19 onwards is forecast** (paragraph 3.16).
- No WTR was published in 2025. https://obr.uk/wtr/welfare-trends-report-october-2025/ and `-2025/` both return 404.

## 2. Files produced
- `data_spending.csv`: £m nominal by benefit, with `pct_gdp` in **per cent of GDP** (all `computed`) and an `is_forecast` column.
- `data_caseload.csv`: thousands, average over the financial year.
- `data_gdp.csv`: OBR BKTL, used for every computed share. It also holds DWP's own "GDP denominator" as a separate `series_id`, which you need to reproduce DWP's published share. That second series is **not** used for any computed share.
- `data_grouped.csv`: official grouped series with their definition text. Columns are `unit` and `measure_type` (`cash` / `pct_gdp` / `caseload` / `prevalence`) plus `pct_gdp_method` (`published` / `computed`).
- Fiscal years are written `YYYY-YY` throughout.

## 3. How % of GDP is computed
- **No benefit-level share of GDP is published** by DWP or OBR for the individual benefits, except the OBR WTR 2024 components (incapacity benefits only, OBR definition). So every `pct_gdp` in `data_spending.csv` is **computed** as cash £m ÷ OBR BKTL £m × 100.
- DWP's published share (Table 4 row 94, a fraction, converted to per cent) is **Disability and Incapacity Benefits Total ÷ DWP's own "GDP denominator"**. I checked this by back-calculation (1978/79: 1,950 / 191,578 = 0.010179). The "GB welfare" tab says only "Deflators and Denominators sourced from the Office for National Statistics"; it gives no series ID or vintage. (Note 6 cites HMT's October 2026 GDP deflator release, but only for the real-terms deflator.) In outturn years it differs from OBR BKTL by between −0.47% and +0.72% (largest gap in 2024-25: 2,955,008 against 2,933,954). The two series are essentially identical from 2026-27. As a result, the published and computed shares of the same total differ slightly (2024-25: 2.405% published against 2.422% computed). Both are kept and labelled.
- **GDP is UK-wide, but the numerators are GB, or England & Wales for devolved benefits from 2020-21.** Shares are therefore "GB (or E&W) spending as % of UK GDP". From 2020-21 the share for devolved benefits falls partly because Scotland is excluded.
- Sickness Benefit in 1948-49 (£43.5m) covers only part of the year, because the National Insurance scheme began in July 1948. Its share of GDP that year is not comparable with full years.

## 4. Benefit-level definitions and breaks (spending)
All benefit-level cash figures come from DWP Table 1a ("Expenditure by benefit, £ million, nominal terms") unless the row says otherwise. I checked Table 1a against Table 4 and the benefit tabs, and they match.
- **Before 1970/71 several benefits are combined in "Other small benefits"** (DWP Note 14). Zeros before a benefit's first non-zero year therefore mean "not separately identified", not zero spending. All series start at their first non-zero year. **Industrial injuries benefits are only separately identified from 1970/71**, even though the scheme began in 1948.
- Sickness Benefit runs 1948-49 to 1995-96 and Invalidity Benefit 1971-72 to 1995-96. Incapacity Benefit runs from 1995-96; its outturn is tiny after about 2014. Severe Disablement Allowance runs from 1975-76; the DWP rows label it "Severe Disablement Allowance / Non-contributory Invalidity Pension", so the predecessor NCIP is included. ESA starts 2008-09 and is given as a total plus contributory and income-based parts. Attendance Allowance starts 1971-72, Mobility Allowance runs 1975-76 to 1992-93, DLA starts 1992-93 and PIP 2013-14. Dates for the main features of IVB (1971–1995), IB (1995–2008), ESA (2008–) and UC (2016–) are listed in OBR WTR 2024 Table 2.1.
- **Industrial injuries** uses Table 1a "Industrial injuries benefits in AME": IIDB, Reduced Earnings Allowance, Retirement Allowance, Industrial Death Benefit and other. It **excludes DEL-funded Pneumoconiosis 1979 and Mesothelioma 2008/2014 schemes**. The wider total including DEL is in the "Industrial injuries benefits" tab (2024/25: £837.9m against £752.1m AME) and in the Table 4 Broader Definition. It was not extracted as a benefit series.
- **Statutory Sick Pay** (benefit name as DWP labels it): the Table 1a row runs 1983-84 to 2021-22. It is £500m to £949m a year from 1983-84 to 1993-94, then £80m in 1994-95, small residual amounts to 2013-14, £5m in 2014-15 and zero from 2015-16 to 2019-20. It then shows **£50m in 2020-21 and £66m in 2021-22**. Note 14 says SSP became fully the employers' responsibility from April 2014, with residual prior-year spending showing from 2014/15, and that "DWP-funded Statutory Sick Pay returned for 2020/21 only as part of the response to the COVID-19 pandemic". The note does not explain the 2021-22 figure. **DWP does not say whether these amounts are the HMRC-administered Coronavirus SSP Rebate Scheme.** I did not collect HMRC figures on that scheme. The zeros from 2015-16 to 2019-20 are real zeros inside the published range.
- **UC health-related spending.** DWP publishes this in Table 4, the "Incapacity benefits" tab and the "Universal Credit and equivalent" tab. Definition (Notes 11 and 26): spending on the **standard allowance plus health element** for UC households where someone has been found to have LCW or LCWRA, or is awaiting a WCA (fit note). Housing, child and disabled-child elements are excluded. The CSV keeps these as separate series:
  - `UC for those with health conditions (legacy-equivalent proxy estimate, older model)`, 2014-15 to 2018-19. Notes 21 and 27 say these come from an older legacy-equivalent model that uses ESA/HB proxies. They appear entirely in the "standard allowance" line, with no health-element split.
  - `UC for those with health conditions (standard allowance + health element)`, from 2019-20 on the current basis. Note 21 says these figures were added from 2019/20 and no longer match earlier publications. It equals Table 4's "UC Health Element" plus "UC Standard Allowance Element" (checked).
  - Components from 2019-20: `Universal Credit Health Element` (DWP's label), `UC standard allowance for those with health conditions` (Table 4 "Universal Credit Standard Allowance Element"), and the fit note / LCW / LCWRA split.
  - Note 11 says UC element splits are analytical estimates first produced at Autumn 2020, and "other credible breakdowns could be reached".
- The **current year (2026/27) is now on a National Accounts basis rather than a DWP Accounts basis** (Note 9). This creates a small break between 2025-26 outturn and the 2026-27 forecast. Figures from 1999/00 onwards are on a Resource Accounting and Budgeting basis (Note 10).

## 5. Caseloads
- Note 8: DWP caseloads are **averages over the full financial year**, not point-in-time counts. Forecast caseloads are post-measures.
- Where DWP publishes both, the **total** (in payment plus entitlement without payment) and **in payment** rows are given separately for AA, DLA and PIP, and for IB (including credits-only). See the `measure` column.
- Start years: AA 1973-74 (OBR WTR 2019 says AA caseloads for 1971-72 and 1972-73 were interpolated, and DWP publishes none for those years). Mobility Allowance runs 1976-77 to 1991-92 and SDA/NCIP starts 1976-77. **Sickness Benefit and Invalidity Benefit run 1978-79 to 1994-95; no caseloads are published before 1978-79.** IB starts 1995-96, DLA 1992-93, PIP 2013-14, ESA 2008-09, **industrial injuries only from 1991-92**, and UC health from 2019-20.
- IB and ESA totals **include credits-only cases**, which receive no payment. The ESA credits-only row is given separately.
- **Discrepancy:** Table 1c row "Invalidity Benefit & Sickness Benefit" equals the "Incapacity benefits" tab's **Invalidity Benefit row alone** in every year (for example 586k in 1978/79, when Sickness Benefit is a separate 552k). It looks mislabelled. The CSV takes IVB and SB caseloads separately from the "Incapacity benefits" tab and does not use the Table 1c row.
- **UC health caseload** ("Incapacity benefits" tab row 168, equal to the "Universal Credit and equivalent" tab's "Universal Credit Health Element" caseload). The UC tab footnote says element caseloads "relate to the number of benefit units" in receipt of the element. It covers LCW, LCWRA and fit-note (awaiting WCA) cases and includes those also on ESA; the overlap is published as a separate row. DWP calls these figures **experimental, with estimates in the outturn period** (Note 22). Because a benefit unit is not the same as an ESA claimant, comparing UC health caseloads with ESA or IB counts needs care. OBR WTR 2024 makes a similar point about its own counts in footnote 13. DWP's Autumn 2026 notes also mention a revised UC in-payment definition for UC caseloads (Note 9).
- DWP warns that caseloads cannot be summed across benefits because claimants overlap (Table 1c footnote).

## 6. Grouped series (`data_grouped.csv`)
| Series | Years | Definition (summary; full text in CSV) |
|---|---|---|
| DWP Table 4 "Disability and Incapacity Benefits Total", plus "of which Disability" and "of which Incapacity" | 1978-79 to 2031-32 | Disability = AA, DLA, MobA, PIP. Incapacity = ESA, IB, IS (incapacity), IVB, SDA, SB and UC health (standard allowance + health element). **Published share of GDP** (DWP denominator) and a computed share (OBR GDP) are both given. Caseloads for both groups are included. |
| DWP Table 4 "Disability, Incapacity and Carers Benefits Total"; "Broader Definition Total" | 1978-79 to 2031-32 | The first adds carers' benefits. The broader total adds Access to Work, AFIP, disabled-child elements, industrial injuries, the UC housing element for UC-health households, associated Housing Benefit and Cost of Living Payments. Computed shares only. |
| DWP Table 4(ii) total, E&W-consistent | 2002-03 to 2031-32 | Same as the Table 4 total, but devolved benefits are E&W in **all** years, so there is no 2020-21 break. |
| DWP "Total incapacity-related benefits" (Incapacity tab) | Cash 1978-79 to 2031-32; caseload 1978-79 to 2031-32 | ESA, IB, IVB, SB, SDA/NCIP, UC health (including fit note) and IS (incapacity). Caseload excludes IS and nets off the UC/ESA overlap. **Break:** the Income Support (incapacity/sick and disabled) component is only populated from 1978/79; it is £130m that year. The 1948-49 to 1977-78 values of the same published total are therefore a separate series, `... (1948-49 to 1977-78, excl. means-tested component)`. Before 1971 that pre-1978 series is Sickness Benefit only. |
| DWP "Disability benefits" tab Total | Cash 1971-72 to 2031-32; caseload 1973-74 to 2031-32 | DLA, PIP, AFIP, AA, Access to Work and MobA. The caseload total is a simple sum, with overlaps not removed. |
| OBR WTR Oct 2024, Chart 1.1 (and 1.2 prevalence) | 1978-79 to 2028-29 | OBR "incapacity benefits". It **excludes the ESA assessment phase and UC fit-note cases**, so it is lower than DWP's incapacity total. UC counts only the standard allowance plus health element for LCW/LCWRA claimants. Published in per cent of GDP. Forecast from 2024-25 (March 2024 EFO). |
| OBR WTR Jan 2019, Chart 3.1 | 1971-72 to 2023-24 | OBR "disability benefits" (extra-costs): AA, MobA, DLA and PIP, GB. GDP vintage as of January 2019. Forecast from 2018-19. |

The OBR and DWP groupings differ in definition and GDP vintage. **Do not splice them into one series.** The gaps are not only about the assessment-phase exclusion. In 1978-79, before ESA or UC existed, OBR shows IVB at 0.415% and Sickness Benefit at 0.372% of GDP. DWP Autumn 2026 cash divided by OBR Oct 2026 GDP gives 0.437% and 0.362%. So OBR's 2024 chart also uses different vintages of spending and/or GDP data. OBR WTR 2024 covers Great Britain only (footnote 7); its `coverage` = GB comes from that footnote.

## 7. Scotland devolution (item E)
- DWP Note 4 says executive competence for **DLA, PIP, Attendance Allowance, Severe Disablement Allowance and Industrial Injuries Disablement Benefit** in Scotland transferred to the Scottish Government on **1 April 2020**: "From this point, Scottish caseload and expenditure are no longer included in our tables." Transfer note L adds that figures to 2019/20 cover GB and figures from 2020/21 cover England and Wales only.
- So **DWP tables exclude Scottish disability payments entirely from 2020/21**. That covers Adult Disability Payment, Child Disability Payment, Pension Age Disability Payment and any Scottish cases of the predecessor benefits. **No separate DWP table covers them.** DWP Note 32 points readers to HM Treasury's Block Grant Transparency publication for Scottish welfare funding. Social Security Scotland and Scottish Fiscal Commission data were not collected.
- Other devolution breaks in DWP tables: Carer's Allowance from 3 September 2018, Cold Weather Payments from winter 2022 and Winter Fuel Payments from April 2024. These affect the carers and broader groupings, not the benefits in this file.
- In the CSVs, `coverage` = `E&W` from 2020-21 for AA, DLA, PIP and SDA. Industrial injuries is marked "GB excl. Scottish IIDB" from 2020-21: Note 4 names only IIDB, and does not say how REA, Retirement Allowance or Industrial Death Benefit for Scottish residents are treated. ESA, IB, UC and SSP stay `GB`.
- **E&W-consistent alternatives:** DWP Table 4(ii) gives England & Wales figures throughout for devolved benefits, from 2002/03. The CSV includes `... (E&W-consistent, derived)` series for DLA, PIP and AA, each the sum of Table 4(ii) age-group rows. I checked that they equal Table 1a exactly from 2020-21. Before 2020-21 they are lower than the GB series.

## 8. Gaps: what I could not find
- **1911 to 1947/48: no official series in these sources.** National Health Insurance sickness and disablement benefit under the 1911 Act is not covered by DWP tables, which start in 1948/49. Other historical sources would be needed, such as Ministry of Health or Government Actuary reports; I did not collect them.
- Industrial injuries are not separately identified before 1970/71. No caseloads exist before the 1970s, apart from State Pension.
- OBR WTR long-run shares start in 1978-79 (incapacity) and 1971-72 (disability). Neither has been updated since 2024 and 2019 respectively.
- I did not collect HMRC figures on the Coronavirus SSP Rebate Scheme (2020–22) or the 1983–1994 SSP reimbursement mechanism. Only DWP's Table 1a SSP line is used.
- I did not collect Scottish devolved disability payments (ADP/CDP/PADP); see section 7.
- No caseload accompanies the UC health proxy estimates for 2014-15 to 2018-19.
- Real-terms series (Table 1b, 2026/27 prices) are in the DWP workbook but not extracted.

## 9. Reproduction
`scripts/download.sh` fetches the source files into `data/raw/`. `scripts/build_spending.py` parses the workbooks using `longparse.py` and checks the expected row label for every row it selects. Run it as `python3 -I scripts/build_spending.py data/raw data/processed`.

Note: `data_gdp.csv` holds **two GDP series**, OBR BKTL and DWP's denominator. Filter on `series_id` before using it.
