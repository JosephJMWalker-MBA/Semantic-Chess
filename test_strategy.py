import unittest
import chess
from academy import CATALOG,attempt
from strategy import accepted,assess

class StrategyTests(unittest.TestCase):
    def test_objectives_accept_all_matching_legal_moves(self):
        cases={"outpost":["c3d5","f4d5"],"half-open":["a1c1","f1c1"],
               "counterplay":["d2d3","f2f3"],"mobility":["a1b3","a1c2"]}
        for kind,expected in cases.items():
            with self.subTest(kind=kind):
                uid="strategy-"+kind;lesson=CATALOG[uid];b=chess.Board(lesson["fen"])
                self.assertEqual(accepted(kind,b),expected)
                for move in expected:
                    result=attempt(uid,move)
                    self.assertEqual(result["status"],"solved")
                    self.assertTrue(result["objective"]["met"])
                    self.assertGreater(result["objective"]["after"],result["objective"]["before"])
                    self.assertFalse(result["checkmate"])
                for move in b.legal_moves:
                    result=attempt(uid,move.uci())
                    self.assertEqual(result["status"]=="solved",move.uci() in expected)
                self.assertEqual(attempt(uid,reveal=True)["status"],"revealed")
                self.assertEqual(b.fen(),lesson["fen"])
    def test_legal_but_unmet_and_illegal_are_distinct(self):
        result=attempt("strategy-counterplay","d2d4")
        self.assertEqual(result["status"],"retry")
        self.assertFalse(result["objective"]["met"])
        self.assertIn("not necessarily a bad chess move",result["message"])
        self.assertEqual(attempt("strategy-counterplay","d2d5")["status"],"illegal")
        with self.assertRaises(ValueError):attempt("strategy-counterplay",reveal=True,step=1)
