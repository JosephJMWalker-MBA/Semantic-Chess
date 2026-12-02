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
