import unittest
import chess
from semantic import Game
from journey_rules import POLICY,BRIEFING_ID,quote
from report import build_report

def fixture():
    record=Game(seed=42).record()
    # Use a valid explicit permutation with Ukraine on e4 and Russia on e5.
    for square,code in (("e4","ua"),("e5","ru")):
        previous=next(s for s,v in record["layout"].items() if v==code)
        record["layout"][square],record["layout"][previous]=record["layout"][previous],record["layout"][square]
    record.update(version=2,policy=POLICY,acknowledgments=[])
    return Game.from_record(record)

class JourneyTests(unittest.TestCase):
    def test_standard_unchanged(self):
        g=Game(seed=42);self.assertEqual(g.record()["version"],1);self.assertNotIn("journey",g.state())
        g.move("e2e4");self.assertNotIn("journey",g.history[-1])
    def test_quote_ack_commit_and_replay(self):
        g=fixture();before=g.record()
        q=g.state()["journey"]["quotes"]["e2e4"]
        self.assertEqual((q["travel_seconds"],q["context_seconds"],q["total_seconds"]),(4,15,19))
        for ack in (None,[],["wrong"],[BRIEFING_ID,BRIEFING_ID]):
            with self.assertRaises(ValueError):g.move("e2e4",ack)
            self.assertEqual(g.record(),before)
        g.move("e2e4",[BRIEFING_ID]);self.assertEqual(g.remaining,{"white":281,"black":300})
        g.move("e7e5",[BRIEFING_ID]);self.assertEqual(g.remaining,{"white":281,"black":281})
        self.assertEqual(Game.from_record(g.record()).state(),g.state())
        self.assertEqual(g.undo().remaining,{"white":281,"black":300})
        self.assertEqual(g.at_ply(0).remaining,{"white":300,"black":300})
        self.assertEqual(build_report(g)["journey"]["remaining"],g.remaining)
        for bad in ([],[[],[BRIEFING_ID]]):
            with self.assertRaises(ValueError):Game.from_record(dict(g.record(),acknowledgments=bad))
    def test_budget_loss_is_authoritative(self):
        g=fixture();g.remaining["white"]=19;g.move("e2e4",[BRIEFING_ID])
        self.assertEqual(g.result_info(),("0-1","journey budget exhausted"))
        self.assertEqual(g.state()["legal"],[]);self.assertEqual(g.state()["journey"]["quotes"],{})
        with self.assertRaises(ValueError):g.move("e7e5",[BRIEFING_ID])
    def test_castle_two_legs_and_knight_distance(self):
        g=fixture()
        self.assertEqual(quote(g.board,chess.Move.from_uci("g1f3"),g.locations)["travel_seconds"],6)
        board=chess.Board("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
        q=quote(board,chess.Move.from_uci("e1c1"),g.locations)
        self.assertEqual(q["travel_seconds"],10);self.assertEqual(len(q["legs"]),2)
    def test_mode_transitions(self):
        g=fixture()
        self.assertEqual(g.fresh_layout("human","standard",mode="standard").record()["version"],1)
        self.assertEqual(g.fresh_layout("human","standard").remaining,g.remaining)
        with self.assertRaises(ValueError):Game(seed=42,mode=POLICY,opponent="stockfish")

    def test_context_locations_are_independent_of_legal_moves_and_replay(self):
        g=fixture()
        expected=[("e4","ua"),("e5","ru")]
        self.assertEqual([(x["square"],x["code"]) for x in g.state()["journey"]["conflict_locations"]],expected)
        g.move("e2e4",[BRIEFING_ID])
        self.assertEqual(g.state()["journey"]["conflict_locations"],g.at_ply(0).state()["journey"]["conflict_locations"])
        self.assertEqual(Game.from_record(g.record()).journey_state()["conflict_locations"],g.journey_state()["conflict_locations"])
