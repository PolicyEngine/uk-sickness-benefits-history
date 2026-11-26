"""Parse DWP benefit and pension rates documents (text dumps) into item -> (prev, cur)."""
import re, json, sys
D = sys.argv[1]
OUT = sys.argv[2]

NUM = r'(-?\d[\d,]*\.\d+|-?\d[\d,]*)'

# (item, section regex, label regex, occurrence)  -- PDF text style
PDF_ITEMS = [
    ('aa_higher', r'^\s*ATTENDANCE ALLOWANCE', r'^\s*higher rate\s'),
    ('aa_lower', r'^\s*ATTENDANCE ALLOWANCE', r'^\s*lower rate\s'),
    ('dla_care_highest', r'^\s*DISABILITY LIVING ALLOWANCE', r'^\s*Highest\s'),
    ('pip_dl_enhanced', r'^\s*PERSONAL INDEPENDENCE PAYMENT', r'^\s*Enhanced\s'),
    ('esa_pa_25plus', r'^\s*EMPLOYMENT AND SUPPORT ALLOWANCE\s*$', r'^\s*25 or over\s'),
    ('esa_wrac', r'^\s*EMPLOYMENT AND SUPPORT ALLOWANCE\s*$', r'^\s*Work-related Activity\s+\d'),
    ('esa_support', r'^\s*EMPLOYMENT AND SUPPORT ALLOWANCE\s*$', r'^\s*Support\s+\d'),
    ('ib_longterm', r'^\s*INCAPACITY BENEFIT\s*$', r'^\s*Long-term Incapacity Benefit\s+\d'),
    ('uc_sa_single_25plus_month', r'^\s*UNIVERSAL CREDIT', r'^\s*Single 25 or over\s'),
    ('uc_lcw_month', r'^\s*UNIVERSAL CREDIT', r'^\s*Limited Capab\w* for Work (element|amount)\s+\d'),
    ('uc_lcwra_month', r'^\s*UNIVERSAL CREDIT', r'^\s*Limited Capab\w* for Work and Work.Related Activity'),
]
HTML_ITEMS = [
    ('aa_higher', r'^## Attendance Allowance', r'^Higher rate \|'),
    ('aa_lower', r'^## Attendance Allowance', r'^Lower rate \|'),
    ('dla_care_highest', r'^## Disability Living Allowance', r'^Highest \|'),
    ('pip_dl_enhanced', r'^## Personal Independence Payment', r'^Enhanced \|'),
    ('esa_pa_25plus', r'^## Employment and Support Allowance', r'^25 or over \|'),
    ('esa_wrac', r'^## Employment and Support Allowance', r'^Work-related activity \|'),
    ('esa_support', r'^## Employment and Support Allowance', r'^Support \|'),
    ('esa_ir_pa_25plus', r'^## Income Related ESA - Personal Allowances', r'^25 or over \|'),
    ('esa_ir_wrac', r'^## Income Related ESA - Premiums', r'^Work-related activity \|'),
    ('esa_ir_support', r'^## Income Related ESA - Premiums', r'^Support \|'),
    ('ib_longterm', r'^## Incapacity Benefit\s*$', r'^Long-term Incapacity Benefit \|'),
    ('uc_sa_single_25plus_month', r'^## Universal Credit', r'^Single 25 or over \|'),
    ('uc_lcw_month', r'^## Universal Credit', r'^Limited Capability for Work amount \|'),
    ('uc_lcwra_month', r'^## Universal Credit', r'^Limited Capability for Work and Work-Related Activity amount \|'),
    ('uc_lcwra_protected_month', r'^## Universal Credit', r'^Limited Capability for Work and Work-Related Activity amount \(pre-2026'),
]

def find(lines, sec, lab, window=140, need_numbers=True):
    for i, l in enumerate(lines):
        if re.search(sec, l, re.I if sec.startswith('^## ') else 0):
            for j in range(i + 1, min(len(lines), i + window)):
                lj = lines[j]
                if re.search(lab, lj, re.I):
                    txt = lj
                    nums = re.findall(NUM + r'(?=\s|$|\|)', txt.replace('£', ''))
                    # LCWRA label may wrap: numbers on next line
                    k = j
                    while len(re.findall(r'\d+\.\d\d', txt)) < 1 and k < j + 3:
                        k += 1; txt += ' ' + lines[k]
                    nums = re.findall(r'\d[\d,]*\.\d\d', txt)
                    return {'line': j + 1, 'text': re.sub(r'\s+', ' ', txt).strip(), 'nums': nums}
    return None

docs = {
    # file : (kind, prev_year_label, cur_year_label)
    'rates_archive/benefitrates2011.txt': ('pdf', '2010-11', '2011-12'),
    'rates_archive/benefitrates2012.txt': ('pdf', '2011-12', '2012-13'),
    'rates/2014-15.txt': ('pdf', '2013-14', '2014-15'),
    'rates/2015-16.txt': ('pdf', '2014-15', '2015-16'),
    'rates/2016-17.txt': ('pdf', '2015-16', '2016-17'),
    'rates/2017-18.txt': ('pdf', '2016-17', '2017-18'),
    'rates/2018-19.txt': ('pdf', '2017-18', '2018-19'),
}
for y in range(2019, 2028):
    docs[f'rates/html_{y}-to-{y+1}.txt'] = ('html', f'{y-1}-{str(y)[2:]}', f'{y}-{str(y+1)[2:]}')
    docs[f'rates/{y}-{str(y+1)[2:]}.txt'] = ('pdf', f'{y-1}-{str(y)[2:]}', f'{y}-{str(y+1)[2:]}')

res = {}
for f, (kind, py, cy) in docs.items():
    try:
        lines = open(f'{D}/{f}', encoding='utf-8').read().splitlines()
    except FileNotFoundError:
        continue
    items = HTML_ITEMS if kind == 'html' else PDF_ITEMS
    out = {}
    for item, sec, lab in items:
        r = find(lines, sec, lab)
        out[item] = r
    res[f] = {'kind': kind, 'prev': py, 'cur': cy, 'items': out}
json.dump(res, open(OUT, 'w'), indent=1)
for f, d in res.items():
    print('==', f, d['prev'], d['cur'])
    for k, v in d['items'].items():
        print(f'   {k:28s}', None if v is None else (v['nums'], v['text'][:90]))
