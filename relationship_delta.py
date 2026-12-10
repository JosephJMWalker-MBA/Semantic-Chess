"""Identity-aware before/after geometry, not evaluation or advice."""
import chess
from pattern_observatory import attacks,pins,MAJOR_TARGETS
from pattern_ecology import SOURCES,stats,accumulate,finish

KINDS=("protection","attack","pin","fork")
LABELS=dict(protection="Friendly protection link",attack="Opposing attack link",pin="Absolute pin",fork="Knight fork state")
MAX_EXAMPLES=6

def identities(before,move):
    # IDs are local to this transition: the occupied squares before the move.
    ids={sq:sq for sq in before.piece_map()}
    actor=ids.pop(move.from_square)
    if before.is_en_passant(move):
        ids.pop(move.to_square-8 if before.turn else move.to_square+8)
    elif before.is_capture(move):ids.pop(move.to_square)
    if before.is_castling(move):
        rank=chess.square_rank(move.from_square);short=before.is_kingside_castling(move)
        rook=ids.pop(chess.square(7 if short else 0,rank))
        ids[chess.square(5 if short else 3,rank)]=rook
    ids[move.to_square]=actor
    return ids

def relationships(board,ids):
    out={}
    def describe(sq):return dict(id=chess.square_name(ids[sq]),square=chess.square_name(sq),piece=board.piece_at(sq).symbol())
    def add(kind,key_squares,display_squares):
        key=(kind,*(ids[sq] for sq in key_squares))
        out[key]=[describe(sq) for sq in display_squares]
    for sq,p in sorted(board.piece_map().items()):
        targets=[]
        for target in sorted(attacks(board,sq,p.color)):
            victim=board.piece_at(target)
            if victim is None:continue
            kind="protection" if victim.color==p.color else "attack"
            add(kind,(sq,target),(sq,target))
            if kind=="attack" and victim.piece_type in MAJOR_TARGETS:targets.append(target)
        if p.piece_type==chess.KNIGHT and len(targets)>=2:
            add("fork",(sq,),[sq,*targets])
    for color in (chess.WHITE,chess.BLACK):
        for s,t,k in sorted(pins(board,color)):
            add("pin",(s,t,k),(s,t,k))
    return out

def delta(before,after,move):
    prior=relationships(before,{sq:sq for sq in before.piece_map()})
    after_ids=identities(before,move)
    current=relationships(after,after_ids)
    survivors=set(after_ids.values())
    removed=prior.keys()-current.keys()
    added=current.keys()-prior.keys()
    kept=current.keys()&prior.keys()
    groups=[]
    for kind in KINDS:
        lost=[key for key in sorted(removed) if key[0]==kind]
        gained=[key for key in sorted(added) if key[0]==kind]
        retained=sum(key[0]==kind for key in kept)
        def lost_example(key):
            # Fork state identity is the knight, so distinguish removed target
            # pieces from capture of the knight itself.
            endpoints=prior[key]
            missing=[p for p in endpoints if chess.parse_square(p["id"]) not in survivors]
            return dict(before=endpoints,reason="endpoint-captured" if missing else "geometry-changed",
                        captured=missing)
        groups.append(dict(kind=kind,label=LABELS[kind],lost=len(lost),gained=len(gained),retained=retained,
                           lost_examples=[lost_example(key) for key in lost[:MAX_EXAMPLES]],
                           gained_examples=[dict(after=current[key]) for key in gained[:MAX_EXAMPLES]]))
    return groups

SCOPE=("Both sides, occupied-square attack-map links filtered by absolute pins; friendly links include all friendly piece types. "
       "IDs are before-move squares local to each transition, tracked through captures, castling, en passant and promotion. "
       "A relocated relationship is retained if its endpoints remain linked. A knight fork state is retained while the same knight still attacks at least two opposing non-pawns, even if targets change. "
       "An absent link is not proof of vulnerability, lost material, strategic harm or a missed opportunity. Pin removal may be beneficial or harmful. "
       "These symmetric state differences are distinct from the existing event-based pattern detector; discovery is an event, not a persistent state. No engine evaluation.")

class Absence:
    def __init__(self):
        self.groups={k:{s:dict(lost=0,gained=0,retained=0,loss=stats(),gain=stats()) for s in SOURCES} for k in KINDS}
        self.coverage={s:0 for s in SOURCES}
    def observe(self,*,uid,digest,root,path,source,side,san,priority,changes):
        self.coverage[source]+=1
        for row in changes:
            g=self.groups[row["kind"]][source]
            for key in ("lost","gained","retained"):g[key]+=row[key]
            evidence=dict(id=uid,root_ply=root,line=list(path),source=source,side=side,san=san,priority=priority,change=row)
            if row["lost"]:accumulate(g["loss"],(digest,root),evidence)
            if row["gained"]:accumulate(g["gain"],(digest,root),evidence)
    def result(self):
        def report(g):
            return dict(lost=g["lost"],gained=g["gained"],retained=g["retained"],loss=finish(g["loss"]),gain=finish(g["gain"]))
        return dict(version=1,coverage=dict(self.coverage),groups=[dict(kind=k,label=LABELS[k],**{s:report(self.groups[k][s]) for s in SOURCES}) for k in KINDS],scope=SCOPE+" Counts are summed relationship states per admitted transition, not unique relationships across games. Actual and imagined populations are separate and may overlap. Examples bounded; coverage follows private memory replay limits.")
