import unittest
from concurrent.futures import Future
from unittest.mock import patch
import chess
import chess.engine
from score_analysis import board_mood,mood_from_scores,analyse,ScoreWorker

class ScoreAnalysisTests(unittest.TestCase):
    def test_board_and_engine_bands(self):
        b=chess.Board()
        self.assertEqual(board_mood(b),"calm")
        for m in ["e2e4","d7d5"]:b.push_uci(m)
        self.assertEqual(board_mood(b),"building")
        score=lambda n:chess.engine.PovScore(chess.engine.Cp(n),chess.WHITE)
        self.assertEqual(mood_from_scores("calm",[score(20),score(10)],chess.WHITE),"calm")
        self.assertEqual(mood_from_scores("calm",[score(50),score(0)],chess.WHITE),"building")
        self.assertEqual(mood_from_scores("building",[score(100),score(0)],chess.WHITE),"tense")
        self.assertEqual(mood_from_scores("calm",[chess.engine.PovScore(chess.engine.Mate(3),chess.WHITE)],chess.WHITE),"tense")
    def test_missing_engine_falls_back(self):
        with patch("score_analysis.engine_path",return_value=None):
            self.assertEqual(analyse(chess.Board()),dict(status="unavailable",mood="calm",source="board"))
    def test_worker_bounded_and_detached(self):
        class Executor:
            def __init__(self):self.calls=[]
            def submit(self,fn,board):
                f=Future();self.calls.append((board,f));return f
        ex=Executor();w=ScoreWorker(executor=ex);b=chess.Board()
        self.assertEqual(w.request("a",b)["status"],"pending")
        b.push_uci("e2e4")
        self.assertEqual(w.request("b",b)["status"],"pending")
        self.assertEqual(len(ex.calls),1)
        self.assertEqual(ex.calls[0][0].fen(),chess.Board().fen())
        ex.calls[0][1].set_result(dict(status="ready",mood="calm",source="engine"))
        self.assertEqual(w.request("b",b)["status"],"pending")
        self.assertEqual(len(ex.calls),2)
        ex.calls[1][1].set_result(dict(status="ready",mood="building",source="engine"))
        self.assertEqual(w.request("b",b),dict(revision="b",status="ready",mood="building",source="engine"))
        self.assertEqual(len(ex.calls),2)
