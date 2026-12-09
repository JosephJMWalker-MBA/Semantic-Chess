import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from session import Session,StaleState
from semantic import Game

class VaultTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.s=Session(Path(d.name)/"session.json")
        self.s.replace_game(self.s.revision,lambda _:Game(seed=42,opponent="stockfish"),intelligence=True)
    def move(self,uci):
        def op(g):g.move(uci);return g
        self.s.transact(self.s.revision,op)
    def finish(self):
        self.s.declare_priority(self.s.revision,[],"preservation")
        self.s.dream(self.s.revision,["d2d4"])
        for m in "e2e4 e7e5 d1h5 b8c6 f1c4 g8f6 h5f7".split():self.move(m)
    def act(self,action,**kw):return self.s.vault_action(self.s.revision,action,**kw)
    def test_explicit_save_restart_and_delete(self):
        self.finish();before=self.s.path.read_bytes();state=self.s.state()
        self.assertFalse(self.s.vault.path.exists())
        with self.assertRaises(ValueError):self.act("save")
        uid=self.act("save",confirm=True)["id"]
        self.assertEqual(self.act("save",confirm=True)["id"],uid)
        self.assertEqual(len(self.act("list")["entries"]),1)
        self.assertFalse(self.s.archive.path.exists())
        self.assertEqual(self.s.state(),state);self.assertEqual(self.s.path.read_bytes(),before)
        other=Session(self.s.path);self.assertIsNone(other.decision_audit)
        self.assertEqual(other.vault_action(other.revision,"list")["entries"][0]["id"],uid)
        with patch("intelligence.analyze") as engine:
            opened=other.vault_rehearsal(other.revision,uid,"open",ply=0)
            self.assertNotIn("reference",opened);self.assertNotIn("historical",opened)
            revealed=other.vault_rehearsal(other.revision,uid,"reveal",ply=0)
            self.assertEqual(revealed["reference"]["uci"],"e2e4");engine.assert_not_called()
        with self.assertRaises(ValueError):other.vault_action(other.revision,"delete",uid=uid)
        other.vault_action(other.revision,"delete",uid=uid,confirm=True)
        self.assertEqual(other.vault_action(other.revision,"list")["entries"],[])
        self.assertEqual(other.path.read_bytes(),before)
    def test_integrity_and_capacity(self):
        self.finish()
        uid=self.act("save",confirm=True)["id"];p=self.s.vault._file(uid);original=p.read_bytes()
        p.write_bytes(original+b"x")
        self.assertEqual(self.act("list")["unreadable"],1)
        for op in (lambda:self.s.vault_rehearsal(self.s.revision,uid,"list"),lambda:self.act("delete",uid=uid,confirm=True),lambda:self.act("save",confirm=True)):
            with self.assertRaises(ValueError):op()
        self.assertEqual(p.read_bytes(),original+b"x")
        p.write_bytes(original)
        with self.assertRaises(ValueError):self.act("delete",uid="../session",confirm=True)
        self.s.reflect_priority(self.s.revision,1,"uncertain")
        with patch("memory_vault.MAX_ENTRIES",1):
            with self.assertRaises(ValueError):self.act("save",confirm=True)
        self.assertEqual(p.read_bytes(),original)
    def test_live_exclusion_and_no_autosave(self):
        with self.assertRaises(ValueError):self.act("save",confirm=True)
        self.finish();self.assertFalse(self.s.vault.path.exists())
        uid=self.act("save",confirm=True)["id"]
        self.s.replace_game(self.s.revision,lambda _:Game())
        self.assertEqual(self.act("list")["entries"][0]["id"],uid)
        self.move("e2e4")
        with self.assertRaises(ValueError):self.act("list")
        with self.assertRaises(ValueError):self.s.vault_rehearsal(self.s.revision,uid,"list")
        with self.assertRaises(StaleState):self.s.vault_action("stale","list")
