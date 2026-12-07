# Long Tail AI Agents — ready-to-paste submission

Listing: https://superteam.fun/earn/listing/long-tail-ai-agents-with-coingecko-data/
Deadline: **15 Dec 2026, 23:59 UTC** (06:59 WIB, 16 Dec)
Prizes: 1st $3,000 · 2nd $2,000 · 3rd $1,250 USDC (+ CoinGecko API plans)

Replace every `<...>` placeholder before submitting.

---

## Project name

Cushion Capital Agent — an autonomous capital agent on Solana that knows when to stop

## One-line pitch

A mandate-driven agent that manages a small USDC portfolio on Solana with
CoinGecko data at its core — and a guardrail layer that shrinks risk as
drawdown grows, halts buys at 6%, and logs every decision with its reason.

## Description

Most trading agents are judged on what they buy. The Cushion Capital Agent
is defined by what it refuses to do.

It manages a USDC portfolio across SOL, RAY and JUP on hourly candles. The
strategy is a trend-regime system: an asset must be in a confirmed uptrend
(close above the slow EMA(56), fast EMA above slow, close clearing the
trend line by 0.8%) before a first 20% tranche is bought. It pyramids only
into winners toward a volatility-scaled 35% per-asset target, never
averages down, and exits on trend breaks, a 2.5% stop, or a 5% trailing
stop.

The distinctive part is the cushion: position targets are read off the
agent's own equity curve — full size at the equity peak, shrinking to a
quarter at 4% drawdown, pressing up to +30% when ahead of the starting
stake. Profits are risked more freely than principal.

Above the strategy sits a guardrail layer that enforces the mandate
outside the strategy's control: an asset allowlist, a hard kill switch
that halts new buys at 6% drawdown (risk-reducing sells always pass), a
6-trades-per-day cap, a $4 minimum notional, and refusal of swap quotes
worse than 100 bps slippage. Every decision and every veto is written to
an audit log with its reason — nothing is silent.

Evidence, all reproducible from the README in one minute: on 14 days of
recorded CoinGecko candles in a falling market, the agent finished at
$19.71 with a 5.34% worst drawdown (score $18.66) where equal-weight
buy-and-hold finished at $17.84 with a 29.72% drawdown (score $12.54).
16 tests cover the kill switch, allowlist, caps and replay determinism;
two runs over the same candles produce byte-identical decision logs. The
repo never holds keys and never sends a transaction — live execution runs
through Steve Capital under the same mandate, deployed by the owner.

Built from scratch during the Long Tail hackathon (7 Dec 2026). The
strategy design was ported from the author's make.fun BTC Ledger bot,
which scored 1.0195 against its momentum baseline's 0.6209.

## How CoinGecko API is used

CoinGecko is the core feed: every price the agent acts on comes from it.
Hourly candles (`/coins/{id}/market_chart`) drive the regime detection,
entries, sizing and exits, and the recorded 14-day candle window is the
backtest corpus. Live spot prices come from `/simple/price`. The agent
runs keyless on the public API by default and switches to the Pro base
URL with the `x-cg-pro-api-key` header when `COINGECKO_API_KEY` is set
(e.g. the hackathon Analyst access). Market data shown is attributed:
Data by CoinGecko API.

## How Solana is used

Every CoinGecko price is cross-checked against Jupiter's onchain price
API by mainnet mint, and intended trades are priced with Jupiter's quote
API and refused when modelled slippage breaks the 100 bps cap. Mainnet
slot and account state are read via Solana JSON-RPC (read-only). Live
execution runs through Steve Capital under the mandate in
`steve_mandate.json` — spot swaps on Jupiter/Orca/Raydium within the
guardrails — deployed and funded by the owner.

## Links

- Public GitHub repo: <https://github.com/<user>/cushion-capital-agent>
- Demo video (≤3 min): <YouTube/Loom/X link to demo.mp4>
- Live demo link: <repo link — agent/bot, no UI>
- Team / X handles: <@your-x-handle>
- Build-in-public post: <X post tagging @coingecko_api and @superteam>

---

## Exact user steps, in order

1. **Create a Superteam Earn account** at superteam.fun/earn (needed for
   both the key claim and the submission). Add a Solana payout wallet for
   USDC rewards.
2. **Claim the free CoinGecko Analyst key** via the access form linked on
   the listing (tally.so) — **deadline 12 Dec 2026, 23:59 UTC** (06:59 WIB
   13 Dec). The key arrives by email; put it in your local `.env`
   (`COINGECKO_API_KEY=...`), never in the repo.
3. **Publish the repo to GitHub** as a public repository named
   `cushion-capital-agent` (push the local git history as-is). Check the
   README renders with the three screenshots.
4. **Upload `demo.mp4`** to YouTube (unlisted is fine if viewable by link),
   Loom, or X. Confirm it plays and is under 3 minutes.
5. **Post on X** about the build, tagging **@coingecko_api** and
   **@superteam** (draft material in `content/x_thread.md` — retarget the
   tags from the OOBE version).
6. **Submit on the Long Tail AI Agents listing** before
   **15 Dec 2026, 23:59 UTC**: paste the fields above, replace the
   placeholders with your repo URL, video link and X handles.
7. Keep the repo and video public until winners are announced (22 Dec).
   If placed 1st–3rd, USDC is paid via Superteam Earn; the API-plan prize
   needs a CoinGecko account email within 14 days of the announcement.

## Verified requirements (listing read 7 Dec 2026)

- Public GitHub repo — mandatory. ✅ local repo ready to push
- Demo video up to 3 minutes, viewable by link — mandatory. ✅ `demo.mp4`
- README with setup steps, `.env.example`, "How CoinGecko API is used",
  "How Solana is used", 2–4 screenshots — mandatory. ✅ all present
- CoinGecko data attributed wherever shown. ✅ README + video credit line
- Built during 1–15 Dec window. ✅ built 7 Dec 2026
- Judging lens: usefulness, CoinGecko data at work, execution (judge can
  run it from README), Solana integration, design/demo; track lens: acts
  reliably on its own, answers grounded in data.
- Not considered: slides/mock-ups without a working build, leaked API
  keys, fabricated results, one project in several tracks.
