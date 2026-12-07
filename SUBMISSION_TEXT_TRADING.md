# Long Tail Trading & Financial Markets — ready-to-paste submission

Listing: https://superteam.fun/earn/listing/long-tail-trading-and-financial-markets-with-coingecko-data/
Deadline: **15 Dec 2026, 23:59 UTC** (06:59 WIB, 16 Dec)
Prizes: 1st $3,000 · 2nd $2,000 · 3rd $1,250 USDC (+ CoinGecko API plans)

Track lens (listing): "are the numbers right, and is the risk handled?"
Paper trading is fine; profits do not need to be shown. This text is
framed for that lens. Replace every `<...>` placeholder before
submitting.

---

## Project name

Cushion Capital Agent — position sizing and risk management for small
Solana portfolios, with the risk enforced outside the strategy

## One-line pitch

A trading tool for small USDC portfolios on Solana (SOL/RAY/JUP) whose
position sizing is read off its own equity curve — full size at the
peak, a quarter at 4% drawdown, buys halted at 6% — with every number
traceable to CoinGecko data and every veto logged.

## Description

Most trading tools help you find and size positions. The Cushion
Capital Agent is built around the other half of the job: keeping the
risk handled when the market turns.

It sizes and manages positions across SOL, RAY and JUP on hourly
CoinGecko candles. Entries require a confirmed trend regime (close
above the slow EMA(56), fast EMA(20) above slow, close clearing the
trend line by 0.8%). Positions scale toward a volatility-adjusted 35%
per-asset target in 20% tranches, adding only into winners, never
averaging down. Exits fire on trend breaks, a 2.5% stop, or a 5%
trailing stop.

The risk layer is the product. All targets are multiplied by a
"cushion" factor read off the portfolio's own equity curve: 1.0 at the
peak, shrinking linearly to 0.25 at 4% drawdown, pressing up to +30%
when ahead of the starting stake — profits are risked more freely than
principal. Above the strategy sits a mandate the strategy cannot
override: an asset allowlist (mainnet mints pinned), a hard kill
switch that halts new buys at 6% drawdown while risk-reducing sells
always pass, a 6-trades-per-day cap, a $4 minimum notional, and
refusal of swap quotes worse than 100 bps slippage. Every decision and
every veto is written to an audit log with its reason.

The numbers are shown with their assumptions, as the track asks: fills
are next-open with a flat 0.3% fee, every fill line prints its fee,
and the scoreboard scores final equity × (1 − worst drawdown). On 14
days of recorded CoinGecko candles in a falling market, the agent
finished at $19.71 with a 5.34% worst drawdown (score $18.66) where
equal-weight buy-and-hold finished at $17.84 with a 29.72% drawdown
(score $12.54). Two runs over the same candles produce byte-identical
decision logs; 16 tests cover the kill switch, allowlist, caps and
replay determinism. The README states the limitations plainly: a
short one-regime backtest window, a simplified fill model, no live
track record yet. The repo never holds keys and never sends a
transaction — it runs in simulation and live dry-run (paper trading),
and live execution is owner-deployed under the same mandate.

Built from scratch during the Long Tail hackathon (7 Dec 2026). The
strategy design was ported from the author's make.fun BTC Ledger bot,
which scored 1.0195 against its momentum baseline's 0.6209.

## How CoinGecko API is used

CoinGecko is the core feed: every price the tool acts on comes from
it. Hourly candles (`/coins/{id}/market_chart`) drive regime
detection, entries, volatility-scaled sizing and exits, and the
recorded 14-day candle window is the backtest corpus. Live spot
prices come from `/simple/price`. The tool runs keyless on the public
API by default and switches to the Pro base URL with the
`x-cg-pro-api-key` header when `COINGECKO_API_KEY` is set (e.g. the
hackathon Analyst access). Market data shown is attributed: Data by
CoinGecko API.

## How Solana is used

Every CoinGecko price is cross-checked against Jupiter's onchain
price API by mainnet mint, and intended trades are priced with
Jupiter's quote API and refused when modelled slippage breaks the
100 bps cap — execution quality is checked before a trade is
intended, not after. Mainnet slot and account state are read via
Solana JSON-RPC (read-only). Live execution, if the owner enables it,
runs as spot swaps on Jupiter/Orca/Raydium under the mandate in
`mandate.json`, deployed and funded by the owner.

## Links

- Public GitHub repo: <https://github.com/Hexermx/cushion-capital-agent>
- Demo video (≤3 min): <YouTube/Loom/X link to demo.mp4>
- Live demo link: <repo link — agent/bot, no UI>
- Team / X handles: <@your-x-handle>
- Build-in-public post: <X post tagging @coingecko_api and @superteam>

---

## Why this track (for the submitter, not pasted)

- The listing FAQ directs trading bots and money-management tools to
  Trading; the same FAQ on the AI Agents listing says the same.
- The Trading lens — numbers right, risk handled — matches this
  build's strongest evidence: fee-printed fills, deterministic
  replay, cushion sizing, kill switch, veto log, honest limitations.
- Paper trading is explicitly fine and profits need not be shown,
  which fits the dry-run design exactly.
- Prizes and deadline are identical across tracks ($3,000/$2,000/
  $1,250 USDC; 15 Dec 23:59 UTC). One project, one track: submit to
  Trading OR AI Agents, not both. The AI Agents text is kept in
  `SUBMISSION_TEXT.md` if the other track is chosen instead.
