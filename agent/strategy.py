"""Strategy logic: trend regime, cushion sizing, exits.

Pure functions of the candle stream — no clock, no randomness — so a replay
over the same candles always produces the same decisions. The design is
ported from the make.fun BTC Ledger bot (score 1.0195 vs momentum baseline
0.6209 on its practice window), retargeted from BTC-quoted 15-minute candles
to USDC-quoted hourly candles on Solana.
"""

import math
from dataclasses import dataclass, field

from .config import Mandate


def ema_series(values, span):
    """Exponential moving average series, seeded with the first value."""
    if not values:
        return []
    k = 2.0 / (span + 1)
    out = [values[0]]
    for v in values[1:]:
        out.append(out[-1] + k * (v - out[-1]))
    return out


def realized_vol(closes, window):
    """Stdev of log returns over the last `window` closes."""
    if len(closes) < 3:
        return 0.0
    rets = [math.log(closes[i] / closes[i - 1]) for i in range(max(1, len(closes) - window), len(closes))]
    if len(rets) < 2:
        return 0.0
    mean = sum(rets) / len(rets)
    var = sum((r - mean) ** 2 for r in rets) / (len(rets) - 1)
    return math.sqrt(var)


def cushion_factor(equity, peak_equity, start_equity, mandate: Mandate):
    """Size multiplier read off the agent's own equity curve.

    Full size at the equity peak, shrinking linearly to `cushion_floor` at
    `cushion_full_dd` drawdown. When equity is above the starting stake the
    factor presses up to +`cushion_press`, scaled by the gain, so profits
    are risked more freely than the original capital.
    """
    if peak_equity <= 0:
        return mandate.cushion_floor
    dd = max(0.0, 1.0 - equity / peak_equity)
    shrink = 1.0 - (1.0 - mandate.cushion_floor) * min(1.0, dd / mandate.cushion_full_dd)
    gain = max(0.0, equity / start_equity - 1.0) if start_equity > 0 else 0.0
    press = 1.0 + mandate.cushion_press * min(1.0, gain / 0.10)
    return shrink * press if dd == 0.0 else shrink


@dataclass
class AssetState:
    closes: list = field(default_factory=list)
    entry_ref: float = 0.0        # reference price of the current episode
    peak_since_entry: float = 0.0
    cooldown_until: int = -1      # step index; no entries at or before this
    in_episode: bool = False


@dataclass
class Decision:
    action: str        # "hold" | "buy" | "sell"
    pct: float = 0.0   # fraction of equity (buy) or of position (sell)
    reason: str = ""


class Strategy:
    def __init__(self, mandate: Mandate):
        self.m = mandate
        self.states = {sym: AssetState() for sym in mandate.allowlist}

    def _indicators(self, st: AssetState):
        fast = ema_series(st.closes, self.m.fast_ema_span)[-1]
        slow = ema_series(st.closes, self.m.slow_ema_span)[-1]
        return fast, slow

    def decide(self, symbol, step, close, position_frac, total_exposure_frac,
               equity, peak_equity):
        """One decision for one asset at one step.

        position_frac / total_exposure_frac are fractions of equity.
        Returns a Decision; the guardrail layer may still veto a buy.
        """
        m = self.m
        st = self.states[symbol]
        st.closes.append(close)
        if len(st.closes) < m.slow_ema_span:
            return Decision("hold", reason="warming up indicators")
        fast, slow = self._indicators(st)

        # --- exits first: capital protection outranks entries ---
        if st.in_episode and position_frac > 0:
            st.peak_since_entry = max(st.peak_since_entry, close)
            if close < slow * (1 - m.trend_exit_band):
                return self._exit(st, step, "trend exit: close 1% below slow EMA")
            if close < st.entry_ref * (1 - m.stop_loss):
                return self._exit(st, step, "stop-loss: close 2.5% below entry ref")
            if close < st.peak_since_entry * (1 - m.trailing_stop):
                return self._exit(st, step, "trailing stop: close 5% below peak since entry")

        # --- entries ---
        cushion = cushion_factor(equity, peak_equity, m.starting_capital_usd, m)
        vol = realized_vol(st.closes, m.vol_window)
        vol_scale = 1.0
        if vol > 0:
            vol_scale = min(m.vol_scale_max, max(m.vol_scale_min, m.vol_reference / vol))
        target = m.per_asset_target * vol_scale * cushion
        cap = m.max_total_exposure * cushion

        uptrend = close > slow and fast > slow
        confirmed = close >= slow * (1 + m.entry_band)

        if not st.in_episode:
            if step <= st.cooldown_until:
                return Decision("hold", reason="cooldown after exit")
            if uptrend and confirmed and total_exposure_frac + m.tranche_pct <= cap + 1e-9:
                st.in_episode = True
                st.entry_ref = close
                st.peak_since_entry = close
                return Decision("buy", m.tranche_pct,
                                "entry: uptrend regime, close clears slow EMA by 0.8%")
            return Decision("hold", reason="no confirmed uptrend entry")

        # in episode: pyramid into winners only, never average down
        if position_frac >= target - 1e-9:
            return Decision("hold", reason="at volatility-scaled target")
        if close <= st.entry_ref * (1 + m.pyramid_gain):
            return Decision("hold", reason="pyramid gate: not +1% above entry ref")
        if total_exposure_frac + m.tranche_pct > cap + 1e-9:
            return Decision("hold", reason="total exposure cap reached")
        return Decision("buy", m.tranche_pct, "pyramid: adding into a winning position")

    def _exit(self, st: AssetState, step, reason):
        st.in_episode = False
        st.entry_ref = 0.0
        st.peak_since_entry = 0.0
        st.cooldown_until = step + self.m.cooldown_steps
        return Decision("sell", 1.0, reason)
