import unittest
import chess
from pattern_ecology import Ecology
from pattern_observatory import observations

class EcologyTests(unittest.TestCase):
    def event(self,e,source,root,patterns,priority="undeclared",digest="a",path=None):
        e.observe(uid="fixture",digest=digest,root=root,path=path or ["g1f3"],source=source,side="white",san="Nf3",priority=priority,patterns=patterns)
    def test_same_transition_pairs_not_category_products(self):
        e=Ecology()
        fork=dict(kind="fork",title="Knight fork",edges=[["e5","c6"],["e5","f7"]])
        pin=dict(kind="pin",title="Absolute pin",edges=[["e1","e7"],["e7","e8"]])
        self.event(e,"actual",0,[fork,fork,pin],"defense")
        self.event(e,"imagined",0,[fork],"defense")
        self.event(e,"imagined",0,[pin],"defense",path=["g1f3","g8f6"])
        self.event(e,"actual",2,[],"defense")
        self.event(e,"actual",0,[fork,pin],"development",digest="b")
        data=e.result();pair=next(x for x in data["pairs"] if x["kinds"]==["fork","pin"])
        self.assertEqual(pair["actual"]["transitions"],2);self.assertEqual(pair["actual"]["roots"],2)
        self.assertEqual(pair["actual"]["records"],2);self.assertEqual(pair["imagined"]["transitions"],0)
        defense=next(p for p in data["priorities"] if p["priority"]=="defense")
        self.assertEqual(defense["actual"]["total"]["transitions"],2);self.assertEqual(defense["actual"]["total"]["roots"],2)
        self.assertEqual(defense["imagined"]["total"]["roots"],1)
        self.assertEqual(defense["imagined"]["total"]["transitions"],2)
        self.assertEqual(defense["actual"]["motifs"][0]["transitions"],1)
        self.assertEqual(data["coverage"]["actual"]["transitions"],3)
    def test_real_geometry_and_bounded_examples(self):
        e=Ecology();b=chess.Board();m=chess.Move.from_uci("g1f3");a=b.copy();a.push(m)
        patterns=observations(b,a,m);self.assertTrue(patterns)
        for i in range(5):self.event(e,"imagined",i*2,patterns)
        row=next(p for p in e.result()["priorities"] if p["priority"]=="undeclared")
        g=next(x for x in row["imagined"]["motifs"] if x["kind"]=="coordination")
        self.assertEqual(g["transitions"],5);self.assertEqual(g["roots"],5);self.assertEqual(len(g["examples"]),2)
