"""Live record with play money: once per finished US trading day the frozen models decide; the trade happens at the NEXT close, and only there. log.jsonl is only appended (each line carries the hash of the one before); receipts.jsonl says when each line was on disk.
Usage: live.py            fetch, decide, append
       live.py --replay D  no fetch, no log, print the decisions of day D (test against the frozen results)"""
import os, sys
for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
import warnings; warnings.filterwarnings("ignore")
import datetime as dt, hashlib, json
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE / "root/round7/code"), str(HERE / "root/round6/code"), str(HERE / "root/round10/code")]
import numpy as np, pandas as pd, m6, models as M5, engine as e, run6 as r, rhythm6, m7, run7, net7, waveb, lead10
from concurrent.futures import ProcessPoolExecutor
START = "2026-12-28"; LOG = HERE / "log.jsonl"; RECEIPTS = HERE / "receipts.jsonl"; A = "BMT"; NAME = {"B": "Bitcoin", "M": "MSCI World", "T": "US-Treasuries"}
LEAD, STRESS, JOINT = "Rhythmus + Blasennetz", "Börsenstress", "Eine Warnung genügt"           # round 10: Bitcoin only if LEAD and STRESS both hold it, otherwise what the warning part holds
BAGS = {"Alle Daten + Halving-Termine": "BOOSTING cal", "Börsenstress": "RISK", "Geplant ohne Kalender": "NO CALENDAR", "Geplant mit Kalender": "WITH CALENDAR"}
def now_ny(): return pd.Timestamp.now(tz="America/New_York")
def easter(y):
    a, b, c = y % 19, y // 100, y % 100; d, e0 = divmod(b, 4); f = (b + 8) // 25; g = (b - f + 1) // 3; h = (19 * a + b - d - g + 15) % 30; i, k = divmod(c, 4); l = (32 + 2 * e0 + 2 * i - h - k) % 7; m = (a + 11 * h + 22 * l) // 451; n, p = divmod(h + l - 7 * m + 114, 31)
    return pd.Timestamp(y, n, p + 1)
def nyse_holiday(u):
    """Full-day NYSE closures under NYSE Rule 7.2 (Saturday New Year's Day never closes December 31)."""
    u = pd.Timestamp(u).normalize().tz_localize(None); y, m, d, w = u.year, u.month, u.day, u.weekday()
    if w >= 5: return False
    if (m, d) == (1, 1) or (m == 1 and d == 2 and w == 0): return True
    if m in (1, 2) and w == 0 and 15 <= d <= 21: return True
    if u == easter(y) - pd.Timedelta(days=2): return True
    if m == 5 and w == 0 and d >= 25: return True
    if y >= 2022 and ((m, d) == (6, 19) or (m == 6 and d == 18 and w == 4) or (m == 6 and d == 20 and w == 0)): return True
    if (m, d) == (7, 4) or (m == 7 and d == 3 and w == 4) or (m == 7 and d == 5 and w == 0): return True
    if m == 9 and w == 0 and d <= 7: return True
    if m == 11 and w == 3 and 22 <= d <= 28: return True
    return (m, d) == (12, 25) or (m == 12 and d == 24 and w == 4) or (m == 12 and d == 26 and w == 0)
def expected_day(now=None):
    now = now_ny() if now is None else pd.Timestamp(now).tz_convert("America/New_York"); u = now.normalize().tz_localize(None)
    while u.weekday() >= 5 or nyse_holiday(u) or pd.Timestamp(u, tz="America/New_York") + pd.Timedelta(hours=18) > now: u -= pd.Timedelta(days=1)
    return u
def last_day():
    t = json.load(open(m6.S5 / "data/y_SPY.json"))["chart"]["result"][0]["timestamp"]; d = pd.to_datetime(t, unit="s", utc=True).tz_convert("America/New_York").normalize(); now = now_ny(); done = [x for x in d if x + pd.Timedelta(hours=18) <= now]
    if not done: sys.exit("stale price source y_SPY.json: no completed US session")
    return max(done).tz_localize(None)
def bag(a): k, pk = a; p, F, sign, drift = pd.read_pickle(pk); return m6.direction(p, F, sign, drift, str((pd.Timestamp("2015-07-01") + pd.Timedelta(days=9 * k)).date()), m6.SEED + 100 * k, 1, True)[0]
def base(pk): p, f5 = pd.read_pickle(pk + "5"); M5.JOBS = 4; return M5.forecasts(p, f5)["average"]
NETS = {"frozen": "Netz ohne Nachtraining", "keeps": "Netz mit Nachtraining", "similar": None, "scratch": None}
def seven(a):
    """round 7: trees of three coins, networks, rhythm with dollar"""
    kind, x, pk = a; D = pd.read_pickle(pk + "7")
    if kind == "trees": return waveb.pooled(D, x)["btc"]
    if kind == "net": return net7.run(D, "btc", x)
    if kind == "lead": return lead10.surprise(*[D["btc"][i] for i in (0, 2)])
    p, E, drift = D["btc"]; return (run7.rhythm(p, drift)[0] + run7.ridge(p, E[["RATES.dollar", "RATES.two", "CARRY.gap63"]].set_axis(["USD.a", "USD.b", "USD.c"], axis=1), drift, "USD")) / 2
def decide(day):
    """forecasts and path of every frozen model up to `day`; decision of `day` = asset held from the next close on"""
    p, F, sign, drift, f5 = m6.inputs(day); pk = str(HERE / "work.pkl"); pd.to_pickle((p, F, sign, drift), pk); pd.to_pickle((p, f5), pk + "5"); assert str(p.index[-1].date()) == day, p.index[-1]
    with ProcessPoolExecutor(10) as ex: b = ex.submit(base, pk); G = list(ex.map(bag, [(k, pk) for k in range(9)])); b = b.result()
    avg = {k: np.mean([g[k] for g in G], 0) for k in BAGS.values()}; n = len(p); a0 = r.ix(p, "2016-01-04"); out = {}
    path = lambda f: e.positions(f, a0, n + 1, .5, "relative", 1)                              # the last element is the decision of `day`
    j0 = r.ix(p, "2016-01-04"); out["Baseline"] = (b[-1], path(b))
    for name, k in BAGS.items(): out[name] = (avg[k][-1], path(avg[k]))
    pos, Ts, z = learned(p, drift, avg["RISK"][:, 1], n); out["Gelernter Rhythmus"] = (z, pos)
    D, _ = m7.inputs(day); pd.to_pickle(D, pk + "7"); J = [("trees", k, pk) for k in range(9)] + [("net", k, pk) for k in NETS] + [("usd", None, pk), ("lead", None, pk)]; sg = m6.swing(p); ms = avg["RISK"][:, 1]; i0 = r.ix(p, "2020-01-02"); y, kn = M5.outcomes(p); bm = np.full(n, np.nan); assert D["btc"][0].index.equals(p.index)
    with ProcessPoolExecutor(8) as ex: Q = list(ex.map(seven, J))
    for t in range(300, n): bm[t] = y[kn <= t, 1].mean()
    put = lambda name, z, m: out.__setitem__(name, (np.r_[np.expm1(drift + sg[:, 0] * z)[-1], m[-1]], e.positions(np.c_[np.expm1(drift + sg[:, 0] * z), m], i0, n + 1, .5, "relative", 1)))
    put("Rhythmus + Dollar", Q[-2], ms); put("Bäume aus drei Währungen", np.mean(Q[:9], 0), ms); N = dict(zip(NETS, Q[9:13])); put("Vier Netze gemittelt", np.mean([v[:, 0] for v in N.values()], 0), ms)
    for k, name in NETS.items(): name and put(name, N[k][:, 0], np.expm1(bm + sg[:, 1] * N[k][:, 3]))
    assert Q[-1][1] < 1e-3 or day > "2026-12-23", Q[-1][1]; put(LEAD, Q[-1][0], ms); out[JOINT] = (None, lead10.either(out[LEAD][1], e.positions(avg["RISK"], i0, n + 1, .5, "relative", 1)))
    F = pd.concat([F, D["btc"][1][[c for c in D["btc"][1] if c not in F]]], axis=1); return p, F, out, Ts
def learned(p, drift, ms, n):
    """rhythm6.rhythm with the decision of the last day: two days are added at the end, their prices are not used"""
    q = pd.concat([p, p.iloc[[-1, -1]].set_axis([p.index[-1] + pd.Timedelta(days=x) for x in (1, 2)])]); d = np.r_[drift, [drift[-1]] * 2]; m = np.r_[ms, [ms[-1]] * 2]; pos, Ts, a0, i1 = rhythm6.rhythm(q, d, m); return pos, Ts, None
def close_hour(u):
    """New York hour at which the US session of day u ends: 13 on the day after Thanksgiving, on December 24 and on July 3 if the next day is a holiday on a weekday, otherwise 16"""
    u = pd.Timestamp(u); first = pd.Timestamp(u.year, 11, 1); friday = first + pd.Timedelta(days=(3 - first.weekday()) % 7 + 22)
    return 13 if u == friday or ((u.month, u.day) in ((12, 24), (7, 3)) and u.weekday() < 4) else 16
def cutoff(u): return (pd.Timestamp(u) + pd.Timedelta(hours=close_hour(u))).tz_localize("America/New_York")
def sha(t): return hashlib.sha256(t.encode()).hexdigest()
def read_jsonl(path, label):
    if not path.exists() or path.stat().st_size == 0:
        return [], []
    raw_bytes = path.read_bytes()
    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AssertionError(f"{label}: invalid UTF-8") from exc
    has_newline = raw_bytes.endswith(b"\n")
    raw_lines = text[:-1].split("\n") if has_newline else text.split("\n")
    parsed = []
    for idx, raw in enumerate(raw_lines, 1):
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise AssertionError(f"{label}: malformed JSON at line {idx}") from exc
        if not isinstance(obj, dict):
            raise AssertionError(f"{label}: malformed JSON at line {idx}")
        parsed.append(obj)
    if not has_newline:
        raise AssertionError(f"{label}: missing final line break")
    return raw_lines, parsed
def lines():
    """Check trailing line breaks, valid JSON lines, the hash chain, and matching receipts."""
    T, L = read_jsonl(LOG, "log.jsonl")
    _, R = read_jsonl(RECEIPTS, "receipts.jsonl")
    # Keep the original assertion contract even when Python runs with -O.
    if len(L) != len(R):
        raise AssertionError(f"log.jsonl and receipts.jsonl: different line counts ({len(L)} and {len(R)})")
    for i, x in enumerate(L):
        try:
            prev = x["previous"]
            log_day = x["day"]
        except (KeyError, TypeError) as exc:
            raise AssertionError(f"log.jsonl: malformed JSON at line {i + 1}") from exc
        try:
            rec_sha = R[i]["sha256"]
            rec_day = R[i]["day"]
            on_disk = R[i]["on_disk"]
        except (KeyError, TypeError) as exc:
            raise AssertionError(f"receipts.jsonl: malformed JSON at line {i + 1}") from exc
        if prev != (sha(T[i - 1]) if i else None):
            raise AssertionError(f"log.jsonl: chain broken at line {i + 1}")
        if rec_sha != sha(T[i]) or rec_day != log_day:
            raise AssertionError(f"log.jsonl: receipt mismatch at line {i + 1}")
        if not isinstance(on_disk, str) or not on_disk:
            raise AssertionError(f"receipts.jsonl: malformed JSON at line {i + 1}")
        x["on_disk"] = on_disk
    return L
def check_companion_prices(day):
    """Require world shares, Treasury bills, and the 16:00 New York hourly Bitcoin bar for `day`."""
    target = pd.Timestamp(day)
    for name in ("y_URTH.json", "y_BIL.json"):
        try:
            r = json.loads((m6.S5 / "data" / name).read_text())["chart"]["result"][0]
            ix = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("America/New_York").normalize().tz_localize(None)
        except Exception as exc:
            sys.exit(f"stale price source {name}: unreadable for {day} ({exc})")
        if "indicators" in r:
            try:
                adj = r["indicators"]["adjclose"][0]["adjclose"]
            except (KeyError, IndexError, TypeError) as exc:
                sys.exit(f"stale price source {name}: missing adjclose for {day} ({exc})")
            if not isinstance(adj, list) or len(adj) != len(ix):
                sys.exit(f"stale price source {name}: mismatched adjclose length for {day}")
            s = pd.Series(adj, ix, dtype=float).dropna()
            s = s[~s.index.duplicated(keep="last")]
            s = s[np.isfinite(s) & (s > 0)]
            have = s.index
        else:
            have = ix
        if target not in set(have):
            latest = str(have.max().date()) if len(have) else "none"
            sys.exit(f"stale price source {name}: saved session {latest}, expected {day}")
    need_ts = int((target + pd.Timedelta(hours=16)).tz_localize("America/New_York").tz_convert("UTC").timestamp()) - 3600
    try:
        ohlc = json.loads((m6.S5 / "data/btc-1h-tail.json").read_text())["data"]["ohlc"]
        bars = {int(b["timestamp"]): float(b["close"]) for b in ohlc}
    except Exception as exc:
        sys.exit(f"stale price source btc-1h-tail.json: unreadable for {day} ({exc})")
    close = bars.get(need_ts)
    if close is None or not np.isfinite(close) or close <= 0:
        sys.exit(f"stale price source btc-1h-tail.json: missing 16:00 New York bar for {day}")
def append(x):
    """write, force to disk, read back, only then take the time"""
    t = json.dumps(x, ensure_ascii=False)
    with open(LOG, "a") as f: f.write(t + "\n"); f.flush(); os.fsync(f.fileno())
    assert LOG.read_text().splitlines()[-1] == t; on = pd.Timestamp.now(tz="UTC").isoformat(timespec="seconds")
    with open(RECEIPTS, "a") as f: f.write(json.dumps(dict(day=x["day"], sha256=sha(t), on_disk=on)) + "\n"); f.flush(); os.fsync(f.fileno())
    return on
def valid(L, days):
    """{session: line}. A decision of day D belongs to ONE session, the first trading day after D, and counts only if it was on disk before that session closed. Otherwise it is void for good: it neither trades later nor changes the state of a model."""
    out = {}
    for x in L:
        i = days.searchsorted(pd.Timestamp(x["day"]), side="right")
        if i < len(days) and x.get("on_disk") and pd.Timestamp(x["on_disk"]) < cutoff(days[i]): out[days[i]] = x
    return out
def books(L, p):
    """play money from the logged decisions only; without a valid decision for a session a model keeps what it holds"""
    R = p[["BTC", "MSCI", "TBILL"]].values; days = p.index; V = valid(L, days); W = {}; s0 = days.searchsorted(pd.Timestamp(START))
    if s0 >= len(days): return W
    for m in L[-1]["decision"]:
        w, a, old = None, None, None
        for i in range(min(s0, days.searchsorted(pd.Timestamp(L[0]["day"]))), len(days)):
            if days[i] in V and m in V[days[i]]["decision"]: a = A.index(V[days[i]]["decision"][m])
            if a is None or i < s0: continue
            if w is None: w = 1e5 * (1 - e.COST[a])
            else:
                w *= R[i, old] / R[i - 1, old]
                if a != old: w *= (1 - e.COST[a]) * (1 - e.COST[old])
            old = a
        if w: W[m] = round(float(w), 2)
    for a, m in enumerate(("Bitcoin halten", "MSCI World halten", "US-Treasuries halten")): W[m] = round(float(1e5 * (1 - e.COST[a]) * R[-1, a] / R[s0, a]), 2)
    return W
def main():
    if "--replay" in sys.argv:
        day = sys.argv[-1]; p, F, out, Ts = decide(day); print({k: (NAME[A[v[1][-1]]], "held today", A[v[1][-2]], None if v[0] is None else [round(float(x), 5) for x in v[0]]) for k, v in out.items()}); pd.to_pickle(dict(out=out, index=p.index), HERE / "replay.pkl"); return out
    import fetch_live
    bad = fetch_live.refresh()
    if any(b.startswith(("y_SPY", "y_URTH", "y_BIL", "btc-1h", "bitstamp")) for b in bad): sys.exit("price source missing: " + "; ".join(bad))
    try:
        L = lines()
    except AssertionError as error:
        sys.exit(str(error))
    day = str(last_day().date()); exp = str(expected_day().date())
    if day < exp: sys.exit(f"stale price source y_SPY.json: saved session {day}, expected {exp}")
    check_companion_prices(day)
    if L and L[-1]["day"] >= day: print("NOTHING NEW", day); return
    p, F, out, Ts = decide(day); dec = {}; ok = list(valid(L, p.index).values()); prev = ok[-1]["decision"] if ok else {}; void = [x["day"] for x in L if not any(x is q for q in ok)]
    for k, (f, path) in out.items():
        if k == JOINT: dec[k] = dec[LEAD] if dec[LEAD] != "B" else dec[STRESS]; continue          # from the two logged decisions of the same line
        if f is None or k not in prev: dec[k] = A[path[-1]]; continue                         # rhythm: path of its own past; others: rule applied to the logged state
        b, m = f; d = b - m; need = .5 * abs(m); last = next((x["risky"][k] for x in reversed(ok) if k in x.get("risky", {})), prev[k]); risky = "B" if d >= need and d > 0 else "M" if -d >= need and d < 0 else last; dec[k] = "T" if b < 0 and m < 0 else risky; out[k] = (f, path, risky)
    risky = {k: v[2] if len(v) > 2 else next(A[q] for q in v[1][::-1] if q != 2) for k, v in out.items()}
    x = dict(day=day, written=pd.Timestamp.now(tz="UTC").isoformat(timespec="seconds"), decision=dec, risky=risky, forecast_30_days={k: None if v[0] is None else [round(float(q), 6) for q in v[0]] for k, v in out.items()}, recalculated={k: A[v[1][-1]] for k, v in out.items()}, close={a: round(float(p[a].iloc[-1]), 6) for a in ("BTC", "MSCI", "TBILL")}, inputs={c: None if not np.isfinite(F[c].iloc[-1]) else round(float(F[c].iloc[-1]), 6) for c in F}, not_refreshed=bad, period=Ts.get(p.index[-1].year), previous=sha(LOG.read_text().splitlines()[-1]) if L else None, void=void)
    x["money"] = books(L + [x], p)
    on = append(x); nxt = pd.Timestamp(day) + pd.offsets.BDay(1); late = pd.Timestamp(on) >= cutoff(nxt)          # a holiday only moves the session back, so this can warn too early, never too late
    if L and L[-1]["day"] in void: print("NOTIFY Live-Protokoll (Spielgeld): Das Signal vom " + pd.Timestamp(L[-1]["day"]).strftime("%d.%m.%Y") + " kam nach Börsenschluss und zählt nicht. Alle Modelle behielten, was sie hatten.")
    print("LOGGED", day, dec, x["money"], "not refreshed:", bad or "none", "| on disk", on, "| LATE, probably void" if late else "| in time")
    ch = [f"{k}: {NAME[prev[k]]} → {NAME[v]}" for k, v in dec.items() if k in prev and prev[k] != v]
    if ch: print("NOTIFY Live-Protokoll (Spielgeld), Signal vom " + pd.Timestamp(day).strftime("%d.%m.%Y") + ", Handel zum nächsten US-Schluss:\n" + "\n".join("- " + c for c in ch))
if __name__ == "__main__": main()
