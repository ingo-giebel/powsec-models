"""BLS series by POST (ten years per call); keeps raw replies."""
import json, sys, time, urllib.request
from pathlib import Path
D = Path(sys.argv[1])
for a, b in ((2009, 2017), (2018, 2026)):
    q = json.dumps({"seriesid": ["LNS14000000", "CES0000000001", "APU000072610", "CES6056132001"], "startyear": str(a), "endyear": str(b)}).encode()
    r = urllib.request.urlopen(urllib.request.Request("https://api.bls.gov/publicAPI/v1/timeseries/data/", q, {"Content-Type": "application/json", "User-Agent": "research-script/1.0"}), timeout=60).read()
    (D / f"bls_post_{a}.json").write_bytes(r); j = json.loads(r); print(a, j["status"], j["message"][:2], [(s["seriesID"], len(s["data"]), s["data"][-1]["year"] + s["data"][-1]["period"], s["data"][0]["year"] + s["data"][0]["period"]) for s in j["Results"]["series"]]); time.sleep(1)
