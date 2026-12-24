"""Download the raw files of round 6 once. Usage: fetch.py <data dir>. Existing files are kept."""
import json, subprocess, sys, time, urllib.parse
from pathlib import Path
D = Path(sys.argv[1]); UA = "research-script/1.0"; log = open(D / "fetch.log", "a")
def get(name, url, tries=2, limit=90):
    f = D / name
    if f.exists() and f.stat().st_size: return True
    for k in range(tries):
        r = subprocess.run(["curl", "-sS", "-L", "--fail", "-m", str(limit), "-A", UA, "-o", str(f), url], capture_output=True, text=True)
        if r.returncode == 0 and f.stat().st_size: break
        f.unlink(missing_ok=True); time.sleep(3)
    ok = f.exists(); print(time.strftime("%F %T"), name, "ok %d" % f.stat().st_size if ok else "FAILED " + r.stderr.strip()[:100], file=log, flush=True); print(name, "ok" if ok else "FAILED " + r.stderr.strip()[:80], flush=True); time.sleep(.6); return ok
Y = {"DXY": "DX-Y.NYB", "COPPER": "HG=F", "OIL": "CL=F", "HYG": "HYG", "LQD": "LQD", "TLT": "TLT", "TIP": "TIP", "SHY": "SHY", "IEF": "IEF", "VIX3M": "^VIX3M", "MOVE": "^MOVE", "KRE": "KRE", "XLY": "XLY", "XLP": "XLP", "IWM": "IWM", "EEM": "EEM", "FXI": "FXI",
     "JPY": "JPY=X", "CNY": "CNY=X", "AUD": "AUDUSD=X", "ETH": "ETH-USD", "MSTR": "MSTR", "SKEW": "^SKEW", "SMH": "SMH", "SLV": "SLV", "TNX": "^TNX", "IRX": "^IRX", "RUT": "^RUT", "QQQ": "QQQ", "SPY": "SPY", "GLD": "GLD", "VIX": "^VIX", "NIKKEI": "^N225", "LTC": "LTC-USD"}
for n, s in Y.items(): get(f"y_{n}.json", f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1=1230768000&period2=1798070400&interval=1d&events=div%7Csplit")
get("stable.json", "https://stablecoins.llama.fi/stablecoincharts/all"); get("tvl.json", "https://api.llama.fi/v2/historicalChainTvl")
get("fng.json", "https://api.alternative.me/fng/?limit=0&format=json")
for a in ("Bitcoin", "Cryptocurrency", "Recession", "Inflation"): get(f"wiki_{a}.json", f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{a}/daily/20150701/20261223")
get("cot.json", "https://publicreporting.cftc.gov/resource/gpe5-46if.json?$limit=2000&cftc_contract_market_code=133741".replace("$", "%24"))
get("ecb_m3.csv", "https://data-api.ecb.europa.eu/service/data/BSI/M.U2.Y.V.M30.X.1.U2.2300.Z01.E?format=csvdata&startPeriod=2010-01-01", limit=150)
get("ecb_assets.csv", "https://data-api.ecb.europa.eu/service/data/ILM/W.U2.C.T000000.Z5.Z01?format=csvdata&startPeriod=2010-01-01", limit=150)
get("h6.zip", "https://www.federalreserve.gov/datadownload/Output.aspx?rel=H6&filetype=zip", limit=150)
get("nfci.csv", "https://www.chicagofed.org/-/media/publications/nfci/nfci-data-series-csv.csv")
t = 1567900800000; k = 0
while t < 1798070400000:
    if not get(f"funding_{k:02d}.json", f"https://fapi.binance.com/fapi/v1/fundingRate?symbol=BTCUSDT&startTime={t}&limit=1000"): break
    r = json.load(open(D / f"funding_{k:02d}.json"))
    if not r: break
    t = r[-1]["fundingTime"] + 1; k += 1
    if len(r) < 1000: break
print("DONE")
