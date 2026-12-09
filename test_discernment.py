import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from semantic import Game
from session import Session,StaleState
from discernment import MAX_DECLARATIONS
from decision_audit import DecisionAudit

class DiscernmentTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.s=Session(Path(d.name)/"session.json")
        self.s.replace_game(self.s.revision,lambda _:Game(seed=42,opponent="stockfish"),intelligence=True)
    def finish(self):
        for m in "e2e4 e7e5 d1h5 b8c6 f1c4 g8f6 h5f7".split():
            def op(g):g.move(m);return g
            self.s.transact(self.s.revision,op)
    def test_deliberate_reconsideration(self):
        rev=self.s.revision;before=self.s.state();saved=self.s.path.read_bytes()
        with patch("intelligence.analyze") as engine:
            a=self.s.declare_priority(rev,[],"preservation")["priority"]
            self.assertEqual(a,self.s.declare_priority(rev,[],"preservation")["priority"])
            b=self.s.declare_priority(rev,["e2e4"],"opportunity")["priority"]
            self.assertEqual(b,self.s.dream(rev,[])["priority"])
            engine.assert_not_called()
        self.assertEqual(before,self.s.state());self.assertEqual(saved,self.s.path.read_bytes())
        with self.assertRaises(ValueError):self.s.reflect_priority(rev,b["id"],"served")
        self.finish();r=self.s.revision
        rows=self.s.private_decision_report(r)["priorities"]
        self.assertEqual([x["final_priority"] for x in rows],[False,True])
        self.assertEqual(rows[1]["decision"]["uci"],"e2e4")
        self.assertEqual(rows[1]["reflection"],None)
        with self.assertRaises(ValueError):self.s.reflect_priority(r,a["id"],"served")
        out=self.s.reflect_priority(r,b["id"],"uncertain")
        self.assertEqual(out["priorities"][1]["reflection"],"uncertain")
        self.assertEqual(self.s.reflect_priority(r,b["id"],None)["priorities"][1]["reflection"],None)
        self.assertNotIn("priorities",self.s.game.record())
        self.assertIsNone(Session(self.s.path).decision_audit)
    def test_invalid_and_undo(self):
        rev=self.s.revision
        for line,p in [([],"bad"),(["e2e5"],"defense")]:
            with self.assertRaises(ValueError):self.s.declare_priority(rev,line,p)
        with self.assertRaises(StaleState):self.s.declare_priority("stale",[],"defense")
        self.assertFalse(self.s.decision_audit.declarations)
        self.s.declare_priority(rev,[],"defense")
        def op(g):g.move("e2e4");g.move("e7e5");return g
        self.s.transact(rev,op);self.s.transact(self.s.revision,lambda g:g.undo())
        self.assertTrue(self.s.decision_audit.declarations[0]["superseded"])
        self.assertIsNone(self.s.dream(self.s.revision,[])["priority"])
    def test_capacity(self):
        a=DecisionAudit()
        for i in range(MAX_DECLARATIONS):a.declare(str(i),0,dict(line=[],san=[]),"defense")
        with self.assertRaises(ValueError):a.declare("new",0,dict(line=[],san=[]),"defense")
        self.assertEqual(len(a.declarations),MAX_DECLARATIONS)
