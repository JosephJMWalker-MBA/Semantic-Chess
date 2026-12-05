"""Combine independently verified evidence; never grant owner/physical approval."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from validation.evidence import verify as verify_functional, GATES, MANUAL
from validation.benchmark_evidence import verify as verify_benchmark, digest

def assess(functional,benchmark,commit):
    verified_commit=verify_functional(functional,commit)
    performance=verify_benchmark(benchmark,verified_commit)
    return dict(schema=1,commit=verified_commit,generated_at=datetime.now(timezone.utc).isoformat(),
        functional=dict(status="VERIFIED",gates=list(GATES),summary_sha256=digest(Path(functional)/"summary.json")),
        performance=dict(status="VERIFIED_OBSERVATION",**performance),
        physical=[dict(id=g,status="NOT_REVIEWED") for g in MANUAL],
        owner_approval="NOT_RECORDED",stable_release_admitted=False,
        disposition="HOLD_PENDING_PHYSICAL_AND_OWNER_REVIEW")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("functional",type=Path)
    parser.add_argument("benchmark",type=Path)
    parser.add_argument("--commit",required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    try:
        result=assess(args.functional,args.benchmark,args.commit)
        # Exclusive creation prevents accidentally overwriting prior evidence.
        with args.out.open("x") as f:json.dump(result,f,indent=2);f.write("\n")
    except (OSError,ValueError,KeyError,TypeError,AttributeError,OverflowError) as exc:
        print("READINESS EVIDENCE REJECTED:",exc,file=sys.stderr);return 1
    print("AUTOMATED BASELINE VERIFIED:",result["commit"])
    print("Benchmark:",result["performance"]["samples"],"samples;",result["performance"]["distributions"],"distributions")
    print("Stable release:",result["disposition"])
    return 0

if __name__=="__main__":sys.exit(main())
