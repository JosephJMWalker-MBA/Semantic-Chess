import unittest
import chess
from semantic import Game
from report import build_report
from pattern_observatory import observations,observe

class PatternTests(unittest.TestCase):
    def motifs(self,fen,uci):
        before=chess.Board(fen)
        move=chess.Move.from_uci(uci)
        self.assertIn(move,before.legal_moves)
        after=before.copy();after.push(move)
        return observations(before,after,move)
    def test_authored_motifs_and_mirrors(self):
        from academy import CATALOG
        for side in ("white","black"):
            for study,kind in (("fork","fork"),("pin","pin"),("discovery","discovery")):
                lesson=CATALOG[study+"-"+side]
                found=self.motifs(lesson["fen"],lesson["solution"])
                self.assertTrue(any(p["kind"]==kind and p["study_id"]==lesson["id"] for p in found),found)
    def test_no_relabel_of_existing_pin(self):
        found=self.motifs("4k3/8/4n3/8/4R3/8/8/K7 w - - 0 1","a1b1")
        self.assertFalse(any(p["kind"]=="pin" for p in found))
    def test_finished_replay_and_no_mutation(self):
        g=Game(seed=42)
        for uci in "e2e4 e7e5 d1h5 b8c6 f1c4 g8f6".split():g.move(uci)
        self.assertEqual(observe(g)["items"],[])
        self.assertFalse(observe(g)["eligible"])
        g.move("h5f7")
        record=g.record()
        report=build_report(g)
        observed=report["pattern_observatory"]
        self.assertTrue(observed["eligible"])
        moment=next(m for m in observed["items"] if m["ply"]==7)
        self.assertEqual(moment["before"]["h5"],"Q")
        self.assertEqual(moment["after"]["f7"],"Q")
        self.assertTrue(any(p["kind"]=="coordination" and ["c4","f7"] in p["edges"] for p in moment["patterns"]))
        self.assertEqual(observe(Game.from_record(record)),observed)
        self.assertEqual(g.record(),record)
        self.assertEqual(report["version"],4)
    def test_catalog_links(self):
        from academy import CATALOG
        g=Game(seed=42)
        for uci in "e2e4 e7e5 d1h5 b8c6 f1c4 g8f6 h5f7".split():g.move(uci)
        self.assertTrue(all(i["id"] in CATALOG for i in build_report(g)["study_recommendations"]["items"]))
