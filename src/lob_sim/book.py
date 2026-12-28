"""Price-time priority Limit Order Book (LOB) matching engine."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Literal

Side = Literal["BID", "ASK"]


@dataclass
class Order:
    """Single resting or incoming limit order."""

    order_id: int
    side: Side
    price: float
    qty: int


@dataclass(frozen=True)
class Fill:
    """Executed trade fill."""

    taker_id: int
    maker_id: int
    price: float
    qty: int
    taker_side: Side


class LimitOrderBook:
    """Exact price-time priority Limit Order Book supporting Limit, Market, and Cancel."""

    def __init__(self) -> None:
        self.bids: dict[float, deque[Order]] = {}
        self.asks: dict[float, deque[Order]] = {}
        self._index: dict[int, tuple[Side, float]] = {}
        self._next_id = 1

    def best_bid(self) -> tuple[float, int] | None:
        if not self.bids:
            return None
        px = max(self.bids.keys())
        return px, sum(o.qty for o in self.bids[px])

    def best_ask(self) -> tuple[float, int] | None:
        if not self.asks:
            return None
        px = min(self.asks.keys())
        return px, sum(o.qty for o in self.asks[px])

    def mid_price(self) -> float | None:
        bb, ba = self.best_bid(), self.best_ask()
        if not bb or not ba:
            return None
        return 0.5 * (bb[0] + ba[0])

    def micro_price(self) -> float | None:
        """Volume-weighted micro-price reflecting top-of-book imbalance."""
        bb, ba = self.best_bid(), self.best_ask()
        if not bb or not ba or (bb[1] + ba[1]) == 0:
            return None
        return (bb[0] * ba[1] + ba[0] * bb[1]) / (bb[1] + ba[1])

    def spread(self) -> float | None:
        bb, ba = self.best_bid(), self.best_ask()
        return (ba[0] - bb[0]) if (bb and ba) else None

    def l2_depth(self, levels: int = 8) -> tuple[list[tuple[float, int]], list[tuple[float, int]]]:
        bid_lvls = [(p, sum(o.qty for o in self.bids[p])) for p in sorted(self.bids.keys(), reverse=True)[:levels]]
        ask_lvls = [(p, sum(o.qty for o in self.asks[p])) for p in sorted(self.asks.keys())[:levels]]
        return bid_lvls, ask_lvls

    def add_limit(self, side: Side, price: float, qty: int) -> tuple[int, list[Fill]]:
        """Submit a limit order; crosses resting liquidity first, rests remaining qty."""
        if qty <= 0 or price <= 0:
            raise ValueError("qty and price must be positive.")
        oid = self._next_id
        self._next_id += 1
        price = round(price, 2)
        fills: list[Fill] = []
        rem = qty

        opp = self.asks if side == "BID" else self.bids
        while rem > 0 and opp:
            best_p = min(opp.keys()) if side == "BID" else max(opp.keys())
            crosses = (price >= best_p) if side == "BID" else (price <= best_p)
            if not crosses:
                break
            q = opp[best_p]
            while rem > 0 and q:
                maker = q[0]
                exec_qty = min(rem, maker.qty)
                fills.append(Fill(oid, maker.order_id, best_p, exec_qty, side))
                rem -= exec_qty
                maker.qty -= exec_qty
                if maker.qty == 0:
                    q.popleft()
                    self._index.pop(maker.order_id, None)
            if not q:
                del opp[best_p]

        if rem > 0:
            book = self.bids if side == "BID" else self.asks
            book.setdefault(price, deque()).append(Order(oid, side, price, rem))
            self._index[oid] = (side, price)
        return oid, fills

    def add_market(self, side: Side, qty: int) -> list[Fill]:
        """Execute an aggressive market order sweeping opposite levels."""
        extreme_px = 1e9 if side == "BID" else 0.01
        _, fills = self.add_limit(side, extreme_px, qty)
        return fills

    def cancel(self, order_id: int) -> bool:
        """Cancel a resting order by ID."""
        loc = self._index.pop(order_id, None)
        if not loc:
            return False
        side, price = loc
        book = self.bids if side == "BID" else self.asks
        q = book.get(price)
        if not q:
            return False
        for o in list(q):
            if o.order_id == order_id:
                q.remove(o)
                if not q:
                    del book[price]
                return True
        return False
