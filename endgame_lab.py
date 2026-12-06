"""Bounded king-and-pawn lessons. Promotion is not a proof of eventual mate."""
import chess

def mirror_move(uci):
    return "".join(chess.square_name(chess.square_mirror(chess.parse_square(s))) for s in (uci[:2],uci[2:4]))+uci[4:]

def promotion_choices(board):
    """Every legal promotion retaining rook/queen material without immediate draw or capture."""
    choices=[]
    for m in sorted(board.legal_moves,key=lambda m:m.uci()):
        if m.promotion not in (chess.QUEEN,chess.ROOK):continue
        trial=board.copy();trial.push(m)
        if trial.is_game_over() and not trial.is_checkmate():continue
        if any(r.to_square==m.to_square and trial.is_capture(r) for r in trial.legal_moves):continue
        choices.append(m.uci())
    return choices

def opposition(board,side):
    a,b=board.king(side),board.king(not side)
    return ((chess.square_file(a)==chess.square_file(b) and abs(chess.square_rank(a)-chess.square_rank(b))==2)
            or (chess.square_rank(a)==chess.square_rank(b) and abs(chess.square_file(a)-chess.square_file(b))==2))

def lessons():
    rows={}
    def add(kind,title,board,goal,hint,choices,**extra):
        if not board.is_valid() or not choices or any(chess.Move.from_uci(m) not in board.legal_moves for m in choices):
            raise RuntimeError("Invalid endgame lesson: "+kind)
        uid="endgame-"+kind
        rows[uid]=dict(id=uid,motif=kind,title=title,fen=board.fen(),solution=choices[0],choices=choices,
            goal=goal,hint=hint,explanation="",arrows=[],side="white" if board.turn else "black",course="endgame",
            endgame_kind=kind,endgame=dict(horizon=2 if "reply" in extra else 1),**extra)
    b=chess.Board("8/8/4k3/8/8/4K3/3P4/8 w - - 0 1")
    moves=[]
    for m in b.legal_moves:
        trial=b.copy();trial.push(m)
        if b.piece_type_at(m.from_square)==chess.KING and opposition(trial,b.turn):moves.append(m.uci())
    add("opposition","King opposition",b,"Establish direct opposition: kings on the same file or rank with one square between, opponent to move.",
        "Advance the king rather than the pawn.",sorted(moves))
    for color in ("white","black"):
        b=chess.Board("7k/5K2/P7/8/8/8/8/8 w - - 0 1")
        key,reply="a6a7","h8h7"
        if color=="black":b=b.mirror();key,reply=mirror_move(key),mirror_move(reply)
        trial=b.copy()
        if chess.Move.from_uci(key) not in trial.legal_moves:raise RuntimeError("Invalid pawn advance")
        trial.push_uci(key)
        if {m.uci() for m in trial.legal_moves}!={reply}:raise RuntimeError("Expected unique defense")
        trial.push_uci(reply)
        final=promotion_choices(trial)
        if len(final)!=2:raise RuntimeError("Expected rook and queen promotions")
        add("escort-"+color,"King escort · protected promotion route",b,
            "Advance the pawn, then promote to a queen or rook without immediate capture or draw.",
            "The king restricts the opposing king. Advance the pawn.",[key],reply=reply,final_choices=final)
    b=chess.Board("8/k1P5/2K5/8/8/8/8/8 w - - 0 1")
    choices=promotion_choices(b)
    if choices!=["c7c8r"]:raise RuntimeError("Expected rook underpromotion")
    trial=b.copy();trial.push_uci("c7c8q")
    if not trial.is_stalemate():raise RuntimeError("Queen promotion must stalemate")
    add("underpromotion","Choose capability, not maximum material",b,
        "Promote to a rook or queen without an immediate draw or capture.",
        "Before choosing a queen, count the defending king's legal moves.",choices)
    return rows

def attempt(lesson,board,move,reveal,step):
    kind=lesson["endgame_kind"]
    if step:
        board.push_uci(lesson["solution"]);board.push_uci(lesson["reply"])
    choices=lesson["final_choices"] if step else lesson["choices"]
    if reveal:move=choices[0]
    if not isinstance(move,str):raise ValueError("Choose a move")
    try:m=chess.Move.from_uci(move)
    except ValueError:raise ValueError("Invalid move")
    if m not in board.legal_moves:return dict(status="illegal",message="That move is not legal in this position.")
    san=board.san(m);board.push(m)
    report=dict(met=move in choices,promotion=chess.piece_name(m.promotion) if m.promotion else None,
                stalemate=board.is_stalemate(),insufficient_material=board.is_insufficient_material(),
                legal_replies=board.legal_moves.count())
    if move not in choices:
        why=("Stalemate: the opposing king has no legal move and is not in check." if report["stalemate"] else
             "Immediate draw by insufficient material." if report["insufficient_material"] else
             "This legal move does not meet the bounded study objective.")
        return dict(status="retry",endgame_report=report,message=san+" — "+why+" Original board retained.")
    arrows=[(move[:2],move[2:4])]
    def pieces():return {chess.square_name(s):p.symbol() for s,p in board.piece_map().items()}
    if "reply" in lesson and step==0:
        r=chess.Move.from_uci(lesson["reply"]);reply_san=board.san(r);board.push(r);arrows.append((r.uci()[:2],r.uci()[2:4]))
        return dict(status="continue",san=san,reply_san=reply_san,pieces=pieces(),arrows=arrows,next_step=1,
            next_hint="Choose queen or rook. Neither can be captured immediately in this position.",
            explanation="The pawn advances; the opposing king has exactly one legal response.",endgame_report=report)
    explanation=("Direct opposition established. The opponent must move; this geometry alone does not prove a win."
        if kind=="opposition" else "Promotion achieved without immediate capture or draw. The pawn's new capability is appropriate to the stated objective; further conversion is still needed."
        if kind!="underpromotion" else "Rook promotion avoids the stalemate caused by queen promotion. More material power is not always useful.")
    return dict(status="revealed" if reveal else "solved",move=move,san=san,pieces=pieces(),arrows=arrows,
        title=lesson["title"],explanation=explanation,checkmate=board.is_checkmate(),endgame_report=report)
