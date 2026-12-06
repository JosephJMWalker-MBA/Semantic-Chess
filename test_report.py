import tempfile
import unittest
from pathlib import Path
from semantic import Game
from session import Session, StaleState
from report import build_report

class ReportTests(unittest.TestCase):
    def game(self,*moves):
        g=Game(seed=42)
        for move in moves:
            g.move(move)
        return g

    def test_empty_and_capture(self):
        empty=build_report(self.game())
        self.assertEqual(empty["material_timeline"],[dict(ply=0,white=39,black=39,balance=0)])
        self.assertEqual(empty["sides"]["white"]["distinct_destinations"],0)
        g=self.game("e2e4","d7d5","e4d5")
        before=g.record()
        r=build_report(g)
        self.assertEqual(r["sides"]["white"]["captures"],1)
        self.assertEqual(r["sides"]["white"]["distinct_destinations"],2)
        self.assertEqual(r["sides"]["white"]["characters_moved"],1)
        self.assertEqual(r["sides"]["black"]["active_characters"],15)
        self.assertEqual(r["material_timeline"][-1]["balance"],1)
        self.assertEqual(r,build_report(Game.from_record(before)))
        self.assertEqual(g.record(),before)

    def test_castling_and_development(self):
        g=self.game("e2e4","e7e5","g1f3","b8c6","f1c4","g8f6","e1g1")
        w=build_report(g)["sides"]["white"]
        self.assertEqual(w["castles"],1)
        self.assertEqual(w["journeys"],5)
        self.assertEqual(w["plies"],4)
        self.assertEqual(w["characters_moved"],5)
        self.assertEqual(w["minor_developed"],2)
        self.assertEqual(w["distinct_destinations"],5)

    def test_promotion_and_material(self):
        g=self.game("a2a4","h7h5","a4a5","h5h4","a5a6","h4h3","a6b7","h3g2","b7a8q")
        r=build_report(g)
        p=r["promotions"][0]
        self.assertEqual((p["id"],p["name"],p["capability"]),("a2","Alice","queen"))
        self.assertEqual(r["sides"]["white"]["promotions"],1)
        self.assertEqual(r["material_timeline"][-1]["white"],46)
        self.assertEqual(r["material_timeline"][-1]["black"],33)

    def test_checkmate(self):
        r=build_report(self.game("f2f3","e7e5","g2g4","d8h4"))
        self.assertEqual(r["result"],"0-1")
        self.assertEqual(r["termination"],"checkmate")
        self.assertEqual(r["sides"]["black"]["checks"],1)

    def test_archived_report_does_not_change_current_game(self):
        with tempfile.TemporaryDirectory() as directory:
            s=Session(Path(directory)/"game.json")
            s.replace_game(s.revision,lambda _:self.game("e2e4"))
            uid=s.archive_current(s.revision)["id"]
            s.replace_game(s.revision,lambda _:self.game())
            before=s.state()
            raw=s.path.read_bytes()
            self.assertEqual(s.report(s.revision,uid)["plies"],1)
            self.assertEqual(s.report(s.revision)["plies"],0)
            self.assertEqual(s.state(),before)
            self.assertEqual(s.path.read_bytes(),raw)
            with self.assertRaises(StaleState):
                s.report("stale",uid)

    def test_finished_record_links_and_no_live_coaching(self):
        from academy import CATALOG
        g=self.game("f2f3","e7e5","g2g4")
        self.assertFalse(build_report(g)["study_recommendations"]["eligible"])
        g.move("d8h4")
        before=g.record();r=build_report(g)["study_recommendations"]
        self.assertTrue(r["eligible"])
        self.assertEqual([(x["id"],x["ply"]) for x in r["items"]],[("conversion-full-board",4)])
        self.assertTrue(all(x["id"] in CATALOG for x in r["items"]))
        self.assertEqual(build_report(Game.from_record(before))["study_recommendations"],r)
        self.assertEqual(g.record(),before)
    def test_opening_targets_and_transpositions(self):
        from academy import CATALOG
        from study_recommendations import OPENINGS,STRUCTURES,targets,position_key
        import chess
        for uid,label,path in OPENINGS+STRUCTURES:
            self.assertIn(uid,CATALOG)
            b=chess.Board()
            for uci in path.split():b.push_uci(uci)
            self.assertEqual(targets([(uid,label,path)])[position_key(b)],(uid,label))
            if uid.startswith("structure-"):self.assertEqual(position_key(b),position_key(chess.Board(CATALOG[uid]["fen"])))
        b=chess.Board()
        for uci in "d2d4 d7d5 e2e4 e7e6 e4e5".split():b.push_uci(uci)
        self.assertEqual(targets(STRUCTURES)[position_key(b)][0],"structure-french-chain")
