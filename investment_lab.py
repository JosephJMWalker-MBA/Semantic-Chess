"""Bounded study-only Journey quotations, with explicit objectives and preservation."""
import chess
import journey_rules as journey
import strategy

# Each uses a fixed didactic map, not the active game's random country layout.
STUDIES=[
 ("economy","Same objective · different travel","6k1/p4ppp/2p5/8/3PP3/8/P6P/R4RK1 w - - 0 1",4,False,False,
  "Establish rook pressure on c6 from the half-open c-file using the least quoted Journey time.",
  "Either rook can reach c1. Count grid units, not pieces.",
  "The nearer rook achieves the same stated local objective with less travel."),
 ("preservation","Spend more to preserve a defender","6k1/p4ppp/2p5/3b4/3PP3/8/P6P/R4RK1 w - - 0 1",6,True,False,
  "Establish rook pressure on c6 while preserving rook protection of a2. Minimize the cost among moves satisfying both objectives.",
  "The bishop attacks a2. A cheaper move can abandon the defender.",
  "The extra travel preserves the a1 rook's geometric protection of a2. Lower cost alone is not sufficient."),
 ("context","A shorter route can cost more","6k1/p4ppp/2p5/8/3PP3/5R2/P6P/R5K1 w - - 0 1",6,False,True,
  "Establish rook pressure on c6 at minimum quoted cost. The fixed study map assigns the dated context surcharge to c1, not c3.",
  "Compare total game seconds, including the arrival surcharge at c1.",
  "The longer route to c3 costs less under the frozen Journey policy. These are abstract game seconds, not real-world distance or conflict severity."),
]

def locations(context):
    result={s:dict(code="",name="Unassigned study square") for s in chess.SQUARES}
    if context:
        result[chess.C1]=dict(code="ua",name="Ukraine")
        result[chess.C3]=dict(code="ca",name="Canada")
    return result

def assess(lesson,board,move):
    if move not in board.legal_moves:raise ValueError("Illegal investment move")
    side=board.turn
    objective=strategy.assess("half-open",board,move)
    after=board.copy();after.push(move)
    retained=bool(after.attackers(side,chess.A2)&after.pieces(chess.ROOK,side))
    guard=not lesson["preserve"] or retained
    quote=journey.quote(board,move,locations(lesson["context"]))
    return dict(move=move.uci(),san=board.san(move),objective_met=objective["met"],preservation_met=guard,
                within_budget=quote["total_seconds"]<=lesson["budget"],quote=quote)

def candidates(lesson,board):
    return [r for m in sorted(board.legal_moves,key=lambda m:m.uci())
            for r in [assess(lesson,board,m)] if r["objective_met"]]

def optimal(lesson,board):
    feasible=[r for r in candidates(lesson,board) if r["preservation_met"] and r["within_budget"]]
    if not feasible:return []
    cost=min(r["quote"]["total_seconds"] for r in feasible)
    return [r["move"] for r in feasible if r["quote"]["total_seconds"]==cost]

def lessons():
    result={}
    for kind,title,fen,budget,preserve,context,goal,hint,explanation in STUDIES:
        board=chess.Board(fen)
        if not board.is_valid():raise RuntimeError("Invalid investment position: "+kind)
        uid="investment-"+kind
        lesson=dict(id=uid,motif=kind,title=title,fen=board.fen(),goal=goal,hint=hint,
                    explanation=explanation,arrows=[],side="white",course="investment",investment_kind=kind,
                    budget=budget,preserve=preserve,context=context)
        rows=candidates(lesson,board);solutions=optimal(lesson,board)
        if len(rows)<2 or not solutions or len(solutions)==len(rows):
            raise RuntimeError("Investment study requires a meaningful alternative: "+uid)
        lesson["solution"]=solutions[0]
        lesson["investment"]=dict(budget=budget,preserve=preserve,policy=journey.POLICY,
            context_squares=["c1"] if context else [],
            briefing=dict(journey.BRIEFING) if context else None)
        result[uid]=lesson
    return result

def attempt(lesson,board,move,reveal):
    solutions=optimal(lesson,board)
    if reveal:move=solutions[0]
    if not isinstance(move,str):raise ValueError("Choose a move")
    try:m=chess.Move.from_uci(move)
    except ValueError:raise ValueError("Invalid move")
    if m not in board.legal_moves:return dict(status="illegal",message="That move is not legal in this position.")
    row=assess(lesson,board,m)
    met=move in solutions
    report=dict(attempt=row,budget=lesson["budget"],met=met,preserve=lesson["preserve"])
    if not met:
        if not row["objective_met"]:why="The stated rook-pressure objective is not achieved."
        elif not row["preservation_met"]:why="The move abandons the required rook protection of a2."
        elif not row["within_budget"]:why="The quoted cost exceeds the study budget."
        else:why="Another feasible move achieves the objective at lower quoted cost."
        return dict(status="retry",investment_report=report,message=row["san"]+" — "+why+" No time charged; original board retained.")
    report["comparison"]=candidates(lesson,board)
    board.push(m)
    return dict(status="revealed" if reveal else "solved",move=move,san=row["san"],
        pieces={chess.square_name(s):p.symbol() for s,p in board.piece_map().items()},
        arrows=[(move[:2],move[2:4]),(move[2:4],"c6")],title=lesson["title"],
        explanation=lesson["explanation"],checkmate=board.is_checkmate(),investment_report=report)
