"""Exact one-move conversion studies: mate first, minimize captures second.
The preference is an exercise constraint, not a new chess rule.
"""
import chess

STUDIES=[
 ("full-board","Resolve before attrition",None,["f2f3","e7e5","g2g4"],
  "Deliver checkmate while retaining as many pieces on the board as possible.",
  "Look at the exposed diagonal toward the white king.",
  "Qh4# ends the game while all 32 pieces remain. The king's exposure, not the material balance, decides the outcome."),
 ("material-temptation","Choose resolution over material","6k1/5ppp/8/8/8/8/8/Kn2R3 w - - 0 1",[],
  "Deliver checkmate in one move with the fewest captures.",
  "The loose knight is tempting, but the opposing king is trapped behind its pawns.",
  "Re8# resolves the position without taking the loose knight. Winning material is unnecessary when mate is already available."),
 ("stalemate","Restrict without stalemating","7k/8/5KQ1/8/8/8/8/8 w - - 0 1",[],
  "Deliver checkmate in one; do not mistake confinement for checkmate.",
  "The queen must give check, and the opposing king must have no legal response.",
  "Qg7# gives check with the queen protected by the king. A position with no legal move but no check is stalemate, not victory."),
 ("necessary-capture","Capture when resolution requires it",None,["e2e4","e7e5","d1h5","b8c6","f1c4","g8f6"],
  "Deliver checkmate in one with the minimum necessary captures.",
  "The bishop protects f7. A queen capture can resolve the position immediately.",
  "Qxf7# requires a capture. Restraint means avoiding unnecessary captures, not refusing necessary ones."),
]

def assess(board,move):
    if move not in board.legal_moves:raise ValueError("Illegal conversion move")
    before=len(board.piece_map());capture=board.is_capture(move)
    after=board.copy();after.push(move)
    return dict(move=move.uci(),san=board.san(move),capture=int(capture),pieces_before=before,
                pieces_after=len(after.piece_map()),check=after.is_check(),checkmate=after.is_checkmate(),
                stalemate=after.is_stalemate(),legal_replies=after.legal_moves.count())

def candidates(board):
    return [assess(board,m) for m in sorted(board.legal_moves,key=lambda m:m.uci())]

def optimal(board):
    mates=[r for r in candidates(board) if r["checkmate"]]
    if not mates:return []
    cost=min(r["capture"] for r in mates)
    return [r for r in mates if r["capture"]==cost]

def lessons():
    out={}
    for kind,title,fen,prefix,goal,hint,explanation in STUDIES:
        b=chess.Board(fen) if fen else chess.Board();san=[]
        for uci in prefix:
            move=chess.Move.from_uci(uci)
            if move not in b.legal_moves:raise RuntimeError("Illegal conversion prefix: "+kind)
            san.append(b.san(move));b.push(move)
        if not b.is_valid() or b.is_game_over():raise RuntimeError("Invalid conversion position: "+kind)
        choices=optimal(b)
        if not choices:raise RuntimeError("No conversion solution: "+kind)
        uid="conversion-"+kind
        out[uid]=dict(id=uid,motif=kind,title=title,fen=b.fen(),solution=choices[0]["move"],
            goal=goal,hint=hint,explanation=explanation,arrows=[],side="white" if b.turn else "black",
            course="conversion",conversion_kind=kind,prefix_san=san,
            conversion=dict(pieces_before=len(b.piece_map()),horizon="mate-in-one"))
    return out

def attempt(lesson,board,move,reveal):
    choices=optimal(board)
    if reveal:move=choices[0]["move"]
    if not isinstance(move,str):raise ValueError("Choose a move")
    try:m=chess.Move.from_uci(move)
    except ValueError:raise ValueError("Invalid move")
    if m not in board.legal_moves:return dict(status="illegal",message="That move is not legal in this position.")
    row=assess(board,m);met=any(r["move"]==move for r in choices)
    report=dict(attempt=row,met=met)
    if not met:
        why=("Stalemate: no legal reply, but the king is not in check." if row["stalemate"] else
             "Checkmate, but another mating move requires fewer captures." if row["checkmate"] else
             "Material captured, but the position is not resolved." if row["capture"] else
             "The move does not deliver checkmate.")
        return dict(status="retry",conversion_report=report,message=row["san"]+" — "+why+" Original board retained.")
    report["minimum_captures"]=choices[0]["capture"]
    report["equivalent_mates"]=[r["san"] for r in choices]
    board.push(m)
    return dict(status="revealed" if reveal else "solved",move=move,san=row["san"],
        pieces={chess.square_name(s):p.symbol() for s,p in board.piece_map().items()},
        arrows=[(move[:2],move[2:4])],title=lesson["title"],checkmate=True,
        explanation=lesson["explanation"] if move==lesson["solution"] else "Checkmate achieved with the minimum number of captures for this exercise.",
        conversion_report=report)
