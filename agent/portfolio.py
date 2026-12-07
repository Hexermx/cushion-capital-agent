"""Simulated portfolio ledger.

Mirrors how a real execution layer would settle: an order decided on candle
t fills at candle t+1's open, paying the modelled fee. The ledger is the
single source of truth for equity, exposure and drawdown; the strategy only
ever sees fractions derived from it.
"""


class Portfolio:
    def __init__(self, starting_usd, fee_rate):
        self.cash = starting_usd
        self.starting = starting_usd
        self.fee_rate = fee_rate
        self.units = {}          # symbol -> units held
        self.pending = []        # orders waiting for the next candle open
        self.trades = 0
        self.fees_paid = 0.0
        self.peak_equity = starting_usd
        self.worst_dd = 0.0
        self.equity_curve = []

    def equity(self, prices):
        total = self.cash
        for sym, u in self.units.items():
            total += u * prices[sym]
        return total

    def position_frac(self, symbol, prices):
        eq = self.equity(prices)
        if eq <= 0:
            return 0.0
        return self.units.get(symbol, 0.0) * prices[symbol] / eq

    def exposure_frac(self, prices):
        eq = self.equity(prices)
        if eq <= 0:
            return 0.0
        return (eq - self.cash) / eq

    def queue(self, symbol, action, pct, decided_at_step):
        self.pending.append({"symbol": symbol, "action": action, "pct": pct,
                             "decided_at": decided_at_step})

    def settle(self, opens):
        """Fill pending orders at this step's opens. Returns fill records."""
        fills = []
        still_pending = []
        for order in self.pending:
            sym = order["symbol"]
            if sym not in opens:
                still_pending.append(order)
                continue
            price = opens[sym]
            if order["action"] == "buy":
                spend = order["pct"] * self.equity(opens)
                spend = min(spend, self.cash)
                if spend <= 0:
                    continue
                fee = spend * self.fee_rate
                units = (spend - fee) / price
                self.cash -= spend
                self.units[sym] = self.units.get(sym, 0.0) + units
                self.fees_paid += fee
                self.trades += 1
                fills.append({**order, "fill_price": price, "usd": spend, "fee": fee})
            elif order["action"] == "sell":
                held = self.units.get(sym, 0.0)
                sell_units = held * order["pct"]
                if sell_units <= 0:
                    continue
                gross = sell_units * price
                fee = gross * self.fee_rate
                self.cash += gross - fee
                self.units[sym] = held - sell_units
                self.fees_paid += fee
                self.trades += 1
                fills.append({**order, "fill_price": price, "usd": gross, "fee": fee})
        self.pending = still_pending
        return fills

    def mark(self, prices):
        """Record equity at current prices; update peak and worst drawdown."""
        eq = self.equity(prices)
        self.equity_curve.append(eq)
        self.peak_equity = max(self.peak_equity, eq)
        if self.peak_equity > 0:
            self.worst_dd = max(self.worst_dd, 1.0 - eq / self.peak_equity)
        return eq

    def score(self, prices):
        """Final equity x (1 - worst drawdown): the risk-adjusted score."""
        return self.equity(prices) * (1.0 - self.worst_dd)
