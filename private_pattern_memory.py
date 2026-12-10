"""Retrospective patterns at saved deliberation roots, never live recommendations."""
import chess
from pattern_observatory import observations
from pattern_memory import KINDS
from rehearsal import roots
from pattern_ecology import Ecology
from relationship_delta import Absence,delta
from relationship_potential import Potential,compare
from relationship_dependency import Dependency,compare as dependency_compare

MAX_SNAPSHOTS=8
MAX_EDGES=2000
MAX_EXAMPLES=4

def build(vault,ids):
    if not isinstance(ids,list) or len(ids)>MAX_SNAPSHOTS:
        raise ValueError("Select at most eight private snapshots.")
    for uid in ids:vault._file(uid)
    groups={k:dict(kind=k,actual=0,imagined=0,actual_records=set(),imagined_records=set(),examples=[]) for k in KINDS}
    coverage=dict(requested=len(ids),included=[],excluded=[],roots=0,actual_edges=0,imagined_edges=0,
                  omitted_imagined_edges=0)
    seen_records=set();ecology=Ecology();absence=Absence();potential=Potential();dependency=Dependency()
    def count(before,move,uid,digest,root,path,source,priority):
        after=before.copy(stack=True);after.push(move)
        patterns=observations(before,after,move)
        ecology.observe(uid=uid,digest=digest,root=root,path=path,source=source,
                        side='white' if before.turn else 'black',san=before.san(move),priority=priority,patterns=patterns)
        absence.observe(uid=uid,digest=digest,root=root,path=path,source=source,
                        side='white' if before.turn else 'black',san=before.san(move),priority=priority,changes=delta(before,after,move))
        potential.observe(uid=uid,digest=digest,root=root,path=path,source=source,
                          side='white' if before.turn else 'black',san=before.san(move),priority=priority,changes=compare(before,after,move))
        dependency.observe(uid=uid,digest=digest,root=root,path=path,source=source,
                            side='white' if before.turn else 'black',san=before.san(move),priority=priority,changes=dependency_compare(before,after,move))
        for pattern in patterns:
            g=groups[pattern["kind"]]
            g[source]+=1;g[source+"_records"].add(digest)
            # Keep examples for each source separately.
            if sum(x["source"]==source for x in g["examples"])<MAX_EXAMPLES:
                g["examples"].append(dict(id=uid,root_ply=root,source=source,line=path,
                    san=before.san(move),side="white" if before.turn else "black",
                    title=pattern["title"],edges=pattern["edges"],study_id=pattern["study_id"]))
        return after
    for uid in dict.fromkeys(ids):
        try:
            game,audit,report=vault.decode(vault._read_bytes(uid))
        except (OSError,ValueError,KeyError,TypeError,AttributeError):
            coverage["excluded"].append(dict(id=uid,reason="Unreadable snapshot"));continue
        digest=report["record_sha256"]
        if digest in seen_records:
            coverage["excluded"].append(dict(id=uid,reason="Same game record; first selected snapshot used"));continue
        seen_records.add(digest)
        eligible=roots(game,audit);coverage["included"].append(dict(id=uid,record_sha256=digest,roots=len(eligible)))
        coverage["roots"]+=len(eligible)
        priorities={row['ply']:row['priority'] for row in audit.declarations if not row['superseded'] and row['ply'] in eligible}
        board=chess.Board();rootset=set(eligible);boards={}
        for ply,event in enumerate(game.history):
            if ply in rootset:boards[ply]=board.copy(stack=True)
            move=chess.Move.from_uci(event["uci"])
            if ply in rootset:
                count(board,move,uid,digest,ply,[move.uci()],"actual",priorities.get(ply,"undeclared"));coverage["actual_edges"]+=1
            board.push(move)
        # All recorded legal projections, including Council/priority/scan lines.
        # Validate entire paths first, so malformed suffixes cannot contribute partial evidence.
        by_root={p:set() for p in eligible}
        for source in ("lines","scans","council","declarations"):
            rows=getattr(audit,source)
            for row in rows.values() if isinstance(rows,dict) else rows:
                if row["superseded"] or row["ply"] not in rootset:continue
                by_root[row["ply"]].add(tuple(row["line"]))
        from dream import replay
        for root,lines in by_root.items():
            valid=set()
            for line in sorted(lines):
                try:replay(boards[root],list(line))
                except (ValueError,TypeError):raise ValueError("Invalid saved hypothetical line; no pattern report produced.")
                valid.update(line[:i] for i in range(1,len(line)+1))
            # Each unique prefix edge once per root, regardless of repeated visits.
            # Count omitted edges precisely; avoid replaying edges past budget.
            states={():boards[root]}
            for path in sorted(valid,key=lambda p:(len(p),p)):
                if coverage["imagined_edges"]>=MAX_EDGES:
                    coverage["omitted_imagined_edges"]+=1;continue
                before=states[path[:-1]];move=chess.Move.from_uci(path[-1])
                states[path]=count(before,move,uid,digest,root,list(path),"imagined",priorities.get(root,"undeclared"))
                coverage["imagined_edges"]+=1
    return dict(version=1,coverage=coverage,ecology=ecology.result(),absence=absence.result(),potential=potential.result(),dependency=dependency.result(),patterns=[dict(kind=k,actual=g["actual"],imagined=g["imagined"],
                actual_records=len(g["actual_records"]),imagined_records=len(g["imagined_records"]),examples=g["examples"])
                for k,g in groups.items()],scope="Actual counts cover only committed human moves at saved decision roots. Imagined counts cover distinct hypothetical prefix edges, both sides, including lines that later occurred. Categories are separate, not additive; counts are geometric observations, not ability, intent, missed chances or move quality. Distinct record digests are not necessarily distinct real matches. No engine analysis.")
