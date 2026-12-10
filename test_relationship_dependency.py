import unittest
import chess
from relationship_dependency import compare,support,obstructions,Dependency
from relationship_delta import identities

class DependencyTests(unittest.TestCase):
    def examine(self,fen,uci):
        b=chess.Board(fen);m=chess.Move.from_uci(uci);self.assertIn(m,b.legal_moves)
        a=b.copy();a.push(m);r=compare(b,a,m)
        self.assertEqual(sum(sum(x.values()) for x in r["matrix"].values()),r["surviving"])
        self.assertEqual(r["surviving"]+r["captured"],len(b.piece_map()))
        self.assertEqual(r["shared_before"],r["counts"]["shared_blocker_ended"]+r["counts"]["shared_blocker_retained"])
        self.assertEqual(r["shared_after"],r["counts"]["shared_blocker_introduced"]+r["counts"]["shared_blocker_retained"])
        return b,a,m,r
    def test_support_lost_and_relocated_identity(self):
        b,a,m,r=self.examine("7k/8/8/8/8/8/N7/R6K w - - 0 1","a1b1")
        self.assertTrue(any(e["before"]["id"]=="a2" and e["before_supporters"][0]["id"]=="a1" for e in r["examples"]["support_lost"]))
        b,a,m,r=self.examine("7k/8/8/8/8/N7/8/R6K w - - 0 1","a1a2")
        self.assertEqual([p["id"] for p in support(b,{sq:sq for sq in b.piece_map()})[chess.A3]],["a1"])
        self.assertEqual([p["id"] for p in support(a,identities(b,m))[chess.A3]],["a1"])
    def test_multiple_supporters_to_one(self):
        _,_,_,r=self.examine("7k/8/8/8/8/8/N6R/R5K1 w - - 0 1","a1b1")
        self.assertTrue(any(e["before"]["id"]=="a2" and len(e["before_supporters"])==2 and len(e["after_supporters"])==1 for e in r["examples"]["multiple_to_sole"]))
    def test_shared_obstruction_both_directions(self):
        b,a,m,r=self.examine("r6k/8/8/8/8/N7/8/R6K w - - 0 1","a3b5")
        prior=obstructions(b,{sq:sq for sq in b.piece_map()})
        self.assertEqual(len(prior[chess.A3]),2)
        self.assertTrue(any(e["id"]=="a3" and e["before_count"]==2 and e["after_count"]==0 for e in r["examples"]["shared_blocker_ended"]))
    def test_capture_and_special_moves(self):
        for fen,uci,captured in [
            ("r6k/8/8/8/8/8/8/R6K w - - 0 1","a1a8",1),
            ("4k3/8/8/8/8/8/8/4K2R w K - 0 1","e1g1",0),
            ("7k/8/8/3pP3/8/8/8/K7 w - d6 0 1","e5d6",1),
            ("7k/P7/8/8/8/8/8/K7 w - - 0 1","a7a8q",0)]:
            _,_,_,r=self.examine(fen,uci);self.assertEqual(r["captured"],captured)
    def test_aggregate_counts_and_bounded_examples(self):
        _,_,_,r=self.examine("r6k/8/8/8/8/N7/8/R6K w - - 0 1","a3b5")
        d=Dependency()
        for i in range(3):d.observe(uid="fixture",digest="game",root=i,path=["a3b5"],source="imagined",side="white",san="Nb5",priority="undeclared",changes=r)
        g=d.result()["groups"];self.assertEqual(g["actual"]["transitions"],0);self.assertEqual(g["imagined"]["transitions"],3)
        event=g["imagined"]["events"]["shared_blocker_ended"]
        self.assertEqual(event["roots"],3);self.assertEqual(len(event["examples"]),2)
