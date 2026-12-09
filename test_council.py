import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from semantic import Game
from session import Session,StaleState
from council import prompt,PERSPECTIVES
from decision_audit import DecisionAudit,MAX_COUNCIL

class CouncilTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.s=Session(Path(d.name)/"session.json")
        self.s.replace_game(self.s.revision,lambda _:Game(seed=42,opponent="stockfish"),intelligence=True)
    def test_catalog_and_scaffolding(self):
        for p in PERSPECTIVES:
            for phase in ("root","branch","end"):
                guided=prompt(p,"guided",phase);question=prompt(p,"question",phase)
                self.assertEqual(guided["question"],question["question"])
                self.assertTrue(guided["steps"]);self.assertEqual(question["steps"],[])
                self.assertNotIn("move",guided)
    def test_no_charge_or_mutation_and_audit(self):
        rev=self.s.revision;state=self.s.state();saved=self.s.path.read_bytes()
        with patch("intelligence.analyze") as engine:
            a=self.s.consult_council(rev,[],"wisdom","question")
            self.assertEqual(a,self.s.consult_council(rev,[],"wisdom","question"))
            b=self.s.consult_council(rev,["e2e4"],"empathy","guided")
            self.assertEqual(b["prompt"]["phase"],"branch")
            self.assertEqual(a["remaining"],3);engine.assert_not_called()
        self.assertEqual(state,self.s.state());self.assertEqual(saved,self.s.path.read_bytes())
        self.assertEqual(len(self.s.decision_audit.council),2)
        with self.assertRaises(ValueError):self.s.private_decision_report(rev)
        for m in "e2e4 e7e5 d1h5 b8c6 f1c4 g8f6 h5f7".split():
            def op(g):g.move(m);return g
            self.s.transact(self.s.revision,op)
        result=self.s.private_decision_report(self.s.revision)
        self.assertEqual(len(result["council"]),2);self.assertEqual(result["council"][1]["matching_plies"],1)
        self.assertIsNone(result["council"][1]["best_played"])
        self.assertNotIn("council",self.s.game.record())
    def test_reject_and_undo(self):
        rev=self.s.revision
        for line,p,level in [(["e2e5"],"wisdom","guided"),([],"bad","question"),([],"wisdom","independent")]:
            with self.assertRaises(ValueError):self.s.consult_council(rev,line,p,level)
        with self.assertRaises(StaleState):self.s.consult_council("stale",[],"wisdom","question")
        self.assertFalse(self.s.decision_audit.council)
        self.s.consult_council(rev,[],"wisdom","question")
        self.s.decision_audit.undo(0)
        self.assertTrue(next(iter(self.s.decision_audit.council.values()))["superseded"])
    def test_cap(self):
        audit=DecisionAudit()
        for i in range(MAX_COUNCIL+2):audit.consulted(str(i),0,dict(line=[],san=[]),prompt("wisdom","question","root"))
        self.assertEqual(len(audit.council),MAX_COUNCIL);self.assertEqual(audit.omitted_council,2)
