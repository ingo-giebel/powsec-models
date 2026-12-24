"""Refresh the data of the live copy. A file is replaced only if the new one can be read and is not much smaller; otherwise the old one stays and is reported."""
import datetime as dt, json, subprocess, sys, time, urllib.parse as u, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent / "root"; UA = "research-script/1.0"; S5, D6, D7, G4, R2 = ROOT / "round5/strategy/data", ROOT / "round6/data", ROOT / "round7/data", ROOT / "round4/global/data", ROOT / "forecast-models/round2"; bad = []
def raw(url, limit=60, tries=3):
    for k in range(tries):
        r = subprocess.run(["curl", "-sS", "-L", "--fail", "-m", str(limit), "-A", UA, url], capture_output=True)
        if r.returncode == 0 and r.stdout: return r.stdout
        time.sleep(3 * (k + 1))
    raise RuntimeError(r.stderr.decode(errors="replace").strip()[:100])
def put(path, url, check, limit=60, small=.98):
    try:
        b = raw(url, limit); tmp = path.with_suffix(path.suffix + ".new"); tmp.write_bytes(b); check(tmp)
        if path.exists() and len(b) < small * path.stat().st_size: raise RuntimeError(f"only {len(b)} bytes")
        tmp.replace(path); return True
    except Exception as e: bad.append(f"{path.name}: {str(e)[:80]}"); return False
    finally: time.sleep(.4)
js = lambda f: json.load(open(f)); csvf = lambda f: (lambda t: None if t.count("\n") > 3 and "," in t[:2000] else 1 / 0)(open(f, errors="replace").read()); zf = lambda f: zipfile.ZipFile(f).testzip()
def yh(f): r = js(f)["chart"]["result"][0]; assert len(r["timestamp"]) > 500
def merge(path, new, key=None):
    if key is None: old = js(path); old.update(new); path.write_text(json.dumps(old)); return
def refresh():
    now = int(time.time()); today = dt.datetime.now(dt.UTC).date(); y = today.year; stop = today - dt.timedelta(days=1)
    yu = lambda s: f"https://query1.finance.yahoo.com/v8/finance/chart/{u.quote(s)}?period1=1230768000&period2={now}&interval=1d&events=div%7Csplit"
    for f in sorted(S5.glob("y_*.json")): n = f.stem[2:]; n in ("SPY", "URTH", "BIL", "QQQ", "ACWI", "GLD", "IEF", "5EVIX", "5E990100-USD-STRD") and put(f, yu("^" + n[2:] if n.startswith("5E") else n), yh)
    for n, s in {"HYG": "HYG", "IEF": "IEF", "VIX3M": "^VIX3M", "XLY": "XLY", "XLP": "XLP", "IWM": "IWM", "SPY": "SPY", "EEM": "EEM", "KRE": "KRE", "SMH": "SMH", "VIX": "^VIX", "GLD": "GLD", "DXY": "DX-Y.NYB", "COPPER": "HG=F", "MOVE": "^MOVE"}.items(): put(D6 / f"y_{n}.json", yu(s), yh)
    put(D6 / "stable.json", "https://stablecoins.llama.fi/stablecoincharts/all", js); put(D6 / "fng.json", "https://api.alternative.me/fng/?limit=0&format=json", js)
    for a in ("Bitcoin", "Recession"): put(D6 / f"wiki_{a}.json", f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{a}/daily/20150701/{stop:%Y%m%d}", js); time.sleep(3)
    put(D6 / "ecb_m3.csv", "https://data-api.ecb.europa.eu/service/data/BSI/M.U2.Y.V.M30.X.1.U2.2300.Z01.E?format=csvdata&startPeriod=2010-01-01", csvf, 120); put(D6 / "ecb_assets.csv", "https://data-api.ecb.europa.eu/service/data/ILM/W.U2.C.T000000.Z5.Z01?format=csvdata&startPeriod=2010-01-01", csvf, 120)
    put(D6 / "h6.zip", "https://www.federalreserve.gov/datadownload/Output.aspx?rel=H6&filetype=zip", zf, 120, .8)
    f = sorted(D6.glob("funding_*.json"))[-1]; s = js(f)[0]["fundingTime"]; k = int(f.stem[-2:])
    if len(js(f)) >= 1000: s = js(f)[-1]["fundingTime"] + 1; f = D6 / f"funding_{k + 1:02d}.json"
    put(f, f"https://fapi.binance.com/fapi/v1/fundingRate?symbol=BTCUSDT&startTime={s}&limit=1000", lambda q: js(q)[0]["fundingRate"])
    put(G4 / "fsi/fsi.csv", "https://www.financialresearch.gov/financial-stress-index/data/fsi.csv", csvf); put(G4 / "ecb/usd.csv", "https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A?format=csvdata&detail=dataonly", csvf, 120)
    for k in ("yield", "real_yield"):
        def tr(q): t = open(q).read(); assert t.startswith("Date") and t.count("\n") >= 1
        put(G4 / f"treasury/{k}_{y}.csv", f"https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/{y}/all?type=daily_treasury_{k}_curve&field_tdr_date_value={y}&page&_format=csv", tr)
    if put(G4 / "fed/h41.zip", "https://www.federalreserve.gov/datadownload/Output.aspx?rel=H41&filetype=zip", zf, 180, .8): (D6 / "h41-assets.json").unlink(missing_ok=True)
    n = max(int(p.stem[4:]) for p in (G4 / "tga").glob("page*.json"))
    while True:
        q = u.urlencode({"filter": "record_date:gte:2011-01-01", "sort": "record_date", "page[size]": 10000, "page[number]": n}); f = G4 / f"tga/page{n}.json"
        if not put(f, "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/operating_cash_balance?" + q, lambda x: js(x)["data"], 120) or n >= js(f)["meta"]["total-pages"]: break
        n += 1
    put(G4 / f"rrp/{y}.json", f"https://markets.newyorkfed.org/api/rp/reverserepo/propositions/search.json?startDate={y}-01-01&endDate={y}-12-31", lambda x: js(x)["repo"]["operations"])
    try:                                                                                   # Bitcoin: finished hours and days, network data of the last 60 days
        f = S5 / "btc-1h-tail.json"; old = js(f); h = {int(b["timestamp"]): b for b in old["data"]["ohlc"]}; h |= {int(b["timestamp"]): b for b in json.loads(raw("https://www.bitstamp.net/api/v2/ohlc/btcusd/?step=3600&limit=1000"))["data"]["ohlc"] if int(b["timestamp"]) + 3600 <= now}; old["data"]["ohlc"] = [h[k] for k in sorted(h)]; f.write_text(json.dumps(old))
    except Exception as e: bad.append(f"btc-1h: {str(e)[:80]}")
    try: merge(R2 / "bitstamp.json", {str(dt.datetime.fromtimestamp(int(b["timestamp"]), dt.UTC).date()): [float(b[c]) for c in ("open", "high", "low", "close")] for b in json.loads(raw("https://www.bitstamp.net/api/v2/ohlc/btcusd/?step=86400&limit=60"))["data"]["ohlc"] if int(b["timestamp"]) + 86400 <= now})
    except Exception as e: bad.append(f"bitstamp: {str(e)[:80]}")
    try:
        r = js(R2 / "cm.json"); a = {x["time"][:10]: x for x in r}; m = "AdrActCnt,BlkCnt,CapMVRVCur,FeeTotNtv,FlowInExNtv,FlowOutExNtv,HashRate,IssTotNtv,PriceUSD,SplyCur"; new = json.loads(raw(f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics={m}&frequency=1d&page_size=1000&start_time={today - dt.timedelta(days=60)}&end_time={stop}"))["data"]; a |= {x["time"][:10]: x for x in new if x.get("PriceUSD") and x.get("CapMVRVCur")}; (R2 / "cm.json").write_text(json.dumps([a[k] for k in sorted(a)]))
    except Exception as e: bad.append(f"cm: {str(e)[:80]}")
    # round 7
    Y7 = {"OIL": "CL=F", "NATGAS": "NG=F", "JPY": "JPY=X", "AUDJPY": "AUDJPY=X", "MXNJPY": "MXNJPY=X", "USDT": "USDT-USD", "VVIX": "^VVIX", "OVX": "^OVX", "GVZ": "^GVZ", "SKEW": "^SKEW"} | {n: n for n in ("XLE", "XLU", "NVDA", "IGV", "MSTR", "MARA", "RIOT", "GBTC")}
    for n, s in Y7.items(): put((D6 if n in ("MSTR", "SKEW", "JPY") else D7) / f"y_{n}.json", yu(s), yh)
    for a in ("Artificial_intelligence", "Quantum_computing", "Mt._Gox", "Tether_(cryptocurrency)", "Ponzi_scheme", "Ethereum", "Litecoin"): put(D7 / f"wiki_{a}.json", f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{u.quote(a, safe='')}/daily/20150701/{stop:%Y%m%d}", js); time.sleep(4)
    put(D7 / "hacks.json", "https://api.llama.fi/hacks", js); put(D7 / "cot_yen.json", "https://publicreporting.cftc.gov/resource/gpe5-46if.json?%24limit=2000&cftc_contract_market_code=097741&%24order=report_date_as_yyyy_mm_dd%20DESC", js); put(D7 / "epu.csv", "https://www.policyuncertainty.com/media/All_Daily_Policy_Data.csv", csvf); put(D7 / "dfa.zip", "https://www.federalreserve.gov/releases/z1/dataviz/download/zips/dfa.zip", zf)
    jg = lambda q: None if "Date,1Y,2Y" in open(q, encoding="cp932").read() else 1 / 0; M = "https://www.mof.go.jp/english/policy/jgbs/reference/interest_rate/"; put(D7 / "jgb_all.csv", M + "historical/jgbcme_all.csv", jg); put(D7 / "jgb_now.csv", M + "jgbcme.csv", jg, small=.05)
    def xls(name, url):
        def conv(q):
            import shutil; t = D7 / "conv"; shutil.rmtree(t, ignore_errors=True); t.mkdir(); shutil.copy(q, t / f"{name}.xls"); subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir", str(t), str(t / f"{name}.xls")], capture_output=True, timeout=120); import pandas as pd; pd.read_excel(t / f"{name}.xlsx"); (t / f"{name}.xlsx").replace(D7 / f"xlsx/{name}.xlsx"); shutil.rmtree(t)
        put(D7 / f"{name}.xls", url, conv, 120, .9)
    xls("gpr", "https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls")
    try: import re; m = re.search(r'//[^"\'\s<>]+ie_data[^"\'\s<>]*', raw("https://shillerdata.com/").decode(errors="replace")); xls("ie_data", "https:" + m[0].replace("&amp;", "&"))
    except Exception as e: bad.append(f"ie_data: {str(e)[:80]}")
    try:
        import urllib.request; a = 2018 if y < 2028 else y - 9; q = json.dumps({"seriesid": ["LNS14000000", "CES0000000001", "APU000072610", "CES6056132001"], "startyear": str(a), "endyear": str(y)}).encode(); b = urllib.request.urlopen(urllib.request.Request("https://api.bls.gov/publicAPI/v1/timeseries/data/", q, {"Content-Type": "application/json", "User-Agent": UA}), timeout=60).read(); j = json.loads(b); assert j["status"] == "REQUEST_SUCCEEDED" and all(len(s["data"]) > 60 for s in j["Results"]["series"]), j["message"]; (D7 / f"bls_post_{a}.json").write_bytes(b)
    except Exception as e: bad.append(f"bls: {str(e)[:80]}")
    for c in ("eth", "ltc"):
        try:
            f = D7 / f"{c}-1h-tail.json"; h = {int(b["timestamp"]): b for b in (js(f)["data"]["ohlc"] if f.exists() else [])}; h |= {int(b["timestamp"]): b for b in json.loads(raw(f"https://www.bitstamp.net/api/v2/ohlc/{c}usd/?step=3600&limit=1000"))["data"]["ohlc"] if int(b["timestamp"]) + 3600 <= now}; f.write_text(json.dumps({"data": {"ohlc": [h[k] for k in sorted(h)]}}))
            r = js(D7 / f"cm_{c}.json"); a = {x["time"][:10]: x for x in r}; m = "AdrActCnt,CapMVRVCur,FlowInExNtv,FlowOutExNtv,HashRate,IssTotNtv,PriceUSD,SplyCur"; new = json.loads(raw(f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets={c}&metrics={m}&frequency=1d&page_size=1000&start_time={today - dt.timedelta(days=60)}&end_time={stop}&ignore_unsupported_errors=true&ignore_forbidden_errors=true"))["data"]; a |= {x["time"][:10]: x for x in new if x.get("PriceUSD") and x.get("CapMVRVCur")}; (D7 / f"cm_{c}.json").write_text(json.dumps([a[k] for k in sorted(a)]))
        except Exception as e: bad.append(f"{c}: {str(e)[:80]}")
    return bad
if __name__ == "__main__": print("not refreshed:", refresh() or "none")
