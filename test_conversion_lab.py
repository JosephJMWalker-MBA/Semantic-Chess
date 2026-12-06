import unittest
import chess
from academy import CATALOG,attempt
from conversion_lab import optimal

class ConversionTests(unittest.TestCase):
    def test_every_legal_candidate(self):
        cases=[("full-board","d8h4",32,0),("material-temptation","e1e8",7,0),
               ("stalemate","g6g7",3,0),("necessary-capture","h5f7",32,1)]
        for kind,expected,count,cost in cases:
            with self.subTest(kind=kind):
                uid="conversion-"+kind;x=CATALOG[uid];b=chess.Board(x["fen"])
                self.assertEqual(len(b.piece_map()),count)
                self.assertIn(expected,[r["move"] for r in optimal(b)])
                # Independent direct outcome check for every legal move.
                mates={}
                for m in b.legal_moves:
                    trial=b.copy();capture=int(b.is_capture(m));trial.push(m)
                    if trial.is_checkmate():mates[m.uci()]=capture
                self.assertEqual(min(mates.values()),cost)
                for m in b.legal_moves:
                    response=attempt(uid,m.uci())
                    self.assertEqual(response["status"]=="solved",mates.get(m.uci())==cost)
                    if response["status"]=="solved":
                        self.assertTrue(response["checkmate"])
                        self.assertEqual(response["conversion_report"]["attempt"]["pieces_after"],count-cost)
                    else:self.assertNotIn("pieces",response)
                self.assertEqual(attempt(uid,reveal=True)["status"],"revealed")
                self.assertEqual(b.fen(),x["fen"])
    def test_material_and_stalemate_distinguished(self):
        loss=attempt("conversion-material-temptation","e1b1")
        self.assertEqual(loss["status"],"retry")
        self.assertEqual(loss["conversion_report"]["attempt"]["capture"],1)
        self.assertFalse(loss["conversion_report"]["attempt"]["checkmate"])
        draw=attempt("conversion-stalemate","g6f7")
        self.assertEqual(draw["status"],"retry")
        self.assertTrue(draw["conversion_report"]["attempt"]["stalemate"])
        self.assertFalse(draw["conversion_report"]["attempt"]["check"])
        self.assertEqual(draw["conversion_report"]["attempt"]["legal_replies"],0)
        self.assertEqual(attempt("conversion-stalemate","g6g7")["status"],"solved")
        with self.assertRaises(ValueError):attempt("conversion-full-board",reveal=True,step=1)
