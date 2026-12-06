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

# Alternate geometries are separate studies rather than merely mirrored boards.
VARIANTS=[
 ("fork","Knight fork · central jump","8/4k3/5r2/8/8/2N5/8/K7 w - - 0 1","c3d5",
  "Fork the king and rook.","Look for a central knight jump.","The knight checks the king and attacks the rook from a new geometry.",[("d5","e7"),("d5","f6")]),
 ("pin","Absolute pin · open file","4k3/8/4n3/8/R7/8/8/K7 w - - 0 1","a4e4",
  "Pin the knight to its king.","A rook can establish an absolute pin on an open file.","The rook pins the knight to the king on the e-file.",[("e4","e6"),("e6","e8")]),
 ("skewer","Skewer · protected rook","3r4/8/3k5/8/R7/8/8/K5B1 w - - 0 1","a4d4",
  "Check the king and expose the rook behind it.","Find the protected checking square on the d-file.","The rook checks along the d-file; the bishop protects the attacking rook.",[("d4","d6"),("d6","d8")]),
 ("discovery","Discovered attack · edge file","q4k2/8/8/8/8/B7/7K/R7 w - - 0 1","a3d6",
  "Uncover an attack on the queen while checking the king.","Move the bishop off the a-file with check.","The bishop checks the king and opens the rook's line to the queen.",[("d6","f8"),("a1","a8")]),
 ("back-rank","Back-rank mate · queenside","1k6/ppp5/8/8/8/8/8/3R3K w - - 0 1","d1d8",
  "Mate in one.","Notice how the pawns restrict the king.","The rook controls the back rank while the king's pawns block escape.",[("d8","b8")]),
 ("smothered","Smothered mate · opposite corner","kr6/pp6/4N3/8/8/8/8/7K w - - 0 1","e6c7",
  "Mate in one.","Find a knight check against the boxed-in king.","The knight mates the king surrounded by its rook and pawns.",[("c7","a8")]),
]
# Opening studies are exact legal move-order examples, not exclusive recommendations.
OPENINGS=[
 ("italian","Italian Game · develop the bishop",["e2e4","e7e5","g1f3","b8c6"],"f1c4",
  "Play the characteristic Italian bishop development.","Develop the bishop toward the vulnerable f7 square.","Bc4 develops a minor piece and eyes f7. Bb5 is also a sound choice, but belongs to a different opening.",[("c4","f7")]),
 ("ruy-lopez","Ruy Lopez · pressure the knight",["e2e4","e7e5","g1f3","b8c6"],"f1b5",
  "Play the characteristic Spanish bishop development.","Place the bishop where it attacks the knight on c6.","Bb5 pressures the knight defending e5; it is not an absolute pin in this position.",[("b5","c6")]),
 ("sicilian","Sicilian Defense · asymmetric center",["e2e4"],"c7c5",
  "Play the characteristic Sicilian reply.","Challenge d4 with the c-pawn.","c5 creates an asymmetric pawn structure and contests d4.",[("c5","d4")]),
 ("french","French Defense · prepare the challenge",["e2e4"],"e7e6",
  "Play the characteristic French reply.","Prepare to challenge the center with the d-pawn.","e6 prepares d5, with a potential tradeoff in the light-squared bishop's mobility.",[("e6","d5")]),
 ("caro-kann","Caro-Kann · prepare d5",["e2e4"],"c7c6",
  "Play the characteristic Caro-Kann reply.","Use the c-pawn to support a later d5.","c6 prepares d5 and leaves the light-squared bishop's diagonal open.",[("c6","d5")]),
 ("queens-gambit","Queen's Gambit · challenge d5",["d2d4","d7d5"],"c2c4",
  "Play the characteristic Queen's Gambit move.","Offer the c-pawn to contest the center.","c4 challenges Black's d5 pawn and seeks central influence.",[("c4","d5")]),
]

def flip(square):
    return chess.square_name(chess.square_mirror(chess.parse_square(square)))

def lessons():
    result={}
    for index,(motif,title,fen,solution,goal,hint,explanation,lines) in enumerate(LESSONS+VARIANTS):
        for color in ("white","black"):
            board=chess.Board(fen)
            move=solution
            arrows=lines
            if color=="black":
                board=board.mirror()
                move=flip(solution[:2])+flip(solution[2:4])
                arrows=[(flip(a),flip(b)) for a,b in lines]
            uid=motif+("-alternate" if index>=len(LESSONS) else "")+"-"+color
            if not board.is_valid():raise RuntimeError("Invalid study position: "+uid)
            if chess.Move.from_uci(move) not in board.legal_moves:raise RuntimeError("Invalid study solution: "+uid)
            result[uid]=dict(id=uid,motif=motif,title=title,fen=board.fen(),solution=move,goal=goal,
                hint=hint if color=="white" or index!=2 else "The pawn can protect a bishop checking from b4.",
                explanation=explanation,arrows=arrows,side=color,course="tactics")
    for uid,title,prefix,move,goal,hint,explanation,arrows in OPENINGS:
        board=chess.Board();san=[]
        for uci in prefix:
            m=chess.Move.from_uci(uci);san.append(board.san(m));board.push(m)
        if chess.Move.from_uci(move) not in board.legal_moves:raise RuntimeError("Invalid opening study: "+uid)
        result["opening-"+uid]=dict(id="opening-"+uid,motif=uid,title=title,fen=board.fen(),solution=move,goal=goal,hint=hint,explanation=explanation,arrows=arrows,side="white" if board.turn else "black",course="opening",prefix_san=san)
    return result
CATALOG=lessons()

def pieces(board):
    return {chess.square_name(s):p.symbol() for s,p in board.piece_map().items()}

def catalog():
    return [dict(id=x["id"],motif=x["motif"],title=x["title"],side=x["side"],course=x["course"],prefix_san=x.get("prefix_san",[]),goal=x["goal"],hint=x["hint"],pieces=pieces(chess.Board(x["fen"]))) for x in CATALOG.values()]

def attempt(uid,move=None,reveal=False):
    if not isinstance(uid,str) or uid not in CATALOG:raise ValueError("Unknown puzzle")
    if type(reveal) is not bool:raise ValueError("Invalid reveal request")
    lesson=CATALOG[uid];board=chess.Board(lesson["fen"])
    if not reveal:
        if not isinstance(move,str):raise ValueError("Choose a move")
        try:m=chess.Move.from_uci(move)
        except ValueError:raise ValueError("Invalid move")
        if m not in board.legal_moves:return {"status":"illegal","message":"That move is not legal in this position."}
        if move!=lesson["solution"]:return {"status":"retry","message":"Legal move, but not the intended "+("opening move" if lesson["course"]=="opening" else "motif")+". Try another or reveal the study."}
    m=chess.Move.from_uci(lesson["solution"]);san=board.san(m);board.push(m)
    return dict(status="revealed" if reveal else "solved",move=m.uci(),san=san,
        pieces=pieces(board),arrows=lesson["arrows"],title=lesson["title"],explanation=lesson["explanation"],checkmate=board.is_checkmate())
