"""Agreement with forecast.py and scikit-learn, and the no-look-ahead proof. Usage: checks.py OUT.json [--sim SEED]"""
import json, sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
import lib as L, raw as R, run as X, forecast_1_2_0 as F

raw, cal = R.load(X.ROOT / 'data'); sim = '--sim' in sys.argv
if sim:
    raw, px = X.simulated(int(sys.argv[-1]), cal)
else:
    px = X.bitstamp()
out = {}
for h in (1, 7):
    a = L.variance_rules(px.var, px.ret, px.wd, h)[0]; b = L.regress(L.base_columns(px.var, px.ret, px.wd, h), np.log(F.later_mean(px.var, h)), h)
    out[f'largest relative difference to forecast.py, {h} d'] = float(np.nanmax(np.abs(b[400:] / a[400:] - 1)))
p, _, e = L.fall_rules(px.c, px.low, px.var, px.wd)
q = L.fall_models(px.var, e, {'x': np.zeros(len(px.t))}, None, {'x': ('x',)})[0]['x']
out['largest difference to forecast.py, fall'] = float(np.nanmax(np.abs(q[1000:] - p[1000:])))
base = X.compute(raw, cal, px); bad, cells = [], 0


def flat(T):
    for n, x in T.items():
        for k, v in {**x['rules'], **x['models'], 'present': x['present']}.items():
            if v is not None:
                yield n, k, v


for cut in ('2020-03-12', '2022-11-08', '2025-04-03'):
    c, g = R.iso(cut), np.random.default_rng(7); i = c - px.t[0] + 1; m = len(px.t) - i; r2 = {}
    for k, (d, v, u) in raw.items():
        w = v.copy(); z = u > c; w[z] = np.abs(v[:-1]).mean() * g.uniform(.5, 1.5, z.sum()) * (1 if k in ('assets', 'tga', 'rrp') else g.choice([-1, 1], z.sum())); r2[k] = (d, w, u)
    r2['assets'] = (r2['assets'][0], r2['assets'][1] + np.where(raw['assets'][2] > c, 5e6, 0), r2['assets'][2])
    o, h, l, cc = (x.copy() for x in (px.o, px.h, px.low, px.c)); cc[i:] = 5 + np.cumsum(g.normal(0, .2, m)); o[i:] = 5 + g.normal(0, 1, m); h[i:] = np.maximum(o, cc)[i:] + g.uniform(0, .5, m); l[i:] = np.minimum(o, cc)[i:] - g.uniform(0, .5, m)
    T = X.compute(r2, cal, X.Px(px.t, o, h, l, cc)); changed = 0
    for (n, k, v), (_, _, w) in zip(flat(base), flat(T)):
        a, b = np.asarray(v)[:i], np.asarray(w)[:i]; cells += a.size
        if not np.array_equal(a, b, equal_nan=True):
            bad.append((cut, n, k, int((~((a == b) | (np.isnan(a) & np.isnan(b)))).sum())))
        changed += not np.array_equal(np.asarray(v)[i:], np.asarray(w)[i:], equal_nan=True)
    out[f'series that change after {cut}'] = changed
out['numbers compared'], out['numbers changed before the cut'] = cells, bad
json.dump(out, open(sys.argv[1], 'w'), indent=1); print(json.dumps(out, indent=1))
