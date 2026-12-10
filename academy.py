"""Authored, isolated tactical motif studies. No live game or engine dependency."""
import chess
import strategy
import decision_lab
import priority_lab
import investment_lab
import conversion_lab
import endgame_lab
import coordination_lab
from pattern_observatory import observations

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
  [("e8","g8")]),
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
 ("skewer","Skewer · protected rook","3r4/8/3k4/8/R7/8/8/K5B1 w - - 0 1","a4d4",
  "Check the king and expose the rook behind it.","Find the protected checking square on the d-file.","The rook checks along the d-file; the bishop protects the attacking rook.",[("d4","d6"),("d6","d8")]),
 ("discovery","Discovered attack · edge file","q7/8/8/8/8/B7/5k1K/R7 w - - 0 1","a3c5",
  "Uncover an attack on the queen while checking the king.","Move the bishop off the a-file with check.","The bishop checks the king and opens the rook's line to the queen.",[("c5","f2"),("a1","a8")]),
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

# Scripted, named branches. Each tuple is (player move, opponent reply or None,
# clue, explanation). Replay is validated at catalog construction; opponent
# replies are illustrative unless the study explicitly verifies all defenses.
SEQUENCES=[
 ("italian-classical","Italian Game · classical center","opening",["e2e4","e7e5","g1f3","b8c6","f1c4","f8c5"],None,
  "Prepare and establish a pawn center.",
  [("c2c3","g8f6","Prepare d4 with the c-pawn.","c3 supports a central pawn advance; Black develops a knight."),
   ("d2d4","e5d4","Now challenge the e5 pawn.","d4 challenges the center. Black accepts the exchange."),
   ("c3d4",None,"Recapture with the supporting pawn.","cxd4 establishes a broad pawn center. It is an illustrative line, not a forced best continuation.")],False,{}),
 ("italian-two-knights","Italian Game · Two Knights, quiet branch","opening",["e2e4","e7e5","g1f3","b8c6","f1c4","g8f6"],None,
  "Develop safely against the Two Knights Defense.",
  [("d2d3","f8c5","Support e4 before committing the center.","d3 supports e4; Black develops the bishop."),
   ("e1g1",None,"Complete kingside castling.","Castling moves the king toward safety and brings the rook into play.")],False,{}),
 ("sicilian-open","Open Sicilian · central exchange","opening",["e2e4","c7c5"],None,
  "Develop a knight, open the center and recapture.",
  [("g1f3","d7d6","Develop the kingside knight.","Nf3 develops and prepares d4. Black chooses a d6 setup."),
   ("d2d4","c5d4","Challenge the c5 pawn.","d4 opens the center; Black exchanges on d4."),
   ("f3d4",None,"Recapture with the developed knight.","Nxd4 centralizes the knight. Other Sicilian branches remain possible.")],False,{}),
 ("french-advance","French Defense · Advance Variation","opening",["e2e4","e7e6","d2d4","d7d5"],None,
  "Establish space, then support the pawn chain.",
  [("e4e5","c7c5","Advance the e-pawn to gain space.","e5 fixes a pawn chain. Black attacks its base with c5."),
   ("c2c3","b8c6","Support d4 against pressure.","c3 supports d4; Black increases central pressure."),
   ("g1f3",None,"Develop and support the central pawns.","Nf3 adds support to d4 and develops a minor piece.")],False,{}),
 ("scholars-defense","Opening trap · defend f7","tactics",["e2e4","e7e5","d1h5","b8c6","f1c4"],None,
  "Defend against a direct mating threat, then develop.",
  [("g7g6","h5f3","Block the queen's diagonal to f7 and attack the queen.","g6 blocks the immediate mating threat and attacks the queen. White retreats to f3, renewing pressure."),
   ("g8f6",None,"Block the queen's line to f7 by developing.","Nf6 now blocks the queen's f-file attack. The move order matters.")],False,
  {0:{"g8f6":("h5f7","Nf6 immediately attacks the queen, but Qxf7 is checkmate. Defend the threat first.")}}),
 ("backrank-deflection","Back-rank mate · remove the defender","tactics",[],"r5k1/4Qppp/8/8/8/8/8/1K2R3 w - - 0 1",
  "Force mate in two by removing the defending rook.",
  [("e7e8","a8e8","Use a forcing queen check on the back rank.","Qe8+ forces the defending rook to capture."),
   ("e1e8",None,"Recapture with the rook on the open file.","Rxe8# completes the back-rank mate. The queen sacrifice removed the only defender.")],True,{}),
]

# Opening-derived structures. Alternate move orders must yield the same
# board, turn, castling rights and legal en-passant opportunity.
STRUCTURES=[
 ("french-chain","French Advance · challenge the chain",
  ["e2e4","e7e6","d2d4","d7d5","e4e5"],
  ["d2d4","d7d5","e2e4","e7e6","e4e5"],
  "c7c5","Challenge the base of White's central pawn chain.",
  "White's d4 pawn supports e5. Attack the base with a pawn break.",
  "c5 attacks d4, the base of the d4–e5 chain. Black seeks counterplay against White's space advantage.",
  [("c5","d4"),("d4","e5")]),
 ("carlsbad","Queen's Gambit Exchange · develop for the structure",
  ["d2d4","d7d5","c2c4","e7e6","b1c3","g8f6","c4d5","e6d5"],
  ["d2d4","g8f6","c2c4","e7e6","b1c3","d7d5","c4d5","e6d5"],
  "c1g5","Develop a bishop actively in this exchange structure.",
  "The bishop can pressure the knight on f6.",
  "Bg5 develops with pressure on f6. The Carlsbad pawn structure also makes a later queenside minority attack or central e4 break possible, depending on development.",
  [("g5","f6")]),
 ("sicilian-files","Open Sicilian · asymmetric files",
  ["e2e4","c7c5","g1f3","d7d6","d2d4","c5d4","f3d4","g8f6","b1c3","a7a6"],
  ["e2e4","c7c5","g1f3","g8f6","b1c3","d7d6","d2d4","c5d4","f3d4","a7a6"],
  "c1e3","Develop the bishop toward a possible queenside-castling setup.",
  "Notice the exchanged d- and c-pawns; develop the remaining bishop.",
  "Be3 is a common development choice in this Najdorf position. White has a half-open d-file and Black a half-open c-file; both sides can use their files for pressure. Castling choices depend on the continuation.",
  [("e3","d4")]),
 ("isolated-queen-pawn","Queen's Gambit Accepted · isolated queen pawn",
  ["d2d4","d7d5","c2c4","d5c4","g1f3","g8f6","e2e3","e7e6","f1c4","c7c5","e1g1","a7a6","d1e2","c5d4","e3d4"],
  None,
  "b8c6","Develop a piece to pressure the isolated d4 pawn.",
  "White has no pawn on either adjacent file. Which knight move attacks d4?",
  "Nc6 adds pressure to d4. An isolated queen pawn can offer active piece play, but cannot be defended by a friendly pawn from an adjacent file.",
  [("c6","d4")]),
]

def replay_prefix(prefix):
    board=chess.Board();san=[]
    for uci in prefix:
        m=chess.Move.from_uci(uci)
        if m not in board.legal_moves:raise RuntimeError("Illegal structure prefix: "+uci)
        san.append(board.san(m));board.push(m)
    return board,san

def position_key(board):
    # Move counters/history are deliberately excluded; not a repetition claim.
    return tuple(board.fen(en_passant="legal").split()[:4])

# A quiet queen retreat creates a two-defense mate-in-two. The proof is
# exhaustive over legal replies to the key, not dependent on an engine score.
BRANCH_FEN="8/8/1Q3K1k/8/8/8/8/8 w - - 0 1"
BRANCH_KEY="b6g1"

def immediate_mates(board):
    result=[]
    for move in sorted(board.legal_moves,key=lambda m:m.uci()):
        board.push(move)
        try:
            if board.is_checkmate():result.append(move.uci())
        finally:board.pop()
    return result

def mate_two_proof(board,key):
    """Return each legal defense and every mate-in-one reply, or None."""
    if key not in board.legal_moves:return None
    after=board.copy();after.push(key)
    defenses=sorted(after.legal_moves,key=lambda m:m.uci())
    if not defenses:return None
    branches=[]
    for reply in defenses:
        san=after.san(reply);after.push(reply)
        try:mates=immediate_mates(after)
        finally:after.pop()
        if not mates:return None
        branches.append(dict(reply=reply.uci(),san=san,mates=mates))
    return branches

def flip(square):
    return chess.square_name(chess.square_mirror(chess.parse_square(square)))

def lessons():
    result={}
    for index,(motif,title,fen,solution,goal,hint,explanation,lines) in enumerate(LESSONS+VARIANTS):
        for color in ("white","black"):
            uid=motif+("-alternate" if index>=len(LESSONS) else "")+"-"+color
            try:board=chess.Board(fen)
            except ValueError as exc:raise RuntimeError("Malformed study FEN: "+uid) from exc
            move=solution
            arrows=lines
            if color=="black":
                board=board.mirror()
                move=flip(solution[:2])+flip(solution[2:4])
                arrows=[(flip(a),flip(b)) for a,b in lines]
            if not board.is_valid():raise RuntimeError("Invalid study position: "+uid)
            if chess.Move.from_uci(move) not in board.legal_moves:raise RuntimeError("Invalid study solution: "+uid)
            result[uid]=dict(id=uid,motif=motif,title=title,fen=board.fen(),solution=move,goal=goal,
                hint=hint if color=="white" or index!=2 else "The pawn can protect a bishop checking from b4.",
                explanation=explanation,arrows=arrows,side=color,course="tactics")
    for uid,title,prefix,move,goal,hint,explanation,arrows in OPENINGS:
        board=chess.Board();san=[]
        for uci in prefix:
            m=chess.Move.from_uci(uci)
            if m not in board.legal_moves:raise RuntimeError("Invalid opening prefix: "+uid)
            san.append(board.san(m));board.push(m)
        if chess.Move.from_uci(move) not in board.legal_moves:raise RuntimeError("Invalid opening study: "+uid)
        result["opening-"+uid]=dict(id="opening-"+uid,motif=uid,title=title,fen=board.fen(),solution=move,goal=goal,hint=hint,explanation=explanation,arrows=arrows,side="white" if board.turn else "black",course="opening",prefix_san=san)
    for uid,title,course,prefix,fen,goal,steps,forced,traps in SEQUENCES:
        board=chess.Board(fen) if fen else chess.Board();san=[]
        for uci in prefix:
            m=chess.Move.from_uci(uci)
            if m not in board.legal_moves:raise RuntimeError("Invalid sequence prefix: "+uid)
            san.append(board.san(m));board.push(m)
        if not board.is_valid():raise RuntimeError("Invalid sequence position: "+uid)
        initial=board.fen();side="white" if board.turn else "black"
        for index,(move,reply,hint,explanation) in enumerate(steps):
            for wrong,(refutation,_) in traps.get(index,{}).items():
                trial=board.copy();m=chess.Move.from_uci(wrong)
                if m not in trial.legal_moves:raise RuntimeError("Invalid trap move: "+uid)
                trial.push(m);r=chess.Move.from_uci(refutation)
                if r not in trial.legal_moves:raise RuntimeError("Invalid trap refutation: "+uid)
                trial.push(r)
                if not trial.is_checkmate():raise RuntimeError("Trap is not mate: "+uid)
            m=chess.Move.from_uci(move)
            if m not in board.legal_moves:raise RuntimeError("Invalid sequence move: "+uid)
            board.push(m)
            if reply:
                r=chess.Move.from_uci(reply)
                if r not in board.legal_moves:raise RuntimeError("Invalid sequence reply: "+uid)
                if forced and set(board.legal_moves)!={r}:raise RuntimeError("Defense not unique: "+uid)
                board.push(r)
            elif index!=len(steps)-1:raise RuntimeError("Missing reply: "+uid)
        if forced and not board.is_checkmate():raise RuntimeError("Forced sequence does not mate: "+uid)
        result["sequence-"+uid]=dict(id="sequence-"+uid,motif=uid,title=title,fen=initial,solution=steps[0][0],goal=goal,
            hint=steps[0][2],explanation=steps[0][3],arrows=[],side=side,course=course,prefix_san=san,steps=steps,forced=forced,traps=traps)
    for uid,title,prefix,alternate,move,goal,hint,explanation,arrows in STRUCTURES:
        board,san=replay_prefix(prefix)
        paths=[san]
        if alternate:
            other,other_san=replay_prefix(alternate)
            if position_key(board)!=position_key(other):raise RuntimeError("Transposition mismatch: "+uid)
            paths.append(other_san)
        if chess.Move.from_uci(move) not in board.legal_moves:raise RuntimeError("Invalid structure solution: "+uid)
        result["structure-"+uid]=dict(id="structure-"+uid,motif=uid,title=title,fen=board.fen(),solution=move,
            goal=goal,hint=hint,explanation=explanation,arrows=arrows,side="white" if board.turn else "black",
            course="structure",prefix_san=san,paths=paths)
    for side in ("white","black"):
        board=chess.Board(BRANCH_FEN)
        key=BRANCH_KEY
        if side=="black":
            board=board.mirror();key=flip(key[:2])+flip(key[2:])
        uid="branch-quiet-mate-"+side
        if not board.is_valid() or immediate_mates(board):raise RuntimeError("Invalid mate-in-two root: "+uid)
        proof=mate_two_proof(board,chess.Move.from_uci(key))
        if proof is None or len(proof)!=2:raise RuntimeError("Incomplete two-defense proof: "+uid)
        # Verify uniqueness of the authored key, so a sound alternative is not rejected.
        keys=[m.uci() for m in board.legal_moves if mate_two_proof(board,m)]
        if keys!=[key]:raise RuntimeError("Nonunique mate-in-two key: "+uid)
        result[uid]=dict(id=uid,motif="quiet-mate",title="Quiet move · every defense",fen=board.fen(),solution=key,
            goal="Force mate in two, then solve every legal defense.",hint="A quiet queen retreat can control the escape file. Look beyond checks.",
            explanation="A quiet move restricts the opposing king and prepares a mate against either defense.",
            arrows=[],side=side,course="calculation",branches=proof)
    result.update(strategy.lessons())
    result.update(decision_lab.lessons())
    result.update(priority_lab.lessons())
    result.update(investment_lab.lessons())
    result.update(conversion_lab.lessons())
    result.update(endgame_lab.lessons())
    result.update(coordination_lab.lessons())
    return result
CATALOG=lessons()

def pieces(board):
    return {chess.square_name(s):p.symbol() for s,p in board.piece_map().items()}

def step_count(lesson):
    if 'coordination' in lesson:return lesson['coordination']['horizon']
    if 'endgame' in lesson:return lesson['endgame']['horizon']
    return 1+len(lesson['branches']) if 'branches' in lesson else len(lesson.get('steps',[None]))

def catalog():
    return [dict(id=x["id"],motif=x["motif"],title=x["title"],side=x["side"],course=x["course"],step_count=step_count(x),prefix_san=x.get("prefix_san",[]),paths=x.get("paths",[]),criteria=x.get("criteria",[]),priorities=x.get("priorities",[]),investment=x.get("investment"),conversion=x.get("conversion"),endgame=x.get("endgame"),coordination=x.get("coordination"),objective_label=x.get("objective_label"),objective_before=x.get("objective_before"),objective_threshold=x.get("objective_threshold"),goal=x["goal"],hint=x["hint"],pieces=pieces(chess.Board(x["fen"]))) for x in CATALOG.values()]

def attempt(uid,move=None,reveal=False,step=0,priority=None):
    if not isinstance(uid,str) or uid not in CATALOG:raise ValueError("Unknown puzzle")
    if type(reveal) is not bool:raise ValueError("Invalid reveal request")
    lesson=CATALOG[uid];board=chess.Board(lesson["fen"])
    if type(step) is not int or not 0<=step<step_count(lesson):raise ValueError("Invalid study step")
    if "priority_kind" in lesson:return priority_lab.attempt(lesson,board,move,reveal,priority)
    if priority is not None:raise ValueError("Priority is not applicable to this study")
    if "coordination_kind" in lesson:return coordination_lab.attempt(lesson,board,move,reveal,step)
    if "endgame_kind" in lesson:return endgame_lab.attempt(lesson,board,move,reveal,step)
    if "conversion_kind" in lesson:return conversion_lab.attempt(lesson,board,move,reveal)
    if "investment_kind" in lesson:return investment_lab.attempt(lesson,board,move,reveal)
    if "decision_kind" in lesson:return decision_lab.attempt(lesson,board,move,reveal)
    if "objective" in lesson:return strategy.attempt(lesson,board,move,reveal)
    if "branches" in lesson:return branch_attempt(lesson,board,move,reveal,step)
    if "steps" in lesson:return sequence_attempt(lesson,board,move,reveal,step)
    if not reveal:
        if not isinstance(move,str):raise ValueError("Choose a move")
        try:m=chess.Move.from_uci(move)
        except ValueError:raise ValueError("Invalid move")
        if m not in board.legal_moves:return {"status":"illegal","message":"That move is not legal in this position."}
        if move!=lesson["solution"]:return {"status":"retry","message":"Legal move, but not the intended "+("opening move" if lesson["course"]=="opening" else "plan" if lesson["course"]=="structure" else "motif")+". Try another or reveal the study."}
    m=chess.Move.from_uci(lesson["solution"]);san=board.san(m)
    before=board.copy(stack=False);board.push(m)
    result=dict(status="revealed" if reveal else "solved",move=m.uci(),san=san,
        pieces=pieces(board),arrows=lesson["arrows"],title=lesson["title"],explanation=lesson["explanation"],checkmate=board.is_checkmate())
    # Only after the accepted or explicitly revealed one-move tactical study.
    # Authored arrows may convey other ideas; the comparison uses verified observations.
    if lesson["course"]=="tactics":
        patterns=observations(before,board,m)
        if patterns:
            result["relationship_study"]=dict(version=1,before=pieces(before),after=pieces(board),
                move=m.uci(),side=lesson["side"],patterns=patterns,
                scope="Observed geometric relationships established by this study move. No engine evaluation, forced gain or guaranteed legal recapture.")
    return result

def sequence_attempt(lesson,board,move,reveal,step):
    steps=lesson["steps"]
    for prior,reply,_,_ in steps[:step]:
        board.push_uci(prior);board.push_uci(reply)
    intended,reply,hint,explanation=steps[step]
    if not reveal:
        if not isinstance(move,str):raise ValueError("Choose a move")
        try:m=chess.Move.from_uci(move)
        except ValueError:raise ValueError("Invalid move")
        if m not in board.legal_moves:return {"status":"illegal","message":"That move is not legal in this position."}
        if move!=intended:
            trap=lesson["traps"].get(step,{}).get(move)
            if trap:
                san=board.san(m);board.push(m);r=chess.Move.from_uci(trap[0]);response=board.san(r);board.push(r)
                return dict(status="trap",message=trap[1],line=[san,response],refutation_pieces=pieces(board),checkmate=board.is_checkmate())
            return {"status":"retry","message":"Legal move, but not the intended continuation in this lesson."}
    m=chess.Move.from_uci(intended);san=board.san(m);board.push(m)
    arrows=[(intended[:2],intended[2:4])]
    response=None
    if reply:
        r=chess.Move.from_uci(reply);response=board.san(r);board.push(r);arrows.append((reply[:2],reply[2:4]))
    done=step==len(steps)-1
    return dict(status=("revealed" if reveal else "solved") if done else "continue",move=intended,san=san,
        reply_san=response,pieces=pieces(board),arrows=arrows,title=lesson["title"],explanation=explanation,
        checkmate=board.is_checkmate(),next_step=None if done else step+1,next_hint=None if done else steps[step+1][2])

def branch_attempt(lesson,board,move,reveal,step):
    key=chess.Move.from_uci(lesson["solution"])
    branches=lesson["branches"]
    if step:
        board.push(key);board.push_uci(branches[step-1]["reply"])
    accepted=[key.uci()] if step==0 else branches[step-1]["mates"]
    if reveal:move=accepted[0]
    if not isinstance(move,str):raise ValueError("Choose a move")
    try:m=chess.Move.from_uci(move)
    except ValueError:raise ValueError("Invalid move")
    if m not in board.legal_moves:return {"status":"illegal","message":"That move is not legal in this position."}
    if move not in accepted:return {"status":"retry","message":"Legal move, but it does not "+("force mate against every defense in two moves." if step==0 else "deliver checkmate here.")}
    san=board.san(m);board.push(m)
    arrows=[(move[:2],move[2:4])]
    hint="The king is restricted to the edge. Deliver mate in one with the queen protected by your king."
    total=len(branches)
    if step==0:
        defense=branches[0];reply=defense["reply"];board.push_uci(reply);arrows.append((reply[:2],reply[2:4]))
        return dict(status="continue",san=san,reply_san=defense["san"],pieces=pieces(board),arrows=arrows,
            explanation="The quiet key forces a mate in two. There are exactly "+str(total)+" legal defenses. Solve the first.",
            next_step=1,next_hint=hint,branch_total=total,branch_done=0)
    if not board.is_checkmate():raise RuntimeError("Stored defense proof failed")
    common=dict(move=move,san=san,pieces=pieces(board),arrows=arrows,title=lesson["title"],checkmate=True,branch_total=total,branch_done=step)
    if step<total:
        next_board=chess.Board(lesson["fen"]);next_board.push(key)
        defense=branches[step];next_board.push_uci(defense["reply"])
        return dict(common,status="branch-complete",explanation="Checkmate against this defense. Return to the key position and examine the next legal reply.",
            next_step=step+1,next_hint=hint,next_pieces=pieces(next_board),next_reply_san=defense["san"])
    return dict(common,status="revealed" if reveal else "solved",explanation="Checkmate. Every legal defense to the quiet key has a mating continuation. Both branches are now examined.")
