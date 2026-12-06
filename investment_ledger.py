"""Descriptive character investment, derived solely from committed history.

Grid units are geometry, not physical distance. Standard chess has no
Journey charges. A terminal budget clamp is accounted for at side level
only: no arbitrary distribution of the actually charged seconds.
"""
import chess

def build_ledger(game,roster=None):
    roster=game.roster() if roster is None else roster
    metered=game.remaining is not None
    rows={}
    visited={}
    for p in roster:
        uid=p["id"]
        start=game.locations[chess.parse_square(uid)]
        rows[uid]=dict(id=uid,name=p["name"],side=p["side"],active=p["active"],
            capability=p["capability"],self_actualized=p["self_actualized"],
            initial_location=start["name"],last_location=p["location"],square=p["square"],
            journeys=0,distinct_arrivals=0,distinct_locations=1,grid_units=0,
            captures=0,captured_at_ply=None,captured_by_id=None,promotion_at_ply=None,
            assessed_travel_seconds=0 if metered else None,
            assessed_context_seconds=0 if metered else None,
            assessed_total_seconds=0 if metered else None,
            context_arrivals=0 if metered else None)
        visited[uid]=set()
    sides={side:dict(assessed_seconds=0 if metered else None,
        charged_seconds=0 if metered else None,uncharged_seconds=0 if metered else None,
        captured_assessed_seconds=0 if metered else None,
        journeys=0,grid_units=0,captures=0,captured_characters=0)
        for side in ("white","black")}

    def leg(uid,origin,dest,quote):
        row=rows[uid]
        row["journeys"]+=1
        visited[uid].add(dest)
        a,b=chess.parse_square(origin),chess.parse_square(dest)
        row["grid_units"]+=abs(chess.square_file(a)-chess.square_file(b))+abs(chess.square_rank(a)-chess.square_rank(b))
        if quote is not None:
            if (quote["origin"],quote["destination"])!=(origin,dest):
                raise ValueError("Journey leg mismatch")
            row["assessed_travel_seconds"]+=quote["travel_seconds"]
            row["assessed_context_seconds"]+=quote["context_seconds"]
            row["assessed_total_seconds"]+=quote["travel_seconds"]+quote["context_seconds"]
            row["context_arrivals"]+=int(quote["briefing"] is not None)

    for ply,event in enumerate(game.history,1):
        uid=event["actor"]["id"];m=chess.Move.from_uci(event["uci"])
        origin,dest=event["uci"][:2],event["uci"][2:4]
        quote=event.get("journey")
        if metered:
            if quote is None:raise ValueError("Missing committed Journey quote")
            side=sides[quote["side"]]
            side["assessed_seconds"]+=quote["total_seconds"]
            side["charged_seconds"]+=quote["before_seconds"]-quote["after_seconds"]
        leg(uid,origin,dest,quote["legs"][0] if metered else None)
        if event.get("rook"):
            rank=chess.square_rank(m.from_square)
            kingside=chess.square_file(m.to_square)>chess.square_file(m.from_square)
            rs=chess.square_name(chess.square(7 if kingside else 0,rank))
            rd=chess.square_name(chess.square(5 if kingside else 3,rank))
            leg(event["rook"]["actor"]["id"],rs,rd,quote["legs"][1] if metered else None)
        if event["promotion"]:rows[uid]["promotion_at_ply"]=ply
        if event["captured"]:
            rows[uid]["captures"]+=1
            victim=rows[event["captured"]["id"]]
            victim.update(captured_at_ply=ply,captured_by_id=uid)
    for uid,row in rows.items():
        row["distinct_arrivals"]=len(visited[uid])
        row["distinct_locations"]=len(visited[uid]|{uid})
        side=sides[row["side"]]
        for k in ("journeys","grid_units","captures"):side[k]+=row[k]
        if not row["active"]:
            side["captured_characters"]+=1
            if metered:side["captured_assessed_seconds"]+=row["assessed_total_seconds"]
    if metered:
        for name,side in sides.items():
            if side["assessed_seconds"]!=sum(r["assessed_total_seconds"] for r in rows.values() if r["side"]==name):
                raise ValueError("Character assessment does not reconcile")
            side["uncharged_seconds"]=side["assessed_seconds"]-side["charged_seconds"]
    return dict(version=1,policy=game.mode,plies=len(game.history),metered=metered,
        characters=[rows[p["id"]] for p in roster],sides=sides)
