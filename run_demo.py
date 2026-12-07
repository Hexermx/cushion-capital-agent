"""Deterministic demo: replay recorded CoinGecko candles through the agent.

Runs the full decision loop on data/fixture_candles.json (real CoinGecko
hourly prices, SOL/RAY/JUP, 14 days), prints every fill and a sample of
decisions, and scores the agent against two baselines on the same data:
holding USDC, and equal-weight buy-and-hold. Score = final equity x
(1 - worst drawdown), so capital preservation counts, not just return.

Usage: python run_demo.py [--log decision_log.jsonl]
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent.config import Mandate
from agent.engine import Engine
from agent.portfolio import Portfolio
from agent.prices import load_fixture

HERE = os.path.dirname(os.path.abspath(__file__))


def fmt_t(ts_ms):
    return datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")


def baseline_buy_hold(candles, mandate):
    """Equal-weight buy at first open, hold to the end, same fee model."""
    p = Portfolio(mandate.starting_capital_usd, mandate.fee_rate)
    symbols = list(candles.keys())
    first_opens = {s: candles[s][0]["open"] for s in symbols}
    for s in symbols:
        p.queue(s, "buy", 1.0 / len(symbols), 0)
    steps = min(len(candles[s]) for s in symbols)
    for step in range(steps):
        opens = {s: candles[s][step]["open"] for s in symbols}
        closes = {s: candles[s][step]["close"] for s in symbols}
        p.settle(opens)
        p.mark(closes)
    final = {s: candles[s][-1]["close"] for s in symbols}
    return p.score(final), p.equity(final), p.worst_dd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default=os.path.join(HERE, "decision_log.jsonl"))
    args = ap.parse_args()

    mandate = Mandate()
    candles, source = load_fixture(os.path.join(HERE, "data", "fixture_candles.json"))
    steps = min(len(candles[s]) for s in candles)
    print(f"Fixture: {source}")
    print(f"Window: {fmt_t(candles['SOL'][0]['t'])} -> {fmt_t(candles['SOL'][steps-1]['t'])} UTC, "
          f"{steps} hourly steps, assets SOL/RAY/JUP, start ${mandate.starting_capital_usd:.2f} USDC\n")

    engine = Engine(mandate)
    log = engine.run(candles)
    final_prices = {s: candles[s][steps - 1]["close"] for s in candles}
    s = engine.summary(final_prices)

    fills = [r for r in log if r["type"] == "fill"]
    vetoes = [r for r in log if r.get("action") == "vetoed"]
    print(f"--- Fills ({len(fills)}) ---")
    for f in fills:
        print(f"  step {f['step']:3d} {fmt_t(f['t'])} {f['action'].upper():4s} {f['symbol']:3s} "
              f"${f['usd']:7.2f} @ ${f['fill_price']:.4f} (fee ${f['fee']:.4f})")
    print(f"\n--- Guardrail vetoes ({len(vetoes)}) ---")
    for v in vetoes[:10]:
        print(f"  step {v['step']:3d} {v['symbol']}: {v['guardrail']}")

    buys = [r for r in log if r["type"] == "decision" and r["action"] == "buy"]
    print(f"\n--- Sample decisions (first 3 buys, with reasons) ---")
    for b in buys[:3]:
        print(f"  step {b['step']:3d} {b['symbol']} close ${b['close']:.4f} -> BUY {b['pct']:.0%} "
              f"| equity ${b['equity']:.2f} dd {b['drawdown']:.2%} | {b['reason']}")

    bh_score, bh_eq, bh_dd = baseline_buy_hold(candles, mandate)
    print("\n--- Scoreboard: final equity x (1 - worst drawdown) ---")
    print(f"  Agent (this build) : score ${s['score_final_x_1minus_dd']:8.4f} | final ${s['final_equity_usd']:8.4f} "
          f"| worst DD {s['worst_drawdown_pct']:.2f}% | {s['trades']} trades, fees ${s['fees_paid_usd']:.4f}")
    print(f"  Buy & hold EW      : score ${bh_score:8.4f} | final ${bh_eq:8.4f} | worst DD {bh_dd*100:.2f}%")
    print(f"  Hold USDC          : score ${mandate.starting_capital_usd:8.4f} | final ${mandate.starting_capital_usd:8.4f} | worst DD 0.00%")
    print(f"\n  Kill switch tripped: {s['kill_switch_tripped']} | open positions at end: {s['open_positions']}")

    with open(args.log, "w") as f:
        for r in log:
            f.write(json.dumps(r) + "\n")
    print(f"\nFull decision log ({len(log)} records) written to {args.log}")


if __name__ == "__main__":
    main()
