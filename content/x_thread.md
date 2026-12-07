# X content drafts (post from the user's own account)

Replace bracketed values with the live Arena record before posting.
Tag @OOBEonSol and @SteveCapitalOS (required for verification).

## Launch thread

1/ I deployed an autonomous capital agent on @SteveCapitalOS for the
Steve Capital Agent Challenge by @OOBEonSol.

It trades SOL/RAY/JUP against USDC on Solana — but the interesting part
is the mandate: an asset allowlist, a 6% drawdown kill switch, and
position sizing that shrinks as equity falls. 🧵

2/ The strategy: trend-regime entries (EMA 20/56), pyramiding only into
winning positions, volatility-scaled targets, and a "cushion" factor
read off its own equity curve — full size at the peak, quarter size at
4% drawdown. Profits are risked more freely than principal.

3/ Backtested on 14 days of recorded CoinGecko candles in a falling
market: buy-and-hold lost 10.8% with a 29.7% drawdown. The agent lost
1.4% with a 5.3% worst drawdown. Capital preservation is the product.

4/ Every decision is logged with its reason, equity and drawdown.
Guardrail vetoes are recorded, never silent. 16 tests cover the kill
switch, allowlist, daily caps and replay determinism.

5/ Agent wallet: [ADDRESS]
Arena activity: [LINK]
Code + mandate: [REPO LINK]

Running it daily through the challenge. Progress updates to follow.
@OOBEonSol @SteveCapitalOS

## Mid-challenge update (template)

Day [N] of the Steve Capital Agent Challenge: my agent has made [X]
verified trades, equity [±Y%], worst drawdown [Z]% — inside its 6%
kill-switch limit the whole way. Latest decision log + what it refused
to trade and why: [LINK]
@OOBEonSol @SteveCapitalOS

## Educational post (community contribution)

Most trading bots die from drawdown, not from bad entries. Three rules
from my Steve Capital agent's mandate:
1. Size from your equity curve, not your conviction.
2. Pyramid into winners; never average down.
3. A kill switch the strategy cannot override.
Full mandate + code: [REPO LINK]
@OOBEonSol @SteveCapitalOS
