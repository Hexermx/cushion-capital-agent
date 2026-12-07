"""Guardrails: the mandate enforced outside the strategy.

The strategy proposes; the guardrails dispose. Every intended trade passes
through here before it reaches the execution layer, exactly as Steve
Capital's spending limits and permissions gate an agent's onchain actions.
A vetoed trade is logged with its reason, never silently dropped.
"""

from .config import Mandate


class Guardrails:
    def __init__(self, mandate: Mandate):
        self.m = mandate
        self.trades_today = 0
        self.current_day = None
        self.halted = False

    def _roll_day(self, step, steps_per_day=24):
        day = step // steps_per_day
        if day != self.current_day:
            self.current_day = day
            self.trades_today = 0

    def check(self, symbol, action, usd_notional, equity, peak_equity, step):
        """Return (allowed, reason). Sells that reduce risk are always allowed."""
        m = self.m
        self._roll_day(step)
        if symbol not in m.allowlist:
            return False, f"guardrail: {symbol} not on mandate allowlist"
        if action == "sell":
            return True, "risk-reducing sell always permitted"
        if action != "buy":
            return True, "hold needs no permission"
        # buys from here
        dd = 0.0 if peak_equity <= 0 else max(0.0, 1.0 - equity / peak_equity)
        if dd >= m.kill_switch_dd:
            self.halted = True
            return False, f"guardrail: kill switch — drawdown {dd:.1%} >= {m.kill_switch_dd:.0%}"
        if self.trades_today >= m.max_trades_per_day:
            return False, f"guardrail: daily trade cap {m.max_trades_per_day} reached"
        if usd_notional < m.min_trade_usd:
            return False, f"guardrail: notional ${usd_notional:.2f} below ${m.min_trade_usd:.2f} minimum"
        return True, "within mandate"

    def record_trade(self):
        self.trades_today += 1

    def check_quote(self, slippage_bps):
        """Refuse an execution quote whose modelled slippage breaks the cap."""
        if slippage_bps > self.m.max_slippage_bps:
            return False, f"guardrail: quote slippage {slippage_bps}bps > {self.m.max_slippage_bps}bps cap"
        return True, "quote within slippage cap"
