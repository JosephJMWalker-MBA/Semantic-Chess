"""Bounded, explicitly selected local archive recurrence. No player attribution."""
from collections import defaultdict
import chess
from semantic import Game
from pattern_observatory import observe
from relationship_atlas import Atlas

MAX_RECORDS=10
MAX_PLIES_PER_RECORD=400
MAX_TOTAL_PLIES=2000
KINDS=("fork","pin","discovery","coordination")

def identity_at_moments(game,moments,on_lifecycle=None):
    """Track original character IDs, not just square occupants or capabilities."""
    board=chess.Board()
    ids={sq:chess.square_name(sq) for sq in board.piece_map()}
    names={p["id"]:p["name"] for p in game.roster()}
    by_ply={m["ply"]:m for m in moments}
    for ply,event in enumerate(game.history,1):
        move=chess.Move.from_uci(event["uci"])
        if on_lifecycle is not None:on_lifecycle(ply,event,board,move,ids)
        src,dst=move.from_square,move.to_square
        actor=ids.pop(src)
        if board.is_en_passant(move):ids.pop(dst-8 if board.turn else dst+8)
        elif board.is_capture(move):ids.pop(dst)
        if board.is_castling(move):
            rank=chess.square_rank(src)
            short=board.is_kingside_castling(move)
            rook=ids.pop(chess.square(7 if short else 0,rank))
            ids[chess.square(5 if short else 3,rank)]=rook
        ids[dst]=actor
        board.push(move)
        if ply in by_ply:
            yield by_ply[ply],{chess.square_name(sq):dict(id=uid,name=names[uid],capability=board.piece_at(sq).symbol()) for sq,uid in ids.items()}

def build_memory(archive,ids):
    if not isinstance(ids,list) or len(ids)>MAX_RECORDS or any(not isinstance(uid,str) or len(uid)!=64 or any(c not in "0123456789abcdef" for c in uid) for uid in ids):
        raise ValueError("Select at most ten valid archive IDs.")
    selected=list(dict.fromkeys(ids))
    groups={kind:dict(kind=kind,occurrences=0,record_ids=set(),examples=[]) for kind in KINDS}
    relationships=defaultdict(lambda:dict(occurrences=0,record_ids=set(),examples=[]))
    atlas=Atlas()
    coverage=dict(requested=len(ids),distinct=len(selected),included=[],excluded=[],plies=0,replayed_plies=0)
    for uid in selected:
        try:
            record=archive.read_record(uid)
            moves=record["moves"]
            if not isinstance(moves,list):raise ValueError("Invalid move sequence")
            if len(moves)>MAX_PLIES_PER_RECORD or coverage["replayed_plies"]+len(moves)>MAX_TOTAL_PLIES:
                coverage["excluded"].append(dict(id=uid,reason="Replay limit"));continue
            coverage["replayed_plies"]+=len(moves)
            game=Game.from_record(record)
        except (OSError,ValueError,KeyError,TypeError):
            coverage["excluded"].append(dict(id=uid,reason="Unreadable or invalid record"));continue
        if not game.result_info()[0]:
            coverage["excluded"].append(dict(id=uid,reason="Unfinished record"));continue
        coverage["included"].append(dict(id=uid,plies=len(moves),mode=game.mode,result=game.result_info()[0]))
        coverage["plies"]+=len(moves)
        observed=observe(game)
        for moment,characters in identity_at_moments(game,observed["items"],lambda ply,event,board,move,ids:atlas.lifecycle(uid,ply,event,board,move,ids)):
            for pattern_index,pattern in enumerate(moment["patterns"]):
                kind=pattern["kind"]
                evidence=dict(record_id=uid,ply=moment["ply"],side=moment["side"],san=moment["san"],kind=kind,pattern_index=pattern_index)
                group=groups[kind]
                group["occurrences"]+=1;group["record_ids"].add(uid)
                if len(group["examples"])<3 and not any(e["record_id"]==uid for e in group["examples"]):
                    group["examples"].append(evidence)
                for edge_index,(a,b) in enumerate(pattern["edges"]):
                    source,target=characters[a],characters[b]
                    atlas.pattern(kind,edge_index,source,target,evidence)
                    key=(kind,source["id"],source["capability"],target["id"],target["capability"])
                    rel=relationships[key]
                    rel.update(kind=kind,source=source,target=target)
                    rel["occurrences"]+=1;rel["record_ids"].add(uid)
                    if len(rel["examples"])<3 and not any(e["record_id"]==uid for e in rel["examples"]):
                        rel["examples"].append(evidence)
    def finish(g):
        result={k:v for k,v in g.items() if k!="record_ids"}
        result["records"]=len(g["record_ids"])
        return result
    recurring=[finish(g) for g in relationships.values() if len(g["record_ids"])>=2]
    recurring.sort(key=lambda g:(-g["records"],-g["occurrences"],g["kind"],g["source"]["id"],g["target"]["id"],g["source"]["capability"],g["target"]["capability"]))
    return dict(version=1,atlas=atlas.result(),coverage=coverage,patterns=[finish(groups[k]) for k in KINDS],
                relationships=recurring[:50],relationship_total=len(recurring),
                limits=dict(records=MAX_RECORDS,plies_per_record=MAX_PLIES_PER_RECORD,total_plies=MAX_TOTAL_PLIES,relationships=50),
                reason="Counts describe selected distinct saved records, not unique real-world matches, player ability or improvement. Both sides and all selected rulesets are included.")
