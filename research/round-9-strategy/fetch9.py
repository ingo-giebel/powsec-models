"""Long daily price histories of 90 markets, only to pretrain a network on how rises end. Indices, raw materials, currencies and sector funds; no single shares, because today's lists leave out failed companies.
Usage: fetch9.py DIRECTORY   existing files are kept"""
import json, sys, time, urllib.parse, urllib.request
from pathlib import Path
S = """^GSPC ^IXIC ^NDX ^RUT ^DJI ^DJT ^DJU ^SOX ^XAU ^NYA ^GSPTSE ^MXX ^BVSP ^MERV ^FTSE ^GDAXI ^FCHI ^AEX ^SSMI ^IBEX ^BFX ^ATX ^OMXC20 ^N225 ^HSI ^TWII ^KS11 ^BSESN ^NSEI ^JKSE ^KLSE ^STI ^AXJO ^AORD ^NZ50 ^TA125.TA 000001.SS 399001.SZ
GC=F SI=F PL=F PA=F HG=F CL=F BZ=F HO=F RB=F NG=F ZC=F ZW=F ZS=F ZL=F ZM=F KC=F SB=F CC=F CT=F OJ=F LE=F HE=F
DX-Y.NYB JPY=X EURUSD=X GBPUSD=X AUDUSD=X NZDUSD=X CAD=X CHF=X SEK=X NOK=X BRL=X MXN=X ZAR=X TRY=X INR=X KRW=X
XLK XLF XLE XLV XLI XLP XLU XLB XLY SMH IBB XBI KRE ITB XHB XME XOP GDX TLT EEM EWZ EWJ FXI EWY RSX VNQ""".split()
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); bad = []
for s in S:
    f = out / (urllib.parse.quote(s, safe="").replace("%", "") + ".json")
    if f.exists(): continue
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1=0&period2=1798070400&interval=1d&events=div%7Csplit"
    for k in range(3):
        try: b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-script/1.0"}), timeout=60).read(); r = json.loads(b)["chart"]["result"][0]; assert len(r["timestamp"]) > 1500; f.write_bytes(b); break
        except Exception as e: err = str(e)[:80]; time.sleep(2 + 4 * k)
    else: bad.append((s, err))
    time.sleep(.35)
print(len(list(out.glob("*.json"))), "files; failed:", bad)
