import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent.engine import Engine
from agent.config import Mandate
from agent.portfolio import Portfolio

M = Mandate()


def test_fill_at_next_open_with_fee():
    p = Portfolio(20.0, 0.003)
    p.queue("SOL", "buy", 0.20, 0)
    fills = p.settle({"SOL": 50.0})
    assert len(fills) == 1
    spend = 4.0
    assert abs(p.cash - (20.0 - spend)) < 1e-9
    assert abs(p.units["SOL"] - (spend * 0.997) / 50.0) < 1e-9
    assert p.trades == 1


def test_sell_full_position():
    p = Portfolio(20.0, 0.003)
    p.queue("SOL", "buy", 0.20, 0)
    p.settle({"SOL": 50.0})
    p.queue("SOL", "sell", 1.0, 1)
    p.settle({"SOL": 55.0})
    assert p.units["SOL"] == 0.0
    assert p.cash > 20.0  # sold higher, net of fees


def test_drawdown_and_score():
    p = Portfolio(20.0, 0.0)
    p.queue("SOL", "buy", 1.0, 0)
    p.settle({"SOL": 100.0})
    p.mark({"SOL": 110.0})   # peak 22
    p.mark({"SOL": 99.0})    # 19.8 -> 10% drawdown from peak
    assert abs(p.worst_dd - 0.10) < 1e-9
    assert abs(p.score({"SOL": 99.0}) - 19.8 * 0.9) < 1e-9


def synthetic_candles(n=200, drift=0.001):
    candles = {}
    for sym, base in (("SOL", 60.0), ("RAY", 2.0), ("JUP", 0.25)):
        series = []
        price = base
        for i in range(n):
            price *= (1 + drift) if i > 60 else 1.0
            series.append({"t": i * 3600000, "open": price, "high": price,
                           "low": price, "close": price})
        candles[sym] = series
    return candles


def test_engine_deterministic_and_trades_on_uptrend():
    candles = synthetic_candles()
    e1 = Engine(M)
    log1 = e1.run(candles)
    e2 = Engine(M)
    log2 = e2.run(candles)
    assert log1 == log2  # byte-identical replay
    fills = [r for r in log1 if r["type"] == "fill"]
    assert len(fills) >= 1  # the uptrend leg must produce entries
    final = {s: candles[s][-1]["close"] for s in candles}
    s = e1.summary(final)
    assert s["final_equity_usd"] > M.starting_capital_usd
    assert s["worst_drawdown_pct"] < 6.0  # kill switch never needed here
