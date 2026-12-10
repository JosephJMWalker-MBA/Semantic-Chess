#!/usr/bin/env python3
"""Run isolated validation gates and retain machine-readable evidence; no release approval."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile
import time
from urllib.request import urlopen

ROOT=Path(__file__).resolve().parent
PY=sys.executable

def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT,text=True).strip()

def stamp():return datetime.now(timezone.utc).isoformat()

def run_gate(name,cmd,out,env=None,timeout=180):
    log=out/(name+".log")
    started=time.monotonic()
    try:
        with log.open("wb") as f:
            result=subprocess.run(cmd,cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=timeout)
        status="PASS" if result.returncode==0 else "FAIL"
        code=result.returncode
    except (OSError,subprocess.TimeoutExpired) as exc:
        with log.open("a") as f:f.write("\n"+str(exc)+"\n")
        status="FAIL";code=None
    entry=dict(id=name,status=status,exit_code=code,seconds=round(time.monotonic()-started,3),log=log.name)
    print(f"{name}: {status}",flush=True)
    if status=="FAIL":print(log.read_text(errors="replace")[-6000:],flush=True)
    return entry

def server_gate(name,cmd,out):
    # Each gate gets a clean save and archive, on an OS-assigned loopback port.
    with tempfile.TemporaryDirectory(prefix="semantic-validation-") as tmp:
        env=dict(os.environ,SEMANTIC_SAVE_PATH=str(Path(tmp)/"session.json"),SEMANTIC_PORT="0",
                 SEMANTIC_EVIDENCE_DIR=str(out),SEMANTIC_TEST_PYTHON=PY)
        logfile=out/(name+"-server.log")
        with logfile.open("wb") as f:
            proc=subprocess.Popen([PY,"serve.py"],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT)
            try:
                for _ in range(150):
                    if proc.poll() is not None:break
                    match=re.search(r"http://127\.0\.0\.1:\d+",logfile.read_text(errors="replace"))
                    if match:
                        try:
                            with urlopen(match.group()+"/api/state",timeout=1) as response:
                                if response.status==200:
                                    env["SEMANTIC_TEST_URL"]=match.group()
                                    return run_gate(name,cmd,out,env)
                        except OSError:pass
                    time.sleep(.1)
                print(name+": FAIL (server startup)",flush=True)
                print(logfile.read_text(errors="replace")[-6000:],flush=True)
                return dict(id=name,status="FAIL",reason="server startup",log=logfile.name)
            finally:
                proc.terminate()
                try:proc.wait(timeout=5)
                except subprocess.TimeoutExpired:proc.kill();proc.wait()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile",choices=["core","full"],default="full")
    parser.add_argument("--out",type=Path)
    args=parser.parse_args()
    out=(args.out or ROOT/"validation-results"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")).resolve()
    out.mkdir(parents=True,exist_ok=False)
    start=stamp()
    head=git("rev-parse","HEAD")
    dirty=bool(git("status","--porcelain","--untracked-files=no"))
    untracked=bool(git("ls-files","--others","--exclude-standard"))
    entries=[]
    entries.append(run_gate("G01-python",[PY,"-m","unittest","discover","-v"],out))
    entries.append(run_gate("G02-invariants",[PY,"-m","unittest","validation.test_invariants","-v"],out))
    # Syntax and pure JS tests without modifying repository files.
    client=out/"client.js"
    client.write_text((ROOT/"web/index.html").read_text().split("<script>")[1].split("</script>")[0])
    board=out/"board3d.mjs";board.write_bytes((ROOT/"web/board3d.js").read_bytes())
    entries.append(run_gate("G03-client-syntax",["node","browser-tests/check-syntax.cjs",str(client)],out))
    entries.append(run_gate("G04-webgl-syntax",["node","--check",str(board)],out))
    entries.append(run_gate("G05-js-tests",["node","--test","browser-tests/geography.test.cjs","browser-tests/journey.test.mjs","browser-tests/layers.test.cjs","browser-tests/presentation.test.cjs","browser-tests/transport.test.cjs","browser-tests/interaction.test.cjs","browser-tests/projection.test.cjs","browser-tests/collections.test.cjs","browser-tests/soundtrack.test.cjs","browser-tests/soundscape.test.cjs","browser-tests/music-director.test.cjs","browser-tests/community.test.cjs","browser-tests/academy.test.cjs","browser-tests/learning-journal.test.cjs","browser-tests/seasons.test.cjs"],out))
    entries.append(server_gate("G06-http",[PY,"-m","validation.http_checks","protocol"],out))
    extended=[
      ("G07-stockfish",[PY,"-m","validation.http_checks","stockfish"]),
      ("G08-browser",["node","browser-tests/smoke.cjs"]),
      ("G09-commands-mobile",["node","browser-tests/acceptance.cjs","voice"]),
      ("G10-webgl",["node","browser-tests/acceptance.cjs","webgl"])]
    for name,cmd in extended:
        if args.profile=="full":entries.append(server_gate(name,cmd,out))
        else:entries.append(dict(id=name,status="NOT_RUN",reason="core profile"))
    manual=[dict(id=name,status="NOT_RUN",reason="Physical acceptance requires human observation") for name in
            ("M01-physical-gpu","M02-real-microphone","M03-speaker-narration","M04-local-stockfish","M05-flag-artwork")]
    after=git("rev-parse","HEAD")
    dirty_after=bool(git("status","--porcelain","--untracked-files=no"))
    untracked_after=bool(git("ls-files","--others","--exclude-standard"))
    clean=head==after and not any((dirty,dirty_after,untracked,untracked_after))
    hashes={str(p.relative_to(out)):sha256(p.read_bytes()).hexdigest() for p in sorted(out.rglob("*")) if p.is_file()}
    automated=all(e["status"]=="PASS" for e in entries)
    result=dict(schema=4,started_at=start,finished_at=stamp(),commit=head,
      commit_after=after,tracked_dirty=dirty,tracked_dirty_after=dirty_after,untracked_dirty=untracked,untracked_dirty_after=untracked_after,profile=args.profile,
      environment=dict(python=sys.version,platform=platform.platform()),
      gates=entries,manual_gates=manual,artifacts_sha256=hashes,
      automated_status="PASS" if automated and clean else "INCOMPLETE" if args.profile=="core" and clean and not any(e["status"]=="FAIL" for e in entries) else "FAIL",
      stable_release_admitted=False)
    (out/"summary.json").write_text(json.dumps(result,indent=2)+"\n")
    print("Evidence:",out/"summary.json",flush=True)
    # Core may pass its selected subset; it never admits a full release.
    return 0 if all(e["status"]!="FAIL" for e in entries) and clean else 1

if __name__=="__main__":sys.exit(main())
