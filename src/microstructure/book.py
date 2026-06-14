"""A simple aggregated limit order book.

Levels are aggregated by price (size per price, not per individual order), which
is all that short-horizon microstructure signals need. Bids and asks are kept in
plain dicts; best quotes are the max bid / min ask.
"""
from __future__ import annotations


class LimitOrderBook:
    """Aggregated price-level limit order book with market-order matching."""

    def __init__(self) -> None:
        self.bids: dict[int, float] = {}  # price -> resting size
        self.asks: dict[int, float] = {}

    # -- order entry --------------------------------------------------------
    def add_limit(self, side: str, price: int, size: float) -> None:
        book = self.bids if side == "bid" else self.asks
        book[price] = book.get(price, 0.0) + size

    def cancel(self, side: str, price: int, size: float) -> None:
        book = self.bids if side == "bid" else self.asks
        if price in book:
            book[price] -= size
            if book[price] <= 1e-12:
                del book[price]

    def market_order(self, side: str, size: float) -> float:
        """Execute a market order against the opposite side.

        ``side="buy"`` consumes asks from the lowest price up. Returns the volume
        actually filled (may be less than requested if the book is thin).
        """
        book = self.asks if side == "buy" else self.bids
        prices = sorted(book) if side == "buy" else sorted(book, reverse=True)
        remaining = size
        for price in prices:
            if remaining <= 0:
                break
            available = book[price]
            taken = min(available, remaining)
            book[price] -= taken
            remaining -= taken
            if book[price] <= 1e-12:
                del book[price]
        return size - remaining

    # -- best-quote views ---------------------------------------------------
    def best_bid(self) -> int | None:
        return max(self.bids) if self.bids else None

    def best_ask(self) -> int | None:
        return min(self.asks) if self.asks else None

    def best_bid_size(self) -> float:
        bb = self.best_bid()
        return self.bids[bb] if bb is not None else 0.0

    def best_ask_size(self) -> float:
        ba = self.best_ask()
        return self.asks[ba] if ba is not None else 0.0

    def mid(self) -> float | None:
        bb, ba = self.best_bid(), self.best_ask()
        if bb is None or ba is None:
            return None
        return (bb + ba) / 2.0

    def spread(self) -> float | None:
        bb, ba = self.best_bid(), self.best_ask()
        if bb is None or ba is None:
            return None
        return ba - bb

    def imbalance(self) -> float:
        """Best-level volume imbalance in [-1, 1]; >0 means more bid than ask."""
        qb, qa = self.best_bid_size(), self.best_ask_size()
        total = qb + qa
        return 0.0 if total == 0 else (qb - qa) / total

    def microprice(self) -> float | None:
        """Size-weighted price: leans toward the side with the thinner queue."""
        bb, ba = self.best_bid(), self.best_ask()
        if bb is None or ba is None:
            return None
        qb, qa = self.best_bid_size(), self.best_ask_size()
        total = qb + qa
        if total == 0:
            return (bb + ba) / 2.0
        return (bb * qa + ba * qb) / total
