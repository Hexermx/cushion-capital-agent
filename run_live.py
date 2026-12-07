"""Live dry-run cycle: real prices, real quotes, zero transactions.

One autonomous cycle against live data:
  1. Read the current Solana slot (read-only RPC) as a liveness proof.
  2. Fetch live prices from CoinGecko, cross-checked against Jupiter's
     onchain price API.
  3. Fetch 14 days of CoinGecko hourly candles and run the full engine
     (strategy + guardrails + simulated ledger) over them.
  4. For any buy intended at the final step, fetch a real Jupiter swap
     quote (read-only) and log the intended transaction. Nothing is
     signed or sent; live execution belongs to the user's Steve Capital
     mandate.

Usage: python run_live.py
"""

import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent.config import Mandate, USDC_MINT
from agent.engine import Engine
from agent.prices import fetch_coingecko_candles, fetch_jupiter_quote, fetch_live_prices, solana_rpc

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    mandate = Mandate()
    symbols = list(mandate.allowlist.keys())
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    print(f"=== Autonomous capital agent — live dry-run cycle, {now} ===\n")

    slot = solana_rpc("getSlot", [])
    print(f"Solana mainnet slot (read-only RPC): {slot}")

    prices, checks = fetch_live_prices(symbols, mandate.allowlist)
    print("\nLive prices (CoinGecko core feed, Jupiter onchain cross-check):")
    for sym in symbols:
        c = checks[sym]
        print(f"  {sym:3s} CoinGecko ${c['coingecko']:.4f} | Jupiter ${c['jupiter']:.4f} | diff {c['diff_pct']:.3f}%")

    print("\nFetching 14d CoinGecko hourly candles and running the engine...")
    candles = {sym: fetch_coingecko_candles(sym, days=14) for sym in symbols}
    engine = Engine(mandate)
    log = engine.run(candles)
    final_prices = {s: candles[s][-1]["close"] for s in symbols}
    s = engine.summary(final_prices)
    print(f"  Simulated over live window: final equity ${s['final_equity_usd']:.2f} "
          f"(start ${s['starting_usd']:.2f}), worst DD {s['worst_drawdown_pct']:.2f}%, "
          f"{s['trades']} trades, score ${s['score_final_x_1minus_dd']:.2f}")

    last_step = max(r["step"] for r in log)
    print(f"\nFinal-step decisions (step {last_step}):")
    for r in log:
        if r["step"] == last_step and r["type"] == "decision":
            print(f"  {r['symbol']:3s} close ${r['close']:.4f} -> {r['action'].upper()} | {r['reason']}")

    intended = [r for r in log if r["step"] == last_step and r["type"] == "decision"
                and r["action"] == "buy"]
    for r in intended:
        notional = r["pct"] * r["equity"]
        amount = int(notional * 1_000_000)  # USDC has 6 decimals
        q = fetch_jupiter_quote(USDC_MINT, mandate.allowlist[r["symbol"]], amount,
                                slippage_bps=50)
        out = int(q["outAmount"])
        impact_bps = float(q.get("priceImpactPct", 0)) * 100
        ok, why = engine.guardrails.check_quote(int(impact_bps))
        print(f"\n  Intended swap (DRY-RUN, not sent): {notional:.2f} USDC -> {out} base units "
              f"{r['symbol']} via Jupiter, price impact {impact_bps:.2f}bps, quote check: {why}")
    if not intended:
        print("\n  No buy intended at the final step; the agent holds USDC under its mandate.")

    print("\nDry-run complete. No transaction was signed or sent; "
          "live execution happens only through the user's Steve Capital mandate.")


if __name__ == "__main__":
    main()
