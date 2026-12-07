import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent.config import Mandate
from agent.guardrails import Guardrails

M = Mandate()


def test_allowlist_refusal():
    g = Guardrails(M)
    allowed, why = g.check("DOGE", "buy", 10.0, 20.0, 20.0, 0)
    assert not allowed and "allowlist" in why


def test_kill_switch_halts_buys_but_not_sells():
    g = Guardrails(M)
    allowed, why = g.check("SOL", "buy", 4.0, 18.7, 20.0, 0)  # 6.5% drawdown
    assert not allowed and "kill switch" in why
    assert g.halted
    allowed, _ = g.check("SOL", "sell", 4.0, 18.7, 20.0, 0)
    assert allowed  # de-risking is always permitted


def test_daily_trade_cap():
    g = Guardrails(M)
    for _ in range(M.max_trades_per_day):
        allowed, _ = g.check("SOL", "buy", 4.0, 20.0, 20.0, 0)
        assert allowed
        g.record_trade()
    allowed, why = g.check("SOL", "buy", 4.0, 20.0, 20.0, 0)
    assert not allowed and "daily trade cap" in why
    # next day the budget resets
    allowed, _ = g.check("SOL", "buy", 4.0, 20.0, 20.0, 24)
    assert allowed


def test_min_notional():
    g = Guardrails(M)
    allowed, why = g.check("SOL", "buy", 1.0, 20.0, 20.0, 0)
    assert not allowed and "minimum" in why


def test_quote_slippage_cap():
    g = Guardrails(M)
    assert g.check_quote(50)[0]
    assert not g.check_quote(250)[0]
