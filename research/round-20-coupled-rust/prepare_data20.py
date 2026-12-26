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
ANCHOR, TRAIN_EARLY, TRAIN_PRIMARY, TEST = (
    "2008-12-31",
    "2012-01-03",
    "2015-01-02",
    "2020-01-02",
)
CUTS = ("2021-12-31", "2022-12-30")
END = "2026-12-23"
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

    def btc_5m(self, completed):
        with np.load(
            io.BytesIO(self.read("round4/shared-data/btc-5min.npz")),
            allow_pickle=False,
        ) as archive:
            times5 = archive["ts"]
            n = int(np.searchsorted(times5, completed))
            return (
                times5[:n].copy(),
                *(archive[k][:n].copy() for k in [*OHLC, "volume"]),
            )

    def round7_frame(self, end):
        source = self.read("round7/full7.pkl")
        require(digest(source) == ROUND7_SHA, "unexpected Round 7 artifact")
        return pd.read_pickle(io.BytesIO(source))["A"]["btc"][1].loc[:end].copy()

    def macro_after_cut_hook(self, df):
        return df


class CorruptedSources:
    """Wrap raw Sources and massively corrupt all observations strictly after `cut_date`.

    Used strictly for causality verification: any pre-cutoff dependence on post-cutoff
    raw data will break prefix byte identity immediately.
    """

    def __init__(self, base, cut_date):
        self.base = base
        self.cut_date = cut_date
        self.cut_ts = pd.Timestamp(cut_date)
        self.cut_utc_end = int(
            (pd.Timestamp(cut_date, tz="UTC") + pd.Timedelta(days=1)).timestamp()
        )

    def read(self, name):
        return self.base.read(name)

    def yahoo(self, name, end, adjusted=False):
        frame = self.base.yahoo(name, end, adjusted=adjusted)
        after = frame.index > self.cut_ts
        if after.any():
            frame.loc[after, OHLC] = frame.loc[after, OHLC] * 17.3
            if "volume" in frame.columns:
                frame.loc[after, "volume"] = frame.loc[after, "volume"] * 5.0 + 1000.0
        return frame

    def btc_5m(self, completed):
        ts, op, hi, lo, cl, vol = self.base.btc_5m(completed)
        after = ts >= self.cut_utc_end
        if after.any():
            op[after] *= 0.07
            hi[after] *= 0.09
            lo[after] *= 0.05
            cl[after] *= 0.07
            vol[after] = vol[after] * 11.0 + 50.0
        return ts, op, hi, lo, cl, vol

    def round7_frame(self, end):
        frame = self.base.round7_frame(end)
        after = frame.index > self.cut_ts
        if after.any():
            frame.loc[after] = frame.loc[after] * -13.0 + 7.5
        return frame

    def macro_after_cut_hook(self, df):
        out = df.copy()
        after = out.index > self.cut_ts
        if after.any():
            out.loc[after] = out.loc[after] * -9.0 + 42.0
        return out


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
    """5-minute bar-volume-weighted typical price proxy (NOT true tick/USD VWAP)."""
    total = volume.sum()
    return (typical * volume).sum() / total if total > 0 else np.nan


def window(typical, volume, start, stop):
    """Half-open intervals of bar start indices. No bar from stop or later."""
    return weighted(typical[start:stop], volume[start:stop])


def self_test():
    price = np.array([100.0, 110.0, 1e9])
    size = np.array([1.0, 3.0, 1e9])
    require(window(price, size, 0, 2) == 107.5, "5-min bar-volume-weighted price proxy")
    price[-1] *= 100
    require(window(price, size, 0, 2) == 107.5, "future bar in morning")
    require(np.isnan(weighted(price, np.zeros(3))), "zero volume")
    times = clocks(pd.DatetimeIndex(["2024-03-08", "2024-03-11", "2024-11-29"]))
    require(times.fill.iloc[1] - times.fill.iloc[0] == 3 * 86400 - 3600, "DST")
    require(times.evening.iloc[-1] - times.fill.iloc[-1] == 210 * 60, "half day")


def bitcoin(src, times, end):
    cal = times.index
    completed = int((pd.Timestamp(end, tz="UTC") + pd.Timedelta(days=1)).timestamp())
    ts, op, hi, lo, cl, vol = src.btc_5m(completed)
    n = len(ts)
    diffs = np.diff(ts)
    duplicates = int((diffs == 0).sum())
    outages = int((diffs > 300).sum())
    incomplete_utc_days = int(n % 288 != 0)
    require(
        ts[0] % 86400 == 0 and duplicates == 0 and outages == 0 and incomplete_utc_days == 0,
        "5-minute grid integrity",
    )
    require(
        (lo > 0).all()
        and (vol >= 0).all()
        and all(np.isfinite(v).all() for v in [op, hi, lo, cl, vol]),
        "5-minute values",
    )
    typ = (hi + lo + cl) / 3
    daily = pd.Series(np.nan, index=cal, name="btc_utc_proxy")
    src_btc = pd.Series(0.0, index=cal, name="src_btc")
    standard = pd.DataFrame(np.nan, index=cal, columns=FIELDS)
    # The archive has daily BTC levels only from Jan 2011. Keep empty OHLCV
    # fields, rather than inventing intraday data from one daily close.
    history = json.loads(src.read("forecast-models/round2/cm.json"))
    for r in history:
        d = r["time"][:10]
        if d < TRAIN_EARLY and d <= end and d in cal and r["PriceUSD"]:
            standard.at[pd.Timestamp(d), "evening_price"] = float(r["PriceUSD"])
            src_btc.at[pd.Timestamp(d)] = 1.0
    proxy = standard.copy()
    fallback = {"morning": [], "evening": [], "utc_day_missing": []}
    for d, clock in times.loc[TRAIN_EARLY:].iterrows():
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
        src_btc.at[d] = 2.0

    # The five-minute archive stops before the last US session. Its next
    # available hourly open *within* the first window is 10:00 ET. Never
    # substitute an hour straddling 09:30 or a price learned after 10:30.
    tail_hourly_sessions = 0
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
        if isinstance(src, CorruptedSources):
            final = [v * 0.07 if idx < 5 else v * 11.0 + 50.0 for idx, v in enumerate(final)]
        standard.loc[END] = proxy.loc[END] = final
        src_btc.at[pd.Timestamp(END)] = 3.0
        tail_hourly_sessions = 1
    for ds in fallback.values():
        require(all(d < TEST for d in ds), "5-minute fallback in test window")
    stats = {
        "bars_5m": n,
        "zero_volume_bars": int((vol == 0).sum()),
        "duplicate_timestamps": duplicates,
        "outage_gaps_gt_300s": outages,
        "incomplete_5m_utc_days": incomplete_utc_days,
        "hourly_tail_sessions": tail_hourly_sessions,
        "last_5m_utc_start": pd.Timestamp(int(ts[-1]), unit="s", tz="UTC").isoformat(),
        "zero_volume_windows": fallback,
        "first_daily_level": str(standard.evening_price.first_valid_index().date()),
    }
    return proxy, standard, daily, src_btc, stats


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
    out = src.macro_after_cut_hook(out)
    # The Round 7 source is itself a dated feature archive, not raw vintages.
    # Authenticate bytes before decoding; this workflow never accepts arbitrary pickle data.
    frame = src.round7_frame(end)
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
    """Keep pre-URTH MSCI price index distinct from dividend-adjusted URTH ETF via src_msci."""
    world = src.yahoo("round12/data/msci_world.json", end).reindex(idx)
    etf = src.yahoo("round5/strategy/data/y_URTH.json", end, adjusted=True)
    # Pin each forward splice with the last common completed close. Thus later
    # prices never determine levels or returns in earlier observations.
    last_index, bridge = "2011-12-30", "2012-01-12"
    require(etf.index[0] == pd.Timestamp(bridge), "unexpected first URTH session")
    result = world[OHLC].copy()
    src_msci = pd.Series(1.0, index=idx, name="src_msci")
    result.loc[TRAIN_EARLY:] = spy.loc[TRAIN_EARLY:, OHLC] * (
        world.at[last_index, "close"] / spy.at[last_index, "close"]
    )
    src_msci.loc[TRAIN_EARLY:bridge] = 2.0
    result.loc[etf.index[1] :] = etf.iloc[1:][OHLC] * (
        result.at[bridge, "close"] / etf.at[bridge, "close"]
    )
    src_msci.loc[etf.index[1] :] = 3.0
    result["volume"] = spy.volume
    return (
        result,
        world.close.rename("msci_world_index"),
        src_msci,
        {
            "urth_inception_date": bridge,
            "urth_zero_volume_sessions": int((etf.volume == 0).sum()),
            "urth_zero_volume_test": int((etf.loc[TEST:].volume == 0).sum()),
            "index_missing_us_sessions": int(world.close.isna().sum()),
        },
    )


def asset(x):
    return x.assign(morning=x.open, evening_price=x.close)[FIELDS]


def build(src, end, single_proxy_only=False):
    spy = src.yahoo("round6/data/y_SPY.json", end, adjusted=True)
    cal = pd.DatetimeIndex([ANCHOR]).append(spy.index)
    require(
        cal.get_loc(TRAIN_EARLY) == 757 and cal[-1] == pd.Timestamp(end),
        "calendar endpoints",
    )
    times = clocks(cal)
    proxy, standard, utc_proxy, src_btc, btc_stats = bitcoin(src, times, end)
    world, index, src_msci, msci_stats = world_market(src, spy, cal, end)
    aux_base = macro(src, cal, end).join([index, utc_proxy, src_btc, src_msci])
    bills = src.yahoo("round7/data/y_BIL.json", end, adjusted=True)
    require(bills.index.equals(spy.index), "BIL session mismatch")

    def panel(btc, fixed, tbill_source_code):
        require(spy.index.equals(fixed.index), "Treasury session mismatch")
        src_tbill = pd.Series(float(tbill_source_code), index=cal, name="src_tbill")
        src_tbill.iloc[0] = 0.0
        aux = aux_base.join([src_tbill])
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
            not combined.loc[TRAIN_EARLY:].iloc[:, 4:22].isna().any().any(),
            "missing execution fields",
        )
        return combined.to_csv(
            index_label="date", date_format="%Y-%m-%d", lineterminator="\n"
        ).encode("ascii")

    proxy_data = panel(proxy, bills, 1)
    if single_proxy_only:
        return proxy_data, {"rows": len(cal)}
    shy = src.yahoo("round6/data/y_SHY.json", end, adjusted=True)
    files = {
        "proxy.csv": proxy_data,
        "standard.csv": panel(standard, bills, 1),
        "shy.csv": panel(proxy, shy, 2),
    }
    coverage = {
        key: {
            "first": str(x.first_valid_index().date()),
            "last": str(x.last_valid_index().date()),
            "missing": int(x.isna().sum()),
        }
        for key, x in aux_base.items()
    }
    return files, {
        "full_rows": len(cal),
        "train_rows_2015": cal.get_loc(TEST) - cal.get_loc(TRAIN_PRIMARY),
        "train_rows_2012": cal.get_loc(TEST) - cal.get_loc(TRAIN_EARLY),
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
    cut_meta = {}
    proxy_lines = files["proxy.csv"].splitlines()
    for cut in CUTS:
        year = cut[:4]
        trimmed, cm = build(src, cut, single_proxy_only=True)
        require(
            files["proxy.csv"].startswith(trimmed),
            f"cut_{year} differs from full prefix",
        )
        corrupted, _ = build(CorruptedSources(src, cut), END, single_proxy_only=True)
        corrupted_lines = corrupted.splitlines()
        prefix_n = cm["rows"] + 1  # header + rows up through cut
        require(
            corrupted_lines[:prefix_n] == proxy_lines[:prefix_n],
            f"corrupt_{year} altered pre-cutoff rows",
        )
        require(
            corrupted_lines[prefix_n:] != proxy_lines[prefix_n:],
            f"corrupt_{year} failed to perturb post-cutoff rows",
        )
        files[f"cut_{year}.csv"] = trimmed
        files[f"corrupt_{year}.csv"] = corrupted
        cut_meta[f"cut_{year}"] = {
            "cut_date": cut,
            "rows": cm["rows"],
            "truncation_prefix_byte_identical": True,
            "corruption_prefix_byte_identical": True,
        }
    info = {
        **meta,
        "cutoffs": cut_meta,
        "inputs_sha256": src.hashes,
        "panels_sha256": {k: digest(v) for k, v in files.items()},
        "software": {"numpy": np.__version__, "pandas": pd.__version__},
        "clocks": "SPY sessions. Unix seconds UTC: info_cutoff_ts (prior UTC-day completion), decision_ts (09:29 ET), execution_ts (09:30 ET fill start), label_maturity_ts (16:00 ET or 13:00 ET half days). Only prior completed rows enter decisions.",
        "bitcoin": "Coin Metrics daily close from 2011 (src_btc=1); missing before (src_btc=0). Bitstamp 5-minute bar-volume-weighted typical price proxy sum((H+L+C)/3 * vol_5m)/sum(vol_5m), explicitly NOT true tick or USD-turnover VWAP (src_btc=2): [09:30,10:30), final hour before close, and 24h UTC day. Standard uses session open/close. Empty windows use separately counted stale standard marks in training only; empty UTC proxies stay missing. Dec 23 2026 outside 5m archive uses 10:00 open and 16:00 close from hourly bars (src_btc=3).",
        "msci": "Non-homogeneous regimes explicitly tracked by src_msci: MSCI World price index through 2011-12-30 (src_msci=1), Jan 3-12 2012 SPY bridge (src_msci=2), and dividend-adjusted URTH ETF from 2012-01-13 onward (src_msci=3). Primary 2015-01-02 training start ensures complete unmasked 756-day lookback without pre-2012 MSCI index splicing.",
        "bills": "Dividend-adjusted BIL (src_tbill=1), alternate dividend-adjusted SHY (src_tbill=2), and uninvested Cash baseline (0% return) kept explicitly distinct. Dec 31 2008 anchor has src_tbill=0.",
        "macro_lag_calendar_days": LAGS,
        "macro": "H.15 10y/2y/real, slope and nominal minus real in percentage points; H.6 M2, ECB assets, OFR, NFCI (masked after final release interval), Moody's Baa-Aaa, VIX and VVIX. Dotted columns are dated Round 7 E inputs, not raw vintages. All are further delayed to the following session.",
        "limitations": "Research marks, not guaranteed executions. Published/revised data and retrospective ETF adjustments, not point-in-time vintages. Multi-cutoff truncation and massive post-cutoff corruption verify strict panel causality up through each cutoff.",
    }
    args.out.mkdir(mode=0o700, parents=True, exist_ok=True)
    for name, data in files.items():
        (args.out / name).write_bytes(data)
    (args.out / "provenance.json").write_text(
        json.dumps(info, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="ascii",
    )
    print(
        f"Full {meta['full_rows']}, train_2015 {meta['train_rows_2015']}, train_2012 {meta['train_rows_2012']}, test {meta['test_rows']}; multi-cutoff truncation & corruption byte-identical"
    )


if __name__ == "__main__":
    main()
