"""Paired strategic objectives: local improvement subject to preservation.
No weighted evaluation, tactical guarantee beyond stated horizon or live authority.
"""
import chess
import strategy

STUDIES=[
 ("outpost-guard","Outpost · preserve the defender","outpost",
  "6k1/p4ppp/5n2/8/4PN2/2N5/P7/6K1 w - - 0 1",
  "Occupy the supported d5 outpost while retaining at least one friendly knight attack on e4.",
  "Both knights can reach d5. Which knight currently defends e4?",
  "Nd5 with the f4 knight preserves the c3 knight's defense of e4. The local objective is satisfied, not an evaluation of the entire position.",
  "Friendly knights attacking e4"),
 ("rook-guard","File pressure · preserve the defender","half-open",
  "6k1/p4ppp/2p5/3b4/3PP3/8/P6P/R4RK1 w - - 0 1",
  "Attack c6 with a rook on the half-open c-file while retaining a friendly rook attack on a2.",
  "The bishop on d5 attacks a2. Which rook currently protects that pawn?",
  "The f1 rook can activate on c1 while the a1 rook continues protecting a2. One move accomplishes both local goals.",
  "Friendly rooks attacking a2"),
 ("mobility-safety","Knight mobility · anticipate the reply","mobility",
  "6k1/1p3ppp/8/8/p7/8/7P/N5K1 w - - 0 1",
  "Increase the corner knight's geometric mobility to at least five destinations without allowing an immediate legal capture of that knight.",
  "Both knight moves increase mobility. Look at the black pawn on a4 and consider its next move.",
  "Nc2 increases mobility without allowing an immediate legal capture of the knight. This one-reply check does not establish long-term safety.",
  "Immediate legal captures of the learner knight"),
]

def preservation(kind,board,side):
    if kind=="outpost-guard":
        return len(board.attackers(side,chess.E4)&board.pieces(chess.KNIGHT,side))
    if kind=="rook-guard":
        return len(board.attackers(side,chess.A2)&board.pieces(chess.ROOK,side))
    raise ValueError("Unknown preservation objective")

def capture_replies(board,side,square):
    if board.turn==side:raise ValueError("Expected opposing turn")
    return [m for m in sorted(board.legal_moves,key=lambda m:m.uci())
            if m.to_square==square and board.is_capture(m)]

def assess(lesson,board,move):
    if move not in board.legal_moves:raise ValueError("Illegal decision move")
    side=board.turn;kind=lesson["decision_kind"]
    primary=strategy.assess(lesson["primary"],board,move)
    after=board.copy();after.push(move)
    if kind=="mobility-safety":
        # Follow the learner's knight even if a different piece was moved.
        knight=next(iter(after.pieces(chess.KNIGHT,side)))
        replies=capture_replies(after,side,knight)
        secondary=dict(label=lesson["secondary_label"],before=None,after=len(replies),
                       comparator="at-most",threshold=0,met=not replies)
    else:
        before=preservation(kind,board,side);value=preservation(kind,after,side)
        secondary=dict(label=lesson["secondary_label"],before=before,after=value,
                       comparator="at-least",threshold=max(1,before),met=value>=max(1,before))
        replies=[]
    primary=dict(primary,comparator="at-least")
    return dict(met=primary["met"] and secondary["met"],criteria=[primary,secondary],
                counterexample=after.san(replies[0]) if replies else None,
                counterexample_uci=replies[0].uci() if replies else None)

def accepted(lesson,board):
    return sorted(m.uci() for m in board.legal_moves if assess(lesson,board,m)["met"])

def lessons():
    result={}
    for kind,title,primary,fen,goal,hint,explanation,label in STUDIES:
        board=chess.Board(fen)
        if not board.is_valid():raise RuntimeError("Invalid decision position: "+kind)
        uid="decision-"+kind
        lesson=dict(id=uid,motif=kind,title=title,fen=board.fen(),goal=goal,hint=hint,
                    explanation=explanation,arrows=[],side="white",course="decision",
                    decision_kind=kind,primary=primary,secondary_label=label)
        solutions=accepted(lesson,board)
        if not solutions:raise RuntimeError("No decision solution: "+uid)
        if not any(strategy.assess(primary,board,m)["met"] and not assess(lesson,board,m)["met"]
                   for m in board.legal_moves):
            raise RuntimeError("Decision requires a genuine tradeoff: "+uid)
        lesson["solution"]=solutions[0]
        lesson["criteria"]=[
            dict(label=strategy.LABELS[primary],before=strategy.inspect(primary,board,board.turn),
                 comparator="at-least",threshold=5 if primary=="mobility" else 1),
            dict(label=label,before=None if kind=="mobility-safety" else preservation(kind,board,board.turn),
                 comparator="at-most" if kind=="mobility-safety" else "at-least",
                 threshold=0 if kind=="mobility-safety" else max(1,preservation(kind,board,board.turn)))
        ]
        result[uid]=lesson
    return result

def attempt(lesson,board,move,reveal):
    if reveal:move=accepted(lesson,board)[0]
    if not isinstance(move,str):raise ValueError("Choose a move")
    try:m=chess.Move.from_uci(move)
    except ValueError:raise ValueError("Invalid move")
    if m not in board.legal_moves:return {"status":"illegal","message":"That move is not legal in this position."}
    report=assess(lesson,board,m);san=board.san(m)
    if not report["met"]:
        message=san+" is legal, but does not satisfy both stated objectives."
        if report["counterexample"]:message+=" Opponent can reply "+report["counterexample"]+"."
        return dict(status="retry",decision=report,message=message+" Original position retained; this is not a full chess evaluation.")
    board.push(m)
    arrows=[(move[:2],move[2:4])]
    if lesson["decision_kind"]=="outpost-guard":arrows.extend([("e4","d5"),("c3","e4")])
    if lesson["decision_kind"]=="rook-guard":arrows.extend([("c1","c6"),("a1","a2")])
    return dict(status="revealed" if reveal else "solved",move=move,san=san,
        pieces={chess.square_name(s):p.symbol() for s,p in board.piece_map().items()},arrows=arrows,
        title=lesson["title"],explanation=lesson["explanation"],checkmate=board.is_checkmate(),decision=report)
