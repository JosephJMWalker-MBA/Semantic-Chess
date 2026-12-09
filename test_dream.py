import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
from semantic import Game
from session import Session,StaleState

class DreamTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.s=Session(Path(d.name)/"session.json")
        self.s.replace_game(self.s.revision,lambda _:Game(seed=42,opponent="stockfish"),intelligence=True)
    def dream(self,line,scan=False):
        return self.s.dream(self.s.revision,line,scan)
    def test_shared_budget_and_isolation(self):
        before=self.s.path.read_bytes();rev=self.s.revision;fen=self.s.game.board.fen()
        with patch("intelligence.analyze",side_effect=lambda b:{"fen":b.fen()}) as engine:
            one=self.dream([],True);self.assertEqual(one["remaining"],2)
            self.assertEqual(self.s.intelligence_scan(rev)["scan"],one["scan"])
            two=self.dream(["e2e4"],True);self.assertEqual(two["remaining"],1);self.assertEqual(two["side"],"black")
            three=self.dream(["e2e4","e7e5"],True);self.assertEqual(three["remaining"],0)
            self.assertEqual(self.dream(["e2e4"],True)["scan"],two["scan"])
            self.assertEqual(self.dream([],True)["remaining"],0)
            with self.assertRaises(ValueError):self.dream(["d2d4"],True)
            self.assertEqual(engine.call_count,3)
        self.assertEqual(self.s.game.board.fen(),fen);self.assertEqual(self.s.revision,rev)
        self.assertEqual(self.s.path.read_bytes(),before);self.assertFalse(self.s.game.history)
        def op(g):g.move("e2e4");return g
        self.s.transact(rev,op)
        with self.assertRaises(StaleState):self.s.dream(rev,[])
        self.assertEqual(self.s.intelligence["remaining"],0);self.assertFalse(self.s.intelligence["dream_scans"])
    def test_failed_and_invalid(self):
        for line in (None,["e2e5"],["e2e4"]*25):
            with self.assertRaises(ValueError):self.dream(line)
        with patch("intelligence.analyze",side_effect=ValueError("failed")):
            with self.assertRaises(ValueError):self.dream(["e2e4"],True)
        self.assertEqual(self.dream([])["remaining"],3)
        self.s.replace_game(self.s.revision,lambda _:Game())
        with self.assertRaises(ValueError):self.dream([])
