import unittest
import chess
from semantic import Game

class AllegianceTests(unittest.TestCase):
    def test_black_opening_and_undo(self):
        g=Game(seed=42,opponent="stockfish",human_side="black")
        self.assertTrue(g.computer_due())
        self.assertFalse(g.state()["can_undo"])
        g.move("e2e4")
        self.assertFalse(g.computer_due())
        self.assertFalse(g.state()["can_undo"])
        with self.assertRaises(ValueError):
            g.undo()
        g.move("e7e5")
        self.assertTrue(g.computer_due())
        self.assertEqual(len(g.undo().history),1)
        g.move("g1f3")
        self.assertFalse(g.computer_due())
        previous=g.undo()
        self.assertEqual([e["uci"] for e in previous.history],["e2e4"])
        self.assertEqual(previous.human_side,"black")
        self.assertEqual(previous.locations,g.locations)
        self.assertIn('[White "Stockfish"]',g.pgn())

    def test_legacy_save(self):
        g=Game(seed=42,opponent="stockfish")
        r=g.record()
        del r["human_side"]
        self.assertEqual(Game.from_record(r).state(),g.state())

    def test_exact_layout_change_side(self):
        g=Game(seed=42)
        next_game=g.fresh_layout("stockfish","casual","black")
        self.assertEqual(next_game.locations,g.locations)
        self.assertTrue(next_game.computer_due())
        self.assertEqual(next_game.record()["human_side"],"black")
        self.assertEqual(next_game.at_ply(0).human_side,"black")

    def test_invalid_side(self):
        with self.assertRaises(ValueError):
            Game(human_side="other")

    def test_local_two_players_never_computer_due(self):
        g=Game(seed=42, human_side="black")
        self.assertFalse(g.computer_due())
        g.move("e2e4")
        self.assertFalse(g.computer_due())
        self.assertTrue(g.state()["can_undo"])
