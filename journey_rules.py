"""Frozen pilot ruleset; game seconds are abstract, not real-world measurements.

No live feeds, no severity scoring, and no inference that unlisted countries
are peaceful. Never revise an admitted policy in place; use a new policy ID.
"""
import chess

POLICY="journey-v1"
INITIAL_SECONDS=300
SECONDS_PER_STEP=2
CONFLICT_SECONDS=15
BRIEFING_ID="ukraine-russia-2026-09-23"
BRIEFING=dict(
    id=BRIEFING_ID,
    title="War in Ukraine — a moment of remembrance",
    as_of="2026-09-23",
    text="The Russian Federation launched its full-scale invasion of Ukraine in February 2022. In a September 2026 Security Council briefing, the United Nations described continuing civilian harm in Ukraine and increasing harm to civilians inside Russia. Families face loss and displacement. Remember the people affected, and the need for civilian protection and a just peace.",
    source_title="United Nations: Security Council briefing on Ukraine, 23 September 2026",
    source_url="https://dppa.un.org/en/node/136802",
)
# A single curated historical snapshot for the pilot, not a global conflict list.
DESTINATIONS={"ua":BRIEFING_ID,"ru":BRIEFING_ID}

def quote(board,move,locations):
    """Quote legal board travel, including both castling characters.
    Manhattan distance counts grid units; no claim about physical distance.
    Only arrivals trigger a surcharge, never intermediate squares.
    """
    legs=[(move.from_square,move.to_square)]
    if board.is_castling(move):
        rank=chess.square_rank(move.from_square)
        kingside=board.is_kingside_castling(move)
        legs.append((chess.square(7 if kingside else 0,rank),chess.square(5 if kingside else 3,rank)))
    journeys=[]
    for src,dst in legs:
        distance=abs(chess.square_file(src)-chess.square_file(dst))+abs(chess.square_rank(src)-chess.square_rank(dst))
        country=locations[dst]
        briefing=DESTINATIONS.get(country["code"])
        journeys.append(dict(origin=chess.square_name(src),destination=chess.square_name(dst),
            country=country["name"],travel_seconds=distance*SECONDS_PER_STEP,
            context_seconds=CONFLICT_SECONDS if briefing else 0,briefing=briefing))
    travel=sum(x["travel_seconds"] for x in journeys)
    context=sum(x["context_seconds"] for x in journeys)
    return dict(travel_seconds=travel,context_seconds=context,total_seconds=travel+context,
        acknowledgments=sorted({x["briefing"] for x in journeys if x["briefing"]}),legs=journeys)

def verify_acknowledgments(estimate,acknowledgments):
    if not isinstance(acknowledgments,list) or any(not isinstance(a,str) for a in acknowledgments) or acknowledgments!=estimate["acknowledgments"]:
        raise ValueError("Acknowledge the listed dated conflict briefing before committing this journey")
