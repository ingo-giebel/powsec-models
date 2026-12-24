"""Raw files of round 7, loaded once. Usage: fetch7.py <data dir>. Existing files are kept."""
import json, subprocess, sys, time, urllib.parse as u
from pathlib import Path
D = Path(sys.argv[1]); D.mkdir(exist_ok=True); UA = "research-script/1.0"; log = open(D / "fetch.log", "a")
def get(name, url, tries=2, limit=90, wait=.6, need=200):
    f = D / name
    if f.exists() and f.stat().st_size >= need: return True
    for k in range(tries):
        r = subprocess.run(["curl", "-sS", "-L", "--fail", "-m", str(limit), "-A", UA, "-o", str(f), url], capture_output=True, text=True)
        if r.returncode == 0 and f.exists() and f.stat().st_size >= need: break
        f.unlink(missing_ok=True); time.sleep(3 + wait)
    ok = f.exists(); m = f"{name} " + (f"ok {f.stat().st_size}" if ok else "FAILED " + r.stderr.strip()[:110]); print(time.strftime("%F %T"), m, file=log, flush=True); print(m, flush=True); time.sleep(wait); return ok
Y = {"NATGAS": "NG=F", "OIL": "CL=F", "XLE": "XLE", "XLU": "XLU", "NVDA": "NVDA", "IGV": "IGV", "MARA": "MARA", "RIOT": "RIOT", "COIN": "COIN", "GBTC": "GBTC", "AUDJPY": "AUDJPY=X", "MXNJPY": "MXNJPY=X", "VVIX": "^VVIX", "OVX": "^OVX", "GVZ": "^GVZ", "USDT": "USDT-USD", "BTC": "BTC-USD", "XRP": "XRP-USD", "EMB": "EMB", "XLF": "XLF", "GDX": "GDX", "URA": "URA", "JPYF": "6J=F", "DBC": "DBC", "BIL": "BIL"}
for n, s in Y.items(): get(f"y_{n}.json", f"https://query1.finance.yahoo.com/v8/finance/chart/{u.quote(s)}?period1=1230768000&period2=1798070400&interval=1d&events=div%7Csplit")
for s in () and ("ICSA", "CCSA", "UNRATE", "PAYEMS", "SAHMREALTIME", "JPNASSETS", "WFRBST01134", "WFRBSB50215", "USEPUINDXD", "CPIAUCSL", "APU000072610", "UMCSENT", "INDPRO", "JTSJOL", "STLFSI4", "DTWEXBGS", "GFDEBTN", "TEMPHELPS", "DGS3MO"): get(f"fred_{s}.csv", f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}")
get("jgb_all.csv", "https://www.mof.go.jp/english/policy/jgbs/reference/interest_rate/historical/jgbcme_all.csv"); get("jgb_now.csv", "https://www.mof.go.jp/english/policy/jgbs/reference/interest_rate/jgbcme.csv")
get("cot_yen.json", "https://publicreporting.cftc.gov/resource/gpe5-46if.json?%24limit=2000&cftc_contract_market_code=097741")
get("hacks.json", "https://api.llama.fi/hacks"); get("shiller.html", "https://shillerdata.com/"); get("gpr.xls", "https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls")
for a in ("Quantum_computing", "Artificial_intelligence", "ChatGPT", "Nvidia", "Unemployment", "Mt._Gox", "Tether_(cryptocurrency)", "Ponzi_scheme", "Ethereum", "Litecoin", "Economic_inequality", "Stock_market_crash", "Bank_run", "Carry_(investment)", "Post-quantum_cryptography"):
    get(f"wiki_{a}.json", f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{u.quote(a, safe='')}/daily/20150701/20261223", wait=4)
M = "AdrActCnt,CapMVRVCur,FlowInExNtv,FlowOutExNtv,HashRate,IssTotNtv,PriceUSD,SplyCur,FeeTotNtv"
for c in ("eth", "ltc", "xrp"):
    rows, url, k = [], f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets={c}&metrics={M}&frequency=1d&page_size=10000&start_time=2011-01-01&end_time=2026-12-22&ignore_unsupported_errors=true&ignore_forbidden_errors=true", 0
    if (D / f"cm_{c}.json").exists(): continue
    while url and get(f"part_{c}_{k}.json", url): j = json.load(open(D / f"part_{c}_{k}.json")); rows += j["data"]; url = j.get("next_page_url"); k += 1
    if rows: json.dump(rows, open(D / f"cm_{c}.json", "w")); print(c, len(rows), rows[0]["time"][:10], rows[-1]["time"][:10], sorted(rows[-1])[:12])
Q = {"security": '(bitcoin OR cryptocurrency) (hack OR hacked OR stolen OR theft)', "quantum": '"quantum computer" (bitcoin OR encryption)', "carry": '"carry trade" yen', "aibubble": '"AI bubble"', "layoffs": 'layoffs unemployment', "ban": '(bitcoin OR cryptocurrency) (ban OR crackdown OR lawsuit)'}
for n, q in Q.items(): get(f"gdelt_{n}.csv", f"https://api.gdeltproject.org/api/v2/doc/doc?query={u.quote(q)}&mode=timelinevol&format=csv&startdatetime=20170101000000&enddatetime=20261223000000", wait=8, need=2000)
print("DONE")
