# Demo video script (2–3 minutes)

One video serves both entries: the OOBE challenge wants social content
showing the agent at work; Long Tail requires a demo video of at most
3 minutes. Record the terminal; no face needed. Keep every number on
screen traceable to data.

## 0:00–0:20 — The problem and the mandate
- Screen: `steve_mandate.json` (or README guardrail table).
- Say: "This is an autonomous capital agent on Solana. It trades SOL,
  RAY and JUP against USDC, but the interesting part is what it refuses
  to do: a mandate with an asset allowlist, a 6% drawdown kill switch,
  and sizing that shrinks as equity falls."

## 0:20–1:00 — Live data, grounded decisions
- Run `python run_live.py`.
- Point at: mainnet slot read, CoinGecko prices cross-checked against
  Jupiter onchain prices (diff < 0.7%), then the engine's final-step
  decisions with reasons.
- Say: "Every number comes from CoinGecko, cross-checked onchain. The
  agent decides hourly; each decision carries its reason."

## 1:00–1:50 — The backtest: preservation in a falling market
- Run `python run_demo.py`. Show the fills list scrolling, then the
  scoreboard.
- Say: "Fourteen days of real recorded candles, a falling market.
  Buy-and-hold lost 10.8% with a 29.7% drawdown. The agent lost 1.4%
  with a 5.3% worst drawdown — it pyramids into winners, cuts size as
  drawdown grows, and exits on trend breaks. Score: final equity times
  one minus worst drawdown."

## 1:50–2:30 — Guardrails and the audit trail
- Show `decision_log.jsonl` lines: a buy with its reason, equity and
  drawdown; mention vetoes are logged, never silent.
- Run `python -m pytest tests/ -q` → 16 passed.
- Say: "The strategy proposes; the guardrails dispose. Sixteen tests
  cover the kill switch, the allowlist, the daily cap and replay
  determinism."

## 2:30–3:00 — Deployment path
- Screen: Steve Capital mandate summary.
- Say: "Live execution runs through Steve Capital under this mandate —
  20 USDC minimum funding, spot swaps only, no perps, no external
  transfers. The agent earns verified Arena XP through sustained,
  genuine activity. Code and evidence are in the repo."

## Recording notes
- Terminal font large; run commands fresh so timestamps are current.
- Do not show any private key, seed phrase, or wallet credentials.
- End card: repo URL + "Built for the Steve Capital Agent Challenge
  (OOBE Protocol) and Long Tail AI Agents track."
