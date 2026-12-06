import unittest
import chess
from academy import CATALOG,attempt
from coordination_lab import roles,quiet_mates

class CoordinationTests(unittest.TestCase):
    def test_complementary_mates(self):
        for kind,move,checker,support in [("arabian","a7h7","h7","f6"),("opera","d1d8","d8","g5")]:
            uid="coordination-"+kind;b=chess.Board(CATALOG[uid]["fen"])
            r=attempt(uid,move);self.assertEqual(r["status"],"solved")
            b.push_uci(move);self.assertTrue(b.is_checkmate())
            evidence=r["coordination_report"]
            self.assertEqual(evidence["legal_replies"],0)
            self.assertEqual(evidence["checkers"][0]["square"],checker)
            self.assertIn(support,[p["square"] for p in evidence["checkers"][0]["support"]])
            self.assertEqual(roles(b)["adjacent"],evidence["adjacent"])
            with self.assertRaises(ValueError):attempt(uid,reveal=True,step=1)
    def test_ladder_all_defenses(self):
        uid="coordination-ladder";x=CATALOG[uid];b=chess.Board(x["fen"])
        root=attempt(uid,"a5a7");self.assertEqual(root["status"],"continue")
        b.push_uci("a5a7")
        self.assertEqual({m.uci() for m in b.legal_moves},{"h7g8","h7h8"})
        for step,branch in enumerate(x["defenses"],1):
            trial=b.copy();trial.push_uci(branch["reply"])
            self.assertIn("b6b8",quiet_mates(trial,"b6"))
            for m in trial.legal_moves:
                response=attempt(uid,m.uci(),step=step)
                expected=trial.copy();expected.push(m)
                self.assertEqual(response["status"] in ("branch-complete","solved"),
                    expected.is_checkmate() and m.from_square==chess.B6 and not trial.is_capture(m))
            response=attempt(uid,"b6b8",step=step)
            self.assertEqual(response["status"],"branch-complete" if step==1 else "solved")
            self.assertEqual(response["coordination_report"]["branch_done"],step)
            self.assertEqual(len(response["pieces"]),4)
        with self.assertRaises(ValueError):attempt(uid,reveal=True,step=3)
