import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from session import Session,StaleState
from semantic import Game
from private_transfer import source
from practice_identity import position_id

class PrivateTransferTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.s=Session(Path(d.name)/"session.json")
        self.s.replace_game(self.s.revision,lambda _:Game(seed=42,opponent="stockfish"),intelligence=True)
        self.s.dream(self.s.revision,["g1f3","g8f6"])
        for uci in "e2e4 e7e5 d1h5 b8c6 f1c4 g8f6 h5f7".split():
            def op(g):g.move(uci);return g
            self.s.transact(self.s.revision,op)
        self.uid=self.s.vault_action(self.s.revision,"save",confirm=True)["id"]
        self.fields=dict(uid=self.uid,root=0,line=["g1f3"],origin="imagined",kind="coordination",variant=0)
    def run_case(self,mode,action,**kw):
        return self.s.vault_transfer(self.s.revision,**dict(self.fields,mode=mode,action=action,**kw))
    def test_recognize_and_apply(self):
        before=self.s.state();saved=self.s.path.read_bytes()
        with patch("intelligence.analyze") as engine:
            r=self.run_case("recognition","open")
            self.assertNotIn("reference",r);self.assertNotIn("patterns",r);self.assertNotIn("study_id",r)
            self.assertNotEqual(r["before"],r["pieces"])
            initial,src,after=source(self.s.vault,self.uid,0,["g1f3"],"imagined","coordination")
            self.assertNotIn(r["position_id"],{position_id(x) for b in (initial,src,after) for x in (b,b.mirror())})
            self.assertEqual(self.run_case("recognition","attempt",category="coordination")["status"],"recognized")
            self.assertTrue(self.run_case("recognition","reveal")["reference"]["patterns"])
            a=self.run_case("application","open");self.assertEqual(a["objective"],"New friendly protection")
            reveal=self.run_case("application","reveal")
            self.assertEqual(self.run_case("application","attempt",move=reveal["reference"]["uci"])["status"],"transferred")
            mixed=self.run_case("mixed","open")
            for key in ("objective","reference","study_id","cue","matched_motif"):self.assertNotIn(key,mixed)
            self.assertIn("cue",self.run_case("mixed","cue"))
            engine.assert_not_called()
        self.assertEqual(before,self.s.state());self.assertEqual(saved,self.s.path.read_bytes())
    def test_evidence_and_revision(self):
        for changes in (dict(line=["b1c3"]),dict(origin="actual"),dict(kind="fork"),dict(root=2)):
            with self.assertRaises(ValueError):self.s.vault_transfer(self.s.revision,**dict(self.fields,mode="recognition",action="open",**changes))
        with self.assertRaises(StaleState):self.s.vault_transfer("stale",**dict(self.fields,mode="recognition",action="open"))
        self.s.replace_game(self.s.revision,lambda _:Game())
        def op(g):g.move("e2e4");return g
        self.s.transact(self.s.revision,op)
        with self.assertRaises(ValueError):self.run_case("recognition","open")
