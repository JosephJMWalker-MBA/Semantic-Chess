import copy
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from validation.evidence import GATES,MANUAL,SCREENSHOTS,verify
from validation.conformance import CASES,CHANNELS,expected
from semantic import Game

class EvidenceTests(unittest.TestCase):
    def setUp(self):
        directory=tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root=Path(directory.name)
        names={g+".log" for g in GATES}|{g+"-server.log" for g in GATES[5:]}|set(SCREENSHOTS)|{"client.js","board3d.mjs"}
        for name in names:
            (self.root/name).write_bytes(b"\x89PNG\r\n\x1a\n" if name in SCREENSHOTS else b"test fixture")
        base=Game(seed=42).record()
        cases=[]
        for name,preset,moves in CASES:
            record=dict(base,moves=moves)
            rows=expected(Game.from_record(record),preset)
            cases.append(dict(case=name,preset=preset,ply=len(moves),checkedSquares=64,record=record,
                counts={k:sum(row[k] is not None for row in rows.values()) for k in CHANNELS},dom=rows,scene=rows))
        (self.root/"renderer-conformance.json").write_text(json.dumps(dict(schema=2,cases=cases)))
        fixtures=[]
        for name,semantic,occupied,square,code in [("enabled",True,True,"e2","jp"),("relocated",True,True,"e4","de"),("disabled",False,True,"e4","de"),("empty",True,False,"e4","de")]:
            source=dict(semantic=semantic,occupied=occupied,characterId="e2" if occupied else None,square=square,code=code)
            marker=dict(characterId="e2",square=square) if semantic and occupied else None
            plate=dict(code=code,opacity=.36) if occupied else None
            projection={k:None for k in [*CHANNELS,"fixture-marker"]}
            projection.update({"plate":plate,"fixture-marker":marker})
            trace=dict(projection=projection,layers=[
                dict(id="fixture-plate",channel="plate",inputs=dict(occupied=occupied,code=code),output=plate),
                dict(id="fixture-marker",channel="fixture-marker",inputs={k:source[k] for k in ("semantic","occupied","characterId","square")},output=marker)])
            fixtures.append(dict(name=name,source=source,trace=trace,dom=[marker] if marker else [],scene=[dict(marker,position=[.5,0,4.5-int(square[1])])] if marker else []))
        (self.root/"extension-admission.json").write_text(json.dumps(dict(schema=1,productionChannels=list(CHANNELS),channelOrder=[*CHANNELS,"fixture-marker"],cases=fixtures)))
        self.summary=dict(schema=4,commit="a"*40,commit_after="a"*40,tracked_dirty=False,tracked_dirty_after=False,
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

    def test_missing_conformance_with_rehashed_inventory(self):
        path=self.root/"renderer-conformance.json"
        path.unlink();self.summary["artifacts_sha256"].pop(path.name);self.write()
        with self.assertRaisesRegex(ValueError,"Required evidence missing"):verify(self.root)

    def test_agreeing_renderers_wrong_against_replay(self):
        path=self.root/"renderer-conformance.json"
        data=json.loads(path.read_text())
        for renderer in ("dom","scene"):
            data["cases"][0][renderer]["e2"]["shield"]["code"]="zz"
        path.write_text(json.dumps(data));self.summary["artifacts_sha256"][path.name]=sha256(path.read_bytes()).hexdigest();self.write()
        with self.assertRaisesRegex(ValueError,"Renderer inventory mismatch"):verify(self.root)

    def test_rehashed_extension_wrong_lifecycle(self):
        path=self.root/"extension-admission.json"
        data=json.loads(path.read_text())
        data["cases"][2]["dom"]=[{"characterId":"e2","square":"e4"}]
        path.write_text(json.dumps(data));self.summary["artifacts_sha256"][path.name]=sha256(path.read_bytes()).hexdigest();self.write()
        with self.assertRaisesRegex(ValueError,"Extension adapter mismatch"):verify(self.root)
