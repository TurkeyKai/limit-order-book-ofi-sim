"""Unit tests for Limit Order Book, OFI & Avellaneda-Stoikov Market-Making Simulator."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

from lob_sim import (
    LimitOrderBook,
    avellaneda_stoikov_quotes,
    compute_ofi,
    explain_lob_via_lm_studio,
    render_lob_report,
    run_market_making_sim,
)
from lob_sim.cli import main as cli_main


class TestLOBSim(unittest.TestCase):
    def test_price_time_priority_matching_and_cancel(self) -> None:
        lob = LimitOrderBook()
        o1, _ = lob.add_limit("ASK", 100.10, 50)
        o2, _ = lob.add_limit("ASK", 100.20, 40)
        o3, _ = lob.add_limit("BID", 100.00, 60)

        self.assertAlmostEqual(lob.mid_price(), 100.05)
        self.assertAlmostEqual(lob.spread(), 0.10)

        # Crossing bid sweeps 100.10 first (50) then 100.20 (20)
        _, fills = lob.add_limit("BID", 100.20, 70)
        self.assertEqual(len(fills), 2)
        self.assertEqual(fills[0].maker_id, o1)
        self.assertEqual(fills[0].qty, 50)
        self.assertEqual(fills[1].maker_id, o2)
        self.assertEqual(fills[1].qty, 20)
        self.assertEqual(lob.best_ask(), (100.20, 20))

        self.assertTrue(lob.cancel(o3))
        self.assertIsNone(lob.best_bid())

    def test_fifo_time_priority_at_identical_price_level(self) -> None:
        lob = LimitOrderBook()
        first_id, _ = lob.add_limit("ASK", 100.10, 30)
        second_id, _ = lob.add_limit("ASK", 100.10, 40)
        _, fills = lob.add_limit("BID", 100.10, 50)
        self.assertEqual(len(fills), 2)
        self.assertEqual(fills[0].maker_id, first_id)
        self.assertEqual(fills[0].qty, 30)
        self.assertEqual(fills[1].maker_id, second_id)
        self.assertEqual(fills[1].qty, 20)
        self.assertEqual(lob.best_ask(), (100.10, 20))

    def test_empty_book_and_cancel_unknown_order(self) -> None:
        lob = LimitOrderBook()
        self.assertIsNone(lob.best_bid())
        self.assertIsNone(lob.best_ask())
        self.assertIsNone(lob.mid_price())
        self.assertFalse(lob.cancel(99999))

    def test_ofi_positive_on_bid_surge_and_negative_on_ask_drop(self) -> None:
        ofi_buy = compute_ofi((100.0, 50), (100.05, 60), (100.10, 50), (100.10, 50))
        ofi_sell = compute_ofi((100.0, 50), (100.0, 50), (100.10, 50), (100.05, 60))
        self.assertGreater(ofi_buy, 0.0)
        self.assertLess(ofi_sell, 0.0)

    def test_avellaneda_stoikov_inventory_skew_symmetry(self) -> None:
        r_long, b_long, a_long = avellaneda_stoikov_quotes(100.0, inventory=10, sigma=0.3)
        r_flat, _, _ = avellaneda_stoikov_quotes(100.0, inventory=0, sigma=0.3)
        r_short, b_short, a_short = avellaneda_stoikov_quotes(100.0, inventory=-10, sigma=0.3)
        self.assertLess(r_long, r_flat)
        self.assertGreater(r_short, r_flat)
        self.assertLess(b_long, a_long)
        self.assertLess(b_short, a_short)

    def test_market_making_simulation_and_warm_svg_report(self) -> None:
        res = run_market_making_sim(steps=120, seed=7)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "lob.html"
            doc = render_lob_report(res, out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", doc)

    def test_lm_studio_offline_fallback(self) -> None:
        res = run_market_making_sim(steps=80, seed=7)
        with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline")):
            txt, live = explain_lob_via_lm_studio(res)
        self.assertFalse(live)
        self.assertIn("Offline Microstructure Desk Note", txt)

    def test_lm_studio_live_mock(self) -> None:
        res = run_market_making_sim(steps=80, seed=7)
        class _R(io.BytesIO):
            def __enter__(self): return self
            def __exit__(self, *a): return None
        with patch("urllib.request.urlopen", return_value=_R(json.dumps({"choices": [{"message": {"content": "Inventory skew kept fills balanced."}}]}).encode())):
            txt, live = explain_lob_via_lm_studio(res)
        self.assertTrue(live)
        self.assertIn("balanced", txt)

    def test_cli_with_lm_studio_and_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "lob_cli.html"
            with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline")):
                rc = cli_main(["--steps", "80", "--lm-studio", "--report", str(out)])
            self.assertEqual(rc, 0)
            self.assertIn("Microstructure Desk Memo", out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
