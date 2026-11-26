"""Build sickness/disability benefit history CSVs from official sources.
Usage: python3 -I build.py <downloads_dir> <out_dir>
"""
import sys, os, re
import openpyxl
import pandas as pd

DL, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from longparse import parse  # noqa: E402

DWP_FILE = os.path.join(DL, 'autumn2026.xlsx')
DWP_URL = ('https://assets.publishing.service.gov.uk/media/6b00617707e86cba56db9779/'
           'Benefit-Expenditure-and-Caseloads-Tables-Autumn-2026..xlsx')
DWP_NAME = 'DWP Benefit expenditure and caseload tables 2026: Outturn and forecast, Autumn Budget 2026 (published 24 Nov 2026)'
OBR_PFD_URL = 'https://obr.uk/download/public-finances-databank-october-2026-efo/'
OBR_PFD_NAME = 'OBR Public finances databank, October 2026 EFO (Aggregates (£bn))'
OBR_WTR24_URL = 'https://obr.uk/download/welfare-trends-report-october-2024-charts-and-tables/'
OBR_WTR24_NAME = 'OBR Welfare trends report October 2024: charts and tables'
OBR_WTR19_URL = 'https://obr.uk/download/january-2019-welfare-trends-report-charts-tables/'
OBR_WTR19_NAME = 'OBR Welfare trends report January 2019: charts and tables'

DEVOLVED_2020 = {'Attendance Allowance', 'Disability Living Allowance', 'Personal Independence Payment',
                 'Severe Disablement Allowance', 'Industrial injuries benefits (AME)'}


def fy(y):  # '1948/49' -> '1948-49'
    return y.replace('/', '-')


df = parse(DWP_FILE)
df['v'] = pd.to_numeric(df['value'], errors='coerce')


def dwp_series(sheet, row, expect, unitpat=None):
    d = df[(df.sheet == sheet) & (df.row == row)]
    if unitpat:
        d = d[d.unit.str.contains(unitpat, regex=False)]
    assert len(d) > 0, (sheet, row)
    lab = d.label.iloc[0]
    assert lab.strip().lower().startswith(expect.lower()), (sheet, row, lab, expect)
    d = d[['year', 'status', 'v', 'value']].copy()
    return d


def trim_leading(d, drop_zero_years_before_first_nonzero=True):
    """Drop rows before first non-zero value and blank/non-numeric cells; keep zeros after start."""
    d = d[d.v.notna()].copy()
    nz = d[d.v != 0]
    if len(nz) == 0:
        return d.iloc[0:0]
    first = nz.year.iloc[0]
    d = d[d.year >= first]
    return d


def trim_trailing_zero(d):
    """Drop trailing exact zeros after a benefit has closed (e.g. Mobility Allowance after 1992/93)."""
    nz = d[d.v != 0]
    if len(nz) == 0:
        return d
    last = nz.year.iloc[-1]
    return d[d.year <= last]


# ---------- GDP ----------
wb = openpyxl.load_workbook(os.path.join(DL, 'obr_pfd_oct2026.xlsx'), data_only=True)
ws = wb['Aggregates (£bn)']
assert ws.cell(4, 31).value == 'Nominal GDP (£ billion)' and ws.cell(5, 31).value == 'BKTL'
gdp_rows = []
for r in range(8, 94):
    y = ws.cell(r, 2).value
    v = ws.cell(r, 31).value
    if isinstance(v, (int, float)):
        gdp_rows.append(dict(fiscal_year=y, gdp_gbp_m=round(v * 1000, 3), source_name=OBR_PFD_NAME,
                             source_url=OBR_PFD_URL,
                             series_id='BKTL (ONS code; nominal GDP at current market prices, UK; OBR forecast from 2026-27)',
                             is_forecast=int(y >= '2026-27')))
gdp = pd.DataFrame(gdp_rows)
# DWP's own GDP denominator (used for DWP published shares), kept separately for reproducibility
dd = dwp_series('GB welfare', 56, 'GDP denominator')
dd = trim_leading(dd)
dwp_gdp = pd.DataFrame(dict(fiscal_year=dd.year.map(fy), gdp_gbp_m=dd.v.values,
                            source_name=DWP_NAME + " - 'GB welfare' tab, 'GDP denominator' (tab states: 'Deflators and Denominators sourced from the Office for National Statistics')",
                            source_url=DWP_URL,
                            series_id='DWP GDP denominator (money GDP, UK; used by DWP for its published shares of GDP; NOT used for computed shares here)',
                            is_forecast=(dd.status == 'Forecast').astype(int).values))
gdp_all = pd.concat([gdp, dwp_gdp], ignore_index=True)
gdp_map = dict(zip(gdp.fiscal_year, gdp.gdp_gbp_m))

# ---------- Spending ----------
SPEND = [
    # (benefit name, sheet, row, expected label start, unit filter, sheet_table text)
    ('Sickness Benefit', 'Table 1a', 60, 'Sickness Benefit', 'nominal', 'Table 1a: Expenditure by benefit (£m nominal), row "Sickness Benefit"'),
    ('Invalidity Benefit', 'Table 1a', 38, 'Invalidity Benefit', 'nominal', 'Table 1a, row "Invalidity Benefit"'),
    ('Incapacity Benefit', 'Table 1a', 34, 'Incapacity Benefit', 'nominal', 'Table 1a, row "Incapacity Benefit"'),
    ('Severe Disablement Allowance', 'Table 1a', 59, 'Severe Disablement Allowance', 'nominal', 'Table 1a, row "Severe Disablement Allowance" (includes predecessor Non-contributory Invalidity Pension)'),
    ('Employment and Support Allowance (total)', 'Table 1a', 22, 'Employment and Support Allowance', 'nominal', 'Table 1a, row "Employment and Support Allowance"'),
    ('Employment and Support Allowance (contributory)', 'Table 1a', 23, 'of which contributory', 'nominal', 'Table 1a, row "ESA - of which contributory"'),
    ('Employment and Support Allowance (income-based)', 'Table 1a', 24, 'of which income-based', 'nominal', 'Table 1a, row "ESA - of which income-based"'),
    ('Attendance Allowance', 'Table 1a', 7, 'Attendance Allowance', 'nominal', 'Table 1a, row "Attendance Allowance"'),
    ('Mobility Allowance', 'Table 1a', 47, 'Mobility Allowance', 'nominal', 'Table 1a, row "Mobility Allowance"'),
    ('Disability Living Allowance', 'Table 1a', 18, 'Disability Living Allowance', 'nominal', 'Table 1a, row "Disability Living Allowance"'),
    ('Personal Independence Payment', 'Table 1a', 55, 'Personal Independence Payment', 'nominal', 'Table 1a, row "Personal Independence Payment"'),
    ('Industrial injuries benefits (AME)', 'Table 1a', 37, 'Industrial injuries benefits in AME', 'nominal', 'Table 1a, row "Industrial injuries benefits in AME" (IIDB, REA, Retirement Allowance, Industrial Death Benefit, other; excludes DEL-funded Pneumoconiosis 1979 and Mesothelioma schemes)'),
    ('Statutory Sick Pay', 'Table 1a', 68, 'Statutory Sick Pay', 'nominal', 'Table 1a, row "Statutory Sick Pay"'),
    ('Universal Credit Health Element', 'Table 4', 17, 'Universal Credit Health Element', 'nominal', 'Table 4, row "Universal Credit Health Element"'),
    ('UC standard allowance for those with health conditions', 'Table 4', 18, 'Universal Credit Standard Allowance Element', 'nominal', 'Table 4, row "Universal Credit Standard Allowance Element"'),
    ('UC for those with health conditions - fit note (awaiting WCA)', 'Incapacity benefits', 43, 'of which fit note', 'nominal', "'Incapacity benefits' tab, UC for those with health conditions, row \"of which fit note\""),
    ('UC for those with health conditions - LCW', 'Incapacity benefits', 44, 'of which limited capability for work', 'nominal', "'Incapacity benefits' tab, row \"of which limited capability for work\""),
    ('UC for those with health conditions - LCWRA', 'Incapacity benefits', 45, 'of which limited capability for work and work-related', 'nominal', "'Incapacity benefits' tab, row \"of which limited capability for work and work-related activity\""),
]

rows = []


def add_spend(name, d, sheet_table, coverage_fn, source_name=DWP_NAME, source_url=DWP_URL):
    for _, r in d.iterrows():
        y = fy(r.year)
        g = gdp_map.get(y)
        rows.append(dict(fiscal_year=y, benefit=name, cash_gbp_m=round(float(r.v), 3),
                         pct_gdp=(round(float(r.v) / g * 100, 5) if g else None),
                         pct_gdp_method='computed',
                         coverage=coverage_fn(name, y), source_name=source_name, source_url=source_url,
                         sheet_table=sheet_table, is_forecast=int(r.status == 'Forecast')))


def cov(name, y):
    if name == 'Industrial injuries benefits (AME)':
        return 'GB' if y < '2020-21' else 'GB excl. Scottish IIDB (Note 4: IIDB in Scotland no longer included from 2020/21)'
    if name in DEVOLVED_2020:
        return 'GB' if y < '2020-21' else 'E&W'
    return 'GB'


for name, sheet, row, expect, unitpat, st in SPEND:
    d = dwp_series(sheet, row, expect, unitpat)
    d = trim_trailing_zero(trim_leading(d))
    add_spend(name, d, st, cov)

# UC for those with health conditions: split at the methodological break (2014/15-2018/19 legacy-equivalent estimate)
d = dwp_series('Incapacity benefits', 42, 'Universal Credit for those with health conditions', 'nominal')
d = trim_leading(d)
add_spend('UC for those with health conditions (legacy-equivalent proxy estimate, older model)', d[d.year < '2019/20'],
          "'Incapacity benefits' tab, row \"Universal Credit for those with health conditions\" (standard allowance + health element), 2014/15-2018/19 (see Notes 21 and 27)", cov)
add_spend('UC for those with health conditions (standard allowance + health element)', d[d.year >= '2019/20'],
          "'Incapacity benefits' tab, row \"Universal Credit for those with health conditions\" (= Table 4 rows UC Health Element + UC Standard Allowance Element)", cov)

# E&W-consistent series derived from Table 4(ii) (sum of published age-group rows)
t4ii = df[(df.sheet == 'Table 4 (ii)') & df.unit.str.contains('nominal', regex=False)]


def t4ii_row(row, expect):
    d = t4ii[t4ii.row == row]
    assert d.label.iloc[0].lower().startswith(expect.lower()), (row, d.label.iloc[0])
    return d.set_index('year')[['v', 'status']]


ew = {
    'Disability Living Allowance (E&W-consistent, derived)': [(7, 'Disability Living Allowance'), (11, 'Disability Living Allowance'), (26, 'Disability Living Allowance')],
    'Personal Independence Payment (E&W-consistent, derived)': [(13, 'Personal Independence Payment'), (28, 'Personal Independence Payment')],
    'Attendance Allowance (E&W-consistent, derived)': [(25, 'Attendance Allowance')],
}
for name, parts in ew.items():
    s = None
    for row, expect in parts:
        x = t4ii_row(row, expect)
        s = x.v.fillna(0) if s is None else s.add(x.v.fillna(0), fill_value=0)
        status = x.status
    d = pd.DataFrame({'year': s.index, 'v': s.values, 'status': status.reindex(s.index).values})
    d = trim_leading(d)
    add_spend(name, d, 'Table 4 (ii) (GB coverage for reserved benefits, E&W coverage for devolved benefits throughout): sum of age-group rows ' + ', '.join(str(p[0]) for p in parts),
              lambda n, y: 'E&W')

spend = pd.DataFrame(rows)
# 2014/15-2018/19 UC standard allowance values are the legacy-equivalent proxy (already in the proxy series): keep the
# standard-allowance series on the post-2019/20 basis only, so no series mixes bases.
spend = spend[~((spend.benefit == 'UC standard allowance for those with health conditions') & (spend.fiscal_year < '2019-20'))]

# sanity: E&W derived equals Table 1a from 2020-21
for a, b in [('Disability Living Allowance (E&W-consistent, derived)', 'Disability Living Allowance'),
             ('Personal Independence Payment (E&W-consistent, derived)', 'Personal Independence Payment'),
             ('Attendance Allowance (E&W-consistent, derived)', 'Attendance Allowance')]:
    x = spend[spend.benefit == a].set_index('fiscal_year').cash_gbp_m
    y = spend[spend.benefit == b].set_index('fiscal_year').cash_gbp_m
    common = [k for k in x.index if k >= '2020-21']
    diff = (x[common] - y[common]).abs().max()
    print('check E&W vs Table1a', b, 'max abs diff 2020-21+ =', round(diff, 3))
# sanity: UC health total = health element + std allowance
u = spend[spend.benefit.str.startswith('UC for those with health conditions (standard')].set_index('fiscal_year').cash_gbp_m
h = spend[spend.benefit == 'Universal Credit Health Element'].set_index('fiscal_year').cash_gbp_m
sa = spend[spend.benefit == 'UC standard allowance for those with health conditions'].set_index('fiscal_year').cash_gbp_m
print('check UC health = HE + SA, max diff', round((u - (h.reindex(u.index).fillna(0) + sa.reindex(u.index))).abs().max(), 4))

# ---------- Caseloads ----------
UC_MEASURE = ('Average over financial year; number of UC benefit units in receipt of the health-related award (LCW/LCWRA, or fit note awaiting WCA) - unit per UC tab footnote: element caseloads relate to benefit units; '
              'includes those also on ESA (overlap published separately); experimental, outturn contains estimates (Note 22)')
CASE = [
    ('Attendance Allowance', 'Table 1c', 7, 'Attendance Allowance', 'Average over financial year; claimants entitled (in payment + entitlement without payment)', 'Table 1c: Caseloads by benefit, row "Attendance Allowance"'),
    ('Attendance Allowance', 'Table 1c', 8, 'of which in payment', 'Average over financial year; claimants in payment only', 'Table 1c, row "AA - of which in payment"'),
    ('Mobility Allowance', 'Table 1c', 47, 'Mobility Allowance', 'Average over financial year; claimants', 'Table 1c, row "Mobility Allowance"'),
    ('Disability Living Allowance', 'Table 1c', 20, 'Disability Living Allowance', 'Average over financial year; claimants entitled (in payment + entitlement without payment)', 'Table 1c, row "Disability Living Allowance"'),
    ('Disability Living Allowance', 'Table 1c', 21, 'of which in payment', 'Average over financial year; claimants in payment only', 'Table 1c, row "DLA - of which in payment"'),
    ('Personal Independence Payment', 'Table 1c', 51, 'Personal Independence Payment', 'Average over financial year; claimants entitled (in payment + entitlement without payment)', 'Table 1c, row "Personal Independence Payment"'),
    ('Personal Independence Payment', 'Table 1c', 52, 'of which in payment', 'Average over financial year; claimants in payment only', 'Table 1c, row "PIP - of which in payment"'),
    ('Sickness Benefit', 'Incapacity benefits', 160, 'Sickness Benefit', 'Average over financial year; claimants', "'Incapacity benefits' tab caseload block, row \"Sickness Benefit\""),
    ('Invalidity Benefit', 'Incapacity benefits', 150, 'Invalidity Benefit', 'Average over financial year; claimants incl. credits-only cases (credits-only split published 1984/85-1994/95 only)', "'Incapacity benefits' tab caseload block, row \"Invalidity Benefit\""),
    ('Incapacity Benefit', 'Table 1c', 33, 'Incapacity Benefit', 'Average over financial year; claimants incl. credits-only cases', 'Table 1c, row "Incapacity Benefit"'),
    ('Incapacity Benefit', 'Table 1c', 34, 'of which in payment', 'Average over financial year; claimants in payment only (excl. credits only)', 'Table 1c, row "IB - of which in payment"'),
    ('Severe Disablement Allowance', 'Table 1c', 54, 'Severe Disablement Allowance', 'Average over financial year; claimants (includes predecessor Non-contributory Invalidity Pension)', 'Table 1c, row "Severe Disablement Allowance"'),
    ('Employment and Support Allowance (total)', 'Table 1c', 24, 'Employment and Support Allowance', 'Average over financial year; claimants incl. credits-only cases', 'Table 1c, row "Employment and Support Allowance"'),
    ('Employment and Support Allowance (credits only)', 'Table 1c', 28, 'of which credits only', 'Average over financial year; credits-only cases (no payment)', 'Table 1c, row "ESA - of which credits only"'),
    ('Industrial injuries benefits', 'Table 1c', 37, 'Industrial Injuries benefits', 'Average over financial year; claimants', 'Table 1c, row "Industrial Injuries benefits"'),
    ('UC for those with health conditions (standard allowance + health element)', 'Incapacity benefits', 168, 'Universal Credit for those with health conditions', UC_MEASURE, "'Incapacity benefits' tab caseload block, row \"Universal Credit for those with health conditions**\""),
    ('UC for those with health conditions - fit note (awaiting WCA)', 'Incapacity benefits', 169, 'of which fit note', UC_MEASURE + ' - fit note (awaiting WCA) subgroup', "'Incapacity benefits' tab, row \"of which fit note\""),
    ('UC for those with health conditions - LCW', 'Incapacity benefits', 170, 'of which limited capability for work', UC_MEASURE + ' - LCW subgroup', "'Incapacity benefits' tab, row \"of which limited capability for work\""),
    ('UC for those with health conditions - LCWRA', 'Incapacity benefits', 171, 'of which limited capability for work and work-related', UC_MEASURE + ' - LCWRA subgroup', "'Incapacity benefits' tab, row \"of which LCWRA\""),
    ('UC for those with health conditions also on ESA (overlap)', 'Incapacity benefits', 173, 'of which, Universal Credit for those with health conditions also', 'Average over financial year; modelled overlap of UC-health and ESA claimants (experimental)', "'Incapacity benefits' tab, row \"of which, UC for those with health conditions also in receipt of ESA\""),
]
crow = []
for name, sheet, row, expect, measure, st in CASE:
    d = dwp_series(sheet, row, expect)
    d = trim_trailing_zero(trim_leading(d))
    for _, r in d.iterrows():
        y = fy(r.year)
        crow.append(dict(fiscal_year=y, benefit=name, caseload_thousands=float(r.v), measure=measure,
                         coverage=cov(name if name != 'Industrial injuries benefits' else 'Industrial injuries benefits (AME)', y),
                         source_name=DWP_NAME, source_url=DWP_URL, sheet_table=st, is_forecast=int(r.status == 'Forecast')))
case = pd.DataFrame(crow)

# ---------- Grouped ----------
grows = []


def add_group(name, d, unit, mtype, method, coverage_fn, definition, source_name, source_url, st, forecast_fn):
    for _, r in d.iterrows():
        y = r.year if '-' in r.year else fy(r.year)
        grows.append(dict(fiscal_year=y, series_name=name, value=float(r.v), unit=unit, measure_type=mtype,
                          pct_gdp_method=method, coverage=coverage_fn(y), definition=definition,
                          source_name=source_name, source_url=source_url, sheet_table=st, is_forecast=forecast_fn(r)))


dwp_fc = lambda r: int(r.status == 'Forecast')
cov_dwp = lambda y: 'GB to 2019-20; E&W for devolved benefits (AA, DLA, PIP, SDA, IIDB) from 2020-21; GB for reserved benefits'

DEF_T4_DI = ("DWP Table 4 'Disability and Incapacity Benefits Total' = Disability Benefits (Attendance Allowance, Disability Living Allowance, Mobility Allowance, Personal Independence Payment) + "
             "Incapacity Benefits (Employment and Support Allowance, Incapacity Benefit, Income Support (incapacity/sick and disabled), Invalidity Benefit, Severe Disablement Allowance, Sickness Benefit, "
             "UC Health Element and UC Standard Allowance Element for households with LCW/LCWRA/awaiting WCA). Note 26: benefits explicitly directed at disabled people and people with health conditions; "
             "disability premiums in other benefits/tax credits and non-disability benefits (e.g. State Pension) excluded. UC health figures 2014/15-2018/19 are legacy-equivalent estimates (Note 27).")
T4 = [
    ('DWP Table 4: Disability and Incapacity Benefits Total', 4, 'Disability and Incapacity Benefits Total', DEF_T4_DI),
    ('DWP Table 4: of which Disability Benefits', 5, 'of which Disability Benefits', 'Attendance Allowance + Disability Living Allowance + Mobility Allowance + Personal Independence Payment (Table 4).'),
    ('DWP Table 4: of which Incapacity Benefits', 10, 'of which Incapacity Benefits', 'ESA + Incapacity Benefit + Income Support (incapacity/sick and disabled) + Invalidity Benefit + Severe Disablement Allowance + Sickness Benefit + UC Health Element + UC Standard Allowance Element (health) (Table 4).'),
    ('DWP Table 4: Disability, Incapacity and Carers Benefits Total', 19, 'Disability, Incapacity and Carers Benefits Total', "Disability and Incapacity Benefits Total + Carers Benefits (Carer's Allowance, Income Support for carers, UC Carer Element) (Table 4)."),
    ('DWP Table 4: Broader Definition Total', 25, 'Broader Definition Total', 'Disability, Incapacity and Carers Benefits Total + additional disability benefits (Access to Work, AFIP, CTC disabled child elements, UC Disabled Child Element) + Industrial Injuries Benefits (incl. DEL schemes) + UC housing element for UC-health households + associated Housing Benefit + Cost of Living Payments to these groups (Table 4).'),
]
for name, row, expect, defin in T4:
    d = trim_leading(dwp_series('Table 4', row, expect, 'nominal'))
    add_group(name, d, '£m nominal', 'cash', '', cov_dwp, defin, DWP_NAME, DWP_URL, f'Table 4 (£m nominal), row {row} "{expect}"', dwp_fc)
    d2 = d.copy()
    d2['v'] = [ (v / gdp_map[fy(y)] * 100) for v, y in zip(d.v, d.year)]
    add_group(name, d2, 'per cent of GDP', 'pct_gdp', 'computed', cov_dwp, defin + ' Share computed as cash / OBR PFD Oct 2026 nominal GDP (BKTL).', DWP_NAME, DWP_URL, f'Table 4 (£m nominal), row {row}; GDP from OBR PFD Oct 2026', dwp_fc)
# DWP published share of GDP (row 94) - numerator is Disability and Incapacity Benefits Total, denominator DWP GDP denominator
d = trim_leading(dwp_series('Table 4', 94, 'Benefit expenditure to support disabled people and people with health conditions, as a share of Gross'))
d['v'] = d.v * 100
add_group('DWP Table 4: Disability and Incapacity Benefits Total', d, 'per cent of GDP', 'pct_gdp', 'published', cov_dwp,
          DEF_T4_DI + " Published share (Table 4 row 94) = Disability and Incapacity Benefits Total / DWP 'GDP denominator' (verified by back-calculation, e.g. 1978/79 1,950/191,578). Converted from fraction to per cent.",
          DWP_NAME, DWP_URL, 'Table 4, row 94 "Benefit expenditure to support disabled people and people with health conditions, as a share of Gross Domestic Product" (x100)', dwp_fc)
# Table 4 caseloads
for name, row, expect, defin in [
    ('DWP Table 4: caseload of Disability Benefits', 99, 'of which Disability Benefits', 'Sum of AA, DLA (each incl. entitlement without payment), Mobility Allowance and PIP caseloads; average over financial year; overlaps between benefits not removed.'),
    ('DWP Table 4: caseload of Incapacity Benefits', 110, 'of which Incapacity Benefits', 'ESA + IB + IVB + SB + SDA + UC for those with health conditions, minus UC/ESA overlap; excludes Income Support (incapacity) which overlaps; incl. credits-only cases; average over financial year.')]:
    d = trim_leading(dwp_series('Table 4', row, expect, 'thousands'))
    add_group(name, d, 'thousands', 'caseload', '', cov_dwp, defin, DWP_NAME, DWP_URL, f'Table 4 caseloads, row {row} "{expect}"', dwp_fc)
# Table 4(ii) E&W-consistent total
d = trim_leading(dwp_series('Table 4 (ii)', 4, 'Disability and Incapacity Benefits Total', 'nominal'))
add_group('DWP Table 4(ii): Disability and Incapacity Benefits Total (E&W coverage for devolved benefits throughout)', d, '£m nominal', 'cash', '', lambda y: 'GB for reserved benefits; E&W for devolved benefits (all years)',
          'As Table 4 Disability and Incapacity Benefits Total but with England & Wales figures throughout for devolved benefits (AA, DLA, PIP, SDA, IIDB) so there is no 2020/21 coverage break (Note 27). Available from 2002/03.',
          DWP_NAME, DWP_URL, 'Table 4 (ii) (£m nominal), row 4', dwp_fc)
# Incapacity tab total
DEF_INC = ("DWP 'Incapacity benefits' tab 'Total incapacity-related benefits': ESA, Incapacity Benefit, Invalidity Benefit, Sickness Benefit, Severe Disablement Allowance/NCIP, UC for those with health conditions "
           "(standard allowance + health element, incl. fit-note cases) and Income Support (incapacity/sick and disabled). Caseloads exclude Income Support and net off UC/ESA overlap. "
           "Before 1970/71 some benefits are combined in 'other benefits' in DWP tables (Note 14).")
d = trim_leading(dwp_series('Incapacity benefits', 4, 'Total incapacity-related benefits', 'nominal'))
PRE78 = ' 1948/49-1977/78 PORTION: the published total excludes means-tested support for sick/disabled people, because the Income Support (incapacity/sick and disabled) component is only populated from 1978/79; kept as a separate series to avoid a definitional break.'
for nm, sub, extra in [('DWP: Total incapacity-related benefits (1948-49 to 1977-78, excl. means-tested component)', d[d.year < '1978/79'], PRE78),
                       ('DWP: Total incapacity-related benefits', d[d.year >= '1978/79'], ' Series starts 1978/79, the first year the Income Support (incapacity) component is populated.')]:
    add_group(nm, sub, '£m nominal', 'cash', '', lambda y: 'GB (SDA E&W from 2020-21)', DEF_INC + extra, DWP_NAME, DWP_URL, "'Incapacity benefits' tab (£m nominal), row 4", dwp_fc)
    d2 = sub.copy(); d2['v'] = [v / gdp_map[fy(y)] * 100 for v, y in zip(sub.v, sub.year)]
    add_group(nm, d2, 'per cent of GDP', 'pct_gdp', 'computed', lambda y: 'GB (SDA E&W from 2020-21)', DEF_INC + extra + ' Share computed with OBR PFD Oct 2026 nominal GDP (BKTL).', DWP_NAME, DWP_URL, "'Incapacity benefits' tab row 4; GDP from OBR PFD Oct 2026", dwp_fc)
d = dwp_series('Incapacity benefits', 120, 'Total incapacity-related benefits')
d = d[(d.v.notna()) & (d.year >= '1978/79')]  # before 1978/79 only SDA/NCIP caseload is published (IVB/SB caseloads not available)
add_group('DWP: Total incapacity-related benefits caseload', d, 'thousands', 'caseload', '', lambda y: 'GB (SDA E&W from 2020-21)', DEF_INC + ' Series starts 1978/79: earlier published totals (1976/77-1977/78) contain only SDA/NCIP because IVB/SB caseloads are not published before 1978/79.', DWP_NAME, DWP_URL, "'Incapacity benefits' tab caseload block, row 120", dwp_fc)
# Disability tab total
DEF_DIS = "DWP 'Disability benefits' tab 'Total': DLA + PIP + Armed Forces Independence Payment + Attendance Allowance + Access to Work Grants + Mobility Allowance (caseload total sums benefits; overlaps not removed)."
d = trim_leading(dwp_series('Disability benefits', 4, 'Total', 'nominal'))
add_group('DWP: Disability benefits total', d, '£m nominal', 'cash', '', cov_dwp, DEF_DIS, DWP_NAME, DWP_URL, "'Disability benefits' tab (£m nominal), row 4 \"Total\"", dwp_fc)
d2 = d.copy(); d2['v'] = [v / gdp_map[fy(y)] * 100 for v, y in zip(d.v, d.year)]
add_group('DWP: Disability benefits total', d2, 'per cent of GDP', 'pct_gdp', 'computed', cov_dwp, DEF_DIS + ' Share computed with OBR PFD Oct 2026 nominal GDP (BKTL).', DWP_NAME, DWP_URL, "'Disability benefits' tab row 4; GDP from OBR PFD Oct 2026", dwp_fc)
d = trim_leading(dwp_series('Disability benefits', 51, 'Total'))
add_group('DWP: Disability benefits total caseload', d, 'thousands', 'caseload', '', cov_dwp, DEF_DIS, DWP_NAME, DWP_URL, "'Disability benefits' tab caseload block, row 51 \"Total\"", dwp_fc)

# OBR WTR October 2024 chart 1.1 (per cent of GDP) and 1.2 (prevalence)
wb24 = openpyxl.load_workbook(os.path.join(DL, 'obr_wtr_oct2024_charts.xlsx'), data_only=True)
DEF_OBR24 = ("OBR WTR Oct 2024 'incapacity benefits': income-replacement benefits for those who find it difficult to work due to ill health - ESA and UC health (both EXCLUDING assessment phase / fit-note cases), "
             "Incapacity Benefit, Invalidity Benefit, Sickness Benefit, Severe Disablement Allowance, Income Support (incapacity/sick and disabled). UC health spending = UC health + standard elements for "
             "LCW/LCWRA claimants only (report footnote 9). Outturn to 2023-24; 2024-25 onwards OBR March 2024 forecast. Values published in per cent of GDP. Great Britain only (report footnote 7). OBR spending/GDP vintages differ from DWP Autumn 2026 (e.g. 1978-79 IVB 0.415% here vs 0.437% computed from DWP cash/OBR Oct 2026 GDP).")
for sheet, hdr_row, unit, mtype, label_map in [
        ('C1.1', 25, 'per cent of GDP', 'pct_gdp', None),
        ('C1.2', 27, 'per cent of working-age population', 'prevalence', None)]:
    ws = wb24[sheet]
    years = [c.value for c in ws[hdr_row]]
    for r in range(hdr_row + 1, ws.max_row + 1):
        lab = ws.cell(r, 2).value
        if not lab:
            continue
        for j, y in enumerate(years):
            if isinstance(y, str) and re.match(r'\d{4}-\d{2}$', y):
                v = ws.cell(r, j + 1).value
                if isinstance(v, (int, float)):
                    grows.append(dict(fiscal_year=y, series_name=f'OBR WTR Oct 2024 ({sheet}): {lab.strip()}', value=float(v), unit=unit,
                                      measure_type=mtype, pct_gdp_method='published' if mtype == 'pct_gdp' else '',
                                      coverage='GB', definition=DEF_OBR24, source_name=OBR_WTR24_NAME, source_url=OBR_WTR24_URL,
                                      sheet_table=f'{sheet}: ' + ws.cell(2, 2).value, is_forecast=int(y >= '2024-25')))
# OBR WTR January 2019 chart 3.1
wb19 = openpyxl.load_workbook(os.path.join(DL, 'obr_wtr_jan2019_charts.xlsx'), data_only=True)
ws = wb19['C3.1']
years = [c.value for c in ws[27]]
DEF_OBR19 = ("OBR WTR Jan 2019 'disability benefits' (extra-costs benefits): Attendance Allowance, Mobility Allowance, Disability Living Allowance, Personal Independence Payment; Great Britain. "
             "Outturn to 2017-18; 2018-19 onwards OBR forecast (as of the report). GDP vintage as of January 2019. Published in per cent of GDP. Note on chart: AA caseloads interpolated for 1971-72 and 1972-73.")
for j, y in enumerate(years):
    if isinstance(y, str) and re.match(r'\d{4}-\d{2}$', y):
        v = ws.cell(28, j + 1).value
        if isinstance(v, (int, float)):
            grows.append(dict(fiscal_year=y, series_name='OBR WTR Jan 2019 (C3.1): Disability benefits spending relative to GDP', value=float(v), unit='per cent of GDP',
                              measure_type='pct_gdp', pct_gdp_method='published', coverage='GB', definition=DEF_OBR19, source_name=OBR_WTR19_NAME,
                              source_url=OBR_WTR19_URL, sheet_table='C3.1: Chart 3.1: Disability benefits spending relative to GDP', is_forecast=int(y >= '2018-19')))
group = pd.DataFrame(grows)
group['value'] = group['value'].round(6)

os.makedirs(OUT, exist_ok=True)
spend.to_csv(os.path.join(OUT, 'data_spending.csv'), index=False)
case.to_csv(os.path.join(OUT, 'data_caseload.csv'), index=False)
gdp_all.to_csv(os.path.join(OUT, 'data_gdp.csv'), index=False)
group.to_csv(os.path.join(OUT, 'data_grouped.csv'), index=False)

# summaries for notes
def span(d, key):
    out = []
    for k, g in d.groupby(key, sort=False):
        o = g[g.is_forecast == 0]
        f = g[g.is_forecast == 1]
        out.append((k, g.fiscal_year.min(), o.fiscal_year.max() if len(o) else '-', g.fiscal_year.max(), len(g)))
    return out
print('SPEND'); [print(' ', x) for x in span(spend, 'benefit')]
print('CASE'); [print(' ', x) for x in span(case.assign(k=case.benefit + ' | ' + case.measure.str[:40]), 'k')]
print('GROUP'); [print(' ', x) for x in span(group.assign(k=group.series_name + ' | ' + group.unit + ' | ' + group.pct_gdp_method), 'k')]
print('GDP', gdp.fiscal_year.min(), gdp.fiscal_year.max(), len(gdp), '| DWP denom', dwp_gdp.fiscal_year.min(), dwp_gdp.fiscal_year.max())
print(spend.shape, case.shape, group.shape, gdp_all.shape)
