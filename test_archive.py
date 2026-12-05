import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from semantic import Game
from session import Session, StaleState

class ArchiveTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.s=Session(Path(d.name)/"session.json")
        self.s.transact(self.s.revision,self.play)
    @staticmethod
    def play(g):
        for m in ("e2e4","d7d5","e4d5"):
            g.move(m)
        return g

    def test_snapshot_deduplicated_and_exact(self):
        rev=self.s.revision
        one=self.s.archive_current(rev)
        two=self.s.archive_current(rev)
        self.assertEqual(one["id"],two["id"])
        self.assertEqual(len(two["entries"]),1)
        self.assertEqual(self.s.revision,rev)
        self.assertEqual(self.s.archive.read(one["id"]).state(),self.s.game.state())

    def test_replace_archives_outgoing_and_restore(self):
        old=self.s.game.state()
        self.s.replace_game(self.s.revision,lambda _:Game(seed=10))
        uid=self.s.archive.listing()["entries"][0]["id"]
        self.s.replace_game(self.s.revision,lambda _:self.s.archive.read(uid))
        self.assertEqual(self.s.game.state(),old)

    def test_invalid_import_preserves_live_and_archive(self):
        old=self.s.state()
        record=self.s.game.record()
        record["moves"].append("e2e8")
        with self.assertRaises(ValueError):
            self.s.replace_game(self.s.revision,lambda _:Game.from_record(record))
        self.assertEqual(self.s.state(),old)
        self.assertEqual(self.s.archive.listing()["entries"],[])

    def test_failed_archive_blocks_replacement(self):
        old=self.s.state()
        with patch.object(self.s.archive,"save",side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                self.s.replace_game(self.s.revision,lambda _:Game(seed=10))
        self.assertEqual(self.s.state(),old)

    def test_stale_and_traversal(self):
        with self.assertRaises(StaleState):
            self.s.archive_current("stale")
        with self.assertRaises(ValueError):
            self.s.archive.read("../session")

    def test_corruption_preserved(self):
        uid=self.s.archive_current(self.s.revision)["id"]
        path=self.s.archive._file(uid)
        path.write_text("damaged")
        with self.assertRaises(ValueError):
            self.s.archive.read(uid)
        with self.assertRaises(ValueError):
            self.s.archive.save(self.s.game)
        self.assertEqual(path.read_text(),"damaged")
        self.assertEqual(self.s.archive.listing()["unreadable"],1)

    def test_listing_cache_reuses_only_verified_content(self):
        from os import utime
        uid=self.s.archive.save(self.s.game)
        path=self.s.archive._file(uid)
        with patch("archive.Game.from_record",wraps=Game.from_record) as replay:
            first=self.s.archive.listing()
            self.assertEqual(replay.call_count,1)
            self.assertEqual(self.s.archive.listing(),first)
            self.assertEqual(replay.call_count,1)
            # A cache hit may not hide corruption even with identical size and mtime.
            data=path.read_bytes()
            st=path.stat()
            path.write_bytes(bytes([data[0]^1])+data[1:])
            utime(path,ns=(st.st_atime_ns,st.st_mtime_ns))
            self.assertEqual(self.s.archive.listing()["unreadable"],1)
            self.assertEqual(replay.call_count,1)
            path.write_bytes(data)
            self.assertEqual(self.s.archive.listing()["entries"][0]["id"],uid)
            self.assertEqual(replay.call_count,2)
            self.s.archive.read(uid)
            self.assertEqual(replay.call_count,3)

    def test_metadata_cache_is_bounded(self):
        with patch("archive.MAX_METADATA_CACHE",2):
            for seed in range(4):
                self.s.archive.save(Game(seed=seed))
            listing=self.s.archive.listing()
            self.assertEqual(len(listing["entries"]),4)
            self.assertEqual(len(self.s.archive._metadata),2)
            self.assertEqual(self.s.archive.listing(),listing)
