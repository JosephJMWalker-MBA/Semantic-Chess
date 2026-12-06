"""Authored, isolated tactical motif studies. No live game or engine dependency."""
import chess

# Sparse constructed positions teach a relationship, not a claim of optimal play.
# Each has a color-reversed counterpart, independently checked by python-chess.
LESSONS=[
 ("fork","Knight fork","3r1k2/8/8/8/3N4/8/8/K7 w - - 0 1","d4e6",
  "Attack the king and rook with a single knight move.",
  "Look for a knight destination that attacks both targets.",
  "The knight checks the king and simultaneously attacks the rook. A fork creates competing threats.",
  [("e6","f8"),("e6","d8")]),
 ("pin","Absolute pin","4k3/8/2n5/8/8/8/8/K4B2 w - - 0 1","f1b5",
  "Restrict the knight by lining it up with its king.",
  "Find a diagonal through the knight to the king.",
  "The bishop attacks the knight along the line to its king. The knight cannot move off that line while the pin remains.",
  [("b5","c6"),("c6","e8")]),
 ("skewer","Skewer","4r3/8/2k5/8/P7/8/8/K4B2 w - - 0 1","f1b5",
  "Check the king along a line that also reaches the rook behind it.",
  "The pawn can protect a bishop checking from b5.",
  "The bishop checks the king, with the rook behind it on the same diagonal. The king must answer the check; the pawn guards the bishop.",
  [("b5","c6"),("c6","e8")]),
 ("discovery","Discovered attack","4q1k1/8/8/8/8/8/4B3/K3R3 w - - 0 1","e2c4",
  "Move the bishop with check and uncover the rook's attack.",
  "The bishop can open the e-file and check along a diagonal.",
  "The bishop gives check while uncovering the rook's line to the queen. This demonstrates a discovered attack with check, not a guaranteed forced win.",
  [("c4","g8"),("e1","e8")]),
 ("back-rank","Back-rank mate","6k1/5ppp/8/8/8/8/8/K3R3 w - - 0 1","e1e8",
  "Deliver checkmate in one move.",
  "The king's own pawns restrict its escape; use the open file.",
  "The rook controls the back rank. The king's own pawns prevent escape, and no defender can capture or interpose.",
  [("e8","g8"),("f7","f8"),("h7","h8")]),
 ("smothered","Smothered mate","6rk/6pp/3N4/8/8/8/8/K7 w - - 0 1","d6f7",
  "Deliver checkmate in one move.",
  "A knight can check without requiring an open line.",
  "The knight checks the king, which is surrounded by its own rook and pawns. A knight check cannot be blocked.",
  [("f7","h8")]),
]

def flip(square):
    return chess.square_name(chess.square_mirror(chess.parse_square(square)))

def lessons():
    result={}
    for motif,title,fen,solution,goal,hint,explanation,lines in LESSONS:
        for color in ("white","black"):
            board=chess.Board(fen)
            move=solution
            arrows=lines
            if color=="black":
                board=board.mirror()
                move=flip(solution[:2])+flip(solution[2:4])
                arrows=[(flip(a),flip(b)) for a,b in lines]
            uid=motif+"-"+color
            if not board.is_valid():raise RuntimeError("Invalid study position: "+uid)
            if chess.Move.from_uci(move) not in board.legal_moves:raise RuntimeError("Invalid study solution: "+uid)
            result[uid]=dict(id=uid,motif=motif,title=title,fen=board.fen(),solution=move,goal=goal,
                hint=hint if color=="white" or motif!="skewer" else "The pawn can protect a bishop checking from b4.",
                explanation=explanation,arrows=arrows,side=color)
    return result
CATALOG=lessons()

def pieces(board):
    return {chess.square_name(s):p.symbol() for s,p in board.piece_map().items()}

def catalog():
    return [dict(id=x["id"],motif=x["motif"],title=x["title"],side=x["side"],goal=x["goal"],hint=x["hint"],pieces=pieces(chess.Board(x["fen"]))) for x in CATALOG.values()]

def attempt(uid,move=None,reveal=False):
    if not isinstance(uid,str) or uid not in CATALOG:raise ValueError("Unknown puzzle")
    if type(reveal) is not bool:raise ValueError("Invalid reveal request")
    lesson=CATALOG[uid];board=chess.Board(lesson["fen"])
    if not reveal:
        if not isinstance(move,str):raise ValueError("Choose a move")
        try:m=chess.Move.from_uci(move)
        except ValueError:raise ValueError("Invalid move")
        if m not in board.legal_moves:return {"status":"illegal","message":"That move is not legal in this position."}
        if move!=lesson["solution"]:return {"status":"retry","message":"Legal move, but not the intended motif. Try another or reveal the study."}
    m=chess.Move.from_uci(lesson["solution"]);san=board.san(m);board.push(m)
    return dict(status="revealed" if reveal else "solved",move=m.uci(),san=san,
        pieces=pieces(board),arrows=lesson["arrows"],title=lesson["title"],explanation=lesson["explanation"],checkmate=board.is_checkmate())
