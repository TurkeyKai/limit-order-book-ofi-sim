# Limit Order Book (LOB), OFI & Market-Making Simulator

[![CI](https://github.com/TurkeyKai/limit-order-book-ofi-sim/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/limit-order-book-ofi-sim/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **High-Frequency Market Microstructure & Market-Making Lab (English + 中文详解)**  
> Inspired by trending `r/quant` & GitHub order-book microstructure engines — implements an exact **Price-Time Priority Limit Order Book** (Limit, Market, Cancel), **Volume-Weighted Micro-Price**, **Cont-Kukanov-Stoikov Order Flow Imbalance (OFI)**, and an **Avellaneda-Stoikov Market-Making Simulator** with warm SVG reports.  
> 参考 `r/quant` 与 GitHub 热门高频微观结构工程：零依赖实现精确**价格-时间优先限价订单簿（LOB）撮合引擎**、成交量加权微价格（Micro-Price）、**订单流不平衡（OFI）**以及经典的 **Avellaneda-Stoikov 做市商库存风控模拟器**。

## Beginner Intuition | 新手直觉速懂
- **Price-Time Priority (价格优先、时间优先)**: Best price fills first; at the same price, earlier orders fill first (`FIFO deque`).
- **Avellaneda-Stoikov Reservation Price (库存偏斜报价)**: When a market maker holds too much long inventory ($q > 0$), they lower both bid and ask quotes to discourage buying and encourage selling back to flat!

## Quick Start
```bash
PYTHONPATH=src python3 -m lob_sim --steps 300 --seed 42 --report docs/sample_lob_report.html
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
