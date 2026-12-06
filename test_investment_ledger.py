import unittest
import chess
from semantic import Game
from investment_ledger import build_ledger
from report import build_report
import journey_rules as jr
import decision_clock as dc

class LedgerTests(unittest.TestCase):
    def play(self,g,*moves):
        for uci in moves:
            ack=jr.quote(g.board,chess.Move.from_uci(uci),g.locations)["acknowledgments"] if g.remaining is not None else None
            g.move(uci,ack,elapsed_ms=1000 if g.decision is not None else None)
        return g
    def row(self,g,uid):
        return next(r for r in build_ledger(g)["characters"] if r["id"]==uid)
    def test_standard_capture_replay_and_review(self):
        g=self.play(Game(seed=42),"e2e4","d7d5","e4d5")
        record=g.record();ledger=build_ledger(g)
        eva=self.row(g,"e2");sam=self.row(g,"d7")
        self.assertEqual((eva["journeys"],eva["grid_units"],eva["distinct_arrivals"],eva["distinct_locations"],eva["captures"]),(2,4,2,3,1))
        self.assertIsNone(eva["assessed_total_seconds"])
        self.assertEqual((sam["active"],sam["captured_at_ply"],sam["captured_by_id"]),(False,3,"e2"))
        self.assertEqual(sam["journeys"],1)
        self.assertEqual(build_ledger(Game.from_record(record)),ledger)
        self.assertEqual(build_ledger(g.at_ply(2)),build_ledger(g.undo()))
        self.assertTrue(self.row(g.at_ply(2),"d7")["active"])
        self.assertEqual(build_report(g)["investment_ledger"],ledger)
        self.assertEqual(g.record(),record)
    def test_revisit_start_and_en_passant(self):
        g=self.play(Game(seed=42),"g1f3","g8f6","f3g1","f6g8")
        row=self.row(g,"g1")
        self.assertEqual((row["journeys"],row["distinct_arrivals"],row["distinct_locations"],row["grid_units"]),(2,2,2,6))
        g=self.play(Game(seed=42),"e2e4","a7a6","e4e5","d7d5","e5d6")
        self.assertEqual(self.row(g,"d7")["captured_by_id"],"e2")
        self.assertEqual(self.row(g,"d7")["captured_at_ply"],5)
    def test_castling_and_context_assessment(self):
        g=Game(seed=42,mode=jr.POLICY)
        # Fixed valid permutation places the context arrival on the rook destination.
        src=next(s for s,v in g.locations.items() if v["code"]=="ua")
        g.locations[src],g.locations[chess.F1]=g.locations[chess.F1],g.locations[src]
        self.play(g,"e2e4","e7e5","g1f3","b8c6","f1c4","g8f6","e1g1")
        king=self.row(g,"e1");rook=self.row(g,"h1")
        self.assertEqual((king["journeys"],king["assessed_travel_seconds"]),(1,4))
        self.assertEqual((rook["journeys"],rook["assessed_travel_seconds"],rook["assessed_context_seconds"],rook["context_arrivals"]),(1,4,15,1))
        ledger=build_ledger(g);w=ledger["sides"]["white"]
        self.assertEqual(w["charged_seconds"],jr.INITIAL_SECONDS-g.remaining["white"])
        self.assertEqual(w["charged_seconds"],w["assessed_seconds"])
        self.assertEqual(w["uncharged_seconds"],0)
        self.assertEqual(build_ledger(Game.from_record(g.record())),ledger)
    def test_promotion_keeps_identity_and_cost(self):
        g=self.play(Game(seed=42,mode=jr.POLICY),"a2a4","h7h5","a4a5","h5h4","a5a6","h4h3","a6b7","h3g2","b7a8q")
        row=self.row(g,"a2")
        self.assertEqual((row["name"],row["capability"],row["promotion_at_ply"],row["journeys"],row["captures"]),("Alice","queen",9,5,2))
        self.assertGreater(row["assessed_total_seconds"],0)
        self.assertEqual(build_ledger(Game.from_record(g.record())),build_ledger(g))
    def test_clamped_charge_not_allocated_to_characters(self):
        # Bounded terminal-charge fixture; the prior balance is intentionally reduced.
        g=Game(seed=42,mode=jr.POLICY);g.remaining["white"]=1
        self.play(g,"e2e4")
        ledger=build_ledger(g);w=ledger["sides"]["white"]
        self.assertEqual(w["charged_seconds"],1)
        self.assertEqual(w["assessed_seconds"],self.row(g,"e2")["assessed_total_seconds"])
        self.assertEqual(w["uncharged_seconds"],w["assessed_seconds"]-1)
        self.assertNotIn("charged_seconds",self.row(g,"e2"))
    def test_classical_decision_time_not_allocated(self):
        g=Game(seed=42,mode=dc.POLICY);g.start_clock(1000)
        m=chess.Move.from_uci("e2e4")
        g.commit_move(m.uci(),jr.quote(g.board,m,g.locations)["acknowledgments"],2000)
        ledger=build_ledger(g)
        self.assertEqual(ledger,build_ledger(Game.from_record(g.record())))
        self.assertEqual(ledger["sides"]["white"]["charged_seconds"],jr.INITIAL_SECONDS-g.remaining["white"])
        self.assertNotIn("decision_ms",self.row(g,"e2"))
