"""Warm editorial HTML report with SVG L2 Order Book Depth & Market-Making PnL."""

from __future__ import annotations

from pathlib import Path

from .microstructure import MarketMakingResult


def _pnl_svg(res: MarketMakingResult, width: int = 740, height: int = 230) -> str:
    pad_l, pad_r, pad_t, pad_b = 58, 20, 20, 32
    pw, ph = width - pad_l - pad_r, height - pad_t - pad_b
    vals = res.pnl_series or [0.0]
    lo, hi = min(vals), max(vals)
    span = max(hi - lo, 1.0)
    n = len(vals)

    pts = " ".join(
        f"{pad_l + (i / max(1, n - 1)) * pw:.1f},{pad_t + ph - ((v - lo) / span) * ph:.1f}"
        for i, v in enumerate(vals)
    )
    return (
        f'<svg viewBox="0 0 {width} {height}" width="100%" height="auto" '
        f'style="background:#fffaf3;border-radius:12px;border:1px solid rgba(180,83,9,0.16)">'
        f'<line x1="{pad_l}" y1="{pad_t + ph}" x2="{width - pad_r}" y2="{pad_t + ph}" stroke="#d6ccc2" />'
        f'<polyline fill="none" stroke="#c2410c" stroke-width="2.4" points="{pts}" />'
        f'<text x="{pad_l - 8}" y="{pad_t + 8}" fill="#78716c" font-size="11" text-anchor="end">${hi:,.1f}</text>'
        f'<text x="{pad_l - 8}" y="{pad_t + ph}" fill="#78716c" font-size="11" text-anchor="end">${lo:,.1f}</text>'
        f"</svg>"
    )


def render_lob_report(
    res: MarketMakingResult,
    output_path: str | Path | None = None,
    briefing: str | None = None,
    used_lm_studio: bool = False,
) -> str:
    brief_html = ""
    if briefing:
        src = "Local LM Studio Live" if used_lm_studio else "Offline Deterministic Fallback"
        brief_html = f'<section class="card"><h2>Microstructure Desk Memo ({src})</h2><pre style="white-space:pre-wrap;font-family:inherit;margin:0;">{briefing}</pre></section>'
    depth_rows = "".join(
        f"<tr><td style='color:#15803d;font-weight:700'>${b[0]:,.2f} ({b[1]})</td>"
        f"<td style='color:#b91c1c;font-weight:700'>${a[0]:,.2f} ({a[1]})</td></tr>"
        for b, a in zip(res.bid_depth, res.ask_depth)
    )
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Limit Order Book &amp; Market-Making Report</title>
  <style>
    body {{ font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: linear-gradient(155deg, #fdfaf5 0%, #fff4e6 55%, #fae8d0 100%); color: #292524; margin: 0; padding: 32px; }}
    .wrap {{ max-width: 1020px; margin: 0 auto; }}
    h1 {{ color: #7c2d12; margin: 0 0 6px; }}
    .sub {{ color: #78716c; margin-bottom: 22px; }}
    .card {{ background: rgba(255, 254, 251, 0.92); border: 1px solid rgba(180, 83, 9, 0.16); border-radius: 16px; padding: 24px; margin-bottom: 18px; box-shadow: 0 10px 26px rgba(124, 45, 18, 0.06); }}
    .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; }}
    .kpi {{ background: #fff7ed; border: 1px solid rgba(234, 88, 12, 0.16); border-radius: 12px; padding: 14px; }}
    .kpi span {{ display: block; font-size: 0.78rem; color: #78716c; }}
    .kpi strong {{ font-size: 1.2rem; color: #c2410c; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 0.9rem; }}
    th, td {{ padding: 9px 12px; border-bottom: 1px solid rgba(180, 83, 9, 0.12); text-align: left; }}
    th {{ color: #78716c; }}
  </style>
</head>
<body>
  <div class="wrap">
    <h1>Limit Order Book &amp; Avellaneda-Stoikov Market-Making Report</h1>
    <div class="sub">{res.steps} Simulation Steps · {res.total_fills} Market-Maker Fills</div>
    <section class="card">
      <div class="kpi-grid">
        <div class="kpi"><span>Mark-to-Market PnL</span><strong>${res.mark_to_market_pnl:+,.2f}</strong></div>
        <div class="kpi"><span>Final Inventory</span><strong>{res.final_inventory:+d} sh</strong></div>
        <div class="kpi"><span>Final Mid Price</span><strong>${res.final_mid:,.2f}</strong></div>
        <div class="kpi"><span>Total Fills</span><strong>{res.total_fills}</strong></div>
      </div>
    </section>
    <section class="card">
      <h2>Market-Maker Mark-to-Market PnL Trajectory</h2>
      {_pnl_svg(res)}
    </section>
    <section class="card">
      <h2>Final L2 Order Book Snapshot (Bid vs Ask Depth)</h2>
      <table><thead><tr><th>Bid Price (Qty)</th><th>Ask Price (Qty)</th></tr></thead><tbody>{depth_rows}</tbody></table>
    </section>
    {brief_html}
  </div>
</body>
</html>
"""
    if output_path is not None:
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(doc, encoding="utf-8")
    return doc
