import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from session import Session,StaleState
from semantic import Game
from pattern_observatory import observations
import chess

class PrivatePatterns(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.s=Session(Path(d.name)/"session.json")
        self.s.replace_game(self.s.revision,lambda _:Game(seed=42,opponent="stockfish"),intelligence=True)
    def move(self,uci):
        def op(g):g.move(uci);return g
        self.s.transact(self.s.revision,op)
    def finish(self):
        self.s.declare_priority(self.s.revision,[],"development")
        self.s.dream(self.s.revision,["g1f3"])
        self.s.dream(self.s.revision,["g1f3","g8f6"])
        self.s.consult_council(self.s.revision,["g1f3"],"precision","question")
        for m in "e2e4 e7e5 d1h5 b8c6 f1c4 g8f6 h5f7".split():self.move(m)
        return self.s.vault_action(self.s.revision,"save",confirm=True)["id"]
    def test_prefix_and_version_dedup(self):
        uid=self.finish()
        self.s.reflect_priority(self.s.revision,1,"uncertain")
        second=self.s.vault_action(self.s.revision,"save",confirm=True)["id"]
        saved=self.s.path.read_bytes();before=self.s.state()
        with patch("intelligence.analyze") as engine:
            out=self.s.vault_patterns(self.s.revision,[uid,second,uid])
            engine.assert_not_called()
        c=out["coverage"];self.assertEqual(c["roots"],1);self.assertEqual(c["actual_edges"],1)
        self.assertEqual(c["imagined_edges"],2);self.assertEqual(len(c["excluded"]),1)
        self.assertEqual(out['absence']['coverage'],{'actual':1,'imagined':2})
        self.assertEqual(out['potential']['coverage'],{'actual':1,'imagined':2})
        self.assertEqual({s:g['transitions'] for s,g in out['dependency']['groups'].items()},{'actual':1,'imagined':2})
        for g in out['dependency']['groups'].values():self.assertEqual(sum(sum(row.values()) for row in g['matrix'].values()),g['surviving'])
        self.assertTrue(any(g['imagined']['activated'] for g in out['potential']['groups']))
        self.assertTrue(any(g['imagined']['lost']>0 for g in out['absence']['groups']))
        ecology=out['ecology'];self.assertEqual(ecology['coverage']['actual']['transitions'],1)
        self.assertEqual(ecology['coverage']['imagined']['transitions'],2)
        context=next(p for p in ecology['priorities'] if p['priority']=='development')
        self.assertEqual(context['actual']['total']['roots'],1);self.assertEqual(context['imagined']['total']['roots'],1)
        self.assertEqual(context['imagined']['total']['transitions'],2)
        self.assertEqual(sum(p['imagined']['total']['transitions'] for p in ecology['priorities']),2)
        expected={k:0 for k in ("fork","pin","discovery","coordination")}
        b=chess.Board()
        for uci in ("g1f3","g8f6"):
            m=chess.Move.from_uci(uci);a=b.copy();a.push(m)
            for p in observations(b,a,m):expected[p["kind"]]+=1
            b=a
        self.assertEqual({g["kind"]:g["imagined"] for g in out["patterns"]},expected)
        self.assertGreater(expected["coordination"],0)
        for g in out["patterns"]:
            for e in g["examples"]:self.assertEqual(e["id"],uid);self.assertEqual(e["root_ply"],0)
        self.assertEqual(self.s.path.read_bytes(),saved);self.assertEqual(self.s.state(),before)
        with patch("private_pattern_memory.MAX_EDGES",1):
            limited=self.s.vault_patterns(self.s.revision,[uid])
            self.assertEqual(limited["coverage"]["imagined_edges"],1)
            self.assertEqual(limited["coverage"]["omitted_imagined_edges"],1)
            self.assertEqual(limited["ecology"]["coverage"]["imagined"]["transitions"],1)
            self.assertEqual(limited['absence']['coverage']['imagined'],1)
            self.assertEqual(limited['potential']['coverage']['imagined'],1)
            self.assertEqual(limited['dependency']['groups']['imagined']['transitions'],1)
        attempt=self.s.vault_rehearsal(self.s.revision,uid,"attempt",ply=0,move="g1f3")
        self.assertTrue(attempt["attempt"]["patterns"]);self.assertNotIn("reference",attempt)
        self.assertTrue(any(g['lost'] for g in attempt['attempt']['relationship_changes']))
        self.assertNotIn('relationship_changes',self.s.vault_rehearsal(self.s.revision,uid,'open',ply=0))
        self.assertTrue(attempt['attempt']['potential']);self.assertNotIn('potential',self.s.vault_rehearsal(self.s.revision,uid,'open',ply=0))
        self.assertEqual(attempt['attempt']['dependency']['surviving'],32);self.assertNotIn('dependency',self.s.vault_rehearsal(self.s.revision,uid,'open',ply=0))
    def test_live_exclusion_and_stale(self):
        uid=self.finish()
        self.s.replace_game(self.s.revision,lambda _:Game());self.move("e2e4")
        with self.assertRaises(ValueError):self.s.vault_patterns(self.s.revision,[uid])
        with self.assertRaises(StaleState):self.s.vault_patterns("stale",[uid])
