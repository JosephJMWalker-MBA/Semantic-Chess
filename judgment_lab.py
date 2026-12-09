"""Explicit objectives, one-move consequences, and counterfactual comparison.
Only authored Academy positions are admitted. No engine or live board input.
"""
from functools import lru_cache
import chess
from pattern_observatory import piece_map
from practice_identity import position_id
import priority_lab
import decision_lab
import conversion_lab

CASES={
 "resolution":dict(study="conversion-material-temptation",title="Resolution or material?",
    context="The game can end immediately, but an opposing knight is also available to capture. Choose what this move should accomplish.",
    priorities=[("mate","Resolve the game by checkmate"),("capture","Capture an opposing piece")],
    criteria=[("mate","Immediate checkmate"),("capture","Opposing piece captured"),("retained","Pieces remaining on the board")]),
 "assignment":dict(study="priority-knight-posts",title="One knight, two responsibilities",
    context="A knight cannot occupy both supported posts at once. Declare the assignment you intend to fulfill.",
    priorities=[("center","Occupy the supported central post d5"),("flank","Occupy the supported queenside post b5")],
    criteria=[("center","Supported central post"),("flank","Supported queenside post")]),
 "preservation":dict(study="decision-mobility-safety",title="Mobility with or without a safeguard",
    context="Increase the corner knight's mobility. Decide whether the immediate-capture safeguard is part of your objective.",
    priorities=[("mobility","Reach the mobility threshold"),("guarded","Reach the threshold and prevent immediate legal capture")],
    criteria=[("mobility","Mobility threshold reached"),("safe","No immediate legal capture of the learner knight"),("guarded","Both conditions met")]),
}

def labels(items):return [dict(id=k,label=v) for k,v in items]

def evaluate(case_id,lesson,board,move):
    if move not in board.legal_moves:raise ValueError("Illegal judgment move")
    after=board.copy();after.push(move)
    result=dict(move=move.uci(),san=board.san(move),pieces=piece_map(after),
                check=after.is_check(),checkmate=after.is_checkmate(),stalemate=after.is_stalemate(),
                legal_replies=after.legal_moves.count(),counterexample=None)
    if case_id=="resolution":
        row=conversion_lab.assess(board,move)
        values=dict(mate=int(row["checkmate"]),capture=row["capture"],retained=row["pieces_after"])
    elif case_id=="assignment":
        eligible,v=priority_lab.assess(lesson,board,move)
        values={key:int(eligible and bool(value)) for key,value in v.items()}
    else:
        assessed=decision_lab.assess(lesson,board,move)
        primary,secondary=assessed["criteria"]
        values=dict(mobility=int(primary["met"]),safe=int(secondary["met"]),guarded=int(assessed["met"]))
        result.update(counterexample=assessed["counterexample"],counterexample_uci=assessed["counterexample_uci"])
    return dict(result,values=values)

@lru_cache(maxsize=3)
def admitted(case_id):
    from academy import CATALOG
    case=CASES[case_id]
    lesson=CATALOG[case["study"]]
    board=chess.Board(lesson["fen"])
    if not board.is_valid() or board.is_game_over():raise RuntimeError("Invalid judgment position")
    rows=[evaluate(case_id,lesson,board,m) for m in sorted(board.legal_moves,key=lambda m:m.uci())]
    keys=[key for key,_ in case["priorities"]]
    if any(not any(r["values"][k] for r in rows) for k in keys):
        raise RuntimeError("Unreachable judgment objective")
    if not any(r["values"][keys[0]]!=r["values"][keys[1]] for r in rows):
        raise RuntimeError("No differentiating judgment choice")
    return lesson,tuple(rows)

def catalog():
    result=[]
    for uid,case in CASES.items():
        lesson,_=admitted(uid);board=chess.Board(lesson["fen"])
        result.append(dict(id=uid,title=case["title"],context=case["context"],
            priorities=labels(case["priorities"]),criteria=labels(case["criteria"]),
            side="white" if board.turn else "black",pieces=piece_map(board),position_id=position_id(board)))
    return dict(version=1,cases=result,scope="One committed move and, for the safeguard, one possible opposing reply. Not a general position evaluation or a measure of wisdom.")

def attempt(case_id,priority,move,compare=False):
    if not isinstance(case_id,str) or case_id not in CASES:raise ValueError("Unknown judgment case")
    case=CASES[case_id]
    if not isinstance(priority,str) or priority not in dict(case["priorities"]):raise ValueError("Declare a valid priority")
    if type(compare) is not bool:raise ValueError("Invalid comparison flag")
    if not isinstance(move,str) or len(move) not in (4,5):raise ValueError("Choose a move")
    lesson,rows=admitted(case_id)
    row=next((r for r in rows if r["move"]==move),None)
    if row is None:return dict(version=1,status="illegal",case_id=case_id,declared=priority)
    answer=dict(version=1,status="examined",case_id=case_id,declared=priority,
                met=bool(row["values"][priority]),attempt=row,criteria=labels(case["criteria"]))
    if compare:
        # Examples only, ordered deterministically; the learner's original choice is unchanged.
        examples=[]
        for key,label in case["priorities"]:
            qualifying=[r for r in rows if r["values"][key]]
            sample=next((r for r in qualifying if not r["values"][priority]),qualifying[0]) if key!=priority else qualifying[0]
            examples.append(dict(priority=key,label=label,qualifying_count=len(qualifying),example=sample))
        answer["comparison"]=examples
    return answer
