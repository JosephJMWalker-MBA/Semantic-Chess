import tempfile
import unittest
from pathlib import Path
from session import Session,StaleState
from semantic import Game
from challenges import evaluate

class ChallengeTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.s=Session(Path(tmp.name)/"session.json")
    def accept(self,offer="steward",side="white"):
        return self.s.challenge_action(self.s.revision,"accept",offer,side)
    def move(self,uci):
        def op(g):g.move(uci);return g
        return self.s.transact(self.s.revision,op)
    def test_accept_and_finished_only(self):
        before=self.s.path.read_bytes();state=self.s.state()
        self.assertIsNone(self.accept("peacemaker")["active"]["outcome"])
        self.assertEqual(before,self.s.path.read_bytes());self.assertEqual(state,self.s.state())
        with self.assertRaises(ValueError):self.accept()
        for m in "e2e4 e7e5 d1h5 b8c6 f1c4 g8f6".split():self.move(m)
        self.assertIsNone(self.s.challenge_status()["active"]["outcome"])
        self.move("h5f7")
        result=self.s.challenge_status()["active"]["outcome"]
        self.assertTrue(result["met"]);self.assertEqual(result["value"],31)
        self.assertFalse(evaluate(self.s.game,"peacemaker","black")["met"])
        self.assertTrue(evaluate(self.s.game,"steward","white")["met"])
        self.assertFalse(evaluate(self.s.game,"explorer","white")["met"])
        self.assertEqual(evaluate(self.s.game,"coordinator","white")["value"],sum(len(p["edges"]) for m in __import__("pattern_observatory").observe(self.s.game)["items"] if m["side"]=="white" for p in m["patterns"] if p["kind"]=="coordination"))
    def test_invalidation(self):
        self.accept();self.move("e2e4")
        self.s.transact(self.s.revision,lambda g:g.undo())
        self.assertIsNone(self.s.challenge)
        self.accept();self.s.replace_game(self.s.revision,lambda g:Game(seed=g.seed))
        self.assertIsNone(self.s.challenge)
        self.accept();self.assertIsNone(Session(self.s.path).challenge)
        with self.assertRaises(StaleState):self.s.challenge_action("stale","cancel")
    def test_failed_save_preserves_acceptance(self):
        from unittest.mock import patch
        self.accept()
        with patch.object(self.s,'_save',side_effect=OSError('test')):
            with self.assertRaises(OSError):self.move('e2e4')
        self.assertEqual(self.s.challenge,('steward','white'));self.assertFalse(self.s.game.history)
    def test_admission(self):
        self.move("e2e4")
        with self.assertRaises(ValueError):self.accept()
        self.s.replace_game(self.s.revision,lambda _:Game(mode="journey-v1"))
        with self.assertRaises(ValueError):self.accept()
