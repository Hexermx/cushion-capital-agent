# Submission checklist

## Primary target: OOBE Protocol — Steve Capital Agent Challenge

- Listing: https://superteam.fun/earn/listing/build-an-autonomous-capital-agent-on-solana-and-compete-for-dollar500-in-rewards/
- Deadline: **2026-12-24** (30-day challenge; aggregators list 24 Dec 2026,
  22:59 UTC — confirm the exact cutoff on the listing header before submitting)
- Rewards: Main 250 USDC (125 / 75 / 50); MultiHopper side-track 125 USDC;
  Ace Data Cloud side-track 75 USDC + $50 credits
- Judging: verified Arena XP, trading/launch volume, breadth of product
  usage, consistency across the 30 days, quality of execution (mandates
  and risk controls), social/community contribution. Wash trading and
  artificial volume are excluded.

### Listing requirements → status

| Requirement | Status |
|---|---|
| Submit entry through Superteam Earn | ⏳ user step (account needed) |
| Fund agent wallet ≥ 20 USDC or SOL equivalent | ⚠️ **user decision: requires $20 capital** |
| Deploy ≥ 1 autonomous agent on Steve Capital | ⏳ user step — mandate ready in `steve_mandate.json` |
| Generate verified activity through Steve Arena | ⏳ follows deployment; run genuine activity daily |
| Provide agent details, wallet address, activity evidence | ✅ strategy/mandate documented; evidence = Arena record + tx links after deployment |
| Social content on X tagging @OOBEonSol @SteveCapitalOS | ✅ drafts in `content/x_thread.md`; ⏳ user posts from own account |
| (Side-track) MultiHopper routing on mainnet + post | optional; needs mainnet routing volume |
| (Side-track) Ace: 5 paid requests with purchased credits + post | optional; needs purchased Ace credits (paid) |

### Remaining user steps (in order)

1. **Decide on the $20 funding.** The challenge cannot be entered without
   funding the agent wallet with at least 20 USDC or SOL equivalent. The
   funds stay in the user's own agent wallet under the mandate's
   guardrails, but trading can lose value. This is the one hard blocker.
2. Create a Superteam Earn account/profile (superteam.fun/earn) and a
   payout wallet (Solana) for USDC rewards.
3. Create the agent on Steve Capital (steve.oobeprotocol.ai), apply
   `steve_mandate.json` (allowlist, spending limits, risk controls,
   denied actions), fund the agent wallet.
4. Let the agent run daily: publish the strategy, execute genuine spot
   activity within the mandate, explore platform features (automations,
   sub-agents) for XP breadth. Keep activity organic — anti-abuse
   excludes circular/wash volume.
5. Publish the repo (GitHub) and post the X thread from
   `content/x_thread.md` (adjust numbers to the live Arena record),
   tagging @OOBEonSol and @SteveCapitalOS. Record the demo video per
   `DEMO_SCRIPT.md` and attach/link it.
6. Submit on Superteam Earn before the deadline: agent details, agent
   wallet address, activity evidence (Arena profile / explorer links),
   social post links.
7. Optional side-tracks: MultiHopper routing (mainnet, volume-ranked)
   and Ace Data Cloud (needs purchased credits) — only if the main
   track is already running well.

## Secondary target: Long Tail hackathon — AI Agents track (CoinGecko)

- Listing: https://superteam.fun/earn/listing/long-tail-ai-agents-with-coingecko-data/
- Deadline: **2026-12-15 23:59 UTC** — much sooner than OOBE
- Prizes: $3,000 / $2,000 / $1,250 USDC (+ CoinGecko API plans)
- Requirements: CoinGecko API data must be core (✅ it is our price feed);
  must use Solana (✅ onchain price cross-check, RPC reads, Jupiter
  quotes); built during the hackathon window Dec 1–15 (✅ built Dec 7);
  one project one track; submission needs public GitHub repo + demo
  video ≤ 3 min + team X handles.
- Optional boost: claim free CoinGecko Analyst access via their form by
  **Dec 12, 23:59 UTC** (emailed API key; the public API already works
  without it at our volume).
- Double-entry verdict: **feasible with the same build.** Submit Long
  Tail first (Dec 15), keep running the agent for OOBE XP until Dec 24.
  No capital required for Long Tail.

## What is already done

- Agent built and tested: 16/16 tests pass; deterministic backtest on
  recorded CoinGecko candles (score $18.66 vs buy-and-hold $12.54 in a
  falling market); live dry-run verified against mainnet slot, live
  prices and Jupiter quotes.
- `steve_mandate.json`, `README.md`, `DEMO_SCRIPT.md`,
  `content/x_thread.md`, `decision_log.jsonl` (evidence trail).
- Nothing submitted, no accounts created, no wallets connected, no
  transactions sent — by design.
