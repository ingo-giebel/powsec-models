from checks import *
import zipfile, xml.etree.ElementTree as ET

p = raw()[0]
ix = p.index
D = six / "data"
F = pd.read_pickle(six / "inputs-full.pkl")
G = Path("../../round4/global/data")
day = pd.Timedelta(days=1)


def at(s, lag):
    return s.sort_index().reindex(ix - lag * day, method="ffill").set_axis(ix)


def test(name, v):
    ok = np.isclose(v, F[name], equal_nan=True)
    print(name, "unequal", sum(~ok), "max delta", np.nanmax(abs(v - F[name])))
    assert ok.all()


def change(s, lag, h):
    return np.log(at(s, lag)) - np.log(at(s, lag + h))


fsi = pd.read_csv(G / "fsi/fsi.csv", parse_dates=["Date"]).set_index("Date")["OFR FSI"]
test("RISK.stress", at(fsi, 4))
test("RISK.stress21", at(fsi, 4).diff(21))
m3 = pd.read_csv(D / "ecb_m3.csv", index_col="TIME_PERIOD")["OBS_VALUE"]
m3.index = pd.to_datetime(m3.index) + pd.offsets.MonthEnd(0)
test("LIQ.m3", change(m3, 32, 365))
ecb = pd.read_csv(D / "ecb_assets.csv", index_col="TIME_PERIOD")["OBS_VALUE"].dropna()
ecb.index = pd.to_datetime(ecb.index + "-5", format="%G-W%V-%u")
test("LIQ.ecb", change(ecb, 6, 91))
with zipfile.ZipFile(D / "h6.zip").open("H6_data.xml") as f:
    for _, el in ET.iterparse(f):
        if el.get("SERIES_NAME") == "M2.M" and el.tag.endswith("Series"):
            m2 = pd.Series(
                {
                    pd.Timestamp(x.get("TIME_PERIOD")) + pd.offsets.MonthEnd(0): float(
                        x.get("OBS_VALUE")
                    )
                    for x in el
                    if x.tag.endswith("Obs")
                }
            )
            break
        if el.tag.endswith("Series"):
            el.clear()
test("LIQ.m2", change(m2, 32, 365))
test("RATES.dollar", np.log(at(etf("DXY", root=six).dropna(), 1)).diff(63))
rows = read(Path("../../forecast-models/round2/cm.json"))
m = pd.Series(
    {pd.Timestamp(r["time"][:10]): float(r.get("CapMVRVCur") or np.nan) for r in rows}
)
test("CHAIN.mvrv", np.log(at(m, 2)))
