import os
import tempfile
import unittest
from decimal import Decimal

from transfer_check import gate1, gate2, risk
from transfer_check.demo import make_tab, old_style_export
from transfer_check.hub import Hub


class Gate1Tests(unittest.TestCase):
    def setUp(self):
        self.tab = make_tab()
        self.rows, self.skipped, self.dupes = gate1.select_rows(self.tab, list(range(len(self.tab.rows))))

    def test_hidden_not_ready_and_duplicates_held_back(self):
        self.assertEqual(self.skipped, {"hidden": 1, "not_ready": 1, "duplicate": 2})
        self.assertEqual(self.rows, [0, 1, 2])

    def test_checked_export_matches_sheet(self):
        self.assertEqual(gate1.verify(self.tab, self.rows, gate1.build_csv(self.tab, self.rows)), [])

    def test_float_noise_written_as_shown(self):
        self.assertIn("12.90", gate1.build_csv(self.tab, self.rows))

    def test_position_based_export_is_caught(self):
        self.assertTrue(gate1.verify(self.tab, self.rows, old_style_export(self.tab, self.rows)))

    def test_missing_row_is_caught(self):
        csv_text = gate1.build_csv(self.tab, self.rows[:-1])
        self.assertTrue(any("rows" in p for p in gate1.verify(self.tab, self.rows, csv_text)))

    def test_missing_column_refused(self):
        self.tab.headers.remove("promo_stock")
        with self.assertRaises(ValueError):
            gate1.build_csv(self.tab, self.rows)


class RiskTests(unittest.TestCase):
    def test_deep_discount_with_exposure_holds(self):
        sev, hits, _ = risk.score_row({"promo_price": 99, "promo_stock": 40, "ref_price": 320, "avg_30d_price": 300})
        self.assertEqual(sev, "hold")

    def test_deep_discount_on_tiny_stock_is_not_hold(self):
        sev, _, _ = risk.score_row({"promo_price": 99, "promo_stock": 1, "ref_price": 320, "avg_30d_price": 300})
        self.assertNotEqual(sev, "hold")

    def test_missing_reference_is_incomplete_not_clear(self):
        sev, hits, incomplete = risk.score_row({"promo_price": 10, "promo_stock": 5})
        self.assertEqual((sev, hits), ("none", []))
        self.assertEqual(len(incomplete), 4)

    def test_exact_decimals_no_float_drift(self):
        # 0.1 + 0.2 style float error must not push a drop over a threshold
        _, hits, _ = risk.score_row({"promo_price": "8.00", "promo_stock": 1000, "ref_price": "10.00", "avg_30d_price": "10.00"})
        self.assertEqual([h[0] for h in hits], ["REF_WATCH"])


class HubAndGate2Tests(unittest.TestCase):
    def test_hold_then_release_is_logged(self):
        path = os.path.join(tempfile.mkdtemp(), "audit.log")
        hub = Hub(path)
        self.assertEqual(hub.submit("b", [], "hold", [])[0], "held")
        self.assertEqual(hub.lead_decides("b", "lead", True, "ok"), "released")
        with open(path) as f:
            self.assertEqual(len(f.readlines()), 2)

    def test_released_batch_cannot_be_re_released(self):
        hub = Hub(os.path.join(tempfile.mkdtemp(), "audit.log"))
        hub.submit("b", [], "none", [])
        with self.assertRaises(ValueError):
            hub.lead_decides("b", "lead", True, "")

    def test_gate2_findings(self):
        a = [{"shop_id": "S1", "item_id": "I1", "promo_price": "10.00", "promo_stock": 5}]
        live = [{"shop_id": "S1", "item_id": "I1", "promo_price": "10.0", "promo_stock": 5},
                {"shop_id": "S2", "item_id": "I2", "promo_price": "1", "promo_stock": 1}]
        kinds = [f[0] for f in gate2.compare_live(a, live)]
        self.assertEqual(kinds, ["live_only"])     # 10.00 == 10.0 exactly; extra live SKU found
        live[0]["promo_price"] = "1.00"
        self.assertIn("value_differs", [f[0] for f in gate2.compare_live(a, live)])


if __name__ == "__main__":
    unittest.main()
