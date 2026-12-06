"""Declared priorities among incompatible local objectives, not a chess evaluation."""
import chess

STUDIES=[
 ("knight-posts","One knight, two assignments","6k1/p1p2ppp/8/8/P3P3/2N5/8/6K1 w - - 0 1",
  "Choose which supported knight post to occupy this turn.",
  "The c3 knight can reach both posts; each has friendly pawn support.",
  [("center","Central post d5","d5","e4"),("flank","Queenside post b5","b5","a4")]),
 ("rook-files","One rook, two pressure points","6k1/pp3pp1/2p4p/8/8/8/P5K1/R7 w - - 0 1",
  "Choose which opposing pawn to pressure along a half-open file.",
  "The rook can reach either file from a1, but cannot occupy both.",
  [("queenside","Pressure c6 from c-file","c6","c"),("kingside","Pressure h6 from h-file","h6","h")]),
]

def values(lesson,board,side):
    result={}
    for key,label,target,support in lesson["targets"]:
        sq=chess.parse_square(target)
        if lesson["priority_kind"]=="knight-posts":
            src=chess.parse_square(support)
            met=(board.piece_at(sq)==chess.Piece(chess.KNIGHT,side)
                 and board.piece_at(src)==chess.Piece(chess.PAWN,side)
                 and sq in board.attacks(src))
        else:
            file=ord(support)-97
            met=(board.piece_at(sq)==chess.Piece(chess.PAWN,not side)
                 and not any(chess.square_file(p)==file for p in board.pieces(chess.PAWN,side))
                 and any(chess.square_file(r)==file and sq in board.attacks(r)
                         for r in board.pieces(chess.ROOK,side)))
        result[key]=int(bool(met))
    return result

def assess(lesson,board,move):
    if move not in board.legal_moves:raise ValueError("Illegal priority move")
    side=board.turn;after=board.copy();after.push(move)
    required=chess.KNIGHT if lesson["priority_kind"]=="knight-posts" else chess.ROOK
    eligible=(board.piece_type_at(move.from_square)==required and not board.is_capture(move) and not after.is_check())
    return eligible,values(lesson,after,side)

def candidates(lesson,board):
    return [(m.uci(),v) for m in sorted(board.legal_moves,key=lambda m:m.uci())
            for eligible,v in [assess(lesson,board,m)] if eligible]

def dominates(a,b):
    return all(a[k]>=b[k] for k in b) and any(a[k]>b[k] for k in b)

def lessons():
    result={}
    for kind,title,fen,goal,hint,targets in STUDIES:
        b=chess.Board(fen)
        if not b.is_valid():raise RuntimeError("Invalid priority study: "+kind)
        uid="priority-"+kind
        x=dict(id=uid,motif=kind,title=title,fen=b.fen(),goal=goal,hint=hint,
               explanation="Evaluate execution against the declared priority, not an overall position score.",
               arrows=[],side="white",course="priority",priority_kind=kind,targets=targets,
               priorities=[dict(id=k,label=label) for k,label,_,_ in targets])
        rows=candidates(x,b);keys=[k for k,_,_,_ in targets]
        if any(values(x,b,b.turn).values()):raise RuntimeError("Priority already achieved: "+uid)
        if any(all(v.values()) for _,v in rows):raise RuntimeError("Objectives not incompatible: "+uid)
        if any(not any(v[k] for _,v in rows) for k in keys):raise RuntimeError("Missing priority alternative: "+uid)
        x["solution"]=next(m for m,v in rows if v[keys[0]])
        result[uid]=x
    return result

def attempt(lesson,board,move,reveal,priority):
    keys={p["id"] for p in lesson["priorities"]}
    if not isinstance(priority,str) or priority not in keys:raise ValueError("Declare a valid priority before moving")
    rows=candidates(lesson,board)
    if reveal:move=next(m for m,v in rows if v[priority])
    if not isinstance(move,str):raise ValueError("Choose a move")
    try:m=chess.Move.from_uci(move)
    except ValueError:raise ValueError("Invalid move")
    if m not in board.legal_moves:return dict(status="illegal",message="That move is not legal in this position.")
    eligible,v=assess(lesson,board,m);san=board.san(m)
    met=eligible and bool(v[priority])
    dominated=any(dominates(other,v) for _,other in rows) if eligible else None
    report=dict(declared=priority,met=met,eligible=eligible,dominated=dominated,
                criteria=[dict(label=p["label"],before=0,after=v[p["id"]],threshold=1,comparator="at-least",
                               met=bool(v[p["id"]]),selected=p["id"]==priority) for p in lesson["priorities"]])
    if not met:
        reason=("This is not an eligible quiet move by the assigned piece." if not eligible else
                "The move serves the other priority, not the one declared." if any(v.values()) else
                "Neither local objective is achieved.")
        return dict(status="retry",priority_report=report,message=san+" — "+reason+" Original board retained.")
    board.push(m)
    return dict(status="revealed" if reveal else "solved",move=move,san=san,
        pieces={chess.square_name(s):p.symbol() for s,p in board.piece_map().items()},
        arrows=[(move[:2],move[2:4])],title=lesson["title"],checkmate=board.is_checkmate(),priority_report=report,
        explanation="Declared priority achieved. The other objective remains unmet this turn. This is a valid tradeoff under the stated criteria, not a claim of best play.")
