"""Unit tests for Limit Order Book, OFI & Avellaneda-Stoikov Market-Making Simulator."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from lob_sim import (
    LimitOrderBook,
    avellaneda_stoikov_quotes,
    compute_ofi,
    render_lob_report,
    run_market_making_sim,
)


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

    def test_ofi_and_avellaneda_stoikov_inventory_skew(self) -> None:
        # Bid price rises -> strongly positive OFI
        ofi = compute_ofi((100.0, 50), (100.05, 60), (100.10, 50), (100.10, 50))
        self.assertGreater(ofi, 0.0)

        # Positive inventory pushes reservation price below mid to encourage selling
        r_long, b_long, a_long = avellaneda_stoikov_quotes(100.0, inventory=10, sigma=0.3)
        r_flat, _, _ = avellaneda_stoikov_quotes(100.0, inventory=0, sigma=0.3)
        self.assertLess(r_long, r_flat)
        self.assertLess(b_long, a_long)

        res = run_market_making_sim(steps=120, seed=7)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "lob.html"
            doc = render_lob_report(res, out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", doc)


if __name__ == "__main__":
    unittest.main()
