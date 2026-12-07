"""Decision engine: one step = settle fills, mark equity, decide, log.

The engine is deliberately boring: fixed asset order, every decision written
to the log with its reason, guardrail vetoes recorded. The log is the
evidence trail a judge (or the user) can replay.
"""

from .config import Mandate
from .guardrails import Guardrails
from .portfolio import Portfolio
from .strategy import Strategy


class Engine:
    def __init__(self, mandate: Mandate):
        self.m = mandate
        self.strategy = Strategy(mandate)
        self.portfolio = Portfolio(mandate.starting_capital_usd, mandate.fee_rate)
        self.guardrails = Guardrails(mandate)
        self.log = []
        self.symbols = list(mandate.allowlist.keys())  # SOL, RAY, JUP — fixed order

    def run(self, candles_by_symbol):
        """Replay aligned hourly candles. Returns the decision log."""
        steps = min(len(candles_by_symbol[s]) for s in self.symbols)
        for step in range(steps):
            opens = {s: candles_by_symbol[s][step]["open"] for s in self.symbols}
            closes = {s: candles_by_symbol[s][step]["close"] for s in self.symbols}
            t = candles_by_symbol[self.symbols[0]][step]["t"]

            for fill in self.portfolio.settle(opens):
                self.guardrails.record_trade()
                self.log.append({"step": step, "t": t, "type": "fill", **fill})

            equity = self.portfolio.mark(closes)
            dd = 0.0 if self.portfolio.peak_equity <= 0 else 1.0 - equity / self.portfolio.peak_equity

            for sym in self.symbols:
                pos = self.portfolio.position_frac(sym, closes)
                expo = self.portfolio.exposure_frac(closes)
                dec = self.strategy.decide(sym, step, closes[sym], pos, expo,
                                           equity, self.portfolio.peak_equity)
                record = {"step": step, "t": t, "type": "decision", "symbol": sym,
                          "close": closes[sym], "action": dec.action, "pct": dec.pct,
                          "reason": dec.reason, "equity": round(equity, 4),
                          "drawdown": round(dd, 4), "position_frac": round(pos, 4)}
                if dec.action in ("buy", "sell"):
                    if dec.action == "buy" and equity > 0:
                        # size the tranche up to the mandate's minimum notional
                        # so a small wallet is not locked out by its own floor
                        min_pct = self.m.min_trade_usd / equity
                        if dec.pct < min_pct:
                            dec.pct = min_pct
                            record["pct"] = dec.pct
                            record["reason"] += " (tranche sized up to minimum notional)"
                    notional = dec.pct * equity if dec.action == "buy" else pos * equity
                    allowed, why = self.guardrails.check(
                        sym, dec.action, notional, equity, self.portfolio.peak_equity, step)
                    record["guardrail"] = why
                    if allowed:
                        self.portfolio.queue(sym, dec.action, dec.pct, step)
                    else:
                        record["action"] = "vetoed"
                self.log.append(record)
        return self.log

    def summary(self, final_prices):
        p = self.portfolio
        return {
            "starting_usd": p.starting,
            "final_equity_usd": round(p.equity(final_prices), 4),
            "worst_drawdown_pct": round(p.worst_dd * 100, 2),
            "score_final_x_1minus_dd": round(p.score(final_prices), 4),
            "trades": p.trades,
            "fees_paid_usd": round(p.fees_paid, 4),
            "open_positions": {s: round(u, 6) for s, u in p.units.items() if u > 0},
            "kill_switch_tripped": self.guardrails.halted,
        }
