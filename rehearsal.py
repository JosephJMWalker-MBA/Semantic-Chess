"""Revisit audited decisions from the current completed training game.
No live assistance, engine calls, new move ranking, or durable private storage.
"""
import chess
from pattern_observatory import piece_map,observations
from practice_identity import position_id
from relationship_delta import delta,SCOPE
from relationship_potential import compare as potential_compare,SCOPE as POTENTIAL_SCOPE
from relationship_dependency import compare as dependency_compare,SCOPE as DEPENDENCY_SCOPE

MAX_PLIES=400
LEVELS=("independent","purpose","guided")
SOURCES=("lines","scans","council","declarations")

def roots(game,audit):
    if audit is None or game.mode!="standard" or not game.result_info()[0]:
        raise ValueError("Rehearsal requires the current completed assisted training game.")
    if len(game.history)>MAX_PLIES:raise ValueError("Rehearsal replay limit: 400 plies.")
    out=set()
    for source in SOURCES:
        entries=getattr(audit,source)
        for row in entries.values() if isinstance(entries,dict) else entries:
            ply=row["ply"]
            if not row["superseded"] and 0<=ply<len(game.history) and ply%2==(game.human_side=="black"):
                out.add(ply)
    return sorted(out)

def run(game,audit,action,ply=None,level="independent",move=None):
    eligible=roots(game,audit)
    if action not in ("list","open","attempt","reveal") or level not in LEVELS:
        raise ValueError("Invalid rehearsal action or support level.")
    if action=="list":
        return dict(version=1,items=[dict(ply=p,side=game.human_side) for p in eligible],
                    scope="Observed deliberation roots, not a ranking of critical positions.")
    if type(ply) is not int or ply not in eligible:raise ValueError("No eligible rehearsal position.")
    b=game.at_ply(ply).board
    prior=[x for x in audit.declarations if x["ply"]==ply and not x["superseded"]]
    priority=prior[-1] if prior else None
    response=dict(version=1,ply=ply,level=level,side=game.human_side,pieces=piece_map(b),
                  position_id=position_id(b),check=b.is_check(),castling=b.castling_xfen(),
                  en_passant=chess.square_name(b.ep_square) if b.has_legal_en_passant() else None,
                  scope="Classical geometry; historical moves are not certified optimal.")
    if level!="independent":
        response["purpose"]=dict(title=priority["title"],question=priority["question"]) if priority else None
    if level=="guided":
        response["questions"]=["What options can you verify?","What trade-off would you accept?","What alternative reply could change your decision?"]
    if action=="open":return dict(response,status="ready")
    if action=="attempt":
        try:
            if not isinstance(move,str) or len(move) not in (4,5):raise ValueError()
            m=chess.Move.from_uci(move)
        except ValueError:return dict(response,status="illegal")
        if m not in b.legal_moves:return dict(response,status="illegal")
        san=b.san(m);capture=b.is_capture(m);after=b.copy(stack=True);after.push(m)
        return dict(response,status="examined",attempt=dict(uci=m.uci(),san=san,pieces=piece_map(after),
                    capture=capture,check=after.is_check(),checkmate=after.is_checkmate(),stalemate=after.is_stalemate(),
                    legal_replies=after.legal_moves.count(),patterns=observations(b,after,m),relationship_changes=delta(b,after,m),relationship_scope=SCOPE,potential=potential_compare(b,after,m),potential_scope=POTENTIAL_SCOPE,dependency=dependency_compare(b,after,m),dependency_scope=DEPENDENCY_SCOPE))
    # Explicit historical disclosure; no fresh analysis or conclusion of equivalence.
    event=game.history[ply];after=b.copy(stack=True);after.push_uci(event["uci"])
    lines=[x for x in audit.lines.values() if x["ply"]==ply and not x["superseded"]]
    scans=[x for x in audit.scans if x["ply"]==ply and not x["superseded"]]
    return dict(response,status="revealed",reference=dict(uci=event["uci"],san=event["san"],pieces=piece_map(after),patterns=observations(b,after,chess.Move.from_uci(event["uci"])),relationship_changes=delta(b,after,chess.Move.from_uci(event["uci"])),relationship_scope=SCOPE,potential=potential_compare(b,after,chess.Move.from_uci(event["uci"])),potential_scope=POTENTIAL_SCOPE,dependency=dependency_compare(b,after,chess.Move.from_uci(event["uci"])),dependency_scope=DEPENDENCY_SCOPE),
                historical=dict(priority=dict(title=priority["title"],reflection=audit.reflections.get(priority["id"])) if priority else None,
                    explored_count=len(lines),lines=[dict(san=x["san"],line=x["line"]) for x in lines[:12]],
                    scans=[dict(line=x["line"],san=x["san"],side=x["side"],best=x["best"],depth=x["depth"]) for x in scans]))
