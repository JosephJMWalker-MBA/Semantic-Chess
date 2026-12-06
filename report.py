"""Versioned descriptive analysis of a recorded game. No engine evaluation."""
from collections import Counter
from hashlib import sha256
import chess
from archive import canonical
from investment_ledger import build_ledger
from study_recommendations import recommend
from pattern_observatory import observe

VALUES={chess.PAWN:1,chess.KNIGHT:3,chess.BISHOP:3,chess.ROOK:5,chess.QUEEN:9,chess.KING:0}

def material(board,side):
    return sum(value*len(board.pieces(kind,side)) for kind,value in VALUES.items())

def build_report(game):
    """Read-only. Derive metrics by replaying the canonical move sequence."""
    board=chess.Board()
    sides={}
    for name in ("white","black"):
        sides[name]=dict(plies=0,journeys=0,captures=0,checks=0,castles=0,
                         promotions=0,active_characters=0,minor_developed=0,
                         remaining_material=39,arrival_counts=Counter())
    moved={"white":set(),"black":set()}
    minor={"white":set(),"black":set()}
    timeline=[dict(ply=0,white=39,black=39,balance=0)]
    promotions=[]
    for ply,event in enumerate(game.history,1):
        color=board.turn
        side="white" if color else "black"
        m=chess.Move.from_uci(event["uci"])
        metric=sides[side]
        metric["plies"]+=1
        actor=event["actor"]["id"]
        moved[side].add(actor)
        # Development counts original bishops/knights that moved at least once.
        initial=chess.Board().piece_type_at(chess.parse_square(actor))
        if initial in (chess.BISHOP,chess.KNIGHT):
            minor[side].add(actor)
        metric["journeys"]+=1
        metric["arrival_counts"][m.to_square]+=1
        if board.is_capture(m):
            metric["captures"]+=1
        if board.is_castling(m):
            metric["castles"]+=1
            rook=event["rook"]
            moved[side].add(rook["actor"]["id"])
            metric["journeys"]+=1
            rank=chess.square_rank(m.from_square)
            rook_dst=chess.square(5 if board.is_kingside_castling(m) else 3,rank)
            metric["arrival_counts"][rook_dst]+=1
        if m.promotion:
            metric["promotions"]+=1
            promotions.append(dict(ply=ply,id=actor,name=event["actor"]["name"],
                side=side,location=event["destination"],capability=chess.piece_name(m.promotion)))
        board.push(m)
        if board.is_check():
            metric["checks"]+=1
        w,b=material(board,chess.WHITE),material(board,chess.BLACK)
        timeline.append(dict(ply=ply,white=w,black=b,balance=w-b))
    roster=game.roster()
    for name,metric in sides.items():
        metric["characters_moved"]=len(moved[name])
        metric["minor_developed"]=len(minor[name])
        metric["active_characters"]=sum(p["active"] for p in roster if p["side"]==name)
        metric["remaining_material"]=material(board,name=="white")
        counts=metric.pop("arrival_counts")
        metric["distinct_destinations"]=len(counts)
        metric["destinations"]=[dict(square=chess.square_name(sq),location=game.locations[sq]["name"],count=count)
            for sq,count in sorted(counts.items(),key=lambda pair:(-pair[1],pair[0]))]
        ranked=sorted((p for p in roster if p["side"]==name and p["moves"]),
                      key=lambda p:(-p["moves"],-p["captures"],p["name"]))
        metric["most_traveled"]=[dict(name=p["name"],id=p["id"],journeys=p["moves"],captures=p["captures"])
            for p in ranked[:3]]
    result,termination=game.result_info()
    patterns=observe(game)
    studies=recommend(game)
    for moment in patterns['items']:
        for pattern in moment['patterns']:
            uid=pattern['study_id']
            if uid and not any(item['id']==uid for item in studies['items']):
                studies['items'].append(dict(id=uid,title=pattern['title'],reason='A related geometric pattern occurred in the record. Practice a separate authored position; this is not a diagnosis.',ply=moment['ply'],side=moment['side']))
    if studies['items'] and patterns['items']:
        studies['reason']='Related practice from observable events, not a diagnosis of errors or an engine evaluation.'
    report=dict(version=4,pattern_observatory=patterns,study_recommendations=studies,investment_ledger=build_ledger(game,roster),record_sha256=sha256(canonical(game.record())).hexdigest(),
        seed=game.seed,opponent=game.opponent,human_side=game.human_side,
        difficulty=game.difficulty,plies=len(game.history),
        result=result or "*",
        termination=termination,
        sides=sides,material_timeline=timeline,promotions=promotions,
        definitions=dict(
          material="Pawn 1, knight/bishop 3, rook 5, queen 9, king excluded. Not a position evaluation.",
          destinations="Distinct landing squares after moves; starting positions and squares passed over are excluded. Not territory control.",
          journeys="One per moving character; castling counts as two journeys but one ply.",
          minor_developed="Original knights and bishops moved at least once, maximum four per side.",
          checks="Moves resulting in check, including checkmate.",
          investment="Character investment is assessed Journey travel/context, not a value assigned to a person. Standard chess has no charge. Distinct locations include the starting square; distinct arrivals exclude it unless revisited. Grid units are Manhattan distance, not physical distance. Actual charge and any budget-clamped excess are side-level only; decision clock time is not allocated to characters.",
          scope="Descriptive game activity, not a skill, learning, or intelligence score."))
    if game.remaining is not None:report["journey"]=game.journey_state()
    return report
