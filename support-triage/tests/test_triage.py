import json
import unittest

from triage.analyzer import KeywordAnalyzer, parse_reply
from triage.pipeline import MAX_WAIT, QUIET, Triage


class TriageTests(unittest.TestCase):
    def test_burst_is_analysed_once(self):
        tr = Triage()
        for i, m in enumerate(["hi", "order 1", "where is my parcel"]):
            tr.receive(i * 5, "C1", m)
        tr.flush(10 + QUIET)
        self.assertEqual((len(tr.calls), len(tr.tickets)), (1, 1))

    def test_max_wait_caps_a_long_burst(self):
        tr = Triage()
        for t in range(0, MAX_WAIT + 20, 10):
            tr.receive(t, "C1", "my payment failed")
        self.assertEqual(len(tr.calls), 1)

    def test_small_talk_skips_the_analyzer(self):
        tr = Triage()
        tr.receive(0, "C1", "hi")
        tr.receive(3, "C1", "thanks")
        tr.flush(100)
        self.assertEqual((tr.calls, tr.skipped_small_talk), ([], 1))

    def test_same_problem_twice_is_one_ticket(self):
        tr = Triage()
        tr.receive(0, "C1", "delivery is late")
        tr.flush(100)
        tr.receive(200, "C1", "still late!!")
        tr.flush(400)
        self.assertEqual(len(tr.tickets), 1)

    def test_double_charge_is_urgent(self):
        issues = KeywordAnalyzer().analyze(["I was charged twice"])
        self.assertEqual([(i.category, i.urgency) for i in issues], [("payment", "high")])

    def test_model_reply_must_quote_real_message(self):
        msgs = ["where is my order"]
        good = json.dumps({"issues": [{"category": "delivery", "urgency": "normal", "evidence": "where is my order"}]})
        made_up = json.dumps({"issues": [{"category": "delivery", "evidence": "my order is 2 weeks late"}]})
        self.assertEqual(len(parse_reply(good, msgs)), 1)
        self.assertEqual(parse_reply(made_up, msgs), [])
        self.assertEqual(parse_reply("not json", msgs), [])


if __name__ == "__main__":
    unittest.main()
