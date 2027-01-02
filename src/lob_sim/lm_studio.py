"""Zero-dependency local LM Studio client for Limit Order Book & Market Making."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Tuple

from .microstructure import MarketMakingResult

DEFAULT_LM_STUDIO_URL = "http://localhost:1234/v1"


def _offline_briefing(res: MarketMakingResult) -> str:
    return (
        "Offline Microstructure Desk Note (LM Studio not detected):\n"
        f"- Steps={res.steps}, Fills={res.total_fills}, FinalMid=${res.final_mid:,.2f}, FinalInv={res.final_inventory:+d} sh.\n"
        f"- Mark-to-Market PnL=${res.mark_to_market_pnl:+,.2f}; Avellaneda-Stoikov skew actively bounds inventory drift."
    )


def explain_lob_via_lm_studio(
    res: MarketMakingResult,
    base_url: str = DEFAULT_LM_STUDIO_URL,
    model: str = "local-model",
    timeout: float = 15.0,
) -> Tuple[str, bool]:
    payload = json.dumps(
        {
            "model": model,
            "temperature": 0.2,
            "max_tokens": 300,
            "messages": [
                {"role": "system", "content": "You are a HFT Microstructure Quant. Summarize Avellaneda-Stoikov market-making PnL, inventory risk, and fill rate in 3 crisp bullets."},
                {"role": "user", "content": f"Steps={res.steps}, Fills={res.total_fills}, FinalInv={res.final_inventory}, FinalMid=${res.final_mid:.2f}, MTM_PnL=${res.mark_to_market_pnl:+.2f}"},
            ],
        }
    ).encode("utf-8")
    req = urllib.request.Request(f"{base_url.rstrip('/')}/chat/completions", data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["choices"][0]["message"]["content"].strip()
        return (text or _offline_briefing(res), True)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
        return (_offline_briefing(res), False)
