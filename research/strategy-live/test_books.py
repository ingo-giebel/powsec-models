"""Tests of the play-money book. No download, no change of log.jsonl or receipts.jsonl (the append test works in a temporary directory)."""
import warnings; warnings.filterwarnings("ignore")
import copy, json, tempfile
from pathlib import Path
import live, numpy as np, pandas as pd, engine as e, run6 as r
x = pd.read_pickle(live.HERE / "replay.pkl"); p = pd.read_pickle(live.HERE / "work.pkl")[0]; ix = p.index; n = len(p); bad = []
def check(name, ok): print("ok   " if ok else "WRONG", name); ok or bad.append(name)
NY = lambda s: pd.Timestamp(s, tz="America/New_York").tz_convert("UTC").isoformat()
# 1. all decisions in time: same money as the portfolio engine
live.START = "2025-06-02"; s0 = r.ix(p, live.START)
L = [dict(day=str(ix[t].date()), on_disk=(ix[t] + pd.Timedelta(hours=23)).tz_localize("America/New_York").isoformat(), decision={m: "BMT"[q[t + 1 - (n + 1 - len(q))]] for m, (_, q) in x["out"].items()}) for t in range(s0 - 1, n)]
W = live.books(L, p); sw = 0
for m, (_, q) in x["out"].items():
    pos = q[len(q) - (n + 1 - s0):][:n - 1 - s0]; w = e.wealth(pos, e.returns(p, s0, n - 1))[-1]; last = q[-2]; fee = 1 if last == pos[-1] else (1 - e.COST[last]) * (1 - e.COST[pos[-1]]); sw += int((np.diff(pos) != 0).sum()); check(f"engine and book agree: {m} {w * fee:.2f} {W[m]:.2f}", abs(w * fee / W[m] - 1) < 1e-6)
check(f"the test contains switches ({sw})", sw > 20)
# 2. small worlds: Bitcoin doubles every session, the others stand still
def world(days): return pd.DataFrame({"BTC": 2. ** np.arange(len(days)), "MSCI": 1., "TBILL": 1.}, pd.DatetimeIndex(days))
def line(day, a, on): return dict(day=day, on_disk=on, decision={"m": a})
def money(L, q, start): live.START = start; return live.books(L, q).get("m")
B, M = 1 - e.COST[0], 1 - e.COST[1]; q = world(["2027-11-23", "2027-11-24", "2027-11-26", "2027-11-29"]); first = line("2027-11-23", "M", NY("2027-11-24 01:10"))
check("Black Friday, on disk 12:59: trades that day", np.isclose(money([first, line("2027-11-24", "B", NY("2027-11-26 12:59"))], q, "2027-11-24"), 1e5 * M * M * B * 2, atol=.01))
check("Black Friday, on disk 14:00: void, also on the next session", np.isclose(money([first, line("2027-11-24", "B", NY("2027-11-26 14:00"))], q, "2027-11-24"), 1e5 * M, atol=.01))
check("exactly at the close: void", np.isclose(money([first, line("2027-11-24", "B", NY("2027-11-26 13:00"))], q, "2027-11-24"), 1e5 * M, atol=.01))
q = world(["2027-01-04", "2027-01-05", "2027-01-06", "2027-01-07"]); first = line("2027-01-04", "M", NY("2027-01-05 01:10"))
check("no line for a day: keeps what it holds, trades one session later with the next line", np.isclose(money([first, line("2027-01-06", "B", NY("2027-01-07 01:10"))], q, "2027-01-05"), 1e5 * M * M * B, atol=.01))
check("a line without receipt is void", np.isclose(money([first, line("2027-01-05", "B", None)], q, "2027-01-05"), 1e5 * M, atol=.01))
late = [first, line("2027-01-05", "B", NY("2027-01-06 16:01")), line("2027-01-06", "M", NY("2027-01-07 01:10"))]; check("a void line is not part of the state", [z["day"] for z in live.valid(late, q.index).values()] == ["2027-01-04", "2027-01-06"])
check("state before the start is taken over", np.isclose(money([first], q, "2027-01-06"), 1e5 * M, atol=.01))
# 3. short sessions as published by the NYSE for 2026 to 2028, and the known ones since 2012
S = "2012-07-03 2012-11-23 2012-12-24 2013-07-03 2013-11-29 2013-12-24 2014-07-03 2014-11-28 2014-12-24 2015-11-27 2015-12-24 2016-11-25 2017-07-03 2017-11-24 2018-07-03 2018-11-23 2018-12-24 2019-07-03 2019-11-29 2019-12-24 2020-11-27 2020-12-24 2021-11-26 2022-11-25 2023-07-03 2023-11-24 2024-07-03 2024-11-29 2024-12-24 2025-07-03 2025-11-28 2025-12-24 2026-11-27 2026-12-24".split()
have = [str(d.date()) for d in ix[ix >= "2012-01-01"] if live.close_hour(d) == 13]; check(f"short sessions 2012 to 2026 ({len(have)})", have == [d for d in S if pd.Timestamp(d) <= ix[-1]])
fut = [str(d.date()) for d in pd.bdate_range("2026-12-24", "2028-12-31") if live.close_hour(d) == 13]; check(f"short sessions 2026-12-24 to 2028 {fut}", fut == ["2026-12-24", "2027-11-26", "2028-07-03", "2028-11-24"])
# 4. append, receipt and chain, in a temporary directory
with tempfile.TemporaryDirectory() as d:
    keep = live.LOG, live.RECEIPTS; live.LOG, live.RECEIPTS = Path(d) / "log.jsonl", Path(d) / "receipts.jsonl"
    live.append(dict(day="2027-01-04", previous=None, decision={"m": "B"})); live.append(dict(day="2027-01-05", previous=live.sha(live.LOG.read_text().splitlines()[-1]), decision={"m": "M"})); Q = live.lines(); check("two lines, both with receipt", len(Q) == 2 and all(z["on_disk"] for z in Q))
    live.LOG.write_text(live.LOG.read_text().replace('"B"', '"T"', 1))
    try: live.lines(); check("a changed line is noticed", False)
    except AssertionError: check("a changed line is noticed", True)
    live.LOG, live.RECEIPTS = keep
Z = live.lines(); check(f"real log: {len(Z)} line(s), receipts {[z['on_disk'] for z in Z]}, in time for the next session", all(z["on_disk"] and pd.Timestamp(z["on_disk"]) < live.cutoff(pd.Timestamp(z["day"]) + pd.offsets.BDay(1)) for z in Z))
print("BOOKS OK" if not bad else f"BOOKS WRONG: {bad}"); raise SystemExit(bool(bad))
