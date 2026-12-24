"""Originals for labour market, wealth, uncertainty, Japan's central bank, and Shiller's price and earnings file."""
import json, re, sys, time, importlib.util
from pathlib import Path
s = importlib.util.spec_from_file_location("f7", Path(__file__).with_name("fetch7.py")); src = Path(__file__).with_name("fetch7.py").read_text().split("Y = {")[0]; exec(src)
for a, b in ((2009, 2018), (2019, 2026)):
    get(f"bls_{a}.json", f"https://api.bls.gov/publicAPI/v1/timeseries/data/LNS14000000?startyear={a}&endyear={b}"); get(f"blsp_{a}.json", f"https://api.bls.gov/publicAPI/v1/timeseries/data/CES0000000001?startyear={a}&endyear={b}"); get(f"blse_{a}.json", f"https://api.bls.gov/publicAPI/v1/timeseries/data/APU000072610?startyear={a}&endyear={b}"); get(f"blst_{a}.json", f"https://api.bls.gov/publicAPI/v1/timeseries/data/CES6056132001?startyear={a}&endyear={b}")
get("dfa.zip", "https://www.federalreserve.gov/releases/z1/dataviz/download/zips/dfa.zip"); get("epu.csv", "https://www.policyuncertainty.com/media/All_Daily_Policy_Data.csv")
t = (D / "shiller.html").read_text(errors="replace"); m = re.findall(r'(?:https?:)?//[^"\'\s<>]+ie_data[^"\'\s<>]*', t); print("shiller links", m[:3])
if m: get("ie_data.xls", ("https:" if m[0].startswith("//") else "") + m[0].replace("&amp;", "&"))
get("claims_dbn.json", "https://api.db.nomics.world/v22/search?q=initial%20claims%20unemployment%20insurance%20weekly&limit=20"); get("boj_dbn.json", "https://api.db.nomics.world/v22/series/BOJ/MD01?observations=0&limit=100")
get("cape_multpl.html", "https://www.multpl.com/s-p-500-earnings-yield/table/by-month")
