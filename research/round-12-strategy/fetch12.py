"""Round 12: daily tables of the data library of Kenneth R. French, unpacked into data/x_*. Existing files stay as they are. usage: fetch12.py"""
import io, urllib.request, zipfile
from pathlib import Path
D = Path(__file__).resolve().parents[1] / "data"; URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/{}"
NAMES = ["49_Industry_Portfolios_daily", "F-F_Research_Data_Factors_daily", "Developed_3_Factors_Daily", "Europe_3_Factors_Daily", "Japan_3_Factors_Daily", "Asia_Pacific_ex_Japan_3_Factors_Daily", "North_America_3_Factors_Daily"]
def get(n):
    f = D / f"{n}_CSV.zip"; D.mkdir(parents=True, exist_ok=True)
    if not f.exists(): f.write_bytes(urllib.request.urlopen(urllib.request.Request(URL.format(f.name), headers={"User-Agent": "research-script/1.0"}), timeout=120).read())
    x = D / f"x_{n}"; x.mkdir(exist_ok=True)
    if not any(x.iterdir()):
        z = zipfile.ZipFile(io.BytesIO(f.read_bytes())); inside = [i for i in z.infolist() if not i.is_dir()]; assert len(inside) == 1; (x / Path(inside[0].filename).name).write_bytes(z.read(inside[0]))
    return f.stat().st_size
if __name__ == "__main__":
    for n in NAMES: print(n, get(n))
