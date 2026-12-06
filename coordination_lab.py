"""Coordination studies: exact legal mating outcomes and geometric role evidence."""
import chess

STUDIES=[
 ("arabian","Arabian mate · rook and knight","7k/R7/5N2/8/8/8/8/K7 w - - 0 1","a7h7",
  "Deliver mate with the rook while the knight supports it and restricts escape.",
  "The knight protects h7 and controls g8. Bring the rook into contact.",
  "The rook checks the king and covers g7; the knight protects h7 and controls g8."),
 ("opera","Opera-style mate · rook and bishop","4kb2/5p2/8/6B1/8/8/8/K2R4 w - - 0 1","d1d8",
  "Deliver mate with the rook supported by the bishop.",
  "The bishop's diagonal reaches d8 and e7.",
  "The rook checks along the back rank; the bishop protects d8 and restricts e7. Black's own pieces occupy f7 and f8."),
]
LADDER="8/7k/1R6/R7/8/8/8/K7 w - - 0 1"
KEY="a5a7"

def pieces(board):
    return {chess.square_name(s):p.symbol() for s,p in board.piece_map().items()}

def describe(board,square):
    return dict(square=chess.square_name(square),piece=chess.piece_name(board.piece_type_at(square)))

def roles(board):
    """Geometric attacks on the final board, not hypothetical king-move legality."""
    if not board.is_checkmate():raise ValueError("Role evidence requires checkmate")
    defending=board.turn;attacking=not defending;king=board.king(defending)
    checkers=[]
    for square in board.checkers():
        checkers.append(dict(**describe(board,square),support=[describe(board,s) for s in board.attackers(attacking,square)]))
    escapes=[]
    for square in chess.SquareSet(chess.BB_KING_ATTACKS[king]):
        escapes.append(dict(square=chess.square_name(square),occupied_by_defender=board.color_at(square)==defending,
                            attackers=[describe(board,s) for s in board.attackers(attacking,square)]))
    return dict(checkers=checkers,king=chess.square_name(king),adjacent=escapes,legal_replies=board.legal_moves.count())

def quiet_mates(board,source):
    result=[]
    for m in sorted(board.legal_moves,key=lambda m:m.uci()):
        if m.from_square!=chess.parse_square(source) or board.is_capture(m):continue
        trial=board.copy();trial.push(m)
        if trial.is_checkmate():result.append(m.uci())
    return result

def lessons():
    result={}
    for kind,title,fen,move,goal,hint,explanation in STUDIES:
        board=chess.Board(fen);choices=quiet_mates(board,move[:2])
        if not board.is_valid() or move not in choices:raise RuntimeError("Invalid coordinated mate: "+kind)
        uid="coordination-"+kind
        result[uid]=dict(id=uid,motif=kind,title=title,fen=board.fen(),solution=move,choices=choices,
            goal=goal,hint=hint,explanation=explanation,arrows=[],side="white",course="coordination",
            coordination_kind=kind,coordination=dict(horizon=1,defenses=0))
    board=chess.Board(LADDER);key=chess.Move.from_uci(KEY)
    if not board.is_valid() or key not in board.legal_moves:raise RuntimeError("Invalid ladder root")
    after=board.copy();after.push(key);branches=[]
    for reply in sorted(after.legal_moves,key=lambda m:m.uci()):
        trial=after.copy();san=trial.san(reply);trial.push(reply)
        choices=quiet_mates(trial,"b6")
        if not choices:raise RuntimeError("Ladder defense without second-rook mate")
        branches.append(dict(reply=reply.uci(),san=san,choices=choices))
    if {r["reply"] for r in branches}!={"h7g8","h7h8"}:raise RuntimeError("Unexpected ladder defenses")
    uid="coordination-ladder"
    result[uid]=dict(id=uid,motif="ladder",title="Ladder mate · alternating responsibilities",fen=board.fen(),solution=KEY,
        choices=[KEY],goal="Use the a5 rook to check on the seventh rank, then mate with the other rook against every legal defense.",
        hint="The b6 rook closes the sixth rank. Raise the other rook to the seventh.",explanation="",
        arrows=[],side="white",course="coordination",coordination_kind="ladder",defenses=branches,
        coordination=dict(horizon=3,defenses=len(branches)))
    return result

def attempt(lesson,board,move,reveal,step):
    branches=lesson.get("defenses",[])
    if step:
        board.push_uci(lesson["solution"]);board.push_uci(branches[step-1]["reply"])
    choices=branches[step-1]["choices"] if step else lesson["choices"]
    if reveal:move=choices[0]
    if not isinstance(move,str):raise ValueError("Choose a move")
    try:m=chess.Move.from_uci(move)
    except ValueError:raise ValueError("Invalid move")
    if m not in board.legal_moves:return dict(status="illegal",message="That move is not legal in this position.")
    san=board.san(m);board.push(m)
    if move not in choices:
        return dict(status="retry",message=san+" — legal, but does not meet the stated coordinated-mating technique. Original board retained.")
    arrows=[(move[:2],move[2:4])]
    if branches and step==0:
        defense=branches[0];board.push_uci(defense["reply"])
        arrows.append((defense["reply"][:2],defense["reply"][2:4]))
        return dict(status="continue",san=san,reply_san=defense["san"],pieces=pieces(board),arrows=arrows,
            next_step=1,next_hint="The first rook closes the seventh rank. Deliver mate with the b6 rook.",
            explanation="The first rook forces the king back. Two legal defenses remain to be examined.",
            coordination_report=dict(branch_done=0,branch_total=len(branches)))
    evidence=roles(board)
    report=dict(**evidence,branch_done=step,branch_total=len(branches))
    common=dict(move=move,san=san,pieces=pieces(board),arrows=arrows,title=lesson["title"],checkmate=True,
                coordination_report=report)
    if branches and step<len(branches):
        other=branches[step];trial=chess.Board(lesson["fen"]);trial.push_uci(lesson["solution"]);trial.push_uci(other["reply"])
        return dict(common,status="branch-complete",explanation="Mate against this defense. Examine the other king response.",
            next_step=step+1,next_hint="The first rook closes the seventh rank. Deliver mate with the other rook.",
            next_pieces=pieces(trial),next_reply_san=other["san"],branch_done=step,branch_total=len(branches))
    return dict(common,status="revealed" if reveal else "solved",
        explanation="Both legal defenses resolved. One rook restricts the seventh rank; the other delivers mate." if branches else
        lesson["explanation"] if move==lesson["solution"] else "Coordinated mate achieved with the specified rook.")
