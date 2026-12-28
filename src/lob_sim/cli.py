"""CLI entrypoint for Limit Order Book & Market-Making Simulator."""

from __future__ import annotations

import argparse
from typing import Sequence

from .microstructure import run_market_making_sim
from .report import render_lob_report


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="lob-sim", description="Limit Order Book & Avellaneda-Stoikov Market-Making CLI.")
    parser.add_argument("--steps", type=int, default=300)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--report", default=None)
    args = parser.parse_args(argv)

    res = run_market_making_sim(steps=args.steps, seed=args.seed)
    print(f"=== LOB Market-Making Sim ({res.steps} steps) ===")
    print(f"MTM PnL: ${res.mark_to_market_pnl:+,.2f} | Final Inv: {res.final_inventory:+d} | Final Mid: ${res.final_mid:,.2f} | Fills: {res.total_fills}")
    if args.report:
        render_lob_report(res, output_path=args.report)
        print(f"Saved HTML report to {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
