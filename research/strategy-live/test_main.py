"""live.main() from start to end with stored forecasts of 2026-12-23: no download, no refit, log and receipts in a temporary directory."""
import warnings; warnings.filterwarnings("ignore")
import contextlib, io, json, sys, tempfile, types
from pathlib import Path
import live, pandas as pd
x = pd.read_pickle(live.HERE / "replay.pkl"); p, F, *_ = pd.read_pickle(live.HERE / "work.pkl"); day = "2026-12-23"; assert str(p.index[-1].date()) == day and str(x["index"][-1].date()) == day
sys.modules["fetch_live"] = types.SimpleNamespace(refresh=lambda: []); live.last_day = lambda: pd.Timestamp(day); live.decide = lambda d: (p, F, dict(x["out"]), {2026: 3.75}); sys.argv = ["live.py"]; ok = True
names = list(x["out"]); want = {k: "BMT"[v[1][-1]] for k, v in x["out"].items()}
def run(on, first):
    """one earlier line (signal of December 22, every model in `first`), then a run for December 23"""
    with tempfile.TemporaryDirectory() as d:
        live.LOG, live.RECEIPTS = Path(d) / "log.jsonl", Path(d) / "receipts.jsonl"
        if first: t = json.dumps(dict(day="2026-12-22", previous=None, decision={k: first for k in names}, risky={k: first for k in names}), ensure_ascii=False); live.LOG.write_text(t + "\n"); live.RECEIPTS.write_text(json.dumps(dict(day="2026-12-22", sha256=live.sha(t), on_disk=on)) + "\n")
        o = io.StringIO()
        with contextlib.redirect_stdout(o): live.main()
        L = live.lines(); again = io.StringIO()
        with contextlib.redirect_stdout(again): live.main()
        return L[-1], o.getvalue(), again.getvalue(), len(L)
def check(n, c): global ok; ok &= bool(c); print("ok   " if c else "WRONG", n)
a, t, again, n = run("2026-12-23T06:10:00+00:00", "T"); check("line in time: accepted, nothing void", n == 2 and a["void"] == [] and a["on_disk"]); moved = sum(v != "T" for v in a["decision"].values()); check(f"changes are reported ({moved} of {len(names)})", moved > 5 and t.count("→") == moved); check("second run on the same day adds nothing", "NOTHING NEW" in again)
def state(k, last):
    if k == live.JOINT: q = state(live.LEAD, last); return q if q != "B" else state(live.STRESS, last)
    f = x["out"][k][0]; return want[k] if f is None else (lambda b, m: "T" if b < 0 and m < 0 else "B" if b - m >= .5 * abs(m) and b > m else "M" if m - b >= .5 * abs(m) and b < m else last)(*f)
check("decisions follow the rule from the logged state", all(a["decision"][k] == state(k, "T") for k in names))
check("the joint model holds Bitcoin only if both parts do", all(y["decision"][live.JOINT] == (y["decision"][live.LEAD] if y["decision"][live.LEAD] != "B" else y["decision"][live.STRESS]) for y in (a, run(None, None)[0], run("2026-12-23T06:10:00+00:00", "B")[0])))
b, t, _, _ = run("2026-12-23T21:30:00+00:00", "T"); check("line after the close: void, named in the next line, reported once", b["void"] == ["2026-12-22"] and t.count("zählt nicht") == 1); check("a void line gives no state: models start from their own past", b["decision"] == want)
c, t, _, n = run(None, None); check("empty log", n == 1 and c["previous"] is None and c["decision"] == want and "NOTIFY" not in t); print(t.strip()[-120:])
print("MAIN OK" if ok else "MAIN WRONG"); raise SystemExit(not ok)
