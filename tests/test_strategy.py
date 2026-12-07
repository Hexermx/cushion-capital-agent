import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent.config import Mandate
from agent.strategy import Strategy, cushion_factor, ema_series, realized_vol

M = Mandate()


def feed(strategy, symbol, closes, start_step=0, equity=20.0, peak=20.0):
    dec = None
    for i, c in enumerate(closes):
        dec = strategy.decide(symbol, start_step + i, c, 0.0, 0.0, equity, peak)
    return dec


def test_ema_series_basics():
    assert ema_series([], 20) == []
    out = ema_series([10.0, 10.0, 10.0], 20)
    assert all(v == 10.0 for v in out)
    rising = ema_series([float(i) for i in range(1, 60)], 20)
    assert rising[-1] < 59.0  # EMA lags a straight ramp


def test_realized_vol_zero_for_flat():
    assert realized_vol([5.0] * 60, 48) == 0.0


def test_cushion_shrinks_with_drawdown_and_presses_when_ahead():
    at_peak = cushion_factor(20.0, 20.0, 20.0, M)
    assert at_peak == 1.0
    at_4pct_dd = cushion_factor(19.2, 20.0, 20.0, M)
    assert abs(at_4pct_dd - M.cushion_floor) < 1e-9
    ahead = cushion_factor(22.0, 22.0, 20.0, M)  # +10% gain at peak
    assert abs(ahead - (1.0 + M.cushion_press)) < 1e-9
    mid = cushion_factor(19.6, 20.0, 20.0, M)
    assert M.cushion_floor < mid < 1.0


def test_no_entry_without_confirmed_uptrend():
    s = Strategy(M)
    dec = feed(s, "SOL", [100.0] * 80)  # flat: close never clears slow EMA by 0.8%
    assert dec.action == "hold"


def test_entry_fires_on_confirmed_uptrend():
    s = Strategy(M)
    closes = [100.0] * 60 + [100.0 * (1.01 ** i) for i in range(1, 30)]
    dec = feed(s, "SOL", closes)
    assert dec.action == "buy"
    assert dec.pct == M.tranche_pct


def test_stop_loss_exit_and_cooldown():
    s = Strategy(M)
    closes = [100.0] * 60 + [100.0 * (1.01 ** i) for i in range(1, 30)]
    dec = feed(s, "SOL", closes)
    assert dec.action == "buy"
    entry_ref = s.states["SOL"].entry_ref
    crash = entry_ref * 0.97  # 3% below entry ref: past the 2.5% stop
    dec = s.decide("SOL", 200, crash, 0.20, 0.20, 19.8, 20.0)
    assert dec.action == "sell" and dec.pct == 1.0
    # during cooldown, even a perfect re-entry setup must hold
    dec = s.decide("SOL", 201, entry_ref * 1.05, 0.0, 0.0, 19.8, 20.0)
    assert dec.action == "hold" and "cooldown" in dec.reason


def test_pyramid_never_averages_down():
    s = Strategy(M)
    # feed a ramp until the entry fires, then stop right there so the
    # entry reference is the latest close and the slow EMA still lags below
    closes = [100.0] * 60 + [100.0 * (1.01 ** i) for i in range(1, 40)]
    dec, step = None, 0
    for i, c in enumerate(closes):
        dec = s.decide("SOL", i, c, 0.0, 0.0, 20.0, 20.0)
        step = i
        if dec.action == "buy":
            break
    assert dec.action == "buy"
    entry_ref = s.states["SOL"].entry_ref
    # price barely above entry: pyramid gate holds (no averaging into weakness)
    dec = s.decide("SOL", step + 1, entry_ref * 1.002, 0.20, 0.20, 20.1, 20.1)
    assert dec.action == "hold" and "pyramid gate" in dec.reason
    # price runs +3%: pyramid add fires
    dec = s.decide("SOL", step + 2, entry_ref * 1.03, 0.20, 0.20, 20.3, 20.3)
    assert dec.action == "buy"
