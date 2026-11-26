"""Parse DWP expenditure workbook sheets into long format.
Each sheet may contain several blocks; each block starts with a header row containing fiscal-year labels (YYYY/YY),
followed by a status row (Outturn/Forecast) unless status embedded in header cell."""
import sys, re, openpyxl, pandas as pd
yr = re.compile(r'^\s*(\d{4}/\d{2})\s*(Outturn|Forecast)?\s*$', re.S)
def parse(path, sheets=None):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    out = []
    for ws in wb.worksheets:
        if sheets and ws.title not in sheets: continue
        rows = list(ws.iter_rows(values_only=True))
        cur = None; block_title = None
        for i, r in enumerate(rows):
            cells = list(r)
            hdr = {}
            for j, c in enumerate(cells):
                if isinstance(c, str):
                    m = yr.match(c.replace('\n', ' '))
                    if m: hdr[j] = [m.group(1), m.group(2)]
            if len(hdr) >= 5:
                # status from next row if not embedded
                if all(v[1] is None for v in hdr.values()) and i + 1 < len(rows):
                    nxt = rows[i + 1]
                    for j in hdr:
                        s = nxt[j] if j < len(nxt) else None
                        hdr[j][1] = s.strip() if isinstance(s, str) else None
                labelcols = [j for j in range(min(hdr)) ]
                block_title = ' '.join(str(cells[j]).strip() for j in labelcols if cells[j] is not None)
                unit = None
                if i + 1 < len(rows):
                    unit = ' '.join(str(rows[i+1][j]).strip() for j in labelcols if rows[i+1][j] is not None)
                cur = (hdr, labelcols, block_title, unit, i + 1)
                continue
            if cur is None: continue
            hdr, labelcols, bt, unit, hrow = cur
            labels = [cells[j] for j in labelcols if j < len(cells)]
            label = None
            for j in labelcols[1:] if len(labelcols) > 1 else labelcols:
                if j < len(cells) and isinstance(cells[j], str) and cells[j].strip():
                    label = cells[j]; break
            if label is None: continue
            for j, (y, st) in hdr.items():
                v = cells[j] if j < len(cells) else None
                out.append(dict(sheet=ws.title, block=bt, unit=unit, header_row=hrow, row=i + 1, label=label.strip(),
                                extra=' '.join(str(cells[k]) for k in labelcols if k < len(cells) and cells[k] is not None and cells[k] != label),
                                year=y, status=st, value=v))
    return pd.DataFrame(out)
if __name__ == '__main__':
    df = parse(sys.argv[1])
    df.to_pickle(sys.argv[2])
    print(df.shape)
    print(df.groupby(['sheet','block','unit']).size().to_string())
