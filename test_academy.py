import unittest
import chess
from academy import CATALOG,catalog,attempt

class AcademyTests(unittest.TestCase):
    def test_valid_motifs_both_colors(self):
        self.assertEqual(len(CATALOG),65)
        for uid,x in CATALOG.items():
            with self.subTest(uid=uid):
                b=chess.Board(x["fen"]);m=chess.Move.from_uci(x["solution"])
                self.assertTrue(b.is_valid());self.assertIn(m,b.legal_moves)
                turn=b.turn;b.push(m);motif=x["motif"]
                if "coordination_kind" in x:
                    self.assertIn(attempt(uid,x["solution"])["status"],("solved","continue"))
                    continue
                if "endgame_kind" in x:
                    self.assertTrue(attempt(uid,x["solution"])["endgame_report"]["met"])
                    continue
                if "conversion_kind" in x:
                    self.assertTrue(attempt(uid,x["solution"])["conversion_report"]["met"])
                    continue
                if "investment_kind" in x:
                    self.assertTrue(attempt(uid,x["solution"])["investment_report"]["met"])
                    continue
                if "priority_kind" in x:
                    self.assertTrue(attempt(uid,x["solution"],priority=x["priorities"][0]["id"])["priority_report"]["met"])
                    continue
                if "decision_kind" in x:
                    self.assertTrue(attempt(uid,x["solution"])["decision"]["met"])
                    continue
                if "objective" in x:
                    self.assertTrue(attempt(uid,x["solution"])["objective"]["met"])
                    continue
                if "branches" in x:
                    self.assertEqual(len(x["branches"]),2)
                    continue
                if "steps" in x:
                    self.assertGreater(len(x["steps"]),1)
                    continue
                if x['course'] in ('opening','structure'):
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
    def test_relationship_comparison_only_after_accepted_or_revealed_tactical_study(self):
        from pattern_observatory import observations,piece_map
        for uid,lesson in CATALOG.items():
            if lesson["course"]!="tactics":continue
            with self.subTest(uid=uid):
                b=chess.Board(lesson["fen"]);m=chess.Move.from_uci(lesson["solution"])
                after=b.copy();after.push(m)
                expected=observations(b,after,m)
                for reveal in (False,True):
                    result=attempt(uid,None if reveal else m.uci(),reveal=reveal)
                    study=result.get("relationship_study")
                    if not expected:
                        self.assertIsNone(study);continue
                    self.assertEqual(study["before"],piece_map(b))
                    self.assertEqual(study["after"],piece_map(after))
                    self.assertEqual(study["patterns"],expected)
                    self.assertEqual(study["side"],lesson["side"])
                    self.assertEqual(study["move"],m.uci())
        self.assertNotIn("relationship_study",attempt("fork-white","d4f5"))
        self.assertNotIn("relationship_study",attempt("fork-white","d4d5"))
        self.assertNotIn("relationship_study",attempt("opening-italian","f1c4"))
        self.assertTrue(all("relationship_study" not in x for x in catalog()))
        pin=attempt("pin-white",reveal=True)["relationship_study"]["patterns"]
        self.assertTrue(any(p["kind"]=="pin" and p["edges"]==[["b5","c6"],["c6","e8"]] for p in pin))

    def test_guided_wonder_existing_studies(self):
        for uid in ("fork-white","coordination-arabian","discovery-white","decision-outpost-guard","priority-knight-posts"):
            x=CATALOG[uid]
            args={"priority":"center"} if uid=="priority-knight-posts" else {}
            self.assertEqual(attempt(uid,x["solution"],**args)["status"],"solved")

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

    def test_sequences_and_trap(self):
        for uid,x in CATALOG.items():
            if "steps" not in x:continue
            b=chess.Board(x["fen"])
            for i,(move,reply,_,_) in enumerate(x["steps"]):
                with self.subTest(uid=uid,step=i):
                    answer=attempt(uid,move,step=i)
                    b.push_uci(move)
                    if reply:b.push_uci(reply)
                    self.assertEqual(answer["pieces"],{chess.square_name(s):p.symbol() for s,p in b.piece_map().items()})
                    self.assertEqual(answer["status"],"continue" if i<len(x["steps"])-1 else "solved")
                    self.assertEqual(attempt(uid,reveal=True,step=i)["pieces"],answer["pieces"])
        mate="sequence-backrank-deflection"
        self.assertEqual(attempt(mate,"e7e8")["reply_san"],"Rxe8")
        self.assertTrue(attempt(mate,"e1e8",step=1)["checkmate"])
        trap=attempt("sequence-scholars-defense","g8f6")
        self.assertEqual(trap["status"],"trap");self.assertTrue(trap["checkmate"])
        self.assertEqual(trap["line"],["Nf6","Qxf7#"])
        for step in (-1,2,True,"0"):
            with self.assertRaises(ValueError):attempt(mate,reveal=True,step=step)

    def test_all_literal_fen_widths_and_corrected_skewer(self):
        from academy import LESSONS,VARIANTS,SEQUENCES
        fens=[x[2] for x in LESSONS+VARIANTS]+[x[4] for x in SEQUENCES if x[4]]
        self.assertEqual(len(fens),13)
        for fen in fens:
            ranks=fen.split()[0].split("/")
            self.assertEqual(len(ranks),8,fen)
            for rank in ranks:self.assertEqual(sum(int(c) if c.isdigit() else 1 for c in rank),8,fen)
        result=attempt("skewer-alternate-white","a4d4")
        self.assertEqual(result["status"],"solved")
        self.assertEqual(result["pieces"]["d4"],"R")
        self.assertEqual(result["pieces"]["d6"],"k")
        self.assertEqual(result["pieces"]["d8"],"r")

    def test_structure_transpositions_and_plans(self):
        from academy import STRUCTURES,replay_prefix,position_key
        self.assertEqual(len(STRUCTURES),4)
        for uid,title,prefix,alternate,move,*_ in STRUCTURES:
            with self.subTest(uid=uid):
                b,san=replay_prefix(prefix)
                self.assertEqual(CATALOG["structure-"+uid]["prefix_san"],san)
                if alternate:
                    other,other_san=replay_prefix(alternate)
                    self.assertNotEqual(san,other_san)
                    self.assertEqual(position_key(b),position_key(other))
                answer=attempt("structure-"+uid,move)
                self.assertEqual(answer["status"],"solved")
        b,_=replay_prefix(STRUCTURES[3][2])
        self.assertEqual(b.piece_at(chess.D4),chess.Piece(chess.PAWN,chess.WHITE))
        self.assertFalse(b.pieces(chess.PAWN,chess.WHITE)&chess.SquareSet(chess.BB_FILE_C|chess.BB_FILE_E))

    def test_exhaustive_defense_proof_both_colors(self):
        from academy import mate_two_proof,immediate_mates
        for side in ("white","black"):
            uid="branch-quiet-mate-"+side;x=CATALOG[uid]
            b=chess.Board(x["fen"]);key=chess.Move.from_uci(x["solution"])
            self.assertEqual(immediate_mates(b),[])
            self.assertEqual([m.uci() for m in b.legal_moves if mate_two_proof(b,m)],[key.uci()])
            root=attempt(uid,key.uci())
            self.assertEqual(root["status"],"continue")
            self.assertEqual(root["branch_total"],2)
            b.push(key)
            self.assertEqual({m.uci() for m in b.legal_moves},{r["reply"] for r in x["branches"]})
            for i,branch in enumerate(x["branches"],1):
                trial=b.copy();trial.push_uci(branch["reply"])
                self.assertEqual(branch["mates"],immediate_mates(trial))
                for move in branch["mates"]:
                    answer=attempt(uid,move,step=i)
                    self.assertTrue(answer["checkmate"])
                    self.assertEqual(answer["status"],"branch-complete" if i==1 else "solved")
                    self.assertEqual(answer["branch_done"],i)
                if i==1:
                    after=b.copy();after.push_uci(x["branches"][1]["reply"])
                    self.assertEqual(answer["next_pieces"],{chess.square_name(s):p.symbol() for s,p in after.piece_map().items()})
            self.assertEqual(attempt(uid,reveal=True,step=2)["status"],"revealed")
            with self.assertRaises(ValueError):attempt(uid,reveal=True,step=3)
        x=CATALOG["branch-quiet-mate-white"]
        self.assertEqual(x["solution"],"b6g1")
        self.assertEqual([(r["reply"],r["mates"]) for r in x["branches"]],[("h6h5",["g1g5"]),("h6h7",["g1g7"])])
