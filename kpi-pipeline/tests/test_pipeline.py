import os
import tempfile
import unittest

from kpi_pipeline import pipeline


def row(tid, owner="Amira", opened="2026-11-02 10:00", closed="2026-11-02 12:00"):
    return {"ticket_id": tid, "type": "Price change", "owner": owner, "opened": opened, "closed": closed}


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.state = os.path.join(tempfile.mkdtemp(), "s.json")

    def test_duplicates_counted_once(self):
        recs, q = pipeline.run([row("T1"), row("T1")], self.state)
        self.assertEqual(len(recs), 1)
        self.assertEqual(q["duplicate_or_already_loaded"], 1)

    def test_rerun_loads_nothing_new(self):
        pipeline.run([row("T1"), row("T2")], self.state)
        recs, q = pipeline.run([row("T1"), row("T2"), row("T3")], self.state)
        self.assertEqual((len(recs), q["loaded"]), (3, 1))

    def test_mixed_date_formats(self):
        recs, _ = pipeline.run([row("T1", opened="02/11/2026 10:00", closed="02 Nov 2026 01:30 PM")], self.state)
        self.assertEqual(recs[0]["closed"], "2026-11-02T13:30:00")

    def test_bad_date_set_aside_not_loaded(self):
        recs, q = pipeline.run([row("T1", opened="soon")], self.state)
        self.assertEqual((recs, q["bad_date_set_aside"]), ([], 1))

    def test_owner_aliases_merge(self):
        recs, _ = pipeline.run([row("T1", " amira "), row("T2", "AMIRA"), row("T3", "Amira K.")], self.state)
        self.assertEqual({r["owner"] for r in recs}, {"Amira"})

    def test_open_tickets_not_counted_as_done(self):
        recs, _ = pipeline.run([row("T1", closed="")], self.state)
        self.assertEqual((pipeline.daily_by_owner(recs), pipeline.open_backlog(recs)), ({}, 1))


if __name__ == "__main__":
    unittest.main()
