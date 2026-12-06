import tempfile
from pathlib import Path
import unittest
from community import Community,MAX_AUDIO

class CommunityTests(unittest.TestCase):
    def test_submission_approval_and_withdrawal(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"catalog.sqlite3";c=Community(path)
            starter=c.public()["requests"][0]["id"]
            body=dict(kind="track",title="Test cue",credit="Test artist",place="ua",mood="calm",note="Remember families",rights=True,bounty=starter,link="https://suno.com/s/test")
            with self.assertRaises(ValueError):c.submit(dict(body,status="approved"))
            with self.assertRaises(ValueError):c.submit(dict(body,rights=False))
            uid=c.submit(body)["id"]
            self.assertEqual(c.public()["tracks"],[])
            self.assertIsNone(c.audio(uid))
            self.assertEqual(Community(path).pending()[0]["id"],uid)
            with self.assertRaises(ValueError):c.moderate(uid,"approve","not listened")
            f=Path(folder)/"test.wav";f.write_bytes(b"test-only opaque bytes")
            with self.assertRaises(ValueError):c.moderate(uid,"approve","missing rights",file=f,listened=True)
            c.moderate(uid,"approve","test fixture",file=f,listened=True,rights=True)
            self.assertEqual(c.public()["tracks"][0]["id"],uid)
            self.assertEqual(c.audio(uid),("audio/wav",f.read_bytes()))
            c.moderate(uid,"withdraw","test withdrawal")
            self.assertEqual(c.public()["tracks"],[])
            self.assertIsNone(c.audio(uid))
    def test_request_needs_review_and_reject_stays_private(self):
        with tempfile.TemporaryDirectory() as folder:
            c=Community(Path(folder)/"db")
            body=dict(kind="request",title="New theme",credit="Guest",place="east-africa",mood="building",note="String ensemble")
            uid=c.submit(body)["id"]
            self.assertEqual(len(c.public()["requests"]),4)
            c.moderate(uid,"approve","reviewed brief")
            self.assertEqual(len(c.public()["requests"]),5)
            uid2=c.submit(body)["id"];c.moderate(uid2,"reject","duplicate")
            self.assertNotIn(uid2,[r["id"] for r in c.public()["requests"]])
            self.assertEqual(c.pending(),[])
