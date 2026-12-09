"""Source-bound recognition and transfer using admitted Academy geometry."""
import chess
from academy import CATALOG
from dream import replay
from rehearsal import roots,SOURCES
from pattern_observatory import observations,piece_map
from practice_identity import position_id
from transfer_lab import candidates,practice,MOTIFS

MODES=("recognition","application","mixed")
TITLES=dict(fork="Knight fork",pin="Absolute pin",discovery="Discovered attack",coordination="New friendly protection")

def source(vault,uid,root,line,origin,kind):
    game,audit,_=vault.decode(vault._read_bytes(uid))
    if type(root) is not int or root not in roots(game,audit) or kind not in MOTIFS:
        raise ValueError("Unknown pattern evidence root or category.")
    if not isinstance(line,list) or not 1<=len(line)<=24 or any(not isinstance(x,str) for x in line):
        raise ValueError("Invalid pattern evidence path.")
    if origin=="actual":
        if line!=[game.history[root]["uci"]]:raise ValueError("Not the recorded root move.")
    elif origin=="imagined":
        found=False
        for name in SOURCES:
            entries=getattr(audit,name)
            for row in entries.values() if isinstance(entries,dict) else entries:
                if not row["superseded"] and row["ply"]==root and row["line"][:len(line)]==line:
                    found=True
        if not found:raise ValueError("Path not present in saved deliberations.")
    else:raise ValueError("Invalid pattern evidence source.")
    initial=game.at_ply(root).board
    before,_=replay(initial,line[:-1])
    after,_=replay(before,line[-1:])
    move=chess.Move.from_uci(line[-1])
    if not any(p["kind"]==kind for p in observations(before,after,move)):
        raise ValueError("Requested pattern not established by evidence move.")
    return initial,before,after

def run(vault,uid,root,line,origin,kind,mode,variant,action,move=None,category=None):
    if mode not in MODES or action not in ("open","attempt","cue","reveal"):
        raise ValueError("Unknown transfer mode or action.")
    initial,before,after=source(vault,uid,root,line,origin,kind)
    # Exclude source root, exact evidence pre/post geometry and their color mirrors.
    excluded={position_id(b) for board in (initial,before,after) for b in (board,board.mirror())}
    catalog={key:lesson for key,lesson in CATALOG.items() if position_id(chess.Board(lesson["fen"])) not in excluded}
    transfer_mode="mixed-transfer" if mode=="mixed" else "transfer"
    seed=uid+":"+str(root)+":"+":".join(line)+":"+origin+":"+kind+":"+mode
    if mode!="recognition":
        data=practice(catalog,before,kind,transfer_mode,seed,variant,action,move)
        if mode=="application" and data["status"]!="unavailable":data["objective"]=TITLES[kind]
        return dict(data,exercise=mode)
    pool=candidates(catalog,before,kind,transfer_mode,seed)
    if type(variant) is not int or not 0<=variant<len(pool):
        if not pool and variant==0:return dict(exercise=mode,status="unavailable",variant_count=0)
        raise ValueError("Invalid recognition position.")
    uid,motif,lesson=pool[variant]
    board=chess.Board(lesson["fen"]);m=chess.Move.from_uci(lesson["solution"])
    result=board.copy(stack=False);result.push(m)
    patterns=observations(board,result,m)
    response=dict(exercise=mode,variant=variant,variant_count=len(pool),status="ready",
                  pieces=piece_map(result),before=piece_map(board),side="white" if board.turn else "black",
                  position_id=position_id(board),scope="Recognize one newly established geometric category in an authored before/after example. Multiple categories may be present; prior exposure is unknown.")
    if action=="open":return response
    if action=="cue":raise ValueError("Recognition has no category cue; reveal explicitly instead.")
    if action=="attempt":
        if category not in MOTIFS:raise ValueError("Choose a known pattern category.")
        matches=[p for p in patterns if p["kind"]==category]
        return dict(response,status="recognized" if matches else "different",selected=category,patterns=matches)
    return dict(response,status="revealed",study_id=uid,reference=dict(san=board.san(m),uci=m.uci(),patterns=patterns))
