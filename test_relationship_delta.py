import unittest
import chess
from relationship_delta import delta,identities,relationships,Absence

class DeltaTests(unittest.TestCase):
    def inspect(self,fen,uci):
        b=chess.Board(fen);m=chess.Move.from_uci(uci);self.assertIn(m,b.legal_moves)
        a=b.copy();a.push(m)
        rows=delta(b,a,m)
        prior=relationships(b,{sq:sq for sq in b.piece_map()})
        after=relationships(a,identities(b,m))
        for row in rows:
            self.assertEqual(row["retained"]+row["lost"],sum(k[0]==row["kind"] for k in prior))
            self.assertEqual(row["retained"]+row["gained"],sum(k[0]==row["kind"] for k in after))
        return b,a,m,{r["kind"]:r for r in rows}
    def test_relocated_attack_is_retained(self):
        b,a,m,rows=self.inspect("r6k/8/8/8/8/8/8/R6K w - - 0 1","a1a2")
        key=("attack",chess.A1,chess.A8)
        self.assertIn(key,relationships(b,{sq:sq for sq in b.piece_map()}))
        self.assertIn(key,relationships(a,identities(b,m)))
        self.assertFalse(any(e["before"][0]["id"]=="a1" and e["before"][1]["id"]=="a8" for e in rows["attack"]["lost_examples"]))
    def test_capture_removes_old_identity(self):
        b,a,m,rows=self.inspect("r6k/8/8/8/8/8/8/R6K w - - 0 1","a1a8")
        self.assertEqual(identities(b,m)[chess.A8],chess.A1)
        self.assertTrue(any(e["reason"]=="endpoint-captured" and any(p["id"]=="a8" for p in e["captured"]) for e in rows["attack"]["lost_examples"]))
    def test_pin_released(self):
        _,_,_,rows=self.inspect("4k3/8/4n3/8/4R3/8/8/K7 w - - 0 1","e4d4")
        self.assertEqual(rows["pin"]["lost"],1);self.assertEqual(rows["pin"]["lost_examples"][0]["reason"],"geometry-changed")
    def test_fork_state_ends(self):
        _,_,_,rows=self.inspect("7k/3r1q2/8/4N3/8/8/8/K7 w - - 0 1","e5c4")
        self.assertEqual(rows["fork"]["lost"],1)
    def test_castling_en_passant_promotion(self):
        for fen,uci,squares in [
            ("4k3/8/8/8/8/8/8/4K2R w K - 0 1","e1g1",{"g1":"e1","f1":"h1"}),
            ("7k/8/8/3pP3/8/8/8/K7 w - d6 0 1","e5d6",{"d6":"e5"}),
            ("7k/P7/8/8/8/8/8/K7 w - - 0 1","a7a8q",{"a8":"a7"})]:
            b,a,m,_=self.inspect(fen,uci);ids=identities(b,m)
            self.assertEqual(set(ids),set(a.piece_map()))
            for dest,src in squares.items():self.assertEqual(ids[chess.parse_square(dest)],chess.parse_square(src))
    def test_aggregate_populations_and_bounds(self):
        b=chess.Board();m=chess.Move.from_uci("g1f3");a=b.copy();a.push(m);changes=delta(b,a,m)
        s=Absence()
        for i in range(3):s.observe(uid="fixture",digest="game",root=i,path=["g1f3"],source="imagined",side="white",san="Nf3",priority="undeclared",changes=changes)
        out=s.result();p=next(x for x in out["groups"] if x["kind"]=="protection");g=next(x for x in changes if x["kind"]=="protection")
        self.assertGreater(g["lost"],0);self.assertEqual(p["imagined"]["lost"],3*g["lost"]);self.assertEqual(p["actual"]["lost"],0)
        self.assertEqual(p["imagined"]["loss"]["roots"],3);self.assertEqual(len(p["imagined"]["loss"]["examples"]),2)
