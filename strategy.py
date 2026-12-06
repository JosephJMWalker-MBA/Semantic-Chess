"""Objective-based quiet-move studies, independent of live game and engine.

The predicates measure named local properties, not overall chess strength.
All legal moves are considered. A passing move satisfies this exercise only.
"""
import chess

STUDIES=[
    ("outpost","Occupy a supported outpost","6k1/p4ppp/8/8/4PN2/2N5/P7/6K1 w - - 0 1",
     "Place a knight on d5, supported by a friendly pawn and without an opposing pawn on either adjacent file ahead of it.",
     "Both knights can reach d5. The e4 pawn supports the square.",
     "A knight on d5 has pawn support and cannot currently be challenged by an advancing enemy pawn from either adjacent file. Other enemy pieces may still contest it."),
    ("half-open","Activate a rook on a half-open file","6k1/p4ppp/2p5/8/3PP3/8/P6P/R4RK1 w - - 0 1",
     "Move either rook to the c-file, with an unobstructed attack on the opposing c6 pawn.",
     "There is no friendly c-pawn. Both rooks can reach c1.",
     "The rook occupies a half-open file and attacks c6. This establishes pressure, not a guarantee of winning the pawn."),
    ("counterplay","Contest a central square","6k1/pp3ppp/5n2/8/8/8/P2P1P1P/6K1 w - - 0 1",
     "Add a friendly pawn attack on e4 without capturing or giving check.",
     "A pawn from either adjacent file can advance one square to attack e4.",
     "A pawn now attacks e4, making a future knight occupation contestable. This does not make every enemy move to e4 illegal."),
    ("mobility","Improve the corner knight","6k1/pp3ppp/8/8/8/8/7P/N5K1 w - - 0 1",
     "Move the knight from a1 so it has at least five geometrically available destinations.",
     "Count the knight's destinations before and after moving, excluding friendly occupied squares.",
     "The knight has more geometric mobility. More destinations can create options, but this count is not a full safety or strategic evaluation."),
]

def inspect(kind,board,side):
    """Feature value in the specified side's perspective, regardless of turn."""
    if kind=="outpost":
        square=chess.D5
        supported=bool(board.attackers(side,square)&board.pieces(chess.PAWN,side))
        adjacent=any(chess.square_file(p) in (2,4) and chess.square_rank(p)>4
                     for p in board.pieces(chess.PAWN,not side))
        return int(board.piece_at(square)==chess.Piece(chess.KNIGHT,side) and supported and not adjacent)
    if kind=="half-open":
        return sum(chess.square_file(r)==2 and chess.C6 in board.attacks(r)
                   for r in board.pieces(chess.ROOK,side)) if (
                   not board.pieces(chess.PAWN,side)&chess.SquareSet(chess.BB_FILE_C)
                   and board.piece_at(chess.C6)==chess.Piece(chess.PAWN,not side)) else 0
    if kind=="counterplay":
        return len(board.attackers(side,chess.E4)&board.pieces(chess.PAWN,side))
    if kind=="mobility":
        knights=board.pieces(chess.KNIGHT,side)
        if len(knights)!=1:raise ValueError("Mobility study requires exactly one learner knight")
        square=next(iter(knights))
        return len(board.attacks(square)&~chess.SquareSet(board.occupied_co[side]))
    raise ValueError("Unknown strategic objective")

LABELS={"outpost":"Supported d5 occupation","half-open":"Rooks attacking c6 from c-file",
        "counterplay":"Friendly pawn attacks on e4","mobility":"Geometrically available knight destinations"}

def assess(kind,board,move):
    if move not in board.legal_moves:raise ValueError("Illegal strategy move")
    side=board.turn;before=inspect(kind,board,side);piece=board.piece_type_at(move.from_square)
    after=board.copy();after.push(move)
    value=inspect(kind,after,side)
    required={"outpost":chess.KNIGHT,"half-open":chess.ROOK,"counterplay":chess.PAWN,"mobility":chess.KNIGHT}[kind]
    quiet=not board.is_capture(move) and not after.is_check()
    threshold=5 if kind=="mobility" else 1
    success=quiet and piece==required and value>=threshold and value>before
    return dict(met=success,label=LABELS[kind],before=before,after=value,threshold=threshold,quiet=quiet)

def accepted(kind,board):
    return sorted(m.uci() for m in board.legal_moves if assess(kind,board,m)["met"])

def lessons():
    result={}
    for kind,title,fen,goal,hint,explanation in STUDIES:
        board=chess.Board(fen)
        if not board.is_valid():raise RuntimeError("Invalid strategy position: "+kind)
        moves=accepted(kind,board)
        if len(moves)<2:raise RuntimeError("Strategy study requires alternatives: "+kind)
        uid="strategy-"+kind
        result[uid]=dict(id=uid,motif=kind,title=title,fen=board.fen(),solution=moves[0],
            goal=goal,hint=hint,explanation=explanation,arrows=[],side="white",course="strategy",
            objective=kind,objective_label=LABELS[kind],objective_before=inspect(kind,board,board.turn),
            objective_threshold=5 if kind=="mobility" else 1)
    return result

def attempt(lesson,board,move,reveal):
    if reveal:move=accepted(lesson["objective"],board)[0]
    if not isinstance(move,str):raise ValueError("Choose a move")
    try:m=chess.Move.from_uci(move)
    except ValueError:raise ValueError("Invalid move")
    if m not in board.legal_moves:return {"status":"illegal","message":"That move is not legal in this position."}
    report=assess(lesson["objective"],board,m)
    san=board.san(m)
    if not report["met"]:
        return dict(status="retry",objective=report,message=san+" is legal, but does not meet this study's stated objective. It is not necessarily a bad chess move.")
    board.push(m)
    arrows=[(move[:2],move[2:4])]
    if lesson["objective"]=="outpost":arrows.append(("e4","d5"))
    if lesson["objective"]=="half-open":arrows.append((move[2:4],"c6"))
    if lesson["objective"]=="counterplay":arrows.append((move[2:4],"e4"))
    return dict(status="revealed" if reveal else "solved",move=move,san=san,
        pieces={chess.square_name(s):p.symbol() for s,p in board.piece_map().items()},arrows=arrows,
        title=lesson["title"],explanation=lesson["explanation"],checkmate=board.is_checkmate(),objective=report)
