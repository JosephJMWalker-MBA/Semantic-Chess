import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import chess
from semantic import Game
from archive import Archive
from pattern_memory import build_memory,identity_at_moments
from relationship_atlas import Atlas

class AtlasTests(unittest.TestCase):
    def game(self,seed,moves):
        g=Game(seed=seed)
        for m in moves.split():g.move(m)
        return g
    def test_finished_memory_capture_and_one_off_links(self):
        with tempfile.TemporaryDirectory() as folder:
            archive=Archive(Path(folder))
            moves="e2e4 e7e5 d1h5 b8c6 f1c4 g8f6 h5f7"
            a=archive.save(self.game(42,moves))
            b=archive.save(self.game(43,moves))
            one=build_memory(archive,[a])["atlas"]
            self.assertEqual(len(one["characters"]),32)
            capture=next(l for l in one["links"].values() if l["kind"]=="capture")
            self.assertEqual((capture["source"]["id"],capture["target"]["id"],capture["records"]),("d1","f7",1))
            event=one["events"][capture["examples"][0]["event_key"]]
            self.assertEqual((event["ply"],event["before"]["f7"],event["after"]["f7"]),(7,"p","Q"))
            self.assertEqual(event["record_id"],a)
            both=build_memory(archive,[a,a,b])["atlas"]
            capture=next(l for l in both["links"].values() if l["kind"]=="capture")
            self.assertEqual((capture["occurrences"],capture["records"]),(2,2))
            self.assertEqual(both,build_memory(archive,[a,a,b])["atlas"])
            with patch("relationship_atlas.MAX_LINKS_PER_CHARACTER",1):
                bounded=build_memory(archive,[a,b])["atlas"]
                self.assertTrue(all(len(c["link_ids"])<=1 for c in bounded["characters"]))
                self.assertTrue(any(c["link_total"]>len(c["link_ids"]) for c in bounded["characters"]))
    def test_pin_semantics(self):
        atlas=Atlas()
        source=atlas.character("f1","B");target=atlas.character("b8","n");king=atlas.character("e8","k")
        evidence=dict(record_id="a",ply=5,kind="pin",pattern_index=0)
        atlas.pattern("pin",0,source,target,evidence)
        atlas.pattern("pin",1,target,king,evidence)
        self.assertEqual({e["kind"] for e in atlas.result()["links"].values()},{"restriction","king_line"})
    def test_promotion_capture_and_en_passant_identity(self):
        for moves,actor,victim,capability,square in [
            ("a2a4 h7h5 a4a5 h5h4 a5a6 h4h3 a6b7 h3g2 b7a8q","a2","a8","Q","a8"),
            ("e2e4 a7a6 e4e5 d7d5 e5d6","e2","d7",None,"d5")]:
            game=self.game(42,moves);atlas=Atlas()
            list(identity_at_moments(game,[],lambda ply,event,board,move,ids:atlas.lifecycle("fixture",ply,event,board,move,ids)))
            result=atlas.result()
            capture=next(e for e in result["links"].values() if e["kind"]=="capture" and e["source"]["id"]==actor and e["target"]["id"]==victim)
            event=result["events"][capture["examples"][0]["event_key"]]
            self.assertEqual(event["capture"]["square"],square)
            if capability:
                c=next(c for c in result["characters"] if c["id"]==actor)
                self.assertEqual(c["promotions"][0]["capability"],capability)
                self.assertEqual(event["promotion"]["character"]["id"],actor)
                self.assertEqual(event["after"]["a8"],"Q")
            else:self.assertNotIn("d5",event["after"])
