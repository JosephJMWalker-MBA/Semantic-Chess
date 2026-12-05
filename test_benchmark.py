import unittest
from benchmark import summarize, fixture
from semantic import Game

class BenchmarkTests(unittest.TestCase):
    def test_summary_and_nearest_rank(self):
        s=summarize(list(range(1,21)))
        self.assertEqual(s["median_ms"],10.5)
        self.assertEqual(s["p95_ms"],19)
        self.assertEqual(s["count"],20)
        self.assertEqual(s["samples_ms"],list(range(1,21)))
        for invalid in ([],[-1],[float("nan")],[float("inf")]):
            with self.assertRaises(ValueError):summarize(invalid)

    def test_fixture_deterministic_and_replayable(self):
        record=fixture()
        self.assertEqual(record,fixture())
        self.assertEqual(Game.from_record(record).record(),record)
        self.assertEqual(len(record["moves"]),100)
        for start in (0,40,80):
            self.assertTrue(all(len(m)==4 for m in record["moves"][start:start+10]))
