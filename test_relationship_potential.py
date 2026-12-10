import unittest
import chess
from relationship_potential import blocked,compare,Potential
from relationship_delta import identities

class PotentialTests(unittest.TestCase):
    def inspect(self,fen,uci):
        b=chess.Board(fen);m=chess.Move.from_uci(uci);self.assertIn(m,b.legal_moves)
        a=b.copy();a.push(m);rows=compare(b,a,m)
        old=blocked(b,{sq:sq for sq in b.piece_map()});new=blocked(a,identities(b,m))
        for row in rows:
            self.assertEqual(row["before"],sum(k[0]==row["kind"] for k in old))
            self.assertEqual(row["after"],sum(k[0]==row["kind"] for k in new))
            self.assertEqual(row["before"],row["retained"]+row["activated"]+row["otherwise_ended"])
            self.assertEqual(row["after"],row["retained"]+row["introduced"])
        return {r["kind"]:r for r in rows}
    def test_one_blocker_removed(self):
        rows=self.inspect("r6k/8/8/8/8/N7/8/R6K w - - 0 1","a3b5")
        self.assertTrue(any(e["before"]["source"]["square"]=="a1" and e["before"]["blocker"]["square"]=="a3" and e["after"]["target"]["square"]=="a8" for e in rows["attack"]["examples"]["activated"]))
    def test_pin_prevents_activation(self):
        rows=self.inspect("r6k/8/8/8/8/8/RN5r/K7 w - - 0 1","b2d3")
        self.assertTrue(any(e["before"]["source"]["square"]=="a2" and e["before"]["target"]["square"]=="h2" and not e["before"]["pin_allows_ray"] for e in rows["attack"]["examples"]["otherwise_ended"]))
        self.assertFalse(any(e["before"]["source"]["square"]=="a2" and e["before"]["target"]["square"]=="h2" for e in rows["attack"]["examples"]["activated"]))
    def test_two_blockers_not_direct_candidate(self):
        b=chess.Board("r6k/8/8/8/P7/N7/8/R6K w - - 0 1")
        rows=blocked(b,{sq:sq for sq in b.piece_map()})
        self.assertNotIn(("attack",chess.A1,chess.A8),rows)
        self.assertIn(("protection",chess.A1,chess.A4),rows)
    def test_relocated_blocker_retains_condition(self):
        rows=self.inspect("r6k/8/8/8/8/P7/8/R6K w - - 0 1","a3a4")
        self.assertTrue(any(e["before"]["source"]["square"]=="a1" and e["after"]["blocker"]["square"]=="a4" and not e["blocker_changed"] for e in rows["attack"]["examples"]["retained"]))
    def test_aggregate_and_example_bounds(self):
        b=chess.Board();m=chess.Move.from_uci("g1f3");a=b.copy();a.push(m)
        changes=compare(b,a,m);p=Potential()
        for i in range(3):p.observe(uid="fixture",digest="game",root=i,path=["g1f3"],source="imagined",side="white",san="Nf3",priority="undeclared",changes=changes)
        out=p.result();self.assertEqual(out["coverage"],{"actual":0,"imagined":3})
        g=next(x for x in out["groups"] if x["kind"]=="protection")
        self.assertGreater(g["imagined"]["activated"],0)
        self.assertEqual(g["imagined"]["events"]["activated"]["roots"],3)
        self.assertEqual(len(g["imagined"]["events"]["activated"]["examples"]),2)
        self.assertEqual(g["actual"]["activated"],0)
