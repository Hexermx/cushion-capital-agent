"""Price data adapters.

CoinGecko is the core market-data source (the Long Tail hackathon requires
it, and its public API needs no key at this volume). Jupiter's price API is
the onchain cross-check, and Jupiter's quote API prices intended swaps in
dry-run mode. Everything here is read-only: no signing, no sending.
"""

import json
import os

import requests

COINGECKO_IDS = {"SOL": "solana", "RAY": "raydium", "JUP": "jupiter-exchange-solana"}
CG_BASE = "https://api.coingecko.com/api/v3"
CG_PRO_BASE = "https://pro-api.coingecko.com/api/v3"
JUP_PRICE = "https://lite-api.jup.ag/price/v3"
JUP_QUOTE = "https://lite-api.jup.ag/swap/v1/quote"


def _cg_get(session, path, params):
    """CoinGecko GET. Uses the Analyst/Pro key from COINGECKO_API_KEY when
    set (header x-cg-pro-api-key against the pro base URL); otherwise the
    keyless public API. The key is read from the environment only — never
    commit it (see .env.example)."""
    key = os.environ.get("COINGECKO_API_KEY", "").strip()
    if key:
        return session.get(f"{CG_PRO_BASE}{path}", params=params,
                           headers={"x-cg-pro-api-key": key}, timeout=30)
    return session.get(f"{CG_BASE}{path}", params=params, timeout=30)


def load_fixture(path):
    """Load recorded candles: {symbol: [{t, open, high, low, close}, ...]}."""
    with open(path) as f:
        data = json.load(f)
    return data["candles"], data.get("source", "fixture")


def fetch_coingecko_candles(symbol, days=14, session=None):
    """Hourly candles from CoinGecko market_chart (public API)."""
    s = session or requests
    r = _cg_get(s, f"/coins/{COINGECKO_IDS[symbol]}/market_chart",
                {"vs_currency": "usd", "days": days})
    r.raise_for_status()
    candles = {}
    for ts, p in r.json()["prices"]:
        h = ts // 3600000
        c = candles.setdefault(h, {"t": h * 3600000, "open": p, "high": p, "low": p, "close": p})
        c["high"] = max(c["high"], p)
        c["low"] = min(c["low"], p)
        c["close"] = p
    return [candles[k] for k in sorted(candles)]


def fetch_live_prices(symbols, mints, session=None):
    """Current USD prices: CoinGecko primary, Jupiter onchain cross-check."""
    s = session or requests
    ids = ",".join(COINGECKO_IDS[sym] for sym in symbols)
    r = _cg_get(s, "/simple/price", {"ids": ids, "vs_currencies": "usd"})
    r.raise_for_status()
    cg = r.json()
    prices = {sym: cg[COINGECKO_IDS[sym]]["usd"] for sym in symbols}
    # cross-check against Jupiter's onchain price; flag >1% disagreement
    r2 = s.get(JUP_PRICE, params={"ids": ",".join(mints[s] for s in symbols)}, timeout=30)
    r2.raise_for_status()
    jup = r2.json()
    checks = {}
    for sym in symbols:
        jp = jup[mints[sym]]["usdPrice"]
        checks[sym] = {"coingecko": prices[sym], "jupiter": jp,
                       "diff_pct": abs(prices[sym] - jp) / jp * 100 if jp else None}
    return prices, checks


def fetch_jupiter_quote(input_mint, output_mint, amount_lamports, slippage_bps=50, session=None):
    """Read-only swap quote for a dry-run intended trade. Never signs/sends."""
    s = session or requests
    r = s.get(JUP_QUOTE, params={"inputMint": input_mint, "outputMint": output_mint,
                                 "amount": amount_lamports, "slippageBps": slippage_bps},
              timeout=30)
    r.raise_for_status()
    return r.json()


def solana_rpc(method, params, rpc_url=None, session=None):
    """Read-only Solana JSON-RPC call (slot, balances, account info)."""
    s = session or requests
    url = rpc_url or os.environ.get("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com")
    r = s.post(url, json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params},
               timeout=30)
    r.raise_for_status()
    return r.json()["result"]
