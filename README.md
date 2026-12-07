# Cushion Capital Agent — Autonomous Capital Agent on Solana

A mandate-driven autonomous capital agent for Solana. It manages a USDC
portfolio across SOL, RAY and JUP with a trend-regime strategy whose
position sizing is governed by its own equity curve: full size at the
equity peak, shrinking to a quarter at 4% drawdown, with a hard kill
switch at 6%. Every decision is logged with its reason; every intended
trade passes a guardrail layer that enforces the mandate outside the
strategy's control.

Built for the OOBE Protocol **Steve Capital Agent Challenge** on Superteam
Earn, and structured to double-enter the CoinGecko **Long Tail** hackathon
AI Agents track (CoinGecko data is the core feed; Solana onchain data is
the cross-check).

**Built during the Long Tail hackathon:** this project was built from
scratch on 7 December 2026, inside the 1–15 December build window. The
strategy design was ported from the author's own earlier make.fun BTC
Ledger bot (see Strategy); all code in this repo was written for this
hackathon.

![Live dry-run](screenshots/1-live-dry-run.png)
![Backtest scoreboard](screenshots/2-backtest-scoreboard.png)
![Guardrail vetoes](screenshots/3-guardrail-vetoes.png)

Market data shown in this project is **Data by CoinGecko API**.

**Safety posture:** this repository never holds keys and never sends a
transaction. It runs in simulation and dry-run modes. Live execution
happens only inside Steve Capital, under the mandate in
`steve_mandate.json`, after the owner funds and deploys the agent.

## Strategy

Ported from a make.fun BTC Ledger bot that scored **1.0195** against its
momentum baseline's **0.6209** on the competition practice window
(final BTC × (1 − worst drawdown); the baseline's 21.2% drawdown is what
killed it). The design transfers because the objective transfers: grow
capital in steps that rarely give back.

- **Regime:** an asset is in uptrend when its close is above the slow
  EMA(56) and the fast EMA(20) is above the slow EMA.
- **Entry:** the close must also clear the slow EMA by 0.8% — buy strength
  that has separated from the trend line, not every touch of it. First
  tranche: 20% of equity.
- **Sizing:** scale toward a 35% per-asset target in 20% tranches, adding
  **only** when the close is +1% above the entry reference (pyramid into
  winners, never average down). The target is scaled by realized
  volatility (48-candle log-return stdev) so noisier assets get smaller
  positions. Total exposure capped at 85%.
- **Cushion:** all targets and the cap are multiplied by a factor read
  off the agent's own equity curve — 1.0 at the peak, linearly to 0.25 at
  4% drawdown; when ahead of the starting stake it presses up to +30%,
  so profits are risked more freely than principal.
- **Exits:** full sell on trend exit (close 1% below slow EMA), stop-loss
  (2.5% below entry reference), or trailing stop (5% below the peak since
  entry). Eight-step cooldown after any exit.

## Guardrails (the mandate, enforced outside the strategy)

| Control | Value |
|---|---|
| Asset allowlist | SOL, RAY, JUP (mainnet mints pinned in config) |
| Kill switch | no new buys at ≥ 6% equity drawdown (sells always allowed) |
| Max trades/day | 6 |
| Min trade notional | $4 (tranches size up to the floor on small wallets) |
| Max quote slippage | 100 bps — worse quotes refused |
| Venues | Jupiter quotes (dry-run); Orca/Raydium via Steve Capital live |

A vetoed trade is written to the decision log with its reason — the log
is the audit trail.

## Architecture

```
agent/
  config.py      Mandate: strategy parameters + guardrail limits + allowlist
  strategy.py    Pure signal logic (EMA regime, cushion sizing, exits)
  portfolio.py   Simulated ledger: next-open fills, 0.3% fee model, drawdown
  guardrails.py  Mandate enforcement: allowlist, kill switch, caps, quote checks
  prices.py      CoinGecko (core feed), Jupiter price cross-check + quotes, Solana RPC reads
  engine.py      Step loop: settle -> mark -> decide -> guardrail -> log
run_demo.py      Deterministic replay of recorded candles + baseline scoreboard
run_live.py      Live dry-run cycle on real prices and real Jupiter quotes
data/fixture_candles.json   Recorded CoinGecko hourly candles (SOL/RAY/JUP, 14d)
steve_mandate.json          The same mandate, shaped for Steve Capital deployment
tests/                      16 tests: strategy gates, guardrails, ledger, determinism
```

Language choice: Python (the lab's tested stack; the strategy is
indicator math and API orchestration, where Python's clarity beats raw
speed — decisions are hourly, not HFT).

## How CoinGecko API is used

CoinGecko is the agent's core market-data feed — every price the strategy
sees comes from it:

- `GET /coins/{id}/market_chart` — hourly candles for SOL, RAY and JUP.
  These drive the EMA regime, entries, sizing and exits, and the recorded
  14-day window in `data/fixture_candles.json` is the backtest corpus.
- `GET /simple/price` — live spot prices for the dry-run cycle.

The agent runs keyless on the public API by default. If `COINGECKO_API_KEY`
is set (see `.env.example`), calls switch to the Pro base URL with the
`x-cg-pro-api-key` header, e.g. with the Long Tail complimentary Analyst
access. No key is committed to this repo.

## How Solana is used

- **Onchain price cross-check:** every CoinGecko spot price is checked
  against Jupiter's onchain price API (`lite-api.jup.ag/price/v3`) by
  mainnet mint; disagreements are surfaced in the decision log.
- **Swap quotes:** intended trades are priced with Jupiter's quote API
  (read-only) and refused when modelled slippage breaks the 100 bps cap.
- **RPC reads:** mainnet slot (and balances/account info where needed)
  via Solana JSON-RPC — read-only, no signing.
- **Live execution path:** through Steve Capital under
  `steve_mandate.json` (spot swaps on Jupiter/Orca/Raydium within the
  mandate), deployed and funded by the owner. This repo itself never
  holds keys and never sends a transaction.

## Run it

```bash
pip install -r requirements.txt
python run_demo.py            # deterministic backtest + scoreboard
python run_live.py            # live dry-run cycle (read-only)
python demo_guardrails.py     # watch the mandate vetoes fire
python -m pytest tests/ -q    # 16 tests
```

Optional: copy `.env.example` to `.env` and set `COINGECKO_API_KEY`
(Analyst/Pro) and/or `SOLANA_RPC_URL`. A demo video (`demo.mp4`, 2:46)
walks through the mandate, the live run, the backtest and the vetoes.

## Backtest evidence (recorded CoinGecko candles, 2026-11-23 → 2026-12-07)

A falling market: SOL/RAY/JUP all trended down over the window. Starting
capital $20.00 (the challenge minimum), score = final × (1 − worst DD):

| Strategy | Final equity | Worst DD | Score | Trades |
|---|---|---|---|---|
| **This agent** | $19.71 | 5.34% | **$18.66** | 14 |
| Buy & hold (equal weight) | $17.84 | 29.72% | $12.54 | 3 |
| Hold USDC | $20.00 | 0.00% | $20.00 | 0 |

The agent lost 1.4% where buy-and-hold lost 10.8% with 5.6× the
drawdown — capital preservation is the design goal, and in a rising
window the same rules pyramid into winners (see the synthetic-uptrend
test). Two runs over the same candles produce byte-identical logs
(`test_engine_deterministic_and_trades_on_uptrend`).

## Honest limitations

- **Backtest window is short and one-regime.** 14 days of falling-market
  candles prove preservation, not profitability. The rising-market claim
  rests on a synthetic-uptrend unit test, not on recorded bull data.
- **Fill model is simplified.** Next-open fills with a flat 0.3% fee; real
  slippage, partial fills and MEV are not modelled. Live quotes are
  checked against the 100 bps cap, but a quote is not a fill.
- **Hourly, three assets.** The agent trades SOL/RAY/JUP on hourly closes.
  It will miss intraday moves by design; it is a capital-preservation
  agent, not an HFT system.
- **No live track record yet.** Live execution runs through Steve Capital
  after owner deployment and funding; until then all results are
  simulation and dry-run evidence, labelled as such.
- **Strategy parameters are judgement calls.** EMA 20/56, the 0.8% entry
  band and the cushion curve were ported from a competition bot and
  sanity-checked on folds, not exhaustively optimised — deliberately, to
  avoid overfitting a 14-day window.

## Deploying on Steve Capital

1. Create the agent in Steve Capital and apply `steve_mandate.json`:
   allowlist, spending limits, risk controls, denied actions
   (perpetuals, token launches, external transfers).
2. Fund the agent wallet with ≥ 20 USDC (or SOL equivalent) — challenge
   requirement.
3. Run the mandate: publish the strategy, let the agent execute spot
   swaps through Jupiter/Orca/Raydium within the guardrails, and
   accumulate verified Arena XP through sustained, genuine activity.
4. Post progress on X tagging @OOBEonSol and @SteveCapitalOS
   (drafts in `content/x_thread.md`), then submit on Superteam Earn
   with agent details, wallet address and activity evidence.

See `SUBMISSION.md` for the full checklist and `DEMO_SCRIPT.md` for the
demo video outline.
