"""Independently re-derive RC15 inventories from replayed game records.
This verifies evidence content, not pixel truth or signed attestation."""
from semantic import Game

CHANNELS=("plate","shield","character","country","coordinate")
POLICIES={
    "play": ("subdued",True,"none","none",False,.36),
    "learn": ("all",True,"hover","hover",False,.58),
    "research": ("all",True,"always","always",True,.58),
    "classic": ("none",False,"none","none",True,.58),
    "pole": ("subdued",True,"none","none",False,.36),
    "custom": ("all",False,"always","none",True,.24),
}
CAPTURE=["e2e4","d7d5","e4d5"]
CASTLE=["e2e4","e7e5","g1f3","b8c6","f1c4","g8f6","e1g1"]
PROMOTE=["a2a4","h7h5","a4a5","h5h4","a5a6","h4h3","a6b7","h3g2","b7a8q"]
CASES=(
    ("initial-play","play",[]),("initial-pole","pole",[]),("initial-learn","learn",[]),
    ("initial-classic","classic",[]),("initial-research","research",[]),
    ("initial-custom","custom",[]),("ordinary-move","research",["e2e4"]),
    ("capture","research",CAPTURE),("review-initial","research",[]),
    ("return-live","research",CAPTURE),("castling","research",CASTLE),
    ("promotion","research",PROMOTE),("reentered-3d","research",PROMOTE+["e7e6"]),
)

def expected(game,preset):
    flags,shields,characters,countries,coordinates,opacity=POLICIES[preset]
    rows={}
    for square in game.state()["squares"]:
        p=square["piece"]
        name,code,cell=square["name"],square["code"],square["square"]
        rows[cell]=dict(
            plate=dict(code=code,opacity=min(.2,opacity) if flags=="subdued" and not p else opacity,style="pole" if preset=="pole" else "plate") if flags in ("all","subdued") or flags=="occupied" and p else None,
            piece=dict(id=p["id"],symbol=p["symbol"],atSquare=True) if p else None,
            shield=dict(code=code,artwork=True,attached=True) if shields and p else None,
            character=dict(text=p["name"]+(" ★" if p["self_actualized"] else ""),visibility=characters,id=p["id"]) if p and characters!="none" else None,
            country=dict(text=name,visibility=countries) if countries!="none" else None,
            coordinate=dict(text=cell,visibility="always") if coordinates else None,
        )
    return rows

def require(condition,message):
    if not condition:raise ValueError(message)

def verify_renderers(data):
    require(data["schema"]==3,"Unsupported renderer evidence schema")
    cases=data["cases"]
    require(len(cases)==len(CASES),"Renderer scenario inventory mismatch")
    baseline=None
    for item,(name,preset,moves) in zip(cases,CASES):
        require(item["case"]==name and item["preset"]==preset and item["ply"]==len(moves) and item["checkedSquares"]==64,"Renderer scenario mismatch: "+name)
        record=item["record"]
        require(record["moves"]==moves,"Renderer fixture mismatch: "+name)
        identity={k:v for k,v in record.items() if k!="moves"}
        if baseline is None:baseline=identity
        require(identity==baseline,"Renderer layout/settings changed: "+name)
        game=Game.from_record(record)
        want=expected(game,preset)
        require(item["dom"]==want and item["scene"]==want,"Renderer inventory mismatch: "+name)
        counts={k:sum(row[k] is not None for row in want.values()) for k in CHANNELS}
        require(item["counts"]==counts,"Renderer projection counts mismatch: "+name)

def verify_extension(data):
    require(data["schema"]==1 and data["productionChannels"]==list(CHANNELS) and data["channelOrder"]==[*CHANNELS,"fixture-marker"],"Extension channel inventory mismatch")
    cases=data["cases"]
    require(len(cases)==4,"Extension scenario inventory mismatch")
    for item,(name,semantic,occupied,square,code) in zip(cases,[
        ("enabled",True,True,"e2","jp"),("relocated",True,True,"e4","de"),
        ("disabled",False,True,"e4","de"),("empty",True,False,"e4","de")]):
        source=dict(semantic=semantic,occupied=occupied,characterId="e2" if occupied else None,square=square,code=code)
        require(item["name"]==name and item["source"]==source,"Extension fixture mismatch: "+name)
        marker=dict(characterId="e2",square=square) if semantic and occupied else None
        plate=dict(code=code,opacity=.36) if occupied else None
        projection={k:None for k in [*CHANNELS,"fixture-marker"]}
        projection.update({"plate":plate,"fixture-marker":marker})
        trace=dict(projection=projection,layers=[
            dict(id="fixture-plate",channel="plate",inputs=dict(occupied=occupied,code=code),output=plate),
            dict(id="fixture-marker",channel="fixture-marker",inputs={k:source[k] for k in ("semantic","occupied","characterId","square")},output=marker)])
        require(item["trace"]==trace,"Extension projection trace mismatch: "+name)
        require(item["dom"]==([marker] if marker else []) and item["scene"]==([dict(marker,position=[.5,0,4.5-int(square[1])])] if marker else []),"Extension adapter mismatch: "+name)
