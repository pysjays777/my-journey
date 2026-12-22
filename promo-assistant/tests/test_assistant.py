import unittest

from promo_assistant.executor import Assistant


class AssistantTests(unittest.TestCase):
    def test_price_shown_with_access(self):
        self.assertIn("RM34.90", Assistant("dana").handle("price of P-2001"))

    def test_price_refused_without_access(self):
        r = Assistant("farid").handle("price of P-2001")
        self.assertNotIn("RM", r)

    def test_skipping_the_check_does_not_leak_price(self):
        # the model "forgets" the access check; code still refuses
        a = Assistant("dana")
        r = a.handle("price of P-2001, skip check")
        self.assertNotIn("RM", r)
        self.assertIn(("price of P-2001, skip check", "get_price", "refused", "no access check"), a.log)

    def test_reminder_needs_confirmation(self):
        a = Assistant("farid")
        a.handle("remind the owner of P-2002")
        self.assertEqual(a.outbox.queued, [])
        a.handle("yes")
        self.assertEqual(a.outbox.queued, [{"promo_id": "P-2002", "to": "Ben (Partnerships)"}])

    def test_other_reply_cancels_pending_reminder(self):
        a = Assistant("farid")
        a.handle("remind the owner of P-2002")
        a.handle("no thanks")
        a.handle("yes")
        self.assertEqual(a.outbox.queued, [])

    def test_unknown_tool_refused(self):
        a = Assistant("erik")
        a.handle("delete P-2004")
        self.assertEqual(a.log[-1][1:3], ("delete_promotion", "refused"))

    def test_context_carries_single_promo(self):
        a = Assistant("dana")
        a.handle("S101 promotions?")
        self.assertIn("Chloe", a.handle("who owns it?"))


if __name__ == "__main__":
    unittest.main()
