"""Optional, predeclared, standard-game objectives, evaluated only after completion."""
from pattern_observatory import observe
from report import build_report

OFFERS={
    "steward":dict(title="The Steward",description="Finish with at least 12 of your original characters active.",threshold=12,unit="active original characters"),
    "coordinator":dict(title="The Coordinator",description="Establish at least three newly observed friendly protection links.",threshold=3,unit="new protection link observations"),
    "explorer":dict(title="The Explorer",description="Reach at least 15 distinct landing squares with your characters.",threshold=15,unit="distinct landing squares"),
    "peacemaker":dict(title="The Peacemaker",description="Deliver checkmate with at least 24 pieces remaining on the board.",threshold=24,unit="pieces remaining"),
}

def catalog():
    return [dict(id=key,**value) for key,value in OFFERS.items()]

def eligible(game):
    return game.mode=="standard" and not game.history and not game.result_info()[0]

def evaluate(game,offer,side):
    if offer not in OFFERS or side not in ("white","black"):raise ValueError("Invalid challenge")
    result,termination=game.result_info()
    if not result:return None
    report=build_report(game);metric=report["sides"][side]
    if offer=="steward":value=metric["active_characters"]
    elif offer=="explorer":value=metric["distinct_destinations"]
    elif offer=="coordinator":
        value=sum(len(p["edges"]) for m in report["pattern_observatory"]["items"] if m["side"]==side for p in m["patterns"] if p["kind"]=="coordination")
    else:value=sum(s["active_characters"] for s in report["sides"].values())
    met=value>=OFFERS[offer]["threshold"]
    if offer=="peacemaker":met=met and termination=="checkmate" and result==("1-0" if side=="white" else "0-1")
    return dict(met=met,value=value,threshold=OFFERS[offer]["threshold"],unit=OFFERS[offer]["unit"],
                result=result,termination=termination,record_sha256=report["record_sha256"])
