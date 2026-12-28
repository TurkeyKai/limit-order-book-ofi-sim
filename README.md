# Limit Order Book (LOB), OFI & Market-Making Simulator

[![CI](https://github.com/TurkeyKai/limit-order-book-ofi-sim/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/limit-order-book-ofi-sim/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **High-Frequency Market Microstructure & Market-Making Lab (English + 中文详解)**  
> Inspired by trending `r/quant` & GitHub order-book microstructure engines — implements an exact **Price-Time Priority Limit Order Book** (Limit, Market, Cancel), **Volume-Weighted Micro-Price**, **Cont-Kukanov-Stoikov Order Flow Imbalance (OFI)**, and an **Avellaneda-Stoikov Market-Making Simulator** with zero external dependencies and warm editorial SVG reports.  
> 参考 `r/quant` 与 GitHub 热门高频微观结构工程：零第三方依赖实现精确**价格-时间优先限价订单簿（LOB）撮合引擎**、成交量加权微价格（Micro-Price）、**订单流不平衡（OFI）**以及经典的 **Avellaneda-Stoikov 做市商库存风控模拟器**。

---

## Beginner Intuition | 新手直觉速懂

1. **Price-Time Priority (价格优先、时间优先)**:  
   Best price fills first; at the exact same price level, earlier orders fill first (`FIFO deque`).
2. **Micro-Price vs Mid-Price (微价格 vs 中间价)**:  
   When bid size $Q_b \gg Q_a$ (heavy buying pressure at the best bid), the true fair value is tilted closer to the ask:
   $$P_{\text{micro}} = \frac{Q_b P_a + Q_a P_b}{Q_b + Q_a}$$
3. **Order Flow Imbalance (OFI, Cont-Kukanov-Stoikov 2014)**:  
   Tracks net buying vs selling pressure at the top of the book (`bid additions/price-ups` minus `ask additions/price-downs`), a classic short-horizon alpha signal.
4. **Avellaneda-Stoikov Inventory Skew (库存偏斜做市报价)**:  
   When a market maker accumulates too much long inventory ($q > 0$), their reservation price drops below mid to discourage buying and attract sellers back to flat:
   $$r(s, q, t) = s - q \gamma \sigma^2 (T - t), \qquad \delta = \gamma \sigma^2 (T - t) + \frac{2}{\gamma}\ln\!\left(1 + \frac{\gamma}{\kappa}\right)$$

---

## Quick Start | 快速开始

### 1. Run Market-Making Simulation & Export Warm SVG Report
```bash
PYTHONPATH=src python3 -m lob_sim --steps 300 --seed 42 --report docs/sample_lob_report.html
```

### 2. Run Unit Tests (`6/6`)
```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
