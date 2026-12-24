"""Contracts of the trade signal: the rule, the costs, no look-ahead, a known wave."""

import json
import sys

import numpy as np
import pandas as pd
import pytest

import trade_signal as t


def prices(days=3600, seed=3, height=0.0):
    """Made-up prices from 2011 on; `height` plants a four-year wave in Bitcoin."""
    rng = np.random.default_rng(seed)
    index = pd.bdate_range("2011-08-18", periods=days)
    years = (index - index[0]).days.to_numpy() / 365.25
    drift = 0.001 + height * np.sin(2 * np.pi * years / 4)
    coin = np.exp(np.cumsum(drift + rng.normal(0, 0.03, days)))
    shares = np.exp(np.cumsum(0.0003 + rng.normal(0, 0.01, days)))
    bills = np.exp(np.cumsum(np.full(days, 0.0001)))
    return pd.DataFrame({"bitcoin": coin, "shares": shares, "bills": bills}, index)


@pytest.mark.parametrize(
    ("bitcoin", "shares", "expected"),
    [
        (0.03, 0.01, 0),  # Bitcoin leads by more than half
        (0.014, 0.01, 7),  # leads, but by less than half: the last call stays
        (0.375, 0.25, 0),  # exactly half is enough
        (0.004, 0.01, 1),
        (-0.01, 0.01, 1),
        (0.01, -0.01, 0),
        (-0.01, -0.02, 2),  # both fall
        (0.01, 0.01, 7),
    ],
)
def test_call(bitcoin, shares, expected):
    assert t.call(bitcoin, shares, 7) == expected


def test_bills_do_not_erase_the_last_asset():
    expected = np.array([[0.03, 0.01], [-0.01, -0.01], [0.011, 0.01]])
    assert t.calls(expected, 0).tolist() == [0, 2, 0]


def test_wealth_charges_every_purchase_and_sale():
    flat = pd.DataFrame(np.ones((4, 3)), columns=t.ASSETS)
    out = t.wealth(flat, np.array([0, 1, 1]), 100.0)
    assert out[1] == pytest.approx(100 * 0.998)
    assert out[-1] == pytest.approx(100 * 0.998 * 0.998 * 0.9995)


def test_wealth_follows_the_asset_held():
    table = pd.DataFrame(
        {"bitcoin": [1, 2, 2], "shares": [1, 1, 3], "bills": [1, 1, 1]}
    )
    out = t.wealth(table, np.array([0, 1]), 1.0)
    assert out[-1] == pytest.approx(6 * 0.998 * 0.998 * 0.9995)


def test_later_prices_do_not_change_earlier_forecasts():
    table = prices()
    changed = table.copy()
    changed.iloc[2801:] *= np.array([7.0, 0.2, 3.0])
    a, b = t.forecasts(table)[0][:2801], t.forecasts(changed)[0][:2801]
    assert np.isfinite(a[-1]).all()
    np.testing.assert_allclose(a, b)


def test_a_planted_wave_is_found():
    table = prices(height=0.004)
    period = t.forecasts(table)[1]
    assert abs(period[2020] - 4) <= 0.5


def test_clock():
    assert t.clock(pd.Timestamp("2021-11-10")) == 0
    assert t.clock(pd.Timestamp("2021-11-11")) == 1
    assert t.clock(pd.Timestamp("2022-11-11")) == 0


def test_chance_counts_only_finished_days():
    table = prices(days=900)
    made = np.zeros(200, int)
    hit, chance, p, always = t.against_chance(table, made, 699)
    assert hit == pytest.approx(always) == pytest.approx(chance)
    assert p == 1


def test_commands(tmp_path, monkeypatch, capsys):
    table = prices(days=3900, height=0.002)
    monkeypatch.setattr(t, "load", lambda last: table)
    kept = str(tmp_path / "prices.json")
    for words in (["today", "--holding", "bitcoin"], ["history"]):
        monkeypatch.setattr(sys, "argv", ["trade_signal.py", *words, "--prices", kept])
        t.main()
    text = capsys.readouterr().out
    assert "INSTRUCTION for the next US close" in text
    assert "Daily calls that were right" in text
    assert len(json.loads((tmp_path / "prices.json").read_text())["days"]) == 3900


def test_instruction():
    assert t.instruction("bitcoin", "bitcoin").startswith("HOLD Bitcoin")
    assert "SELL Bitcoin. BUY world shares" in t.instruction("bitcoin", "shares")


def test_load(monkeypatch):
    days = pd.bdate_range("2011-08-18", periods=300)
    coin = {str(d.date()): (1, 1, 1, i + 1.0) for i, d in enumerate(days)}
    monkeypatch.setattr(t.forecast, "bitstamp", lambda first, last: coin)

    def fetch(url, **query):
        use = days[100:] if "URTH" in url else days
        stamps = [int(d.timestamp()) + 15 * 3600 for d in use]
        close = [50.0 if "URTH" in url else 10.0] * len(use)
        row = {"timestamp": stamps, "indicators": {"adjclose": [{"adjclose": close}]}}
        return {"chart": {"result": [row]}}

    monkeypatch.setattr(t.forecast, "fetch", fetch)
    table = t.load("2012-12-31")
    assert len(table) == 300
    assert table.shares.eq(50).all()  # index scaled to the fund before it existed
    assert table.bitcoin.iloc[-1] == 300
