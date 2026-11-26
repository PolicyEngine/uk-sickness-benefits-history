"""Build rates.csv from the DWP Abstract 2025, DWP benefit and pension rates documents,
ESA Regulations 2008 (as made) and the National Insurance Act 1911 (as enacted).

Usage: python3 -I scripts/build_rates.py data/rates_inputs data/processed/rates.csv
"""
import csv, json, sys, datetime as dt
import pandas as pd

S, OUT = sys.argv[1], sys.argv[2]

# ---------------------------------------------------------------- sources
ABS_NAME = 'DWP, Abstract of DWP benefit rate statistics 2025 (published 28 Jan 2026), data tables'
ABS_URL = 'https://assets.publishing.service.gov.uk/media/697391a9276692606c0137af/data-tables-abstract-of-dwp-benefit-rate-statistics-2025.ods'

RATES_SRC = {
    # fiscal year : (name, url, sheet/table note)
    'benefitrates2010': ('DWP, Work and Pensions - Social Security Benefit Up-rating: proposed rates of benefit for 2010 (Secretary of State statement table; dwp.gov.uk/docs/benefitrates2010.pdf, National Archives copy)',
                         'https://webarchive.nationalarchives.gov.uk/ukgwa/20130404012132id_/http://www.dwp.gov.uk/docs/benefitrates2010.pdf'),
    'benefitrates2011': ('DWP, The Department for Work and Pensions - Social Security Benefit Up-rating: proposed rates of benefit for 2011 (Minister for Pensions statement table; dwp.gov.uk/docs/benefitrates2011.pdf, National Archives copy)',
                         'https://webarchive.nationalarchives.gov.uk/ukgwa/20140325033018id_/http://www.dwp.gov.uk/docs/benefitrates2011.pdf'),
    'benefitrates2012': ('DWP, Schedule of proposed benefit rates from April 2012 (dwp.gov.uk/docs/benefitrates2012.pdf, National Archives copy)',
                         'https://webarchive.nationalarchives.gov.uk/ukgwa/20140103094456id_/http://www.dwp.gov.uk/docs/benefitrates2012.pdf'),
    '2013-14csv': ('DWP, Benefit and pension rates: April 2013 (CSV)',
                   'https://assets.publishing.service.gov.uk/media/5a7c72e840f0b626628ac231/benefit-rates.csv'),
    '2014-15': ('DWP, Proposed benefit and pension rates 2014 to 2015',
                'https://assets.publishing.service.gov.uk/media/5a748212ed915d0e8bf18db3/Benefit_and_Pension_rates_2014-15.pdf'),
    '2015-16': ('DWP, Proposed benefit and pension rates 2015 to 2016',
                'https://assets.publishing.service.gov.uk/media/5a7eac8fed915d74e33f1b40/proposed_benefit_and_pension_rates_2015_to_2016.pdf'),
    '2016-17': ('DWP, Proposed benefit and pension rates 2016 to 2017',
                'https://assets.publishing.service.gov.uk/media/5a7f304fed915d74e33f4e0d/proposed_benefit_and_pension_rates_2016_to_2017.pdf'),
    '2017-18': ('DWP, Proposed benefit and pension rates 2017 to 2018',
                'https://assets.publishing.service.gov.uk/media/5a809e8be5274a2e87dbad87/proposed-benefit-and-pension-rates-2017-to-2018.pdf'),
    '2018-19': ('DWP, Benefit and pension rates 2018 to 2019',
                'https://assets.publishing.service.gov.uk/media/5ac4abbae5274a0b107ead7e/proposed-benefit-and-pension-rates-2018-to-2019.pdf'),
    '2019-20': ('DWP, Benefit and pension rates 2019 to 2020', 'https://www.gov.uk/government/publications/benefit-and-pension-rates-2019-to-2020/proposed-benefit-and-pension-rates-2019-to-2020'),
    '2020-21': ('DWP, Benefit and pension rates 2020 to 2021', 'https://www.gov.uk/government/publications/benefit-and-pension-rates-2020-to-2021/benefit-and-pension-rates-2020-to-2021'),
    '2021-22': ('DWP, Benefit and pension rates 2021 to 2022', 'https://www.gov.uk/government/publications/benefit-and-pension-rates-2021-to-2022/benefit-and-pension-rates-2021-to-2022'),
    '2022-23': ('DWP, Benefit and pension rates 2022 to 2023', 'https://www.gov.uk/government/publications/benefit-and-pension-rates-2022-to-2023/proposed-benefit-and-pension-rates-2022-to-2023'),
    '2023-24': ('DWP, Benefit and pension rates 2023 to 2024', 'https://www.gov.uk/government/publications/benefit-and-pension-rates-2023-to-2024/benefit-and-pension-rates-2023-to-2024'),
    '2024-25': ('DWP, Benefit and pension rates 2024 to 2025', 'https://assets.publishing.service.gov.uk/media/660d236c38f66c001184a967/benefit-pension-rates-2024-2025.pdf'),
    '2025-26': ('DWP, Benefit and pension rates 2025 to 2026', 'https://assets.publishing.service.gov.uk/media/67efe453cb0feef57df7e571/benefit_and_pension_rates_2025_to_2026.pdf'),
    '2026-27': ('DWP, Benefit and pension rates 2026 to 2027', 'https://www.gov.uk/government/publications/benefit-and-pension-rates-2026-to-2027/proposed-benefit-and-pension-rates-2026-to-2027'),
    '2027-28': ('DWP, Proposed benefit and pension rates 2027 to 2028 (published 11 Nov 2026)', 'https://www.gov.uk/government/publications/benefit-and-pension-rates-2027-to-2028/proposed-benefit-and-pension-rates-2027-to-2028'),
}
ESA_SI = ('The Employment and Support Allowance Regulations 2008 (SI 2008/794), Schedule 4 Part 4, as made',
          'https://www.legislation.gov.uk/uksi/2008/794/schedule/4/made')
NIA = ('National Insurance Act 1911 (1 & 2 Geo. 5 c. 55), Fourth Schedule Part I Table A, as enacted',
       'https://www.legislation.gov.uk/ukpga/Geo5/1-2/55/pdfs/ukpga_19110055_en.pdf')

# ---------------------------------------------------------------- price indices
def ons(p):
    d = {}
    for r in csv.reader(open(p)):
        if len(r) == 2 and len(r[0]) == 8 and r[0][4] == ' ' and r[0][5:].isalpha():
            d[r[0]] = float(r[1])
        elif len(r) == 2 and len(r[0]) == 4 and r[0].isdigit():
            d[r[0]] = float(r[1])
    return d
CPI = ons(f'{S}/downloads/ons/d7bt.csv')
RPI = ons(f'{S}/downloads/ons/chaw.csv')
CDKO = ons(f'{S}/downloads/ons/cdko.csv')
MON = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']
# The Abstract 2025 uses ONS-revised April 2025 values rounded to 1 dp (its Note 53):
# CPI 138.0 (D7BT as published: 138.2) and RPI 402.0 (CHAW as published: 402.2).
CPI_BASE, RPI_BASE = 138.0, 402.0
BASE_LABEL_CPI = 'April 2025 prices, CPI (ONS D7BT, 2015=100; April 2025 = 138.0 as revised and used by the Abstract)'
BASE_LABEL_RPI = 'April 2025 prices, RPI (ONS CHAW, Jan 1987=100; April 2025 = 402.0 as revised and used by the Abstract)'
PUB_CPI = 'April 2025 prices, CPI, real value at date of up-rating as published in Abstract 2025'
PUB_RPI = 'April 2025 prices, RPI, real value at date of up-rating as published in Abstract 2025'

def idx(series, y, m):
    k = f'{y} {MON[m-1]}'
    if (y, m) == (2025, 4):
        return CPI_BASE if series is CPI else RPI_BASE
    return series.get(k)

def fy(y, m):
    s = y if m >= 4 else y - 1
    return f'{s}-{str(s+1)[2:]}'

rows = []
COLS = ['benefit', 'component', 'effective_date', 'weekly_rate_cash_gbp', 'real_value_gbp', 'real_price_base',
        'source_name', 'source_url', 'sheet_table',
        'fiscal_year', 'price_index', 'real_value_type', 'original_amount', 'original_frequency', 'status', 'notes']

def add(benefit, component, eff, fyear, weekly, real, base, rtype, src, url, table,
        orig=None, freq='weekly', status='in force', notes=''):
    pidx = 'none' if not base else ('RPI long-run (CDKO)' if 'CDKO' in base else ('CPI' if 'CPI' in base else 'RPI'))
    rows.append(dict(benefit=benefit, component=component, effective_date=eff, fiscal_year=fyear, price_index=pidx,
                     weekly_rate_cash_gbp=None if weekly is None else round(weekly, 4),
                     real_value_gbp='' if real is None else round(real, 2), real_price_base=base,
                     real_value_type=rtype, source_name=src, source_url=url, sheet_table=table,
                     original_amount=orig if orig is not None else weekly, original_frequency=freq,
                     status=status, notes=notes))

def add_computed(benefit, component, y, m, weekly, src, url, table, orig=None, freq='weekly',
                 status='in force', notes='', eff=None):
    eff = eff or f'{y}-{m:02d}'
    c, r = idx(CPI, y, m), idx(RPI, y, m)
    if c is None and r is None:
        add(benefit, component, eff, fy(y, m), weekly, None, '', 'none (no price index yet for this date)',
            src, url, table, orig, freq, status, notes)
        return
    if c is not None:
        add(benefit, component, eff, fy(y, m), weekly, weekly * CPI_BASE / c, BASE_LABEL_CPI,
            'computed: cash x CPI(Apr 2025)/CPI(month of up-rating)', src, url, table, orig, freq, status, notes)
    if r is not None:
        add(benefit, component, eff, fy(y, m), weekly, weekly * RPI_BASE / r, BASE_LABEL_RPI,
            'computed: cash x RPI(Apr 2025)/RPI(month of up-rating)', src, url, table, orig, freq, status, notes)

# ---------------------------------------------------------------- 1. Abstract 2025
X = pd.read_excel(f'{S}/downloads/abstract2025/abstract2025.ods', engine='odf', sheet_name=None, header=None)

def table(sheet, title_prefix):
    v = X[sheet]
    start = None
    for i in range(len(v)):
        if isinstance(v.iloc[i, 0], str) and v.iloc[i, 0].startswith(title_prefix) and str(v.iloc[i + 1, 0]).startswith('Date of up-rating'):
            start = i
            break
    hdr = [str(c) for c in v.iloc[start + 1].tolist()]
    out = []
    for i in range(start + 2, len(v)):
        r = v.iloc[i].tolist()
        if pd.isna(r[0]):
            break
        out.append(r)
    return v.iloc[start, 0], hdr, out

def num(x):
    return x if isinstance(x, (int, float)) and not pd.isna(x) else None

validation = []

def abstract_series(sheet, prefix, benefit, component, min_date=None, notes='', uc=False, status='in force'):
    title, hdr, data = table(sheet, prefix)
    tname = f'{sheet} / {title.split(":")[0]}'
    for r in data:
        d = r[0]
        if isinstance(d, (pd.Timestamp, dt.datetime)):
            y, m = d.year, d.month
            eff = f'{y}-{m:02d}'
            label_note = ''
        else:  # UC text rows e.g. 'April 2020 with temporary uplift'
            s = str(d)
            y = int([t for t in s.split() if t.isdigit() and len(t) == 4][0])
            m = 10 if 'October' in s else 4
            eff = f'{y}-{m:02d}'
            label_note = f'Abstract row label: "{s.strip()}". '
            if 'October 2021' in s:
                label_note += 'Abstract Note 38: October 2021 rates are presented as if in force from April 2021, so the published real value uses April 2021 CPI. '
        comp = component
        if isinstance(d, (pd.Timestamp, dt.datetime)) and uc and (d.year, d.month) == (2020, 4):
            label_note = 'Rate announced for April 2020 before the temporary GBP 20/week uplift (Abstract Note 35); superseded from 6 April 2020 by the uplifted rate. '
            comp = component + ' [announced April 2020 rate, superseded by uplift]'
        if uc and not isinstance(d, (pd.Timestamp, dt.datetime)):
            comp = component + (' [from 6 Oct 2021, uplift removed]' if 'October 2021' in str(d) else ' [includes temporary GBP 20/week uplift]')
        if min_date and (y, m) < min_date:
            continue
        rate = num(r[1])
        if uc:
            weekly = rate * 12 / 52
            real_c = num(r[4])
            cpi_at = num(r[8])
            pubs = [(real_c * 12 / 52 if real_c else None, PUB_CPI)]
            freq, orig = 'monthly', rate
        else:
            weekly = rate
            pubs = [(num(r[4]), PUB_CPI), (num(r[7]), PUB_RPI)]
            cpi_at, rpi_at = num(r[11]), num(r[13])
            freq, orig = 'weekly', rate
        n = notes + label_note + ('UC amounts are monthly; weekly equivalent = monthly x 12 / 52. ' if uc else '')
        any_real = False
        for val, base in pubs:
            if val is not None:
                any_real = True
                add(benefit, comp, eff, fy(y, m), weekly, val, base,
                    'published (Abstract)' + (' converted x12/52' if uc else ''), ABS_NAME, ABS_URL, tname,
                    orig, freq, status, n.strip())
        if uc:
            rr = idx(RPI, y, 4 if 'October 2021' in str(d) else m)
            add(benefit, comp, eff, fy(y, m), weekly, weekly * RPI_BASE / rr, BASE_LABEL_RPI,
                'computed: cash x RPI(Apr 2025)/RPI(month of up-rating) (Abstract publishes no RPI value for UC)',
                ABS_NAME, ABS_URL, tname, orig, freq, status, n.strip())
        if not any_real:
            add(benefit, comp, eff, fy(y, m), weekly, None, '', 'none published', ABS_NAME, ABS_URL,
                tname, orig, freq, status, n.strip())
        # validation of the computed method against published values
        c = idx(CPI, y, m)
        if c is not None and num(r[4]) is not None:
            validation.append((sheet, prefix, eff, round(rate * CPI_BASE / c, 2), num(r[4]), cpi_at, c))

abstract_series('Sickness_Benefit', 'Table 28', 'Sickness benefit', 'Standard rate, single person (no dependant additions)',
                status='historical', notes='Replaced by incapacity benefit in April 1995 (context). ')
abstract_series('Sickness_Benefit', 'Table 30', 'Invalidity benefit', 'Invalidity benefit rate, single person (Abstract Table 30)',
                min_date=(1971, 9), status='historical',
                notes='Invalidity benefit introduced September 1971 for long-term incapacity; Table 30 rows before Sept 1971 repeat sickness benefit and are omitted here. Abstract does not state whether age-related invalidity allowance is included; from 1973 values exceed sickness benefit, consistent with the invalidity pension basic rate. ')
abstract_series('Incapacity_Benefit', 'Table 22', 'Incapacity benefit', 'Short-term lower rate, single person',
                notes='Closed to new claims from 27 Oct 2008 (context). ')
abstract_series('Incapacity_Benefit', 'Table 24', 'Incapacity benefit', 'Short-term higher rate, single person',
                notes='Closed to new claims from 27 Oct 2008 (context). ')
abstract_series('Incapacity_Benefit', 'Table 26', 'Incapacity benefit', 'Long-term rate, single person (excludes age additions)',
                notes='Successor to invalidity benefit (context); closed to new claims from 27 Oct 2008 (context). ')
abstract_series('Employment_Support_Allowance', 'Table 21', 'Employment and support allowance', 'Personal allowance, single person aged 25 or over (excludes components)',
                notes='Basic/personal allowance only; work-related activity or support component is added after assessment (see separate rows). ')
abstract_series('Universal_Credit', 'Table 16', 'Universal credit', 'Standard allowance, single claimant aged 25 or over (weekly equivalent)',
                uc=True,
                notes='Standard allowance only (excludes LCW/LCWRA health elements). ')

# ---------------------------------------------------------------- 2. Rates documents
P = json.load(open(f'{S}/downloads/parsed_rates.json'))

def f2(x):
    return float(x.replace(',', ''))

def doc_vals(fname):
    d = P.get(fname)
    out = {}
    if not d:
        return out
    for k, v in d['items'].items():
        if v and len(v['nums']) >= 2:
            out[k] = (f2(v['nums'][-2]), f2(v['nums'][-1]))
    return out

docmap = {
    '2011-12': ('rates_archive/benefitrates2011.txt', 'benefitrates2011'),
    '2012-13': ('rates_archive/benefitrates2012.txt', 'benefitrates2012'),
    '2014-15': ('rates/2014-15.txt', '2014-15'),
    '2015-16': ('rates/2015-16.txt', '2015-16'),
    '2016-17': ('rates/2016-17.txt', '2016-17'),
    '2017-18': ('rates/2017-18.txt', '2017-18'),
    '2018-19': ('rates/2018-19.txt', '2018-19'),
}
for y in range(2019, 2028):
    docmap[f'{y}-{str(y+1)[2:]}'] = (f'rates/html_{y}-to-{y+1}.txt', f'{y}-{str(y+1)[2:]}')

# collect (fiscal_year, item) -> list of (value, doc_key, column)
obs = {}
def put(fyear, item, val, key, col):
    obs.setdefault((fyear, item), []).append((val, key, col))

def prevfy(f):
    a = int(f[:4]) - 1
    return f'{a}-{str(a+1)[2:]}'

for cur, (fname, key) in docmap.items():
    vals = doc_vals(fname)
    # PDF twin of the HTML pages (2019+) as an extra check / fallback
    if fname.startswith('rates/html_'):
        twin = doc_vals(f'rates/{cur}.txt')
        for k, v in twin.items():
            if k not in vals:
                vals[k] = v
            else:
                if vals[k] != v:
                    print('HTML/PDF MISMATCH', cur, k, vals[k], v)
    for item, (pv, cv) in vals.items():
        put(prevfy(cur), item, pv, key, 'previous-year column')
        put(cur, item, cv, key, 'current-year column')

# April 2013 CSV (single column) - values read by hand from the CSV and checked below
csv13 = {'aa_higher': 79.15, 'esa_pa_25plus': 71.70, 'ib_longterm': 101.35, 'uc_sa_single_25plus_month': 311.55,
         'dla_care_highest': 79.15, 'pip_dl_enhanced': 79.15, 'esa_wrac': 28.45, 'esa_support': 34.80,
         'uc_lcw_month': 123.62, 'uc_lcwra_month': 303.66}
for k, v in csv13.items():
    put('2013-14', k, v, '2013-14csv', 'April 2013 rate')
# 2010 statement (garbled text layer; values tied to labels by order and cross-checked with the 2011 document)
for k, (pv, cv) in {'aa_higher': (70.35, 71.40), 'esa_pa_25plus': (64.30, 65.45),
                    'esa_wrac': (25.50, 25.95), 'esa_support': (30.85, 31.40)}.items():
    put('2009-10', k, pv, 'benefitrates2010', 'previous-year column (2009)')
    put('2010-11', k, cv, 'benefitrates2010', 'current-year column (2010)')

# special: 2026-27 doc previous-year column for protected LCWRA equals 2025-26 single LCWRA
checks = []
final = {}
for (f, item), lst in sorted(obs.items()):
    vals = sorted(set(v for v, _, _ in lst))
    if len(vals) > 1:
        checks.append(('CONFLICT', f, item, lst))
    else:
        checks.append(('ok' if len(lst) > 1 else 'single-source', f, item, lst))
    # prefer the document for that year (current-year column); else previous-year column of next year
    pref = [x for x in lst if x[1] != 'benefitrates2010'] or lst
    cur_src = [x for x in pref if x[2].startswith('current') or x[2].startswith('April 2013')]
    choice = cur_src[0] if cur_src else pref[0]
    final[(f, item)] = (choice, len(lst), vals)

ITEMS = {
    'aa_higher': ('Attendance allowance', 'Higher rate', 'weekly'),
    'dla_care_highest': ('Disability living allowance', 'Care component, highest rate', 'weekly'),
    'pip_dl_enhanced': ('Personal independence payment', 'Daily living component, enhanced rate', 'weekly'),
    'esa_pa_25plus': ('Employment and support allowance', 'Personal allowance, single person aged 25 or over (excludes components)', 'weekly'),
    'esa_wrac': ('Employment and support allowance', 'Work-related activity component (contributory/new style ESA)', 'weekly'),
    'esa_support': ('Employment and support allowance', 'Support component (contributory/new style ESA)', 'weekly'),
    'esa_ir_pa_25plus': ('Employment and support allowance', 'Income-related ESA personal allowance, single 25 or over', 'weekly'),
    'esa_ir_wrac': ('Employment and support allowance', 'Income-related ESA work-related activity component', 'weekly'),
    'esa_ir_support': ('Employment and support allowance', 'Income-related ESA support component', 'weekly'),
    'ib_longterm': ('Incapacity benefit', 'Long-term rate, single person (excludes age additions)', 'weekly'),
    'uc_sa_single_25plus_month': ('Universal credit', 'Standard allowance, single claimant aged 25 or over (weekly equivalent)', 'monthly'),
    'uc_lcw_month': ('Universal credit', 'Limited capability for work (LCW) element/amount (weekly equivalent)', 'monthly'),
    'uc_lcwra_month': ('Universal credit', 'LCWRA element/amount, standard rate (weekly equivalent)', 'monthly'),
    'uc_lcwra_protected_month': ('Universal credit', 'LCWRA amount, protected rate: pre-2026 claimants, severe conditions criteria, terminally ill (weekly equivalent)', 'monthly'),
}
# series already covered by the Abstract for these years -> only add rates-doc rows outside Abstract coverage
ABSTRACT_COVER = {'esa_pa_25plus': range(2008, 2026), 'ib_longterm': range(1995, 2026),
                  'uc_sa_single_25plus_month': range(2013, 2026)}
NOTES = {
    'esa_wrac': 'Closed to new claims from 3 April 2017 (existing recipients keep it). ',
    'uc_lcw_month': 'LCW element closed to new claims from 3 April 2017 (existing recipients keep it). ',
    'uc_lcwra_month': 'From 6 April 2026 the standard LCWRA amount for new claimants was cut to 217.26/month (Universal Credit Act 2025); the protected rate applies to pre-April-2026 claimants, those meeting the severe conditions criteria and the terminally ill. Before 2026-27 there was a single LCWRA rate. ',
    'uc_lcwra_protected_month': 'Created from April 2026 (Universal Credit Act 2025). ',
    'esa_ir_support': 'From 2026-27 DWP rates tables list separate income-related ESA amounts (personal allowance raised, components frozen in 2026-27), differing from contributory/new style ESA. ',
    'esa_ir_wrac': 'See note on income-related ESA support component. ',
    'esa_ir_pa_25plus': 'See note on income-related ESA support component. ',
    'uc_sa_single_25plus_month': '',
    'dla_care_highest': 'DLA closed to new adult claims from 2013 (replaced by PIP for people of working age); still paid to children and some adults. ',
    'pip_dl_enhanced': 'PIP introduced from 8 April 2013 (new claims, phased). ',
}
for (f, item), (choice, nsrc, vals) in sorted(final.items()):
    if item not in ITEMS or item == 'aa_lower':
        continue
    y = int(f[:4])
    if item in ABSTRACT_COVER and y in ABSTRACT_COVER[item]:
        continue
    if (item.startswith('esa_ir_') or item == 'uc_lcwra_protected_month') and y < 2026:
        continue  # separate amounts only exist from 2026-27
    benefit, comp, freq = ITEMS[item]
    val, key, col = choice
    name, url = RATES_SRC[key]
    weekly = val * 12 / 52 if freq == 'monthly' else val
    st = 'proposed (announced 11 Nov 2026; not yet in force)' if f == '2027-28' else 'in force'
    n = NOTES.get(item, '')
    if freq == 'monthly':
        n += 'Monthly amount converted to weekly equivalent x 12 / 52. '
    if item == 'uc_sa_single_25plus_month' and f in ('2020-21', '2021-22'):
        n += 'Includes the temporary GBP 20/week uplift (April 2020 to October 2021). '
    n += f'Cross-check: {nsrc} DWP column(s) agree.' if len(vals) == 1 and nsrc > 1 else ('Single DWP source for this year.' if nsrc == 1 else f'CONFLICT across sources: {vals}')
    if key == 'benefitrates2010' and col.startswith('previous'):
        n += ' Read from a PDF whose text layer is partly garbled; value tied to its label by row order and checked against the 2010 column of the 2011 document.'
    add_computed(benefit, comp, y, 4, weekly, name, url, f'{col}', orig=val, freq=freq, status=st, notes=n.strip())

# ---------------------------------------------------------------- 3. Statute rows
add_computed('Employment and support allowance', 'Work-related activity component (as made, from 27 Oct 2008)', 2008, 10, 24.00,
             ESA_SI[0], ESA_SI[1], 'Schedule 4 Part 4 para 12', notes='Statutory rate at ESA introduction (27 October 2008); not from a DWP rates table.')
add_computed('Employment and support allowance', 'Support component (as made, from 27 Oct 2008)', 2008, 10, 29.00,
             ESA_SI[0], ESA_SI[1], 'Schedule 4 Part 4 para 13', notes='Statutory rate at ESA introduction (27 October 2008); not from a DWP rates table.')

for sex, amt, orig in (('men', 0.50, "10s. a week"), ('women', 0.375, "7s. 6d. a week")):
    for yr in ('1911', '1913'):
        real = amt * CDKO['2025 APR'] * (RPI_BASE / RPI['2025 APR']) / CDKO[yr]
        add('Sickness benefit (National Insurance Act 1911)', f'Ordinary rate, {sex} (first 26 weeks) [deflated from {yr} prices]', '1911',
            '', amt, real,
            f'April 2025 prices, RPI long-run series (ONS CDKO, Jan 1974=100), deflated from {yr} annual average; April 2025 CDKO scaled by 402.0/402.2 to match the Abstract',
            'computed (long-run RPI, annual)', NIA[0], NIA[1], 'Fourth Schedule, Part I, Table A (PDF p.111, Act p.447)',
            orig=orig, freq='weekly (pre-decimal)', status='historical',
            notes=f'Converted to decimal: {orig} = GBP {amt:.3f}. The schedule also has Table B ("Reduced Rates in the case of Unmarried Minors"), Table C ("Reduced Rates for Persons over Fifty in certain cases") and Table D ("Rates and Conditions for Married Women"). Section 8(8)(b) bars sickness benefit until 26 weeks of insurance and 26 weekly contributions, so the rate could not be paid in 1911; the exact first payment date was not verified in this pass. Two deflation years shown (1911 and 1913 annual averages).')

# ---------------------------------------------------------------- 4. Derived totals
def get_weekly(benefit, comp_prefix, eff):
    for r in rows:
        if r['benefit'] == benefit and r['component'].startswith(comp_prefix) and r['effective_date'] == eff:
            return r
    return None

derived = []
effs = sorted(set(r['effective_date'] for r in rows if r['benefit'] == 'Employment and support allowance'))
for eff in effs:
    pa = get_weekly('Employment and support allowance', 'Personal allowance, single person aged 25', eff)
    for comp_prefix, label in (('Support component', 'support group'), ('Work-related activity component', 'work-related activity group')):
        c = get_weekly('Employment and support allowance', comp_prefix, eff)
        if pa and c:
            derived.append(('Employment and support allowance', f'DERIVED total: single 25+, {label} (personal allowance + {comp_prefix.lower()})',
                            eff, pa['weekly_rate_cash_gbp'] + c['weekly_rate_cash_gbp'],
                            f"{pa['source_name']} + {c['source_name']}" if pa['source_name'] != c['source_name'] else pa['source_name'],
                            pa['source_url'] if pa['source_url'] == c['source_url'] else f"{pa['source_url']} ; {c['source_url']}",
                            'status: ' + c['status']))
seen = set()
for sa in [r for r in rows if r['benefit'] == 'Universal credit' and r['component'].startswith('Standard allowance, single')]:
    key = (sa['effective_date'], sa['original_amount'])
    if key in seen or 'announced for April 2020' in sa['notes']:
        continue
    seen.add(key)
    for comp_prefix, label in (('LCWRA element/amount, standard', 'with LCWRA (standard rate)'), ('LCWRA amount, protected', 'with LCWRA (protected rate)')):
        cands = [r for r in rows if r['benefit'] == 'Universal credit' and r['component'].startswith(comp_prefix) and r['fiscal_year'] == sa['fiscal_year']]
        if not cands:
            continue
        c = cands[0]
        tag = ''
        if 'pandemic' in sa['notes']:
            tag = ' [standard allowance includes temporary GBP 20/week uplift]'
        if sa['effective_date'] == '2021-10':
            tag = ' [from 6 Oct 2021, uplift removed]'
        derived.append(('Universal credit', f'DERIVED total: single 25+, standard allowance + {label} (weekly equivalent){tag}', sa['effective_date'],
                        sa['weekly_rate_cash_gbp'] + c['weekly_rate_cash_gbp'],
                        f"{sa['source_name']} + {c['source_name']}" if sa['source_name'] != c['source_name'] else sa['source_name'],
                        sa['source_url'] if sa['source_url'] == c['source_url'] else f"{sa['source_url']} ; {c['source_url']}",
                        'status: ' + c['status']))
for benefit, comp, eff, weekly, src, url, st in derived:
    y, m = int(eff[:4]), int(eff[5:7])
    add_computed(benefit, comp, y, m, weekly, src, url, 'derived sum of rows above', orig=round(weekly, 4),
                 freq='weekly' if benefit != 'Universal credit' else 'weekly equivalent of monthly amounts (x12/52)',
                 status=st.replace('status: ', ''),
                 notes='Derived by adding published components (UC monthly amounts x 12 / 52); not itself a published DWP figure. Real value computed from the cash sum with the CPI/RPI of the up-rating month.' if benefit == 'Universal credit' else 'Derived by adding published components; not itself a published DWP figure.')

# ---------------------------------------------------------------- cross-check Abstract vs rates docs
print('Abstract vs rates-doc cross-check:')
amap = {'esa_pa_25plus': ('Employment and support allowance', 'Personal allowance'), 'ib_longterm': ('Incapacity benefit', 'Long-term'),
        'uc_sa_single_25plus_month': ('Universal credit', 'Standard allowance')}
nchk = nbad = 0
for (f, item), (choice, nsrc, vals) in final.items():
    if item not in amap: continue
    b, cp = amap[item]
    ab = [r for r in rows if r['benefit'] == b and r['component'].startswith(cp) and r['fiscal_year'] == f and r['source_name'] == ABS_NAME]
    if not ab: continue
    abv = set(r['original_amount'] for r in ab)
    nchk += 1
    if not any(abs(a - v) < 0.006 for a in abv for v in vals):
        nbad += 1; print('   MISMATCH', f, item, abv, vals)
print('   checked', nchk, 'mismatches', nbad)

# ---------------------------------------------------------------- uniqueness
from collections import Counter
cnt = Counter((r['benefit'], r['component'], r['effective_date'], r['price_index'], r['real_price_base']) for r in rows)
dups = [k for k, v in cnt.items() if v > 1]
print('duplicate keys (benefit, component, date, index, base):', len(dups))
for k in dups: print('   ', k)
cnt2 = Counter((r['benefit'], r['component'], r['effective_date'], r['price_index']) for r in rows)
print('duplicate keys (benefit, component, date, index):', sum(1 for v in cnt2.values() if v > 1))

# ---------------------------------------------------------------- write
with open(OUT, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=[c for c in COLS if c != 'notes'], extrasaction='ignore')
    w.writeheader()
    for r in rows:
        w.writerow(r)
print('rows', len(rows))

# report checks
bad = [c for c in checks if c[0] == 'CONFLICT']
print('conflicts:', len(bad))
for c in bad:
    print('  ', c)
print('single-source items:')
for c in checks:
    if c[0] == 'single-source' and c[2] in ITEMS:
        print('  ', c[1], c[2], c[3])
diffs = [(a, b, e, comp, pub, cat, c) for a, b, e, comp, pub, cat, c in validation if abs(comp - pub) > 0.011]
print('method validation: n =', len(validation), ' mismatches >1p:', len(diffs))
for d in diffs[:20]:
    print('  ', d)
