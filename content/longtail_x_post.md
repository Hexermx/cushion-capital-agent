# Build-in-public X post (Long Tail) — ready to post

Tag @coingecko_api and @superteam (required by the listing).
Replace `https://github.com/Hexermx/cushion-capital-agent` and `<VIDEO LINK>` before posting. Attach the
demo video or screenshot 2 (backtest scoreboard) to the first post.

---

1/ Built for the Long Tail hackathon: the Cushion Capital Agent — a
Solana trading tool that sizes positions off its own equity curve.
Full size at the peak, quarter size at 4% drawdown, buys halted at
6%. Profits get risked; principal gets protected. 🧵

2/ CoinGecko data drives every decision: hourly candles for regime,
entries and exits; live prices cross-checked against Jupiter onchain
prices (diff < 0.5% in the live dry-run). Every number traceable,
every decision logged with its reason.

3/ The risk layer sits outside the strategy: asset allowlist, kill
switch, 6-trades/day cap, 100 bps quote guard. Vetoes are recorded,
never silent. 16 tests cover the mandate and replay determinism —
two runs, byte-identical logs.

4/ 14 days of recorded candles, falling market: buy-and-hold −10.8%
with 29.7% drawdown. The agent −1.4% with 5.3% worst drawdown.
Capital preservation is the product; the README lists the limits
honestly.

5/ Code + 2:46 demo: https://github.com/Hexermx/cushion-capital-agent · <VIDEO LINK>
Built 7 Dec 2026 for Long Tail with @coingecko_api data on Solana.
@superteam
