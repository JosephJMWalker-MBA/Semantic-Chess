import tempfile
from pathlib import Path
import unittest
import chess
from semantic import Game
from session import Session, StaleState

class ReviewTests(unittest.TestCase):
    def test_review_keeps_live_game_and_capture_identity(self):
        g=Game(seed=42)
        for m in ("e2e4","d7d5","e4d5"):
            g.move(m)
        original=g.record()
        past=g.at_ply(2)
        self.assertEqual(past.locations,g.locations)
        self.assertEqual(past.ids[chess.D5]["name"],"Sam")
        sam=next(p for p in g.roster() if p["name"]=="Sam")
        eva=next(p for p in g.roster() if p["name"]=="Eva")
        self.assertFalse(sam["active"])
        self.assertEqual(sam["captured_by"],"Eva")
        self.assertEqual(eva["captures"],1)
        self.assertEqual(len(eva["journey"]),3)
        self.assertEqual(g.record(),original)

    def test_castle_and_roster(self):
        g=Game(seed=42)
        for m in ("e2e4","e7e5","g1f3","b8c6","f1c4","g8f6","e1g1"):
            g.move(m)
        leo=next(p for p in g.roster() if p["name"]=="Leo")
        self.assertEqual(leo["square"],"f1")
        self.assertEqual(leo["moves"],1)
        self.assertEqual(len(g.roster()),32)

    def test_review_bounds_and_exact_layout(self):
        g=Game(seed=42)
        for ply in (-1,1,True,"0"):
            with self.assertRaises(ValueError):
                g.at_ply(ply)
        a,b=chess.A1,chess.A2
        g.locations[a],g.locations[b]=g.locations[b],g.locations[a]
        self.assertEqual(g.fresh_layout("human","casual").locations,g.locations)
        self.assertEqual(g.at_ply(0).locations,g.locations)

    def test_session_review_does_not_write(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"game.json"
            s=Session(path)
            rev=s.revision
            data=path.read_bytes()
            self.assertEqual(s.review(rev,0)["review_ply"],0)
            self.assertEqual(s.revision,rev)
            self.assertEqual(path.read_bytes(),data)
            with self.assertRaises(StaleState):
                s.review("stale",0)
