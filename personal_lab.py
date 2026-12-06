"""Read-only practice from verified completed archive records.

The recorded move is a historical reference, not an optimal solution.
Only the submitted alternative is examined; no move search or engine.
"""
import chess
from semantic import Game
from pattern_observatory import observe,observations,piece_map
from practice_identity import position_id

MAX_PLIES=400
MODES=("recall","application","transfer","mixed-transfer")

def load(archive,uid):
    record=archive.read_record(uid)
    moves=record["moves"]
    if not isinstance(moves,list) or len(moves)>MAX_PLIES:
        raise ValueError("Personal laboratory replay limit: 400 plies.")
    game=Game.from_record(record)
    if not game.result_info()[0]:
        raise ValueError("Personal laboratory requires a finished archived record.")
    return game

def run(archive,uid,action,ply=None,pattern_index=None,mode="recall",move=None,variant=0):
    if action not in ("list","open","attempt","reveal","cue") or mode not in MODES:
        raise ValueError("Invalid laboratory action or mode")
    game=load(archive,uid)
    moments=observe(game)["items"]
    if action=="list":
        return dict(version=1,record_id=uid,items=[
            dict(ply=m["ply"],pattern_index=i,side=m["side"],kind=p["kind"],title=p["title"])
            for m in moments for i,p in enumerate(m["patterns"])])
    if type(ply) is not int or type(pattern_index) is not int or pattern_index<0:
        raise ValueError("Invalid laboratory moment")
    moment=next((m for m in moments if m["ply"]==ply),None)
    if moment is None or pattern_index>=len(moment["patterns"]):
        raise ValueError("No such recorded pattern")
    target=moment["patterns"][pattern_index]
    board=chess.Board()
    for event in game.history[:ply-1]:board.push_uci(event["uci"])
    if mode in ("transfer","mixed-transfer"):
        from academy import CATALOG
        from transfer_lab import practice
        answer=practice(CATALOG,board,target["kind"],mode,uid+":"+str(ply)+":"+str(pattern_index),variant,action,move)
        return dict(answer,version=1,record_id=uid,ply=ply,pattern_index=pattern_index)
    if action=="cue":raise ValueError("Cue is available only for transfer positions")
    response=dict(version=1,record_id=uid,ply=ply,pattern_index=pattern_index,side=moment["side"],mode=mode,
                  kind=target["kind"],title=target["title"],pieces=piece_map(board),position_id=position_id(board),
                  check=board.is_check(),castling=board.castling_xfen(),en_passant=chess.square_name(board.ep_square) if board.has_legal_en_passant() else None,
                  scope="Classical chess geometry only; Journey costs and decision clocks are not simulated. Recorded moves are not certified best moves.")
    if action=="open":return dict(response,status="ready")
    def reference():
        return dict(uci=moment["uci"],san=moment["san"],pieces=moment["after"],pattern=target)
    if action=="reveal":return dict(response,status="revealed",reference=reference())
    try:
        if not isinstance(move,str) or len(move) not in (4,5):raise ValueError()
        candidate=chess.Move.from_uci(move)
    except ValueError:return dict(response,status="illegal")
    if candidate not in board.legal_moves:return dict(response,status="illegal")
    after=board.copy(stack=False);after.push(candidate)
    found=[p for p in observations(board,after,candidate) if p["kind"]==target["kind"]]
    attempt=dict(uci=candidate.uci(),san=board.san(candidate),pieces=piece_map(after),patterns=found)
    if candidate.uci()==moment["uci"]:
        return dict(response,status="recorded",attempt=attempt,reference=reference())
    if mode=="application" and found:
        return dict(response,status="related",attempt=attempt)
    return dict(response,status="different",attempt=attempt)
