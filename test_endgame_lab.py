import unittest
import chess
from academy import CATALOG,attempt
from endgame_lab import promotion_choices,opposition

class EndgameTests(unittest.TestCase):
    def test_opposition(self):
        uid="endgame-opposition";b=chess.Board(CATALOG[uid]["fen"])
        for m in b.legal_moves:
            trial=b.copy();trial.push(m)
            expected=m.uci()=="e3e4"
            self.assertEqual(attempt(uid,m.uci())["status"]=="solved",expected)
            if expected:self.assertTrue(opposition(trial,chess.WHITE))
    def test_escort_both_colors(self):
        for side,key,reply,prefix in [("white","a6a7","h8h7","a7a8"),("black","a3a2","h1h2","a2a1")]:
            uid="endgame-escort-"+side;b=chess.Board(CATALOG[uid]["fen"])
            root=attempt(uid,key)
            self.assertEqual(root["status"],"continue")
            b.push_uci(key)
            self.assertEqual([m.uci() for m in b.legal_moves],[reply])
            b.push_uci(reply)
            self.assertEqual(set(promotion_choices(b)),{prefix+"q",prefix+"r"})
            self.assertEqual(root["pieces"],{chess.square_name(s):p.symbol() for s,p in b.piece_map().items()})
            for m in b.legal_moves:
                result=attempt(uid,m.uci(),step=1)
                self.assertEqual(result["status"]=="solved",m.uci() in {prefix+"q",prefix+"r"})
            self.assertEqual(attempt(uid,reveal=True,step=1)["status"],"revealed")
            with self.assertRaises(ValueError):attempt(uid,reveal=True,step=2)
    def test_underpromotion(self):
        uid="endgame-underpromotion"
        q=attempt(uid,"c7c8q");self.assertEqual(q["status"],"retry");self.assertTrue(q["endgame_report"]["stalemate"])
        for piece in "bn":self.assertTrue(attempt(uid,"c7c8"+piece)["endgame_report"]["insufficient_material"])
        r=attempt(uid,"c7c8r");self.assertEqual(r["status"],"solved")
        self.assertEqual(r["endgame_report"]["promotion"],"rook")
        self.assertGreater(r["endgame_report"]["legal_replies"],0)
        self.assertNotIn("pieces",q)
