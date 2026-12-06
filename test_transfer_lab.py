import unittest
import chess
from academy import CATALOG
from transfer_lab import candidates,practice,MOTIFS

class TransferTests(unittest.TestCase):
    def test_all_supported_categories_and_distinct_positions(self):
        source=chess.Board()
        for motif in MOTIFS:
            pool=candidates(CATALOG,source,motif,"transfer","fixture")
            self.assertTrue(pool,motif)
            for i,(uid,kind,lesson) in enumerate(pool):
                self.assertEqual(kind,motif)
                out=practice(CATALOG,source,motif,"transfer","fixture",i,"attempt",lesson["solution"])
                self.assertEqual(out["status"],"transferred")
                self.assertEqual(out["study_id"],uid)
        lesson=CATALOG["fork-white"]
        source=chess.Board(lesson["fen"])
        ids={uid for uid,_,_ in candidates(CATALOG,source,"fork","transfer","fixture")}
        self.assertNotIn("fork-white",ids);self.assertNotIn("fork-black",ids)
    def test_mixed_pool_and_no_reference_leak(self):
        pool=candidates(CATALOG,chess.Board(),"fork","mixed-transfer","fixture")
        self.assertEqual({kind for _,kind,_ in pool},set(MOTIFS))
        self.assertEqual(pool,candidates(CATALOG,chess.Board(),"fork","mixed-transfer","fixture"))
        out=practice(CATALOG,chess.Board(),"fork","mixed-transfer","fixture",0,"open")
        for key in ("study_id","reference","cue","matched_motif","goal","kind"):
            self.assertNotIn(key,out)
