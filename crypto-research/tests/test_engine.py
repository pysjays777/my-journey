import unittest

from research import engine
from research.candles import synthetic
from research.indicators import ema, rsi


class EngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = engine.run(synthetic())

    def test_no_trade_risks_more_than_cap(self):
        eq = 10000.0
        for t in self.res["trades"]:
            risk = (t["entry"] - t["stop"]) * t["qty"]
            self.assertLessEqual(risk, engine.RISK_PCT * eq * 1.0001)
            eq += t["pnl"]

    def test_losses_never_exceed_stop(self):
        for t in self.res["trades"]:
            if t["why"] == "stop":
                self.assertAlmostEqual(t["exit"], t["stop"])

    def test_one_position_at_a_time(self):
        spans = [(t["entry_t"], t["exit_t"]) for t in self.res["trades"]]
        for (a0, a1), (b0, _) in zip(spans, spans[1:]):
            self.assertGreater(b0, a1)

    def test_cooldown_respected(self):
        spans = [(t["entry_t"], t["exit_t"]) for t in self.res["trades"]]
        for (_, a1), (b0, _) in zip(spans, spans[1:]):
            self.assertGreaterEqual(b0 - a1, engine.COOLDOWN)

    def test_indicators_basic(self):
        self.assertEqual(ema([10] * 5, 3), [10] * 5)
        self.assertEqual(rsi(list(range(1, 30)))[-1], 100.0)


if __name__ == "__main__":
    unittest.main()
