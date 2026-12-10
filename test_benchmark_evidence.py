import json
from pathlib import Path
import tempfile
import unittest
from hashlib import sha256
from unittest.mock import patch
from archive import canonical
from benchmark import fixture,summarize,private_fixture,private_manifest
from validation.benchmark_evidence import BACKEND,BROWSER,verify
from validation.readiness import assess

class BenchmarkEvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name);self.commit="a"*40
        def workload(spec):
            return {k:{name:summarize([float(x) for x in range(n)]) for name,n in ops.items()} for k,ops in spec.items()}
        record=fixture()
        self.put("fixture.json",record)
        self.put("private-fixture.json",private_manifest(private_fixture()))
        self.put("backend.json",workload(BACKEND))
        self.put("browser.json",dict(schema=1,environment=dict(viewport=[1280,900],device_pixel_ratio=1,browser="test",renderer="Chromium SwiftShader software WebGL; placeholder flags; reduced motion"),workloads=workload(BROWSER)))
        for name in ("B01-browser.log","B01-browser-server.log"):(self.root/name).write_text("fixture log")
        self.summary=dict(schema=1,protocol="semantic-chess-benchmark-v3",commit=self.commit,commit_after=self.commit,dirty=False,dirty_after=False,backend="backend.json",
            browser=dict(id="B01-browser",status="PASS",exit_code=0,log="B01-browser.log"),
            record_sha256=sha256(canonical(record)).hexdigest(),environment=dict(python="test",platform="test",machine="test",processor="",logical_cpus=1,chess="test"))
        self.rehash()
    def put(self,name,data):(self.root/name).write_text(json.dumps(data))
    def rehash(self):
        self.summary["artifacts_sha256"]={p.name:sha256(p.read_bytes()).hexdigest() for p in self.root.iterdir() if p.name!="benchmark-summary.json"}
        self.put("benchmark-summary.json",self.summary)
    def test_full_observation(self):
        result=verify(self.root,self.commit)
        self.assertEqual(result["samples"],485);self.assertEqual(result["distributions"],30)
    def test_missing_learning_workload_rehashed(self):
        data=json.loads((self.root/"backend.json").read_text())
        del data["learning_completed_10"]
        self.put("backend.json",data);self.rehash()
        with self.assertRaisesRegex(ValueError,"workload inventory"):verify(self.root,self.commit)
    def test_wrong_learning_sample_count_rehashed(self):
        data=json.loads((self.root/"backend.json").read_text())
        data["learning_completed_10"]["transfer_open"]=summarize([0.0]*9)
        self.put("backend.json",data);self.rehash()
        with self.assertRaisesRegex(ValueError,"sample count"):verify(self.root,self.commit)
    def test_private_workload_and_fixture(self):
        data=json.loads((self.root/"backend.json").read_text())
        del data["private_learning_8"]
        self.put("backend.json",data);self.rehash()
        with self.assertRaisesRegex(ValueError,"workload inventory"):verify(self.root,self.commit)
    def test_rehashed_wrong_private_fixture(self):
        data=json.loads((self.root/"private-fixture.json").read_text())
        data["omitted_imagined_edges"]+=1
        self.put("private-fixture.json",data);self.rehash()
        with self.assertRaisesRegex(ValueError,"Private benchmark fixture mismatch"):verify(self.root,self.commit)
    def test_wrong_private_limit_sample_count(self):
        data=json.loads((self.root/"backend.json").read_text())
        data["private_learning_8"]["private_pattern_at_limit"]=summarize([0.0]*4)
        self.put("backend.json",data);self.rehash()
        with self.assertRaisesRegex(ValueError,"sample count"):verify(self.root,self.commit)
    def test_rehashed_wrong_summary(self):
        data=json.loads((self.root/"backend.json").read_text())
        data["0"]["record_replay"]["median_ms"]=999
        self.put("backend.json",data);self.rehash()
        with self.assertRaisesRegex(ValueError,"Timing summary mismatch"):verify(self.root,self.commit)
    def test_rehashed_wrong_fixture(self):
        record=fixture();record["moves"]=record["moves"][:99]
        self.put("fixture.json",record);self.summary["record_sha256"]=sha256(canonical(record)).hexdigest();self.rehash()
        with self.assertRaisesRegex(ValueError,"Benchmark fixture mismatch"):verify(self.root,self.commit)
    def test_wrong_revision_and_missing_browser(self):
        with self.assertRaisesRegex(ValueError,"revision"):verify(self.root,"b"*40)
        self.summary["browser"]=None;self.rehash()
        with self.assertRaisesRegex(ValueError,"Full browser"):verify(self.root,self.commit)
    def test_missing_file_rehashed(self):
        (self.root/"browser.json").unlink();self.rehash()
        with self.assertRaisesRegex(ValueError,"inventory"):verify(self.root,self.commit)
    def test_ready_never_means_admitted(self):
        with tempfile.TemporaryDirectory() as d:
            outside=Path(d);(outside/"summary.json").write_text("{}")
            with patch("validation.readiness.verify_functional",return_value=self.commit):
                result=assess(outside,self.root,self.commit)
        self.assertFalse(result["stable_release_admitted"])
        self.assertEqual(result["owner_approval"],"NOT_RECORDED")
        self.assertEqual(len(result["physical"]),5)
