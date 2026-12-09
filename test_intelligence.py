import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
import chess
import chess.engine
from session import Session,StaleState
from semantic import Game
from intelligence import classify,completed_depth

class IntelligenceTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.s=Session(Path(tmp.name)/"session.json")
    def new(self):
        return self.s.replace_game(self.s.revision,lambda _:Game(seed=3,opponent="stockfish"),intelligence=True)
    def move(self,uci):
        def op(g):g.move(uci);return g
        self.s.transact(self.s.revision,op)
    def test_budget_and_revision(self):
        with self.assertRaises(ValueError):self.s.intelligence_scan(self.s.revision)
        self.new();before=self.s.path.read_bytes()
        with patch("intelligence.analyze",return_value={"test":True}) as engine:
            result=self.s.intelligence_scan(self.s.revision)
            self.assertEqual(result["remaining"],2)
            self.assertEqual(self.s.intelligence_scan(self.s.revision),result)
            self.assertEqual(engine.call_count,1);self.assertEqual(before,self.s.path.read_bytes())
            self.move("e2e4")
            with self.assertRaises(ValueError):self.s.intelligence_scan(self.s.revision)
            self.move("e7e5")
            self.assertEqual(self.s.intelligence_scan(self.s.revision)["remaining"],1)
            self.move("g1f3");self.move("b8c6")
            self.assertEqual(self.s.intelligence_scan(self.s.revision)["remaining"],0)
            self.s.transact(self.s.revision,lambda g:g.undo())
            with self.assertRaises(ValueError):self.s.intelligence_scan(self.s.revision)
            self.assertEqual(engine.call_count,3)
        self.assertIsNone(Session(self.s.path).intelligence)
        self.new();self.assertEqual(self.s.intelligence_status()["remaining"],3)
    def test_failed_scan_and_load(self):
        self.new()
        with patch("intelligence.analyze",side_effect=ValueError("unavailable")):
            with self.assertRaises(ValueError):self.s.intelligence_scan(self.s.revision)
        self.assertEqual(self.s.intelligence_status()["remaining"],3)
        with self.assertRaises(StaleState):self.s.intelligence_scan("stale")
        self.s.replace_game(self.s.revision,lambda g:g)
        self.assertFalse(self.s.intelligence_status()["enabled"])
        with self.assertRaises(ValueError):self.s.replace_game(self.s.revision,lambda _:Game(),intelligence=True)
    def test_complete_comparable_scores(self):
        b=chess.Board();moves=list(b.legal_moves)
        rows=[dict(pv=[m],depth=6,score=chess.engine.PovScore(chess.engine.Cp(100 if i==0 else -150),b.turn)) for i,m in enumerate(moves)]
        out=classify(b,rows);self.assertTrue(out["critical"]);self.assertEqual(out["best"]["uci"],moves[0].uci())
        self.assertEqual(sum(m["label"]=="blunder" for m in out["moves"]),len(moves)-1)
        with self.assertRaises(ValueError):classify(b,rows[:-1])
        rows[-1]["depth"]=5
        with self.assertRaises(ValueError):classify(b,rows)
        rows[-1]['depth']=6
        partial=[dict(rows[0],depth=7)]
        self.assertEqual(classify(b,completed_depth(b,rows+partial))['depth'],6)
    def test_mate_and_black_perspective(self):
        b=chess.Board();b.push_uci('e2e4');moves=list(b.legal_moves)
        scores=[chess.engine.Mate(2),chess.engine.Mate(-3)]+[chess.engine.Cp(0)]*(len(moves)-2)
        rows=[dict(pv=[m],depth=6,score=chess.engine.PovScore(score,chess.BLACK)) for m,score in zip(moves,scores)]
        out=classify(b,rows)
        self.assertEqual(out['best']['uci'],moves[0].uci());self.assertEqual(out['best']['mate'],2)
        self.assertEqual(next(x for x in out['moves'] if x['uci']==moves[1].uci())['label'],'blunder')
        self.assertEqual(next(x for x in out['moves'] if x['uci']==moves[2].uci())['label'],'missed-mate')
