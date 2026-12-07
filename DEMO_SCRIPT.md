# Demo video script (2:46, Long Tail hackathon)

The shipped `demo.mp4` follows this outline: title card, mandate,
live dry-run on real data, backtest scoreboard, guardrail vetoes,
run-it-yourself, end card. Every number on screen is traceable to
CoinGecko data or to a command a judge can rerun from the README.

## 0:00–0:14 — Title
- Screen: project name, one-line pitch, "Long Tail Hackathon · Built
  7 Dec 2026".
- Say: "This is the Cushion Capital Agent: an autonomous agent on
  Solana that manages a small USDC portfolio — and is defined by what
  it refuses to do."

## 0:14–0:37 — The mandate
- Screen: guardrail table (allowlist, kill switch, cushion sizing,
  pyramiding, trade caps, quote guard, audit trail).
- Say: "The strategy only proposes trades. A separate guardrail layer
  enforces the mandate: an allowlist, a drawdown kill switch, and
  sizing that shrinks as equity falls."

## 0:37–1:07 — Live data, grounded decisions
- Screen: `python run_live.py` output — mainnet slot, CoinGecko
  prices cross-checked against Jupiter onchain prices (diff < 0.5%),
  final-step decisions with reasons.
- Say: "Live run, real data: CoinGecko prices cross-checked against
  Jupiter onchain prices, then hourly decisions, each with its reason."

## 1:07–1:42 — Backtest: preservation in a falling market
- Screen: `python run_demo.py` fills and scoreboard.
- Say: "Fourteen days of real recorded candles, a falling market.
  Buy-and-hold lost 10.8 percent with a 29.7 percent drawdown. The
  agent lost 1.4 percent, worst drawdown 5.3 percent."

## 1:42–2:15 — Guardrails firing
- Screen: `python demo_guardrails.py` vetoes.
- Say: "Here the guardrails fire: a buy at seven percent drawdown is
  vetoed by the kill switch, an off-allowlist buy is refused, a bad
  quote is rejected — while risk-reducing sells always pass."

## 2:15–2:35 — Run it yourself
- Screen: the four README commands, 16 tests passing.
- Say: "Sixteen tests cover the kill switch, the allowlist, the caps
  and replay determinism. A judge can run everything from the README —
  no keys, no funds, no transactions."

## 2:35–2:46 — End card
- Screen: "Grounded data. Bounded risk. Auditable decisions." +
  CoinGecko core feed / Solana cross-check + repo URL + attribution.
- Say: "The Cushion Capital Agent: grounded in CoinGecko data, checked
  onchain, and bounded by a mandate it cannot break. Thank you."

## Recording notes
- Terminal font large; run commands fresh so timestamps are current.
- Never show a private key, seed phrase, API key, or wallet credential.
- Attribute market data wherever shown: "Data by CoinGecko API".
