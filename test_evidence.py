import copy
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from validation.evidence import GATES,MANUAL,SCREENSHOTS,verify

class EvidenceTests(unittest.TestCase):
    def setUp(self):
        directory=tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root=Path(directory.name)
        names={g+".log" for g in GATES}|{g+"-server.log" for g in GATES[5:]}|set(SCREENSHOTS)|{"client.js","board3d.mjs"}
        for name in names:
            (self.root/name).write_bytes(b"\x89PNG\r\n\x1a\n" if name in SCREENSHOTS else b"test fixture")
        self.summary=dict(schema=2,commit="a"*40,commit_after="a"*40,tracked_dirty=False,tracked_dirty_after=False,
            untracked_dirty=False,untracked_dirty_after=False,profile="full",automated_status="PASS",stable_release_admitted=False,
            gates=[dict(id=g,status="PASS",exit_code=0) for g in GATES],
            manual_gates=[dict(id=g,status="NOT_RUN") for g in MANUAL],
            artifacts_sha256={p.name:sha256(p.read_bytes()).hexdigest() for p in self.root.iterdir()})
        self.write()
    def write(self):
        (self.root/"summary.json").write_text(json.dumps(self.summary))
    def test_valid_fixture(self):
        self.assertEqual(verify(self.root,"a"*40),"a"*40)
    def test_tampered_log(self):
        (self.root/"G01-python.log").write_text("changed")
        with self.assertRaisesRegex(ValueError,"Hash mismatch"):verify(self.root)
    def test_missing_file(self):
        (self.root/"webgl-before.png").unlink()
        with self.assertRaises(ValueError):verify(self.root)
    def test_wrong_revision(self):
        with self.assertRaises(ValueError):verify(self.root,"b"*40)
    def test_gate_and_release_claim_rejected(self):
        original=copy.deepcopy(self.summary)
        for key,value in [("profile","core"),("stable_release_admitted",True),("untracked_dirty",True),("gates",self.summary["gates"][:-1])]:
            self.summary=copy.deepcopy(original);self.summary[key]=value;self.write()
            with self.assertRaises(ValueError):verify(self.root)
    def test_manual_claim_rejected(self):
        self.summary["manual_gates"][0]["status"]="PASS";self.write()
        with self.assertRaises(ValueError):verify(self.root)
