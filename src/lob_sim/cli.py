"""CLI entrypoint for Limit Order Book & Market-Making Simulator."""

from __future__ import annotations

import argparse
from typing import Sequence

from .lm_studio import DEFAULT_LM_STUDIO_URL, explain_lob_via_lm_studio
from .microstructure import run_market_making_sim
from .report import render_lob_report


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="lob-sim", description="Limit Order Book & Avellaneda-Stoikov Market-Making CLI.")
    parser.add_argument("--steps", type=int, default=300)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--lm-studio", action="store_true")
    parser.add_argument("--lm-studio-url", default=DEFAULT_LM_STUDIO_URL)
    parser.add_argument("--model", default="local-model")
    parser.add_argument("--report", default=None)
    args = parser.parse_args(argv)

    res = run_market_making_sim(steps=args.steps, seed=args.seed)
    print(f"=== LOB Market-Making Sim ({res.steps} steps) ===")
    print(f"MTM PnL: ${res.mark_to_market_pnl:+,.2f} | Final Inv: {res.final_inventory:+d} | Final Mid: ${res.final_mid:,.2f} | Fills: {res.total_fills}")
    brief, live = (None, False)
    if args.lm_studio:
        brief, live = explain_lob_via_lm_studio(res, base_url=args.lm_studio_url, model=args.model)
        print(f"\n{brief}")
    if args.report:
        render_lob_report(res, briefing=brief, used_lm_studio=live, output_path=args.report)
        print(f"Saved HTML report to {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
