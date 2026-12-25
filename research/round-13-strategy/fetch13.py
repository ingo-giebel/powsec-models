#!/opt/homebrew/bin/python3.14
"""Round 13 (M5.1): download long-horizon exogenous macro, yield-curve, credit-spread, valuation, and fresh country-holdout equity series.

Prints only file names, byte counts, and HTTP status — never values (preserving strict pre-test blindness).
Reuses existing Round 12 Kenneth French industry/factor archives via read-only copies/links.
"""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import time
import urllib.parse
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
D = HERE / "data"
R12_DATA = HERE.parent / "round12" / "data"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) research-script/1.0"


def fetch(rel: str, url: str, timeout: int = 90) -> bool:
    dst = D / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() and dst.stat().st_size > 100:
        print(f"KEEP {rel} ({dst.stat().st_size} B)", flush=True)
        return True
    for attempt in range(2):
        r = subprocess.run(
            ["curl", "-sS", "-L", "--fail", "-m", str(timeout), "-A", UA, "-o", str(dst), url],
            capture_output=True,
            text=True,
            check=False,
        )
        if r.returncode == 0 and dst.exists() and dst.stat().st_size > 100:
            print(f"OK   {rel} ({dst.stat().st_size} B)", flush=True)
            time.sleep(0.35)
            return True
        dst.unlink(missing_ok=True)
        time.sleep(1.5)
    err = (r.stderr or "").strip()[:100]
    print(f"MISS {rel}: {err}", flush=True)
    return False


def main() -> int:
    D.mkdir(parents=True, exist_ok=True)

    # 1. Link/copy Round 12 Kenneth French archives
    for z in sorted(R12_DATA.glob("*_CSV.zip")):
        dst_z = D / z.name
        if not dst_z.exists():
            shutil.copy2(z, dst_z)
        stem = z.name.replace("_CSV.zip", "")
        xdir = D / f"x_{stem}"
        if not xdir.exists():
            xdir.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(dst_z) as zf:
                zf.extractall(xdir)
        print(f"R12  {z.name} ({dst_z.stat().st_size} B)", flush=True)
    if (R12_DATA / "msci_world.json").exists() and not (D / "msci_world.json").exists():
        shutil.copy2(R12_DATA / "msci_world.json", D / "msci_world.json")

    # 2. Official Federal Reserve H.15 Selected Interest Rates (daily & monthly archive)
    if fetch("fed_h15.zip", "https://www.federalreserve.gov/datadownload/Output.aspx?rel=H15&filetype=zip", timeout=150):
        x_h15 = D / "x_fed_h15"
        if not x_h15.exists():
            x_h15.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(D / "fed_h15.zip") as zf:
                zf.extractall(x_h15)

    # 3. FRED public CSV series (1919/1954-2026 rates, Moody's Aaa/Baa credit spreads, CPI)
    fred_ids = [
        "BAA",       # Moody's Seasoned Baa Corporate Bond Yield (monthly 1919-, or daily DBAA 1986-)
        "AAA",       # Moody's Seasoned Aaa Corporate Bond Yield (monthly 1919-, or daily DAAA 1986-)
        "DBAA",      # Daily Moody's Baa (1986-)
        "DAAA",      # Daily Moody's Aaa (1986-)
        "DGS10",     # Daily 10-Year Treasury Constant Maturity (1962-)
        "DGS2",      # Daily 2-Year Treasury Constant Maturity (1976-)
        "DGS3MO",    # Daily 3-Month Treasury Constant Maturity (1981-)
        "DTB3",      # Daily 3-Month Treasury Bill Secondary Market (1954-)
        "TB3MS",     # Monthly 3-Month Treasury Bill (1934-)
        "GS10",      # Monthly 10-Year Treasury Constant Maturity (1953-)
        "DFF",       # Daily Effective Federal Funds Rate (1954-)
        "CPIAUCSL",  # Monthly US CPI All Urban Consumers (1947-)
        "CPIAUCNS",  # Monthly US CPI NSA (1913-)
    ]
    for fid in fred_ids:
        fetch(f"fred/{fid}.csv", f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={fid}", timeout=45)

    # 4. Robert Shiller S&P 500 1871-present monthly Earnings, Dividends, CPI, Long Rate, CAPE
    fetch(
        "shiller_sp500.csv",
        "https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv",
        timeout=60,
    )

    # 5. Chicago Fed NFCI (1971-2026, secondary sensitivity check only)
    fetch(
        "nfci.csv",
        "https://www.chicagofed.org/-/media/publications/nfci/nfci-data-series-csv.csv",
        timeout=60,
    )

    # 6. Long-horizon Yahoo market yields (^TNX 1962-, ^IRX 1960-) + Untouched Fresh Country Equity Holdout
    yahoo_series = {
        # Market yields backup / verification
        "rate_TNX": "^TNX",
        "rate_IRX": "^IRX",
        "rate_FVX": "^FVX",
        "rate_TYX": "^TYX",
        # Fresh Out-of-Sample Country Equity Holdout (untouched in Round 12)
        "country_UK_FTSE": "^FTSE",
        "country_DE_DAX": "^GDAXI",
        "country_FR_CAC": "^FCHI",
        "country_JP_NIKKEI": "^N225",
        "country_CA_TSX": "^GSPTSE",
        "country_AU_AORD": "^AORD",
        "country_CH_SMI": "^SSMI",
        "country_NL_AEX": "^AEX",
        "country_HK_HSI": "^HSI",
        "country_SG_STI": "^STI",
        "country_SE_OMX": "^OMX",
        "country_TW_TWII": "^TWII",
        "country_KR_KOSPI": "^KS11",
        "country_MX_IPC": "^MXX",
        "country_BR_BVSP": "^BVSP",
    }
    # period1=-315619200 (1960-01-01 UTC) to 2026-12-25 UTC
    for name, sym in yahoo_series.items():
        qsym = urllib.parse.quote(sym)
        url = (
            f"https://query1.finance.yahoo.com/v8/finance/chart/{qsym}"
            "?period1=-315619200&period2=1798156800&interval=1d&events=div%7Csplit"
        )
        fetch(f"yahoo/{name}.json", url, timeout=45)

    # Record input SHA-256 manifest
    manifest_lines = []
    for f in sorted(D.rglob("*")):
        if f.is_file() and not f.name.startswith("."):
            rel = f.relative_to(D).as_posix()
            if not rel.startswith("x_"):
                h = hashlib.sha256(f.read_bytes()).hexdigest()
                manifest_lines.append(f"{h}  {f.stat().st_size:10d}  {rel}")
    (HERE / "INPUT-HASHES.txt").write_text("\n".join(manifest_lines) + "\n", encoding="utf-8")
    print(f"DONE: {len(manifest_lines)} raw files hashed in INPUT-HASHES.txt", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
