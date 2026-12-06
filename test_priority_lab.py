import unittest
import chess
from academy import CATALOG,attempt
from priority_lab import candidates,dominates

class PriorityLabTests(unittest.TestCase):
    def test_incompatible_objectives_and_exact_moves(self):
        cases=[("knight-posts",{"center":"c3d5","flank":"c3b5"}),
               ("rook-files",{"queenside":"a1c1","kingside":"a1h1"})]
        for kind,expected in cases:
            uid="priority-"+kind;x=CATALOG[uid];b=chess.Board(x["fen"])
            rows=candidates(x,b)
            self.assertFalse(any(all(v.values()) for _,v in rows))
            for key,good in expected.items():
                with self.subTest(uid=uid,priority=key):
                    self.assertEqual([m for m,v in rows if v[key]],[good])
                    for m in b.legal_moves:
                        result=attempt(uid,m.uci(),priority=key)
                        self.assertEqual(result["status"]=="solved",m.uci()==good)
                    result=attempt(uid,good,priority=key)
                    self.assertFalse(result["priority_report"]["dominated"])
                    self.assertEqual(sum(c["met"] for c in result["priority_report"]["criteria"]),1)
                    other=next(m for k,m in expected.items() if k!=key)
                    rejected=attempt(uid,other,priority=key)
                    self.assertEqual(rejected["status"],"retry")
                    self.assertFalse(rejected["priority_report"]["dominated"])
                    self.assertNotIn("pieces",rejected)
                    self.assertIn("other priority",rejected["message"])
                    self.assertEqual(attempt(uid,reveal=True,priority=key)["move"],good)
            self.assertEqual(b.fen(),x["fen"])
    def test_priority_admission_and_dominance(self):
        uid="priority-knight-posts"
        for invalid in (None,"","invalid",True,[]):
            with self.assertRaises(ValueError):attempt(uid,"c3d5",priority=invalid)
        with self.assertRaises(ValueError):attempt("fork-white","d4e6",priority="center")
        self.assertEqual(attempt(uid,"c3c4",priority="center")["status"],"illegal")
        self.assertTrue(dominates({"a":1,"b":0},{"a":0,"b":0}))
        self.assertFalse(dominates({"a":1,"b":0},{"a":0,"b":1}))
        self.assertFalse(dominates({"a":1,"b":0},{"a":1,"b":0}))
