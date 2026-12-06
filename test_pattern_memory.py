import tempfile
import unittest
from pathlib import Path
from semantic import Game
from session import Session,StaleState
from pattern_memory import build_memory

class MemoryTests(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory();self.addCleanup(folder.cleanup)
        self.s=Session(Path(folder.name)/"game.json")
    def saved(self,seed,finished=True):
        g=Game(seed=seed)
        moves="e2e4 e7e5 d1h5 b8c6 f1c4 g8f6 h5f7".split()
        for m in moves if finished else moves[:-1]:g.move(m)
        return self.s.archive.save(g)
    def test_distinct_records_and_character_identity(self):
        a=self.saved(42);b=self.saved(43);unfinished=self.saved(44,False)
        old=self.s.state();raw=self.s.path.read_bytes()
        result=self.s.pattern_memory(self.s.revision,[a,a,b,unfinished])
        self.assertEqual(result["coverage"]["distinct"],3)
        self.assertEqual(len(result["coverage"]["included"]),2)
        self.assertEqual(result["coverage"]["excluded"],[dict(id=unfinished,reason="Unfinished record")])
        self.assertEqual(result["coverage"]["plies"],14)
        self.assertEqual(result["coverage"]["replayed_plies"],20)
        link=next(r for r in result["relationships"] if r["kind"]=="coordination" and r["source"]["id"]=="f1" and r["target"]["id"]=="d1")
        self.assertEqual(link["records"],2)
        self.assertEqual({e["record_id"] for e in link["examples"]},{a,b})
        self.assertEqual(result,self.s.pattern_memory(self.s.revision,[a,a,b,unfinished]))
        self.assertEqual(self.s.state(),old);self.assertEqual(self.s.path.read_bytes(),raw)
    def test_invalid_and_corrupt_and_stale(self):
        a=self.saved(42);self.s.archive._file(a).write_text("damaged")
        result=build_memory(self.s.archive,[a])
        self.assertFalse(result["coverage"]["included"])
        self.assertEqual(result["coverage"]["excluded"][0]["reason"],"Unreadable or invalid record")
        self.assertEqual(self.s.archive._file(a).read_text(),"damaged")
        for ids in (["../bad"],[a]*11,None):
            with self.assertRaises(ValueError):build_memory(self.s.archive,ids)
        with self.assertRaises(StaleState):self.s.pattern_memory("stale",[])
    def test_limits_and_empty(self):
        from unittest.mock import patch
        a=self.saved(42)
        with patch("pattern_memory.MAX_PLIES_PER_RECORD",6):
            self.assertEqual(build_memory(self.s.archive,[a])["coverage"]["excluded"][0]["reason"],"Replay limit")
        result=build_memory(self.s.archive,[])
        self.assertEqual(result["relationships"],[])
        self.assertTrue(all(p["records"]==0 for p in result["patterns"]))
