"""Read the raw files into {name: (day numbers, values, first usable day)} and the calendar. Day number = days since 1970-01-01."""
import csv, json, re, subprocess, xml.etree.ElementTree as ET, zipfile
from datetime import date, datetime
from pathlib import Path
import numpy as np

EPOCH = date(1970, 1, 1).toordinal()
num = lambda d: d.toordinal() - EPOCH
iso = lambda s: num(date.fromisoformat(s[:10]))
MON = {m: i + 1 for i, m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}


def business(B):
    """Business days with a weekday continuation, so that the newest values also get a usable day."""
    last = B[-1]
    return np.r_[B, [d for d in range(last + 1, last + 15) if (d + 3) % 7 < 5]]


def after(d, B, k):
    """k-th business day after d."""
    return B[np.searchsorted(B, d, 'right') + k - 1]


def series(d, v, known):
    o = np.argsort(d)
    d, v, known = np.asarray(d)[o], np.asarray(v, float)[o], np.asarray(known)[o]
    assert (np.diff(d) > 0).all() and (np.diff(known) >= 0).all() and np.isfinite(v).all()
    return d, v, known


def treasury(root):
    out = {'y2': {}, 'y10': {}, 'r10': {}}
    for y in [y for y in range(2011, 2100) if (root / f'treasury/yield_{y}.csv').exists() and (root / f'treasury/real_yield_{y}.csv').exists()]:
        for f, cols in (('yield', {'y2': '2 Yr', 'y10': '10 Yr'}), ('real_yield', {'r10': '10 YR'})):
            for r in csv.DictReader(open(root / f'treasury/{f}_{y}.csv')):
                d = num(datetime.strptime(r['Date'], '%m/%d/%Y').date())
                for k, c in cols.items():
                    if r[c] not in ('', 'N/A'):
                        out[k][d] = float(r[c])
    return out


def h41(root):
    z = zipfile.ZipFile(root / 'fed/h41.zip')
    for _, e in ET.iterparse(z.open('H41_data.xml'), events=('end',)):
        if e.tag.endswith('Series'):
            if e.get('SERIES_NAME') == 'RESPPMA_N.WW':
                return {iso(o.get('TIME_PERIOD')): float(o.get('OBS_VALUE')) for o in e.iter() if o.tag.endswith('Obs')}
            e.clear()


def tga(root):
    out = {}
    for p in sorted(root.glob('tga/page*.json')):
        for r in json.loads(p.read_text())['data']:
            a, d = r['account_type'], r['record_date']
            if a in ('Federal Reserve Account', 'Treasury General Account (TGA)'):
                v = r['close_today_bal']
            elif a == 'Treasury General Account (TGA) Closing Balance':
                v = r['open_today_bal']
            else:
                continue
            assert iso(d) not in out, (d, a)
            out[iso(d)] = float(v)
    return out


def rrp(root, B, last):
    out = {int(b): 0.0 for b in B if b >= num(date(2011, 1, 1)) and b <= last}
    for p in sorted(root.glob('rrp/*.json')):
        for o in json.loads(p.read_text())['repo']['operations']:
            if 'Reverse' in o['operationType']:
                d = iso(o['operationDate'])
                out[d] = out.get(d, 0.0) + float(o['totalAmtAccepted']) / 1e6
    return out


def text(p):
    t = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', p.read_text(errors='replace'))
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t))


def fomc(root):
    """Last day of every regular meeting; the cancelled one of March 2020 is returned as well."""
    days = []
    for y in range(2011, 2021):
        for m, d in re.findall(r'([A-Z][a-z]+(?:/[A-Z][a-z]+)?(?: \d+-[A-Z][a-z]+)?) (\d+(?:-\d+)?)(?: \(cancelled\))? Meeting - ' + str(y), text(root / f'fomc/{y}.htm')):
            month = re.split(r'[/-]', m)[-1].strip()[:3].lower()
            days.append(num(date(y, MON[month], int(d.split('-')[-1]))))
    t = text(root / 'fomc/calendar.htm')
    parts = re.split(r'(20\d\d) FOMC Meetings', t)
    names = r'(January|February|March|April|May|June|July|August|September|October|November|December|Jan/Feb|Apr/May|Jul/Aug|Oct/Nov)'
    for y, body in zip(parts[1::2], parts[2::2]):
        if 2021 <= int(y) <= 2026:
            for m, d in re.findall(names + r' (\d{1,2}(?:-\d{1,2})?)\*?(?= )(?! \(notation)', body):
                if '-' in d:
                    days.append(num(date(int(y), MON[m.split('/')[-1][:3].lower()], int(d.split('-')[-1]))))
    return sorted(set(days))


def releases(root):
    out = {'cpi': [], 'jobs': []}
    for y in range(2011, 2027):
        t = subprocess.run(['pdftotext', '-layout', str(root / f'omb/{y}.pdf'), '-'], capture_output=True, text=True).stdout.splitlines()
        for k, name in (('cpi', 'Consumer Price Index'), ('jobs', 'The Employment Situation')):
            i = [j for j, l in enumerate(t) if name in l]
            assert len(i) == 1, (y, k, i)
            for j in (i[0], i[0] + 1, i[0] - 1, i[0] + 2, i[0] - 2):
                n = [int(x) for x in re.findall(r'(?<![\d/])\d{1,2}(?![\d/])', t[j].replace(name, ''))]
                if len(n) == 12:
                    break
            if len(n) != 12:  # 2026: numbers spread over several lines; the plain reading order has them in one
                r = subprocess.run(['pdftotext', '-raw', str(root / f'omb/{y}.pdf'), '-'], capture_output=True, text=True).stdout.splitlines()
                j = next(j for j, l in enumerate(r) if l.strip() == name)
                n = [int(x) for x in r[j + 2].split()]
            assert len(n) == 12, (y, k, t[i[0] - 2:i[0] + 3])
            out[k] += [num(date(y, m + 1, d)) for m, d in enumerate(n)]
    for v in out.values():
        assert all((d + 3) % 7 < 5 for d in v)
    return out


def load(root):
    root = Path(root)
    T = treasury(root)
    B = np.array(sorted(T['y2']))
    X = business(B)
    raw = {k: series(list(v), list(v.values()), list(v)) for k, v in T.items()}
    f = {iso(r['Date']): float(r['OFR FSI']) for r in csv.DictReader(open(root / 'fsi/fsi.csv'))}
    f = {d: v for d, v in f.items() if d >= num(date(2011, 1, 1))}
    raw['fsi'] = series(list(f), list(f.values()), [after(d, X, 2) for d in f])
    e = {iso(r['TIME_PERIOD']): float(r['OBS_VALUE']) for r in csv.DictReader(open(root / 'ecb/usd.csv')) if r['OBS_VALUE'] and r['TIME_PERIOD'] >= '2011'}
    raw['eur'] = series(list(e), list(np.log(list(e.values()))), list(e))
    a = {d: v for d, v in h41(root).items() if d >= num(date(2011, 1, 1))}
    raw['assets'] = series(list(a), list(a.values()), [d + 2 for d in a])
    g = tga(root)
    raw['tga'] = series(list(g), list(g.values()), [after(d, X, 1) for d in g])
    q = rrp(root, B, B[-1])
    raw['rrp'] = series(list(q), list(q.values()), list(q))
    return raw, {'fomc': fomc(root), **releases(root)}


def first_published(root, raw):
    """Stress index with the replaced values of the publisher's revision list put back."""
    import pandas as pd
    d, v, k = raw['fsi']
    v, n = v.copy(), 0
    book = Path(root) / 'fsi/revisions.xlsx'
    for sheet in pd.ExcelFile(book).sheet_names[1:]:
        t = pd.read_excel(book, sheet_name=sheet, header=None)
        head = next(i for i in range(len(t)) if str(t.iloc[i, 0]).strip() == 'Date')
        assert 'FSI' in str(t.iloc[head, 1])
        for r in t.iloc[head + 1:, :2].itertuples(index=False):
            if pd.notna(r[0]) and pd.notna(r[1]):
                j = np.flatnonzero(d == num(pd.Timestamp(r[0]).date()))
                if len(j):
                    v[j[0]] = float(r[1]); n += 1
    return (d, v, k), n


if __name__ == '__main__':
    import sys
    raw, cal = load(sys.argv[1])
    day = lambda x: date.fromordinal(int(x) + EPOCH).isoformat()
    for k, (d, v, u) in raw.items():
        print(k, len(d), 'first', day(d[0]), 'last', day(d[-1]), 'usable', day(u[-1]), 'longest gap', int(np.diff(d).max()), 'mean delay', round(float((u - d).mean()), 2))
    for k, v in cal.items():
        ys = [day(x)[:4] for x in v]
        print(k, len(v), {y: ys.count(y) for y in sorted(set(ys))})
    print([day(x) for x in cal['fomc'] if day(x)[:4] in ('2012', '2019', '2020', '2024')])
    print([day(x) for x in cal['cpi'] if day(x)[:4] == '2026'])
    print('replaced stress values', first_published(sys.argv[1], raw)[1])
