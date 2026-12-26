"""Translate frozen, local Round 20 inputs to the Rust panel format. No model fitting.

Set POWSEC_DATA_ROOT to the source archive, then run with --out OUTSIDE the
checkout. Daily fields on row t become features only on the following session.
Never distribute panels containing vendor observations with research results.
"""

import argparse
import hashlib
import io
import json
import os
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

# Calendar and source metadata, not learner parameters. One extra anchor allows
# 756 prior returns at the first training decision; missing levels stay empty.
ANCHOR, TRAIN, TEST = "2008-12-31", "2012-01-03", "2020-01-02"
CUT, END = "2022-12-30", "2026-12-23"
NY = "America/New_York"
OHLC = ["open", "high", "low", "close"]
FIELDS = ["morning", "evening_price", "open", "high", "low", "volume"]
LAGS = {
    "H15": 1,
    "M2_month_end": 32,
    "ECB_friday": 6,
    "OFR_FSI": 4,
    "NFCI_friday": 7,
    "Moody": 10,
}
# Only this known, local Round 7 artifact may be deserialized.
ROUND7_SHA = "d2831e11d9276494a941b6169ef5ad46d572dcbb2b26d7ec23a74faeb6e79e93"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


class Sources:
    """Record all consumed bytes by relative archive name, never a local path."""

    def __init__(self, root):
        self.root = root
        self.hashes = {}

    def read(self, name):
        data = (self.root / name).read_bytes()
        checksum = digest(data)
        require(self.hashes.setdefault(name, checksum) == checksum, f"Changed: {name}")
        return data

    def yahoo(self, name, end, adjusted=False):
        obj = json.loads(self.read(name))["chart"]["result"][0]
        idx = pd.to_datetime(obj["timestamp"], unit="s", utc=True)
        idx = idx.tz_convert(NY).tz_localize(None).normalize()
        values = obj["indicators"]
        frame = pd.DataFrame(values["quote"][0], index=idx).loc[ANCHOR:end].copy()
        require(frame.index.is_unique and frame.index.is_monotonic_increasing, name)
        if adjusted:
            adj = pd.Series(values["adjclose"][0]["adjclose"], index=idx).loc[
                ANCHOR:end
            ]
            # Apply the same adjustment to all four prices; no dividend double count.
            frame[OHLC] = frame[OHLC].mul(adj / frame.close, axis="index")
        return frame


def early_close(day):
    # SPY provides the session set, including special closures. In this sample
    # the half sessions are July 3, Christmas Eve and the Friday after Thanksgiving.
    return (day.month, day.day) in {(7, 3), (12, 24)} or (
        day.month == 11 and day.weekday() == 4 and 23 <= day.day <= 29
    )


def clocks(cal):
    midnight = cal.tz_localize(NY).as_unit("s").asi8
    fill = midnight + 9 * 3600 + 30 * 60
    evening = midnight + np.array([13 if early_close(d) else 16 for d in cal]) * 3600
    # The previous UTC-day feature is complete at the following 00:00 UTC.
    # Use this upper bound even when the exchange closed early or before a weekend.
    utc = cal.as_unit("s").asi8
    latest = np.r_[utc[0], utc[:-1] + 86400]
    stamps = np.column_stack((latest, fill - 60, fill, evening))
    require(
        (np.diff(stamps, axis=1) > 0).all() and (evening[:-1] <= latest[1:]).all(),
        "clock order",
    )
    return pd.DataFrame(
        stamps, index=cal, columns=["latest", "decision", "fill", "evening"]
    )


def weighted(typical, volume):
    """Bar-volume-weighted typical price; no trades means no proxy."""
    total = volume.sum()
    return (typical * volume).sum() / total if total > 0 else np.nan


def window(typical, volume, start, stop):
    """Half-open intervals of bar start indices. No bar from stop or later."""
    return weighted(typical[start:stop], volume[start:stop])


def self_test():
    price = np.array([100.0, 110.0, 1e9])
    size = np.array([1.0, 3.0, 1e9])
    require(window(price, size, 0, 2) == 107.5, "weighted price")
    price[-1] *= 100
    require(window(price, size, 0, 2) == 107.5, "future bar in morning")
    require(np.isnan(weighted(price, np.zeros(3))), "zero volume")
    times = clocks(pd.DatetimeIndex(["2024-03-08", "2024-03-11", "2024-11-29"]))
    require(times.fill.iloc[1] - times.fill.iloc[0] == 3 * 86400 - 3600, "DST")
    require(times.evening.iloc[-1] - times.fill.iloc[-1] == 210 * 60, "half day")


def bitcoin(src, times, end):
    cal = times.index
    completed = int((pd.Timestamp(end, tz="UTC") + pd.Timedelta(days=1)).timestamp())
    with np.load(
        io.BytesIO(src.read("round4/shared-data/btc-5min.npz")), allow_pickle=False
    ) as archive:
        times5 = archive["ts"]
        n = int(np.searchsorted(times5, completed))
        ts = times5[:n]
        op, hi, lo, cl, vol = (archive[k][:n] for k in [*OHLC, "volume"])
    require(
        ts[0] % 86400 == 0 and n % 288 == 0 and (np.diff(ts) == 300).all(),
        "5-minute gaps",
    )
    require(
        (lo > 0).all()
        and (vol >= 0).all()
        and all(np.isfinite(v).all() for v in [op, hi, lo, cl, vol]),
        "5-minute values",
    )
    typ = (hi + lo + cl) / 3
    daily = pd.Series(np.nan, index=cal, name="btc_utc_proxy")
    standard = pd.DataFrame(np.nan, index=cal, columns=FIELDS)
    # The archive has daily BTC levels only from Jan 2011. Keep empty OHLCV
    # fields, rather than inventing intraday data from one daily close.
    history = json.loads(src.read("forecast-models/round2/cm.json"))
    for r in history:
        d = r["time"][:10]
        if d < TRAIN and d <= end and d in cal and r["PriceUSD"]:
            standard.at[pd.Timestamp(d), "evening_price"] = float(r["PriceUSD"])
    proxy = standard.copy()
    fallback = {"morning": [], "evening": [], "utc_day_missing": []}
    for d, clock in times.loc[TRAIN:].iterrows():
        if clock.fill > ts[-1]:
            continue
        start = (clock.fill - ts[0]) // 300
        stop = (clock.evening - ts[0]) // 300
        first = (int(d.timestamp()) - ts[0]) // 300
        require(first <= start and stop <= first + 288 <= n, "UTC day bounds")
        require(
            ts[start] == clock.fill and ts[stop - 1] + 300 == clock.evening,
            "session bounds",
        )
        daily.at[d] = window(typ, vol, first, first + 288)
        if np.isnan(daily.at[d]):
            fallback["utc_day_missing"].append(d.date().isoformat())
        session = slice(start, stop)
        marks = [
            op[start],
            cl[stop - 1],
            op[start],
            hi[session].max(),
            lo[session].min(),
            vol[session].sum(),
        ]
        standard.loc[d] = marks
        for k, (which, pos) in enumerate((("morning", start), ("evening", stop - 12))):
            price = window(typ, vol, pos, pos + 12)
            if np.isfinite(price):
                marks[k] = price
            else:
                # Separate, explicitly counted stale valuation mark, never a VW proxy.
                fallback[which].append(d.date().isoformat())
        proxy.loc[d] = marks

    # The five-minute archive stops before the last US session. Its next
    # available hourly open *within* the first window is 10:00 ET. Never
    # substitute an hour straddling 09:30 or a price learned after 10:30.
    if end == END:
        hour = json.loads(src.read("round5/strategy/data/btc-1h-tail.json"))["data"][
            "ohlc"
        ]
        bars = {int(r["timestamp"]): r for r in hour if int(r["timestamp"]) < completed}
        t = times.loc[END]
        require(ts[-1] + 300 == completed - 86400, "unexpected 5-minute tail")
        candles = [bars[s] for s in range(t.fill + 1800, t.evening, 3600)]
        initial = float(candles[0]["open"])
        last = float(candles[-1]["close"])
        final = [
            initial,
            last,
            initial,
            max(float(b["high"]) for b in candles),
            min(float(b["low"]) for b in candles),
            sum(float(b["volume"]) for b in candles),
        ]
        standard.loc[END] = proxy.loc[END] = final
    for ds in fallback.values():
        require(all(d < TEST for d in ds), "5-minute fallback in test window")
    stats = {
        "bars_5m": n,
        "zero_volume_bars": int((vol == 0).sum()),
        "last_5m_utc_start": pd.Timestamp(int(ts[-1]), unit="s", tz="UTC").isoformat(),
        "zero_volume_windows": fallback,
        "first_daily_level": str(standard.evening_price.first_valid_index().date()),
    }
    return proxy, standard, daily, stats


def fed(src, prefix, member, names, end):
    """Select only the named H.15 and H.6 observations up to the source cut."""
    found = {}
    with zipfile.ZipFile(io.BytesIO(src.read(prefix))) as zf, zf.open(member) as xml:
        for _, series in ET.iterparse(xml, events=("end",)):
            if not series.tag.endswith("}Series"):
                continue
            name = series.get("SERIES_NAME")
            if name in names:
                data = {
                    o.get("TIME_PERIOD"): float(o.get("OBS_VALUE"))
                    for o in series
                    if o.tag.endswith("}Obs")
                    and o.get("OBS_STATUS") == "A"
                    and o.get("TIME_PERIOD") <= end
                }
                values = pd.Series(data, dtype=float)
                values.index = pd.to_datetime(values.index)
                found[names[name]] = values.sort_index()
            series.clear()
    require(set(found) == set(names.values()), "missing Fed series")
    return found


def macro(src, cal, end):
    def available(values, source):
        # Apply calendar lags *before* projecting onto SPY sessions. No backfill.
        values = values.dropna().sort_index().loc[:end].copy()
        values.index += pd.Timedelta(days=LAGS[source])
        return values.reindex(cal, method="ffill")

    def series(name, key, fmt="%Y-%m-%d"):
        x = pd.read_csv(io.BytesIO(src.read(name)), index_col=0)[key]
        x.index = pd.to_datetime(x.index, format=fmt)
        return x.sort_index().loc[:end]

    data = fed(
        src,
        "round13/data/fed_h15.zip",
        "H15_data.xml",
        {
            "RIFLGFCY10_N.B": "dgs10",
            "RIFLGFCY02_N.B": "dgs2",
            "RIFLGFCY10_XII_N.B": "real10",
        },
        end,
    )
    out = pd.DataFrame(
        {name: available(s, "H15") for name, s in data.items()}, index=cal
    )
    out["slope"] = out.dgs10 - out.dgs2
    out["breakeven"] = out.dgs10 - out.real10
    m2 = fed(src, "round6/data/h6.zip", "H6_data.xml", {"M2.M": "m2"}, end)["m2"]
    m2.index += pd.offsets.MonthEnd(0)
    out["m2"] = available(m2, "M2_month_end")
    ecb = pd.read_csv(io.BytesIO(src.read("round6/data/ecb_assets.csv")))
    ecb.index = pd.to_datetime(ecb.TIME_PERIOD + "-5", format="%G-W%V-%u")
    out["ecb_assets"] = available(ecb.OBS_VALUE, "ECB_friday")
    out["ofr_fsi"] = available(
        series("round4/global/data/fsi/fsi.csv", "OFR FSI"), "OFR_FSI"
    )
    nfci = series("round6/data/nfci.csv", "NFCI", "%m/%d/%Y")
    out["nfci"] = available(nfci, "NFCI_friday")
    # Do not silently extend the discontinued archive beyond one release interval.
    out.loc[
        out.index >= nfci.index.max() + pd.Timedelta(days=LAGS["NFCI_friday"] + 7),
        "nfci",
    ] = np.nan
    baa, aaa = (
        series(f"round13/data/fred/{name}.csv", name) for name in ("DBAA", "DAAA")
    )
    out["baa_minus_aaa"] = available(baa - aaa, "Moody")
    for key, file in [
        ("vix", "round6/data/y_VIX.json"),
        ("vvix", "round7/data/y_VVIX.json"),
    ]:
        out[key] = src.yahoo(file, end).close.reindex(cal)
    # The Round 7 source is itself a dated feature archive, not raw vintages.
    # Authenticate bytes before decoding; this workflow never accepts arbitrary pickle data.
    source = src.read("round7/full7.pkl")
    require(digest(source) == ROUND7_SHA, "unexpected Round 7 artifact")
    frame = pd.read_pickle(io.BytesIO(source))["A"]["btc"][1].loc[:end]
    for key in [
        "LIQ.net",
        "LIQ.m2",
        "LIQ.ecb",
        "RATES.dollar",
        "RATES.infl",
        "RISK.credit",
        "RISK.stress",
        "ATTN.greed",
        "ATTN.wiki",
        "ATTN.recession",
    ]:
        out[key] = frame[key].reindex(cal)
    return out


def world_market(src, spy, idx, end):
    """Keep the world price index in warmup, then trade US-listed proxies."""
    world = src.yahoo("round12/data/msci_world.json", end).reindex(idx)
    etf = src.yahoo("round5/strategy/data/y_URTH.json", end, adjusted=True)
    # Pin each forward splice with the last common completed close. Thus later
    # prices never determine levels or returns in earlier observations.
    last_index, bridge = "2011-12-30", "2012-01-12"
    require(etf.index[0] == pd.Timestamp(bridge), "unexpected first URTH session")
    result = world[OHLC].copy()
    result.loc[TRAIN:] = spy.loc[TRAIN:, OHLC] * (
        world.at[last_index, "close"] / spy.at[last_index, "close"]
    )
    result.loc[etf.index[1] :] = etf.iloc[1:][OHLC] * (
        result.at[bridge, "close"] / etf.at[bridge, "close"]
    )
    result["volume"] = spy.volume
    return (
        result,
        world.close.rename("msci_world_index"),
        {
            "urth_zero_volume_sessions": int((etf.volume == 0).sum()),
            "urth_zero_volume_test": int((etf.loc[TEST:].volume == 0).sum()),
            "index_missing_us_sessions": int(world.close.isna().sum()),
        },
    )


def asset(x):
    return x.assign(morning=x.open, evening_price=x.close)[FIELDS]


def build(src, end):
    spy = src.yahoo("round6/data/y_SPY.json", end, adjusted=True)
    cal = pd.DatetimeIndex([ANCHOR]).append(spy.index)
    require(
        cal.get_loc(TRAIN) == 757 and cal[-1] == pd.Timestamp(end), "calendar endpoints"
    )
    times = clocks(cal)
    proxy, standard, utc_proxy, btc_stats = bitcoin(src, times, end)
    world, index, msci_stats = world_market(src, spy, cal, end)
    aux = macro(src, cal, end).join([index, utc_proxy])
    bills = src.yahoo("round7/data/y_BIL.json", end, adjusted=True)
    require(bills.index.equals(spy.index), "BIL session mismatch")

    def panel(btc, fixed):
        require(spy.index.equals(fixed.index), "Treasury session mismatch")
        combined = pd.concat(
            [
                times,
                btc.add_prefix("btc_"),
                asset(world).add_prefix("msci_"),
                asset(fixed).add_prefix("tbill_"),
                aux,
            ],
            axis=1,
        )
        require(
            combined.index.equals(cal) and combined.columns.is_unique,
            "calendar or column alignment",
        )
        require(not np.isinf(combined.to_numpy()).any(), "infinite values")
        require(
            not combined.loc[TRAIN:].iloc[:, 4:22].isna().any().any(),
            "missing execution fields",
        )
        return combined.to_csv(
            index_label="date", date_format="%Y-%m-%d", lineterminator="\n"
        ).encode("ascii")

    proxy_data = panel(proxy, bills)
    if end == CUT:
        return {"cut.csv": proxy_data}, {"cut_rows": len(cal)}
    shy = src.yahoo("round6/data/y_SHY.json", end, adjusted=True)
    files = {
        "proxy.csv": proxy_data,
        "standard.csv": panel(standard, bills),
        "shy.csv": panel(proxy, shy),
    }
    coverage = {
        key: {
            "first": str(x.first_valid_index().date()),
            "last": str(x.last_valid_index().date()),
            "missing": int(x.isna().sum()),
        }
        for key, x in aux.items()
    }
    return files, {
        "full_rows": len(cal),
        "train_rows": cal.get_loc(TEST) - cal.get_loc(TRAIN),
        "test_rows": len(cal) - cal.get_loc(TEST),
        "auxiliary": coverage,
        "half_sessions": [str(d.date()) for d in cal if early_close(d)],
        "btc": btc_stats,
        "world": msci_stats,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    require(
        not args.out.resolve().is_relative_to(Path(__file__).resolve().parents[2]),
        "use external scratch storage",
    )
    self_test()
    src = Sources(Path(os.environ["POWSEC_DATA_ROOT"]))
    files, meta = build(src, END)
    trimmed, cut_meta = build(src, CUT)
    require(
        files["proxy.csv"].startswith(trimmed["cut.csv"]),
        "cut differs from full prefix",
    )
    files.update(trimmed)
    info = {
        **meta,
        **cut_meta,
        "cut_prefix_byte_identical": True,
        "inputs_sha256": src.hashes,
        "panels_sha256": {k: digest(v) for k, v in files.items()},
        "software": {"numpy": np.__version__, "pandas": pd.__version__},
        "clocks": "SPY sessions. Unix seconds UTC: prior row UTC-day completion, 09:29 decision, 09:30 start of fills, 16:00 mark (13:00 half days), America/New_York. Only prior rows enter decisions.",
        "bitcoin": "Coin Metrics daily close from 2011; missing before. Bitstamp 5-minute HLC/3 weighted by bar volume, NOT tick or USD trade VWAP. [09:30,10:30), last hour before close, and 24h UTC day. Standard uses session open/close; both keep the UTC proxy as an auxiliary level. Empty windows use separately counted standard stale marks for training only; empty UTC proxies stay missing. Dec 23 2026 outside 5m archive: both use 10:00 open and 16:00 close from hourly bars; UTC proxy missing.",
        "msci": "MSCI World price index through 2011. Jan 3-12 2012 SPY bridge; then adjusted URTH. Splices based on prior common close. SPY volume throughout. Stale zero-volume URTH training marks are not evidence of fills. Raw World close auxiliary has gaps.",
        "bills": "Adjusted BIL, alternate adjusted SHY; vendor adjusted/raw close ratio applied to OHLC. Dec 31 2008 anchor contains the World index but no BTC or Treasury ETF prices.",
        "macro_lag_calendar_days": LAGS,
        "macro": "H.15 10y/2y/real, slope and nominal minus real in percentage points; H.6 M2, ECB assets, OFR, NFCI (masked after final release interval), Moody's Baa-Aaa, VIX and VVIX. Dotted columns are dated Round 7 E inputs, not raw levels: liquidity changes, dollar-index and breakeven changes, credit relative strength, stress, sentiment and attention. Inherited timing includes wiki and sentiment +2 days. All are further delayed to the following session.",
        "limitations": "Research marks, not guaranteed executions. Published/revised data and retrospective ETF adjustments, not point-in-time vintages. Truncation cuts each dated source before panel transformations, including precomputed E rows; it cannot detect revisions or test upstream E construction.",
    }
    args.out.mkdir(mode=0o700, parents=True, exist_ok=True)
    for name, data in files.items():
        (args.out / name).write_bytes(data)
    (args.out / "provenance.json").write_text(
        json.dumps(info, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="ascii",
    )
    print(
        f"Full {meta['full_rows']}, train {meta['train_rows']}, test {meta['test_rows']}, cut {cut_meta['cut_rows']}; byte-identical prefix"
    )


if __name__ == "__main__":
    main()
