"""Explicit, bounded training analysis; never part of chess adjudication."""
import chess
import chess.engine
from opponent import engine_path

BUDGET=3
MAX_MOVES=64
MIN_DEPTH=5
BLUNDER_CP=200
NEAR_CP=50

def analyze(board):
    legal=list(board.legal_moves)
    path=engine_path()
    if not path:raise ValueError("Stockfish unavailable; no intelligence spent.")
    if not legal or len(legal)>MAX_MOVES:raise ValueError("Position outside the intelligence scan limit; no intelligence spent.")
    try:
        with chess.engine.SimpleEngine.popen_uci(path,timeout=3) as engine:
            with engine.analysis(board,chess.engine.Limit(time=1.5),multipv=len(legal)) as stream:
                rows=completed_depth(board,stream)
    except (OSError,TimeoutError,chess.engine.EngineError) as exc:
        raise ValueError("Intelligence scan unavailable; no intelligence spent.") from exc
    return classify(board,rows)

def completed_depth(board,stream):
    # The final iterative-deepening pass may be interrupted. Retain complete
    # earlier depths instead of treating a partial final pass as comparable.
    legal=set(board.legal_moves);depths={}
    for row in stream:
        pv=row.get("pv",[]);depth=row.get("depth")
        if not pv or pv[0] not in legal or type(depth) is not int or depth<MIN_DEPTH or "score" not in row:
            continue
        bucket=depths.setdefault(depth,{})
        if row.get("lowerbound") or row.get("upperbound"):
            bucket.pop(pv[0],None)
        else:bucket[pv[0]]=dict(row)
    complete=[d for d,bucket in depths.items() if set(bucket)==legal]
    if not complete:raise ValueError("No complete comparable scan at sufficient depth; no intelligence spent.")
    return list(depths[max(complete)].values())

def classify(board,rows):
    """Only comparable exact root evaluations at a common completed depth."""
    legal=set(board.legal_moves)
    parsed={}
    if not isinstance(rows,list):raise ValueError("Incomplete engine analysis; no intelligence spent.")
    for row in rows:
        pv=row.get("pv",[])
        if not pv or pv[0] not in legal or row.get("upperbound") or row.get("lowerbound") or "score" not in row:
            continue
        depth=row.get("depth")
        if type(depth) is not int or depth<MIN_DEPTH:continue
        score=row["score"].pov(board.turn)
        cp=score.score();mate=score.mate()
        if cp is None and mate is None:continue
        parsed[pv[0]]=(score,depth,cp,mate)
    if set(parsed)!=legal or len({x[1] for x in parsed.values()})!=1:
        raise ValueError("No complete comparable scan at sufficient depth; no intelligence spent.")
    ordered=sorted(parsed,key=lambda m:(parsed[m][0],m.uci()),reverse=True)
    if not ordered:raise ValueError("No legal moves to scan.")
    best=ordered[0];_,depth,bcp,bmate=parsed[best]
    def near(cp,mate):
        if bmate is not None:return mate is not None and (mate>0)==(bmate>0) and abs(mate-bmate)<=1
        return cp is not None and bcp-cp<=NEAR_CP
    def risk(cp,mate):
        if mate is not None and mate<0 and (bmate is None or bmate>0):return "blunder"
        if bcp is not None and cp is not None and bcp-cp>=BLUNDER_CP:return "blunder"
        if bmate is not None and bmate>0 and (mate is None or mate<=0):return "missed-mate"
        return "alternative"
    moves=[]
    for m in ordered:
        _,_,cp,mate=parsed[m]
        label="best" if m==best else "near" if near(cp,mate) else risk(cp,mate)
        moves.append(dict(uci=m.uci(),san=board.san(m),from_square=chess.square_name(m.from_square),
                          to_square=chess.square_name(m.to_square),label=label,cp=cp,mate=mate))
    critical=sum(x["label"] in ("best","near") for x in moves)<=2 and len(moves)>2
    return dict(depth=depth,critical=critical,best=moves[0],moves=moves,
                scope="Finite-depth Stockfish estimates, from side-to-move perspective. Critical means at most two evaluated moves within the near-best criterion. A destination depends on the moving piece and promotion choice. Not guaranteed optimal play.")
