# Rates data: sources, method, breaks and gaps

Companion to `rates.csv` (699 rows, long format). Compiled 26 November 2026. Every cash figure comes from a published DWP rates table, except four statutory amounts:

- the 1911 Act's men's and women's rates (four rows: two amounts, each deflated two ways);
- the October 2008 ESA work-related activity and support components (four rows: two amounts, each with CPI and RPI).

The October 2008 `DERIVED` ESA totals also rest on those statutory components. Nothing is interpolated. Totals labelled `DERIVED` add two published components together; DWP does not publish those totals.

## How to read rates.csv

- **Columns.** The first nine are benefit, component, effective_date, weekly_rate_cash_gbp, real_value_gbp, real_price_base, source_name, source_url, sheet_table. The extras are fiscal_year, price_index, real_value_type, original_amount, original_frequency, status and notes.
- **One row per (rate, date, price index).** Most observations appear twice, once with CPI and once with RPI.
  - **Filter on `price_index`** (`CPI`, `RPI`, `RPI long-run (CDKO)` or `none`), not on `real_price_base`. The base text differs between published and computed rows, so an exact match on it would cut each series off at 2025.
  - All real values are at April 2025 prices. Never mix CPI and RPI within one chart.
  - The key (benefit, component, effective_date, price_index) is unique; the build script asserts this.
- **`real_value_type`** takes four values:
  - `published (Abstract)`: copied from the DWP Abstract.
  - `computed`: I applied the Abstract's own method to rates that the Abstract does not cover. These include RPI values for the UC standard allowance, for which the Abstract publishes CPI only.
  - `computed (long-run RPI, annual)`: the 1911 rows.
  - `none`: the 2027-28 proposed rates, because no April 2027 price index exists yet.
- **`weekly_rate_cash_gbp`** is always weekly. Universal credit (UC) amounts are monthly in the source. They are converted to a weekly equivalent as monthly × 12 / 52. `original_amount` and `original_frequency` keep the published monthly figure.
- **`effective_date`** is YYYY-MM, the month of up-rating. The Abstract uses month markers, not exact days; April up-ratings take effect in the first full week of the tax year.
- **`status`** is `in force`, `historical` or `proposed (announced 11 Nov 2026; not yet in force)`.
  - `historical`: sickness benefit, invalidity benefit and 1911 rows.
  - `in force`: incapacity benefit, which is still paid to legacy cases.
  - `proposed`: all 2027-28 rows.
- **UC standard allowance rows for 2020 and 2021** carry a tag in the component text: `[announced April 2020 rate, superseded by uplift]`, `[includes temporary GBP 20/week uplift]` or `[from 6 Oct 2021, uplift removed]`.
- The `notes` column is not published: it held working notes, some of them unsourced.

## Sources and exact download URLs

1. **DWP, Abstract of DWP benefit rate statistics 2025.** This is the latest edition, published 28 January 2026 and badged Accredited Official Statistics. Collection page: https://www.gov.uk/government/collections/abstract-of-statistics-for-benefits-national-insurance-contributions-and-indices-of-prices-and-earnings
   - Edition page: https://www.gov.uk/government/statistics/abstract-of-dwp-benefit-rate-statistics-2025
   - Data tables (ODS): https://assets.publishing.service.gov.uk/media/697391a9276692606c0137af/data-tables-abstract-of-dwp-benefit-rate-statistics-2025.ods
   - Tables used:

     | Sheet | Table | Content | Years |
     |---|---|---|---|
     | `Sickness_Benefit` | Table 28 | sickness benefit, single person | Jul 1948 to Apr 1994 |
     | `Sickness_Benefit` | Table 30 | invalidity benefit, single person | Sep 1971 to Apr 1994 |
     | `Incapacity_Benefit` | Table 22 | short-term lower rate | Apr 1995 to Apr 2025 |
     | `Incapacity_Benefit` | Table 24 | short-term higher rate | Apr 1995 to Apr 2025 |
     | `Incapacity_Benefit` | Table 26 | long-term rate, single | Apr 1995 to Apr 2025 |
     | `Employment_Support_Allowance` | Table 21 | ESA single 25+ personal allowance | Oct 2008 to Apr 2025 |
     | `Universal_Credit` | Table 16 | UC standard allowance, single 25+ (monthly) | Apr 2013 to Apr 2025 |

   - The Abstract has **no attendance allowance, DLA, PIP, ESA component or UC LCW/LCWRA tables**. I checked the 2025 and 2018 ODS editions and the 2002, 2004 and 2007 PDF editions (National Archives copies). None has an extra-costs benefit series.
2. **DWP benefit and pension rates documents.** Each document gives the previous year's and the new year's rate side by side. I used both columns and cross-checked every year where two documents overlap.
   - 2009-10 and 2010-11: `benefitrates2010.pdf`, the written ministerial statement table, titled "Work and Pensions - Social Security Benefit Up-rating". Download: https://webarchive.nationalarchives.gov.uk/ukgwa/20130404012132id_/http://www.dwp.gov.uk/docs/benefitrates2010.pdf. Its text layer is partly garbled, so it is used only for the 2009 column; see the gaps section. The 2010-11 rows cite the 2011 document.
   - 2010-11 and 2011-12: "The Department for Work and Pensions - Social Security Benefit Up-rating" (proposed rates for 2011). Download: https://webarchive.nationalarchives.gov.uk/ukgwa/20140325033018id_/http://www.dwp.gov.uk/docs/benefitrates2011.pdf
   - 2011-12 and 2012-13: "Schedule of proposed benefit rates from April 2012". Download: https://webarchive.nationalarchives.gov.uk/ukgwa/20140103094456id_/http://www.dwp.gov.uk/docs/benefitrates2012.pdf
   - The `id_` in these archive URLs returns the raw file rather than the archive viewer page.
   - April 2013 (CSV): https://assets.publishing.service.gov.uk/media/5a7c72e840f0b626628ac231/benefit-rates.csv
   - 2014-15: https://assets.publishing.service.gov.uk/media/5a748212ed915d0e8bf18db3/Benefit_and_Pension_rates_2014-15.pdf
   - 2015-16: https://assets.publishing.service.gov.uk/media/5a7eac8fed915d74e33f1b40/proposed_benefit_and_pension_rates_2015_to_2016.pdf
   - 2016-17: https://assets.publishing.service.gov.uk/media/5a7f304fed915d74e33f4e0d/proposed_benefit_and_pension_rates_2016_to_2017.pdf. Agrees with the April 2016 final list at https://assets.publishing.service.gov.uk/media/5a7f6f3eed915d74e33f668c/benefit-and-pension-rates-from-6-april-2016.pdf
   - 2017-18: https://assets.publishing.service.gov.uk/media/5a809e8be5274a2e87dbad87/proposed-benefit-and-pension-rates-2017-to-2018.pdf
   - 2018-19: https://assets.publishing.service.gov.uk/media/5ac4abbae5274a0b107ead7e/proposed-benefit-and-pension-rates-2018-to-2019.pdf
   - 2019-20 to 2027-28: the gov.uk HTML pages `https://www.gov.uk/government/publications/benefit-and-pension-rates-YYYY-to-YYYY`. Each was cross-checked against the PDF attached to the same page; all values agreed. Where the HTML lacked a row (the ESA 25+ personal allowance in 2024-25 and 2025-26), I used the PDF:
     - 2024-25 PDF: https://assets.publishing.service.gov.uk/media/660d236c38f66c001184a967/benefit-pension-rates-2024-2025.pdf
     - 2025-26 PDF: https://assets.publishing.service.gov.uk/media/67efe453cb0feef57df7e571/benefit_and_pension_rates_2025_to_2026.pdf
     - 2026-27 PDF: https://assets.publishing.service.gov.uk/media/69931706ceeaa48d377f6bd5/Benefit-and-pension-rates-2026-2027.pdf
     - 2027-28 proposed rates PDF, published 11 Nov 2026: https://assets.publishing.service.gov.uk/media/6af3064dd6f102e67326eb1b/benefit_and_pension_rates_27_28.pdf
3. **National Insurance Act 1911**, as enacted, from the legislation.gov.uk PDF: https://www.legislation.gov.uk/ukpga/Geo5/1-2/55/pdfs/ukpga_19110055_en.pdf
   - The rates are in the Fourth Schedule, Part I, Table A, "Ordinary Rates" (PDF page 111, Act page 447).
   - The Act's wording: *"Sickness benefit: for men, the sum of 10s. a week throughout the whole period of twenty-six weeks; for women, the sum of 7s. 6d. a week…"*
   - Decimal equivalents: 10s = £0.50 and 7s 6d = £0.375. Disablement benefit was 5s.
   - The schedule also has Table B, "Reduced Rates in the case of Unmarried Minors"; Table C, "Reduced Rates for Persons over Fifty in certain cases"; and Table D, "Rates and Conditions for Married Women". Their scope is set by the sections the schedule cites, which I did not review.
   - Section 8(8)(b) bars sickness benefit until 26 weeks of insurance and 26 weekly contributions. I did not verify the first payment date.
   - The common "10s for 13 weeks then 5s" description does not match the Act as enacted, which gives 26 weeks at the full rate.
4. **ESA Regulations 2008 (SI 2008/794)**, Schedule 4 Part 4, as made: https://www.legislation.gov.uk/uksi/2008/794/schedule/4/made
   - Work-related activity component £24.00; support component £29.00. Personal allowance 25+ £60.50, which matches Abstract Table 21 for October 2008.
   - I used it only for the October 2008 component amounts, because no DWP rates table covering October 2008 was found.

## Price indices and base year

- **Base: April 2025 prices**, the Abstract 2025's own base. The real values are "real value at date of up-rating". The Abstract also publishes an average real value over the period each rate applied; that is not included here.
- **CPI** is ONS series D7BT, "CPI INDEX 00: ALL ITEMS 2015=100", monthly from January 1988: https://www.ons.gov.uk/economy/inflationandpriceindices/timeseries/d7bt/mm23 (release of 18 Nov 2026).
  - The Abstract publishes CPI real values only from April 1988. CPI is its main index.
- **RPI** is ONS series CHAW, "RPI All Items Index: Jan 1987=100": https://www.ons.gov.uk/economy/inflationandpriceindices/timeseries/chaw/mm23
  - The Abstract publishes RPI real values from 1948. Only RPI spans the whole 1948 to 2026 period. ONS says RPI does not meet the standard for accredited official statistics (Abstract Note 1).
- **April 2025 base values.** Per its Note 53, the Abstract uses ONS-revised April 2025 index values rounded to one decimal place: CPI 138.0 and RPI 402.0. ONS's published series still show 138.2 and 402.2. I used 138.0 and 402.0 so the computed rows sit on the same footing as the published ones.
- **Computed rows** are cash × index(April 2025) / index(month of up-rating). I used April for the April up-ratings and October 2008 for ESA at introduction.
  - Validation: the method reproduced 139 of the 140 published CPI real values in Tables 16, 21, 22, 24, 26, 28 and 30 to within 1p.
  - The one exception is the UC "From October 2021" row. Abstract Note 38 presents it as if in force from April 2021 and deflates it with April 2021 CPI.
- **Converting to April 2026 prices** (2026-27 rates in force): multiply any CPI real value by 142.1/138.0 = 1.0297, or any RPI real value by 414.4/402.0 = 1.0308. These are D7BT and CHAW for April 2026.
- **1911 deflator.** ONS CDKO, which ONS titles "Retail Prices Index: Long run series: 1800 to 2024: Jan 1974=100", annual averages: 1911 = 9.6 and 1913 = 9.8. URL: https://www.ons.gov.uk/economy/inflationandpriceindices/timeseries/cdko/mm23
  - CDKO is an RPI-based long-run series, not CPI.
  - The April 2025 CDKO value (1586.7) was scaled by 402.0/402.2.
  - Check against the Abstract: CDKO turns the July 1948 sickness benefit of £1.30 into £66.1 at April 2025 prices, against the Abstract's £65.99. The difference is about 0.2%.
  - Results: 10s in 1911 is about £82.60 at April 2025 prices (£80.91 using 1913 prices). 7s 6d is £61.95 (£60.69).
  - These are annual-average, RPI-based estimates over more than a century. Treat them as indicative.

## Definitions and breaks (do not splice silently)

- **Sickness benefit, 1948 to 1994 (Table 28).** Standard rate for a single person with no dependant additions.
  - After September 1971 it was the short-term benefit; invalidity benefit took over long-term cases.
  - The Abstract's dates are up-rating months; the first is July 1948.
- **Invalidity benefit, 1971 to 1994 (Table 30).** The rows before September 1971 in the Abstract's table repeat sickness benefit; I dropped them because invalidity benefit did not exist yet.
  - From October 1973 the Table 30 rate exceeds sickness benefit (7.75 against 7.35). That fits the invalidity pension basic rate.
  - The Abstract does not say whether the age-related invalidity allowance is included. Treat the series as invalidity pension, single person.
- **Incapacity benefit (April 1995 onwards).** Three rates:
  - Short-term lower rate, weeks 1 to 28. This is the sickness benefit successor.
  - Short-term higher rate, weeks 29 to 52.
  - Long-term rate, week 53 onward. This is the invalidity benefit successor.

  The long-term rate excludes age additions. The rates are still published to 2027-28 for remaining cases, although the benefit closed to new claims when ESA started.
  - Like-for-like long-term chain: invalidity pension (Table 30), then incapacity benefit long-term (Table 26). The cash rate runs from £57.60 (invalidity, April 1994) to £58.85 (incapacity long-term, April 1995). Eligibility rules changed in 1995; the tables do not cover that.
- **ESA (October 2008 onwards).**
  - Abstract Table 21 is the **personal allowance only**: single, 25 or over.
  - **Support group = personal allowance + support component.** **WRAG = personal allowance + work-related activity component.** Both appear as `DERIVED` rows. The WRAC closed to new claims from April 2017.
  - The main ESA series uses **contributory/new style** amounts.
  - From 2026-27 DWP lists separate **income-related ESA** amounts:
    - 2026-27: personal allowance 97.75 and support component 48.50 (frozen), against new style 95.55 + 50.35.
    - 2027-28: 102.93 + 48.92, against 98.90 + 52.10.
    - Both sets are in the CSV.
  - Context, not taken from the tables: components were payable only after the initial assessment phase, so the October 2008 'support group' total is a schedule rate, not an amount new claimants received straight away.
- **UC health element (April 2013 onwards).** **LCWRA is a monthly amount** added to the standard allowance. Weekly equivalent = monthly × 12 / 52, which the CSV notes say on every row.
  - LCW element: closed to new claims from April 2017; included for completeness.
  - **From April 2026 there are two LCWRA amounts:**
    - standard (new claimants): £217.26 a month in 2026-27, frozen at £217.26 for 2027-28;
    - protected (pre-2026 claimants, severe conditions criteria, terminally ill): £429.80 in 2026-27 and £441.41 proposed for 2027-28. The 2025-26 single rate was £423.27.
  - `DERIVED` "standard allowance + LCWRA" totals exist for both amounts.
  - The UC standard allowance for 2020-21 and April 2021 includes the temporary £20 a week uplift. The Abstract gives three separate rows: the April 2020 announced rate (never paid, so no derived total), the uplifted April 2020 and 2021 rates, and the October 2021 rate without the uplift.
- **Extra-costs benefits.** AA higher rate, DLA care highest rate and PIP enhanced daily living carry identical cash amounts in every year covered (2009/10 to 2027-28). DLA closed to new working-age claims as PIP was introduced from April 2013.
- **Like-for-like.** The out-of-work series move between contributory short-term, contributory long-term and (in UC) means-tested structures. A UC or ESA household may also get other elements. The figures are single-person basic rates, not household incomes.

## Cross-checks performed

- Every year where two DWP documents overlap agreed, except one case. For 2021-22 UC standard allowance, the 2021-22 document shows £411.51 (with uplift) and the 2022-23 document's previous-year column shows £324.84 (after October 2021). Both are correct for different parts of the year, and the Abstract carries both.
- All 46 overlapping Abstract/rates-document values agreed: ESA personal allowance, IB long-term and UC standard allowance.
- The HTML and PDF versions agreed for 2019-20 to 2027-28.

## Gaps

- **Attendance allowance before April 2009, and DLA care before April 2010.** No DWP rates table online that I could find. The Abstract has no AA table in any edition I checked.
  - Possible fill sources, not used: the annual Social Security Benefits Up-rating Orders on legislation.gov.uk, and the Secretary of State's up-rating statements in Hansard. Both are official but are not DWP rates tables, and need a decision on whether to use them.
  - AA started in 1971 (DLA in 1992, PIP in 2013). Those earlier years are unfilled.
- **AA higher rate 2009-10 (£70.35) and ESA 2009-10 components.** Read from the 2010 statement, whose PDF text layer is partly garbled. Each value was tied to its label by row order. The neighbouring 2010 column matches the 2011 document exactly, and ESA 25+ (£64.30) matches the Abstract. I could not read DLA 2009-10 reliably, so it is omitted.
- **ESA October 2008 components** come from statute (SI as made), not a DWP rates table.
- **2012-13** extra-costs and ESA component rates have one DWP source (`benefitrates2012`, current-year column). ESA personal allowance and IB long-term for that year match the Abstract.
- **Not covered:** severe disablement allowance and invalid care allowance/carer's allowance, plus all dependant additions. The Abstract's "person plus adult dependant" tables (29, 31, 23, 25, 27) are in the ODS but not extracted.
- **No real values for 2027-28 proposed rates**, because there is no April 2027 index yet.
- **No CPI real values before 1988.** Use the RPI rows for anything before that.

## Reproduction

`scripts/download.sh` does not fetch the rates sources; their addresses are listed above, and `data/rates_inputs/` holds the parsed inputs. `scripts/parse_rates.py` extracts the rates documents; `scripts/build_rates.py` builds the CSV and prints its cross-checks.
