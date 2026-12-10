#!/usr/bin/env python3
"""Opt-in, isolated performance observations. Never a release or FPS gate."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import version
import json
import math
import os
from pathlib import Path
import platform
import random
import statistics
import sys
import tempfile
from time import perf_counter_ns

from archive import Archive, canonical
from semantic import Game
from session import Session
from report import build_report
from pattern_memory import build_memory
from personal_lab import run as practice
from judgment_lab import attempt as judge, catalog as judgment_catalog
from decision_audit import DecisionAudit
from memory_vault import MemoryVault
from private_pattern_memory import build as private_memory, MAX_EDGES
from dream import project
from validate import ROOT, git, server_gate

def summarize(samples):
    if not samples or any(not math.isfinite(x) or x<0 for x in samples):
        raise ValueError("Expected finite nonnegative timings")
    ordered=sorted(samples)
    return dict(count=len(samples),median_ms=statistics.median(samples),
                p95_ms=ordered[math.ceil(.95*len(ordered))-1],
                min_ms=ordered[0],max_ms=ordered[-1],samples_ms=samples)

def measure(operation,count=20,warmup=3):
    for _ in range(warmup):operation()
    timings=[]
    for _ in range(count):
        t=perf_counter_ns()
        operation()
        timings.append((perf_counter_ns()-t)/1e6)
    return summarize(timings)

def fixture():
    # Same deterministic seed/move policy as the RC6 endurance workload.
    g=Game(seed=77)
    rng=random.Random(77)
    for _ in range(100):
        if g.board.is_game_over():raise RuntimeError("Benchmark fixture ended prematurely")
        g.move(rng.choice(sorted(m.uci() for m in g.board.legal_moves)))
    return g.record()

def private_fixture():
    """Deterministic synthetic audited games; no engine or real private data."""
    games=[]
    for seed in range(8):
        game=Game(seed=100+seed,opponent="stockfish")
        audit=DecisionAudit()
        rng=random.Random(900+seed)
        for _ in range(16):
            board=game.board.copy(stack=True);line=[]
            for _ in range(24):
                if board.is_game_over():break
                uci=rng.choice(sorted(m.uci() for m in board.legal_moves))
                line.append(uci);board.push_uci(uci)
            _,data=project(game.board,line)
            audit.explore("benchmark-root",0,data)
        audit.declare("benchmark-root",0,dict(line=[],san=[]),"development")
        for move in "e2e4 e7e5 d1h5 b8c6 f1c4 g8f6 h5f7".split():game.move(move)
        games.append((game,audit))
    return games

def private_manifest(games):
    entries=[]
    for game,audit in games:
        record=game.record();report=audit.report(game,3)
        prefixes={tuple(row["line"][:i]) for row in audit.lines.values() for i in range(1,len(row["line"])+1)}
        entries.append(dict(id=sha256(canonical(dict(version=1,game=record,audit=report))).hexdigest(),
                            record_sha256=report["record_sha256"],root_ply=0,lines=len(audit.lines),imagined_edges=len(prefixes)))
    total=sum(e["imagined_edges"] for e in entries)
    if total<=MAX_EDGES:raise RuntimeError("Private fixture must exceed analysis edge limit")
    return dict(version=1,entries=entries,actual_edges=len(entries),imagined_edges=min(total,MAX_EDGES),omitted_imagined_edges=total-MAX_EDGES)

def backend(record,private=None):
    results={}
    with tempfile.TemporaryDirectory(prefix="semantic-benchmark-") as directory:
        root=Path(directory)
        for ply in (0,40,80):
            prefix=dict(record,moves=record["moves"][:ply])
            game=Game.from_record(prefix)
            session=Session(root/f"session-{ply}.json")
            session.replace_game(session.revision,lambda _:Game.from_record(prefix))
            move=record["moves"][ply]
            def commit():
                # Reset outside each timed transaction below.
                session.transact(session.revision,lambda candidate:apply(candidate,move))
            timings=[]
            for index in range(23):
                session.replace_game(session.revision,lambda _:Game.from_record(prefix))
                t=perf_counter_ns();commit();elapsed=(perf_counter_ns()-t)/1e6
                if index>=3:timings.append(elapsed)
            results[str(ply)]={
                "state_projection":measure(lambda:(game.state(),game.roster())),
                "record_replay":measure(lambda:Game.from_record(prefix)),
                "report":measure(lambda:build_report(game)),
                "transaction_with_fsync":summarize(timings)}
        archive=Archive(root/"library")
        for ply in range(10,101,10):
            archive.save(Game.from_record(dict(record,moves=record["moves"][:ply])))
        results["archive_10"]={
            "cold_metadata":measure(lambda:Archive(archive.path).listing(),count=10,warmup=0),
            "warm_metadata":measure(archive.listing,count=10),
        }
        finished=Archive(root/"completed")
        ids=[]
        for seed in range(10):
            g=Game(seed=seed)
            for move in "e2e4 e7e5 d1h5 b8c6 f1c4 g8f6 h5f7".split():g.move(move)
            ids.append(finished.save(g))
        item=next(m for m in practice(finished,ids[0],"list")["items"] if m["kind"]=="coordination")
        fields=dict(ply=item["ply"],pattern_index=item["pattern_index"])
        judgment_catalog()
        results["learning_completed_10"]={
            "finished_report":measure(lambda:build_report(finished.read(ids[0])),count=10),
            "pattern_memory_atlas":measure(lambda:build_memory(finished,ids),count=10),
            "personal_open":measure(lambda:practice(finished,ids[0],"open",**fields),count=10),
            "transfer_open":measure(lambda:practice(finished,ids[0],"open",mode="transfer",**fields),count=10),
            "judgment_comparison":measure(lambda:judge("resolution","mate","e1e8",True),count=10)}
        games=private_fixture() if private is None else private
        manifest=private_manifest(games)
        vault=MemoryVault(root/"synthetic-private-vault")
        private_ids=[vault.save(game,audit,3) for game,audit in games]
        if private_ids!=[x["id"] for x in manifest["entries"]]:raise RuntimeError("Private fixture digest mismatch")
        def analyze(selected,expected_actual,expected_imagined,expected_omitted):
            out=private_memory(vault,selected);c=out["coverage"]
            if (len(c["included"]),c["actual_edges"],c["imagined_edges"],c["omitted_imagined_edges"])!=(len(selected),expected_actual,expected_imagined,expected_omitted):
                raise RuntimeError("Private benchmark coverage mismatch")
            if not all(k in out for k in ("ecology","absence","potential","dependency")):raise RuntimeError("Private analysis missing a lens")
            return out
        results["private_learning_8"]={
            "vault_listing":measure(vault.listing,count=10),
            "private_pattern_single":measure(lambda:analyze(private_ids[:1],1,manifest["entries"][0]["imagined_edges"],0),count=10,warmup=1),
            "private_pattern_at_limit":measure(lambda:analyze(private_ids,manifest["actual_edges"],manifest["imagined_edges"],manifest["omitted_imagined_edges"]),count=5,warmup=1),
            "rehearsal_attempt":measure(lambda:vault.rehearse(private_ids[0],"attempt",ply=0,move="d2d4"),count=10)}
    return results

def apply(game,move):
    game.move(move)
    return game

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path)
    parser.add_argument("--backend-only",action="store_true")
    args=parser.parse_args()
    out=(args.out or ROOT/"validation-results"/("benchmark-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"))).resolve()
    out.mkdir(parents=True,exist_ok=False)
    commit=git("rev-parse","HEAD")
    dirty=bool(git("status","--porcelain"))
    record=fixture()
    (out/"fixture.json").write_text(json.dumps(record,indent=2)+"\n")
    private=private_fixture()
    (out/"private-fixture.json").write_text(json.dumps(private_manifest(private),indent=2)+"\n")
    observations=backend(record,private)
    (out/"backend.json").write_text(json.dumps(observations,indent=2)+"\n")
    browser=None
    if not args.backend_only:
        browser=server_gate("B01-browser",["node","browser-tests/benchmark.cjs"],out)
    after=git("rev-parse","HEAD")
    dirty_after=bool(git("status","--porcelain"))
    result=dict(schema=1,protocol="semantic-chess-benchmark-v3",commit=commit,commit_after=after,
                dirty=dirty,dirty_after=dirty_after,record_sha256=sha256(canonical(record)).hexdigest(),
                environment=dict(python=sys.version,platform=platform.platform(),machine=platform.machine(),
                    processor=platform.processor(),logical_cpus=os.cpu_count(),chess=version("chess")),
                backend="backend.json",browser=browser,
                scope="Local isolated observations; no latency threshold, hardware FPS or release claim.",
                artifacts_sha256={p.name:sha256(p.read_bytes()).hexdigest() for p in out.iterdir() if p.is_file()})
    (out/"benchmark-summary.json").write_text(json.dumps(result,indent=2)+"\n")
    print("Benchmark evidence:",out/"benchmark-summary.json")
    for ply,metrics in observations.items():
        for name,values in metrics.items():
            print(f"{ply:>10} {name:>24}: median {values['median_ms']:.3f} ms, p95 {values['p95_ms']:.3f} ms")
    if browser is not None and browser["status"]=="PASS":
        browser_data=json.loads((out/"browser.json").read_text())
        for workload,metrics in browser_data["workloads"].items():
            for name,values in metrics.items():
                print(f"browser {workload:>6} {name:>24}: median {values['median_ms']:.3f} ms, p95 {values['p95_ms']:.3f} ms")
    return int(dirty or dirty_after or commit!=after or (browser is not None and browser["status"]!="PASS"))

if __name__=="__main__":sys.exit(main())
