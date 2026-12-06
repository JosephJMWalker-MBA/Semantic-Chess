import unittest
import chess
from academy import CATALOG,catalog,attempt

class AcademyTests(unittest.TestCase):
    def test_valid_motifs_both_colors(self):
        self.assertEqual(len(CATALOG),30)
        for uid,x in CATALOG.items():
            with self.subTest(uid=uid):
                b=chess.Board(x["fen"]);m=chess.Move.from_uci(x["solution"])
                self.assertTrue(b.is_valid());self.assertIn(m,b.legal_moves)
                turn=b.turn;b.push(m);motif=x["motif"]
                if x['course']=='opening':
                    self.assertFalse(b.is_checkmate())
                    self.assertTrue(x['prefix_san'])
                elif motif=="fork":
                    self.assertTrue(b.is_check())
                    self.assertEqual(b.piece_type_at(m.to_square),chess.KNIGHT)
                    self.assertTrue(any(b.piece_type_at(s)==chess.ROOK and b.color_at(s)!=turn for s in b.attacks(m.to_square)))
                elif motif=="pin":
                    knight=next(iter(b.pieces(chess.KNIGHT,not turn)))
                    self.assertTrue(b.is_pinned(not turn,knight))
                elif motif=="skewer":
                    self.assertTrue(b.is_check())
                    king=b.king(not turn);rook=next(iter(b.pieces(chess.ROOK,not turn)))
                    self.assertTrue(chess.BB_SQUARES[king] & chess.between(m.to_square,rook))
                    self.assertTrue(b.is_attacked_by(turn,m.to_square))
                elif motif=="discovery":
                    self.assertTrue(b.is_check())
                    rook=next(iter(b.pieces(chess.ROOK,turn)));queen=next(iter(b.pieces(chess.QUEEN,not turn)))
                    self.assertIn(queen,b.attacks(rook))
                else:self.assertTrue(b.is_checkmate())
                self.assertEqual(attempt(uid,x["solution"])["status"],"solved")
                self.assertEqual(attempt(uid,reveal=True)["status"],"revealed")
    def test_catalog_and_invalid_attempts(self):
        for row in catalog():
            self.assertNotIn("solution",row);self.assertNotIn("arrows",row)
        self.assertEqual(attempt("fork-white","d4d5")["status"],"illegal")
        self.assertEqual(attempt("fork-white","d4f5")["status"],"retry")
        with self.assertRaises(ValueError):attempt("missing",reveal=True)

    def test_opening_move_order_and_alternatives(self):
        italian=CATALOG["opening-italian"];spanish=CATALOG["opening-ruy-lopez"]
        self.assertEqual(italian["fen"],spanish["fen"])
        self.assertEqual(italian["prefix_san"],["e4","e5","Nf3","Nc6"])
        self.assertEqual(attempt("opening-italian","f1b5")["status"],"retry")
        self.assertEqual(attempt("opening-ruy-lopez","f1b5")["san"],"Bb5")
        self.assertEqual(attempt("opening-sicilian","c7c5")["san"],"c5")
