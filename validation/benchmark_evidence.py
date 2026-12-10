"""Verify benchmark provenance, inventory and summary arithmetic, not timing claims."""
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import statistics
from archive import canonical
from benchmark import fixture,private_fixture,private_manifest

BACKEND={str(p):{k:20 for k in ("state_projection","record_replay","report","transaction_with_fsync")} for p in (0,40,80)}
BACKEND["archive_10"]={"cold_metadata":10,"warm_metadata":10}
BACKEND["learning_completed_10"]={k:10 for k in ("finished_report","pattern_memory_atlas","personal_open","transfer_open","judgment_comparison")}
BACKEND["private_learning_8"]={"vault_listing":10,"private_pattern_single":10,"private_pattern_at_limit":5,"rehearsal_attempt":10}
BROWSER={str(p):{"selection_dispatch":30,"move_to_visible_commit":10} for p in (0,40,80)}
BROWSER["webgl"]={"camera_dispatch":20}
FILES={"fixture.json","private-fixture.json","backend.json","browser.json","B01-browser.log","B01-browser-server.log"}

def require(ok,message):
    if not ok:raise ValueError(message)

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def verify_metrics(actual,expected):
    require(set(actual)==set(expected),"Benchmark workload inventory mismatch")
    count=0
    for workload,metrics in expected.items():
        require(set(actual[workload])==set(metrics),"Benchmark operation inventory mismatch")
        for name,n in metrics.items():
            m=actual[workload][name]
            label=workload+"/"+name
            require(set(m)=={"count","median_ms","p95_ms","min_ms","max_ms","samples_ms"},"Timing fields mismatch: "+label)
            samples=m["samples_ms"]
            require(type(m["count"]) is int and m["count"]==n and isinstance(samples,list) and len(samples)==n,"Timing sample count mismatch: "+label)
            require(all(type(x) in (int,float) and math.isfinite(x) and x>=0 for x in samples),"Invalid timing sample: "+label)
            ordered=sorted(samples)
            values={"median_ms":statistics.median(samples),"p95_ms":ordered[math.ceil(.95*n)-1],"min_ms":ordered[0],"max_ms":ordered[-1]}
            for key,value in values.items():
                require(type(m[key]) in (int,float) and math.isfinite(m[key]) and math.isclose(m[key],value,rel_tol=1e-12,abs_tol=1e-12),"Timing summary mismatch: "+label+"/"+key)
            count+=n
    return count

def verify(directory,expected_commit):
    root=Path(directory).resolve()
    summary=json.loads((root/"benchmark-summary.json").read_text())
    require(summary["schema"]==1 and summary["protocol"]=="semantic-chess-benchmark-v3","Benchmark protocol mismatch")
    require(isinstance(expected_commit,str) and re.fullmatch(r"[0-9a-f]{40}",expected_commit) and summary["commit"]==summary["commit_after"]==expected_commit,"Benchmark revision mismatch")
    require(summary["dirty"] is False and summary["dirty_after"] is False,"Dirty benchmark tree")
    require(summary["backend"]=="backend.json","Backend reference mismatch")
    gate=summary["browser"]
    require(isinstance(gate,dict) and gate["id"]=="B01-browser" and gate["status"]=="PASS" and type(gate["exit_code"]) is int and gate["exit_code"]==0 and gate["log"]=="B01-browser.log","Full browser benchmark required")
    paths=list(root.iterdir())
    require(all(p.is_file() and not p.is_symlink() for p in paths),"Invalid benchmark artifact type")
    require({p.name for p in paths}==FILES|{"benchmark-summary.json"} and set(summary["artifacts_sha256"])==FILES,"Benchmark artifact inventory mismatch")
    for name in FILES:
        require(digest(root/name)==summary["artifacts_sha256"][name],"Benchmark hash mismatch: "+name)
    record=json.loads((root/"fixture.json").read_text())
    require(record==fixture() and sha256(canonical(record)).hexdigest()==summary["record_sha256"],"Benchmark fixture mismatch")
    private=json.loads((root/"private-fixture.json").read_text())
    require(private==private_manifest(private_fixture()),"Private benchmark fixture mismatch")
    env=summary["environment"]
    require(all(k in env for k in ("python","platform","machine","processor","logical_cpus","chess")),"Benchmark environment missing")
    browser=json.loads((root/"browser.json").read_text())
    require(browser["schema"]==1 and browser["environment"]["viewport"]==[1280,900] and browser["environment"]["device_pixel_ratio"]==1 and isinstance(browser["environment"]["browser"],str) and browser["environment"]["renderer"]=="Chromium SwiftShader software WebGL; placeholder flags; reduced motion","Browser environment mismatch")
    samples=verify_metrics(json.loads((root/"backend.json").read_text()),BACKEND)+verify_metrics(browser["workloads"],BROWSER)
    return dict(protocol=summary["protocol"],samples=samples,distributions=sum(map(len,BACKEND.values()))+sum(map(len,BROWSER.values())),fixture_sha256=summary["record_sha256"],private_fixture_sha256=digest(root/"private-fixture.json"),summary_sha256=digest(root/"benchmark-summary.json"))
