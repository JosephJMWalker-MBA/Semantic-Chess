import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from semantic import Game
from session import Session,StaleState

class RehearsalTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.s=Session(Path(d.name)/"session.json")
        self.s.replace_game(self.s.revision,lambda _:Game(seed=42,opponent="stockfish"),intelligence=True)
    def move(self,uci):
        def op(g):g.move(uci);return g
        self.s.transact(self.s.revision,op)
    def finish(self):
        for m in "e2e4 e7e5 d1h5 b8c6 f1c4 g8f6 h5f7".split():self.move(m)
    def run_case(self,action,**fields):
        return self.s.rehearse_decision(self.s.revision,action,**fields)
    def test_hidden_then_explicit_reveal(self):
        rev=self.s.revision
        self.s.dream(rev,["d2d4"])
        self.s.declare_priority(rev,[],"preservation")
        with patch("intelligence.analyze",return_value={"best":{"uci":"g1f3","san":"Nf3"},"depth":6}):
            self.s.intelligence_scan(rev)
        with self.assertRaises(ValueError):self.run_case("list")
        self.finish();before=self.s.path.read_bytes();state=self.s.state()
        with patch("intelligence.analyze") as engine:
            self.assertEqual(self.run_case("list")["items"],[{"ply":0,"side":"white"}])
            independent=self.run_case("open",ply=0)
            for field in ("reference","historical","purpose","questions","attempt"):self.assertNotIn(field,independent)
            guided=self.run_case("open",ply=0,level="guided")
            self.assertEqual(guided["purpose"]["title"],"Preservation")
            self.assertEqual(len(guided["questions"]),3)
            self.assertEqual(self.run_case("attempt",ply=0,move="e2e5")["status"],"illegal")
            attempt=self.run_case("attempt",ply=0,move="e2e4")
            self.assertEqual(attempt["status"],"examined");self.assertNotIn("reference",attempt);self.assertNotIn("historical",attempt)
            alternative=self.run_case("attempt",ply=0,move="d2d4")
            self.assertEqual(alternative["status"],"examined")
            reveal=self.run_case("reveal",ply=0)
            self.assertEqual(reveal["reference"]["uci"],"e2e4")
            self.assertEqual(reveal["historical"]["lines"][0]["line"],["d2d4"])
            self.assertEqual(reveal["historical"]["scans"][0]["best"]["uci"],"g1f3")
            engine.assert_not_called()
        self.assertEqual(before,self.s.path.read_bytes());self.assertEqual(state,self.s.state())
        with self.assertRaises(ValueError):self.run_case("open",ply=2)
        with self.assertRaises(StaleState):self.s.rehearse_decision(rev,"list")
    def test_superseded_and_no_persistence(self):
        self.s.dream(self.s.revision,["d2d4"]);self.move("e2e4");self.move("e7e5")
        self.s.transact(self.s.revision,lambda g:g.undo())
        self.finish()
        self.assertEqual(self.run_case("list")["items"],[])
        restored=Session(self.s.path)
        with self.assertRaises(ValueError):restored.rehearse_decision(restored.revision,"list")
