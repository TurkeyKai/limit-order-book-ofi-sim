"""Order Flow Imbalance (OFI) and Avellaneda-Stoikov Market-Making Simulator."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from .book import LimitOrderBook


def compute_ofi(
    prev_bid: tuple[float, int],
    curr_bid: tuple[float, int],
    prev_ask: tuple[float, int],
    curr_ask: tuple[float, int],
) -> float:
    """Cont-Kukanov-Stoikov (2014) top-of-book Order Flow Imbalance (OFI)."""
    pb_p, pb_q = prev_bid
    cb_p, cb_q = curr_bid
    pa_p, pa_q = prev_ask
    ca_p, ca_q = curr_ask

    if cb_p > pb_p:
        e_bid = float(cb_q)
    elif cb_p == pb_p:
        e_bid = float(cb_q - pb_q)
    else:
        e_bid = float(-pb_q)

    if ca_p < pa_p:
        e_ask = float(ca_q)
    elif ca_p == pa_p:
        e_ask = float(ca_q - pa_q)
    else:
        e_ask = float(-pa_q)

    return e_bid - e_ask


def avellaneda_stoikov_quotes(
    mid: float,
    inventory: int,
    sigma: float,
    gamma: float = 0.1,
    kappa: float = 1.5,
    time_rem: float = 0.5,
) -> tuple[float, float, float]:
    """Compute Avellaneda-Stoikov reservation price and optimal bid/ask quotes."""
    reservation = mid - inventory * gamma * (sigma ** 2) * time_rem
    half_spread = 0.5 * gamma * (sigma ** 2) * time_rem + (1.0 / gamma) * math.log(1.0 + gamma / kappa)
    bid = round(reservation - half_spread, 2)
    ask = round(reservation + half_spread, 2)
    return reservation, bid, ask


@dataclass
class MarketMakingResult:
    """Simulation output for an Avellaneda-Stoikov market maker interacting with an LOB."""

    steps: int
    final_mid: float
    final_inventory: int
    realized_cash: float
    mark_to_market_pnl: float
    total_fills: int
    pnl_series: list[float]
    bid_depth: list[tuple[float, int]]
    ask_depth: list[tuple[float, int]]


def run_market_making_sim(steps: int = 300, seed: int = 42) -> MarketMakingResult:
    """Simulate a live LOB with background order flow and an Avellaneda-Stoikov market maker."""
    rng = random.Random(seed)
    lob = LimitOrderBook()
    mid = 100.00
    # Seed initial L2 depth
    for lvl in range(1, 9):
        lob.add_limit("BID", mid - 0.05 * lvl, rng.randint(20, 80))
        lob.add_limit("ASK", mid + 0.05 * lvl, rng.randint(20, 80))

    inventory = 0
    cash = 0.0
    total_fills = 0
    pnl_series: list[float] = []

    for step in range(steps):
        time_rem = max(0.05, 1.0 - step / steps)
        cur_mid = lob.mid_price() or mid
        _, q_bid, q_ask = avellaneda_stoikov_quotes(cur_mid, inventory, sigma=0.35, gamma=0.12, kappa=2.0, time_rem=time_rem)

        # Simulate informed/noise order arrivals hitting our quotes
        shock = rng.gauss(0.0, 0.08)
        mid = max(50.0, cur_mid + shock)

        # Replenish background liquidity around moving mid
        lob.add_limit("BID", round(mid - rng.uniform(0.04, 0.35), 2), rng.randint(5, 25))
        lob.add_limit("ASK", round(mid + rng.uniform(0.04, 0.35), 2), rng.randint(5, 25))

        # Market-maker fill probability decays exponentially with quote distance
        dist_b = max(0.0, mid - q_bid)
        dist_a = max(0.0, q_ask - mid)
        if rng.random() < math.exp(-3.5 * dist_b) * 0.35:
            inventory += 1
            cash -= q_bid
            total_fills += 1
        if rng.random() < math.exp(-3.5 * dist_a) * 0.35:
            inventory -= 1
            cash += q_ask
            total_fills += 1

        # Occasional aggressive market order sweeping the book
        if rng.random() < 0.25:
            lob.add_market("BID" if rng.random() < 0.5 else "ASK", rng.randint(5, 20))

        pnl_series.append(cash + inventory * mid)

    bid_d, ask_d = lob.l2_depth(levels=8)
    return MarketMakingResult(
        steps=steps,
        final_mid=round(mid, 2),
        final_inventory=inventory,
        realized_cash=round(cash, 2),
        mark_to_market_pnl=round(cash + inventory * mid, 2),
        total_fills=total_fills,
        pnl_series=pnl_series,
        bid_depth=bid_d,
        ask_depth=ask_d,
    )
