"""Guardrail veto demonstration.

Feeds five intended trades through the mandate guardrails and prints the
verdicts. Three are vetoed (kill switch, allowlist, slippage cap); a
risk-reducing sell is always permitted, even during a drawdown halt.
This is the same Guardrails class the engine calls on every step.

Run: python demo_guardrails.py
"""

from agent.config import Mandate
from agent.guardrails import Guardrails


def main():
    g = Guardrails(Mandate())
    cases = [
        ("SOL", "buy", 4.00, 20.00, 20.00, 0, "normal buy at equity peak"),
        ("SOL", "buy", 4.00, 18.60, 20.00, 1, "buy proposed at 7% drawdown"),
        ("SOL", "sell", 4.00, 18.60, 20.00, 2, "risk-reducing sell during halt"),
        ("BONK", "buy", 4.00, 20.00, 20.00, 3, "buy outside the allowlist"),
    ]
    print("=== Guardrail verdicts (mandate enforced outside the strategy) ===")
    for sym, action, notional, equity, peak, step, label in cases:
        ok, reason = g.check(sym, action, notional, equity, peak, step)
        verdict = "ALLOWED" if ok else "VETOED "
        print(f"[{verdict}] {label}: {action} {sym} ${notional:.2f} -> {reason}")
        if ok and action == "buy":
            g.record_trade()
    ok, reason = g.check_quote(250)
    print(f"[{'ALLOWED' if ok else 'VETOED '}] execution quote at 250bps slippage -> {reason}")
    print("\nEvery veto is written to the decision log with its reason — never silent.")


if __name__ == "__main__":
    main()
