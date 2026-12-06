import unittest
import chess
from academy import CATALOG,attempt
from decision_lab import accepted,assess
import strategy

class DecisionLabTests(unittest.TestCase):
    def test_exact_paired_objectives_and_rejected_alternatives(self):
        cases=[("outpost-guard","f4d5","c3d5"),("rook-guard","f1c1","a1c1"),
               ("mobility-safety","a1c2","a1b3")]
        for kind,good,bad in cases:
            with self.subTest(kind=kind):
                uid="decision-"+kind;lesson=CATALOG[uid];b=chess.Board(lesson["fen"])
                self.assertEqual(accepted(lesson,b),[good])
                for m in b.legal_moves:
                    result=attempt(uid,m.uci())
                    self.assertEqual(result["status"]=="solved",m.uci()==good)
                result=attempt(uid,good)
                self.assertTrue(all(c["met"] for c in result["decision"]["criteria"]))
                rejected=attempt(uid,bad)
                self.assertEqual(rejected["status"],"retry")
                self.assertTrue(rejected["decision"]["criteria"][0]["met"])
                self.assertFalse(rejected["decision"]["criteria"][1]["met"])
                self.assertNotIn("pieces",rejected)
                self.assertEqual(attempt(uid,reveal=True)["status"],"revealed")
                self.assertEqual(b.fen(),lesson["fen"])
    def test_actual_legal_counterexample(self):
        uid="decision-mobility-safety"
        report=attempt(uid,"a1b3")["decision"]
        self.assertEqual(report["counterexample"],"axb3")
        self.assertEqual(report["counterexample_uci"],"a4b3")
        b=chess.Board(CATALOG[uid]["fen"]);b.push_uci("a1b3")
        reply=chess.Move.from_uci(report["counterexample_uci"])
        self.assertIn(reply,b.legal_moves)
        self.assertTrue(b.is_capture(reply))
        self.assertEqual(b.piece_at(reply.to_square),chess.Piece(chess.KNIGHT,chess.WHITE))
        self.assertEqual(attempt(uid,"a1c2")["decision"]["criteria"][1]["after"],0)
        self.assertEqual(attempt(uid,"a1a2")["status"],"illegal")
        with self.assertRaises(ValueError):attempt(uid,reveal=True,step=1)
