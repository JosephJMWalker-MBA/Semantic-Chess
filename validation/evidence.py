"""Independent, fail-closed verification of a validation evidence bundle."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from validation.conformance import verify_renderers,verify_extension

GATES=("G01-python","G02-invariants","G03-client-syntax","G04-webgl-syntax",
       "G05-js-tests","G06-http","G07-stockfish","G08-browser","G09-commands-mobile","G10-webgl")
MANUAL=("M01-physical-gpu","M02-real-microphone","M03-speaker-narration",
        "M04-local-stockfish","M05-flag-artwork")
SCREENSHOTS=("mobile-2d.png","webgl-before.png","webgl-after.png","webgl-capture.png","webgl-castling.png","webgl-promotion.png")

def verify(directory,expected_commit=None):
    root=Path(directory).resolve()
    summary=json.loads((root/"summary.json").read_text())
    def require(condition,message):
        if not condition:raise ValueError(message)
    require(summary["schema"]==4,"Unsupported evidence schema")
    commit=summary["commit"]
    require(isinstance(commit,str) and re.fullmatch(r"[0-9a-f]{40}",commit),"Invalid commit")
    require(commit==summary["commit_after"],"Commit changed during execution")
    require(expected_commit is None or commit==expected_commit,"Unexpected commit")
    require(summary["tracked_dirty"] is False and summary["tracked_dirty_after"] is False,"Dirty tracked tree")
    require(summary["untracked_dirty"] is False and summary["untracked_dirty_after"] is False,"Untracked source files")
    require(summary["profile"]=="full" and summary["automated_status"]=="PASS","Full automated pass required")
    require(summary["stable_release_admitted"] is False,"Automated evidence cannot admit a release")
    gates=summary["gates"]
    require(tuple(g["id"] for g in gates)==GATES,"Missing, duplicate or reordered automated gates")
    require(all(g["status"]=="PASS" and type(g.get("exit_code")) is int and g["exit_code"]==0 for g in gates),"Gate did not pass")
    require(tuple(g["id"] for g in summary["manual_gates"])==MANUAL,"Manual gate inventory mismatch")
    require(all(g["status"]=="NOT_RUN" for g in summary["manual_gates"]),"Unreviewed manual acceptance claim")
    manifest=summary["artifacts_sha256"]
    paths=list(root.rglob("*"))
    require(not any(p.is_symlink() for p in paths),"Symlinks prohibited in evidence")
    actual={str(p.relative_to(root)) for p in paths if p.is_file()}-{"summary.json"}
    require(set(manifest)==actual,"Evidence inventory mismatch")
    required={g+".log" for g in GATES}|{g+"-server.log" for g in GATES[5:]}|set(SCREENSHOTS)|{"client.js","board3d.mjs","renderer-conformance.json","extension-admission.json"}
    require(required<=actual,"Required evidence missing")
    for name,digest in manifest.items():
        require(sha256((root/name).read_bytes()).hexdigest()==digest,"Hash mismatch: "+name)
    for name in SCREENSHOTS:
        require((root/name).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"),"Invalid screenshot: "+name)
    verify_renderers(json.loads((root/"renderer-conformance.json").read_text()))
    verify_extension(json.loads((root/"extension-admission.json").read_text()))
    return commit

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    parser.add_argument("--commit")
    args=parser.parse_args()
    try:
        commit=verify(args.directory,args.commit)
    except (OSError,ValueError,KeyError,TypeError) as exc:
        print("EVIDENCE REJECTED:",exc,file=sys.stderr);return 1
    print("FULL AUTOMATED EVIDENCE VERIFIED:",commit)
    print("Stable release: HOLD pending physical acceptance.")
    return 0

if __name__=="__main__":sys.exit(main())
