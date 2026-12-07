"""Mandate configuration for the autonomous capital agent.

The mandate is the contract the agent runs under: which assets it may touch,
how much capital it may deploy, and the risk limits it must never cross. The
same values are mirrored in steve_mandate.json for deployment on Steve
Capital, where they map to spending limits, permissions and guardrails.
"""

from dataclasses import dataclass, field

# Solana mainnet mints the agent is allowed to trade. Anything outside this
# allowlist is refused by the guardrail layer before a quote is requested.
ALLOWLIST = {
    "SOL": "So11111111111111111111111111111111111111112",
    "RAY": "4k3Dyjzvzp8eMZWUXbBCjEvwSkkk59S5iCNLY3QrkX6R",
    "JUP": "JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN",
}
USDC_MINT = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"


@dataclass(frozen=True)
class Mandate:
    # Capital
    starting_capital_usd: float = 20.0  # matches the challenge minimum funding
    base_asset: str = "USDC"

    # Strategy (ported from the make.fun BTC Ledger bot; see README)
    fast_ema_span: int = 20
    slow_ema_span: int = 56
    entry_band: float = 0.008          # close must clear slow EMA by 0.8%
    tranche_pct: float = 0.20          # each buy is 20% of equity
    per_asset_target: float = 0.35     # scale toward 35% per asset
    pyramid_gain: float = 0.01         # add only when +1% above entry ref
    vol_reference: float = 0.010       # 1% hourly stdev = neutral sizing
    vol_window: int = 48
    vol_scale_min: float = 0.5
    vol_scale_max: float = 1.5
    max_total_exposure: float = 0.85
    cushion_full_dd: float = 0.04      # cushion shrinks to 25% at 4% drawdown
    cushion_floor: float = 0.25
    cushion_press: float = 0.30        # up to +30% size when ahead of start
    trend_exit_band: float = 0.01      # exit if close 1% below slow EMA
    stop_loss: float = 0.025           # exit if close 2.5% below entry ref
    trailing_stop: float = 0.05        # exit if close 5% below peak since entry
    cooldown_steps: int = 8
    fee_rate: float = 0.003            # modelled swap fee + slippage, 0.3%

    # Guardrails (hard limits, enforced outside the strategy)
    kill_switch_dd: float = 0.06       # halt all new entries at 6% drawdown
    max_trades_per_day: int = 6
    min_trade_usd: float = 4.0         # ignore dust-sized intended trades
    max_slippage_bps: int = 100        # refuse quotes worse than 1% slippage
    allowlist: dict = field(default_factory=lambda: dict(ALLOWLIST))
