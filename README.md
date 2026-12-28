# Limit Order Book (LOB), OFI & Market-Making Simulator

[![CI](https://github.com/TurkeyKai/limit-order-book-ofi-sim/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/limit-order-book-ofi-sim/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **High-Frequency Market Microstructure & Market-Making Lab (English + 中文详解)**  
> Inspired by trending `r/quant` & GitHub order-book microstructure engines — implements an exact **Price-Time Priority Limit Order Book** (Limit, Market, Cancel), **Volume-Weighted Micro-Price**, **Cont-Kukanov-Stoikov Order Flow Imbalance (OFI)**, and an **Avellaneda-Stoikov Market-Making Simulator** with zero external dependencies and warm editorial SVG reports.  
> 参考 `r/quant` 与 GitHub 热门高频微观结构工程：零第三方依赖实现精确**价格-时间优先限价订单簿（LOB）撮合引擎**、成交量加权微价格（Micro-Price）、**订单流不平衡（OFI）**以及经典的 **Avellaneda-Stoikov 做市商库存风控模拟器**。

---

## 1. Beginner Intuition | 新手直觉速懂

How do modern electronic exchanges (NASDAQ, TSX, CME) match orders, and how do market makers stay profitable without getting run over by inventory risk?
1. **Price-Time Priority (价格优先、时间优先)**:  
   Best price fills first (highest bid / lowest ask); at the exact same price level, earlier orders fill first via a strict **FIFO queue (`collections.deque`)**.
2. **Micro-Price vs Mid-Price (微价格 vs 中间价)**:  
   Simple mid-price $(P_b + P_a)/2$ ignores queue sizes. When bid size $Q_b \gg Q_a$, buying pressure is heavy so true fair value tilts toward the ask:
   $$P_{\text{micro}} = \frac{Q_b P_a + Q_a P_b}{Q_b + Q_a}$$
3. **Order Flow Imbalance (OFI, Cont-Kukanov-Stoikov 2014)**:  
   Measures net aggressive & passive buying pressure at the top of the book between ticks — one of the strongest empirical short-horizon return predictors in market microstructure.
4. **Avellaneda-Stoikov Inventory Skew (库存偏斜做市报价)**:  
   If a market maker holds excess long inventory ($q > 0$), they lower their **Reservation Price** $r(s, q, t)$ below mid-price so their Ask becomes more attractive (encouraging buyers to take inventory off their hands) and their Bid retreats:
   $$r(s, q, t) = s - q \gamma \sigma^2 (T - t), \qquad \delta = \gamma \sigma^2 (T - t) + \frac{2}{\gamma}\ln\!\left(1 + \frac{\gamma}{\kappa}\right)$$

---

## 2. Step-by-Step Simulation Walkthrough | 分步撮合与做市模拟讲解

1. **Step 1 — Initialize Order Book & Seed Liquidity**: Build best bid/ask price levels with FIFO resting limit orders.
2. **Step 2 — Compute Top-of-Book Signals**: At every tick, extract `best_bid`, `best_ask`, `mid_price`, `micro_price`, and incremental `OFI`.
3. **Step 3 — Quote via Avellaneda-Stoikov**: Compute inventory-skewed reservation price $r$ and optimal half-spread $\delta/2$ to post two-sided maker quotes.
4. **Step 4 — Process Aggressive Order Flow & Track MTM PnL**: Match incoming market/crossing orders strictly by price-time priority, update cash & inventory $q_t$, and mark-to-market total PnL $= \text{Cash}_t + q_t \cdot P_{\text{mid},t}$.

---

## 3. Quick Start & Python API | 快速开始与代码调用

```bash
# Run 300-step Avellaneda-Stoikov market-making simulation & export warm SVG report
PYTHONPATH=src python3 -m lob_sim --steps 300 --seed 42 --report docs/sample_lob_report.html

# Verify all 6 unit tests (FIFO matching, cancels, OFI sign, inventory skew, report)
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

```python
from lob_sim import LimitOrderBook, avellaneda_stoikov_quotes

lob = LimitOrderBook()
lob.add_limit("ASK", 100.10, 50)
lob.add_limit("BID", 100.00, 80)
print("Mid:", lob.mid_price(), "Micro-Price:", round(lob.micro_price(), 4))
print("A-S Quotes (q=+10):", avellaneda_stoikov_quotes(mid=100.05, inventory=10, sigma=0.30))
```

---

## 4. Project Structure & Common Pitfalls | 目录结构与新手避坑
- `src/lob_sim/book.py`: Exact Price-Time Priority `LimitOrderBook` (`add_limit`, `cancel`, `mid_price`, `micro_price`, `spread`).
- `src/lob_sim/microstructure.py`: `compute_ofi`, `avellaneda_stoikov_quotes`, and `run_market_making_sim`.
- `src/lob_sim/report.py`: Warm editorial SVG Mid-Price / Inventory / MTM PnL report (`docs/sample_lob_report.html`).
- **Pitfall (Symmetric Quoting Blowup)**: Quoting symmetric spreads around mid without inventory skew causes a market maker to accumulate massive inventory during directional trends (**adverse selection**). Notice how $\gamma > 0$ pulls inventory back toward zero!
