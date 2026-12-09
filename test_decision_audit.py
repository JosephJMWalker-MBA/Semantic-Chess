import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
from semantic import Game
from session import Session,StaleState
from decision_audit import DecisionAudit,MAX_LINES
from report import build_report

class AuditTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.s=Session(Path(d.name)/"session.json")
        self.s.replace_game(self.s.revision,lambda _:Game(seed=42,opponent="stockfish"),intelligence=True)
    def move(self,uci):
        def op(g):g.move(uci);return g
        self.s.transact(self.s.revision,op)
    def test_actual_and_hypothetical_separated(self):
        rev=self.s.revision;before=self.s.path.read_bytes()
        self.s.dream(rev,["e2e4","e7e5"])
        self.s.dream(rev,["d2d4"])
        with patch("intelligence.analyze",return_value={"best":{"uci":"e2e4","san":"e4"},"depth":7,"critical":True}):
            self.s.intelligence_scan(rev);self.s.intelligence_scan(rev)
        with patch("intelligence.analyze",return_value={"best":{"uci":"e7e5","san":"e5"},"depth":6}):
            self.s.dream(rev,["e2e4"],True)
        self.assertEqual(before,self.s.path.read_bytes())
        with self.assertRaises(ValueError):self.s.private_decision_report(rev)
        for m in "e2e4 e7e5 d1h5 b8c6 f1c4 g8f6 h5f7".split():self.move(m)
        audit=self.s.private_decision_report(self.s.revision)
        self.assertEqual(audit["successful_scans"],2);self.assertEqual(audit["remaining"],1)
        self.assertEqual([x["matching_plies"] for x in audit["lines"]],[2,0,1])
        self.assertEqual([x["best_played"] for x in audit["scans"]],[True,True])
        self.assertEqual(audit["record_sha256"],build_report(self.s.game)["record_sha256"])
        self.assertNotIn("scans",build_report(self.s.game))
        self.assertNotIn("scans",self.s.game.record())
        self.assertIsNone(Session(self.s.path).decision_audit)
        with self.assertRaises(StaleState):self.s.private_decision_report(rev)
    def test_undo_never_rewrites_prior_observation(self):
        rev=self.s.revision;self.s.dream(rev,["d2d4"])
        self.move("e2e4");self.move("e7e5")
        self.s.transact(self.s.revision,lambda g:g.undo())
        self.s.dream(self.s.revision,["e2e4"])
        for m in "e2e4 e7e5 d1h5 b8c6 f1c4 g8f6 h5f7".split():self.move(m)
        rows=self.s.private_decision_report(self.s.revision)["lines"]
        self.assertTrue(rows[0]["superseded"]);self.assertIsNone(rows[0]["actual"])
        self.assertEqual(rows[1]["matching_plies"],1)
    def test_bounds(self):
        a=DecisionAudit()
        for i in range(MAX_LINES+2):a.explore(str(i),0,dict(line=[],san=[]))
        self.assertEqual(len(a.lines),MAX_LINES);self.assertEqual(a.omitted,2)
