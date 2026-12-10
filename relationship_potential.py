"""One-obstruction occupied ray conditions; no search or move advice."""
import chess
from relationship_delta import identities
from pattern_observatory import attacks
from pattern_ecology import SOURCES,stats,accumulate,finish

KINDS=("protection","attack")
ORTHOGONAL=((1,0),(-1,0),(0,1),(0,-1))
DIAGONAL=((1,1),(1,-1),(-1,1),(-1,-1))
MAX_SAMPLES=4
EVENTS=("activated","otherwise_ended","introduced","retained")
SCOPE=("One-obstruction slider geometry only: the first occupied square obstructs the second occupied square on a rook, bishop or queen ray. "
       "Both colors and all occupied target types included. A source pin may impose another constraint. Clearing a blocker is not sufficient to guarantee legality, a safe move or a forced gain. "
       "No moves are proposed or searched. Activated means the same slider and target identities form a pin-filtered attack-map link after the examined move; endpoints may relocate. "
       "Other ended conditions are not necessarily lost opportunities. Retained means the same endpoints remain one-obstruction aligned; the blocker may change. "
       "Counts describe state changes, not predictions, strategic value or missed chances.")

def describe(board,ids,sq):
    return dict(id=chess.square_name(ids[sq]),square=chess.square_name(sq),piece=board.piece_at(sq).symbol())

def blocked(board,ids):
    out={}
    for sq,p in sorted(board.piece_map().items()):
        if p.piece_type not in (chess.ROOK,chess.BISHOP,chess.QUEEN):continue
        directions=ORTHOGONAL if p.piece_type==chess.ROOK else DIAGONAL if p.piece_type==chess.BISHOP else ORTHOGONAL+DIAGONAL
        for dx,dy in directions:
            x,y=chess.square_file(sq)+dx,chess.square_rank(sq)+dy
            first=None
            while 0<=x<8 and 0<=y<8:
                t=chess.square(x,y);victim=board.piece_at(t)
                if victim is not None:
                    if first is None:first=t
                    else:
                        kind="protection" if victim.color==p.color else "attack"
                        out[(kind,ids[sq],ids[t])]=dict(source=describe(board,ids,sq),blocker=describe(board,ids,first),
                            target=describe(board,ids,t),pin_allows_ray=t in board.pin(p.color,sq))
                        break
                x+=dx;y+=dy
    return out

def compare(before,after,move):
    original={sq:sq for sq in before.piece_map()}
    current_ids=identities(before,move)
    prior=blocked(before,original);current=blocked(after,current_ids)
    current_squares={uid:sq for sq,uid in current_ids.items()}
    def active(key):
        _,source,target=key
        s=current_squares.get(source);t=current_squares.get(target)
        if s is None or t is None:return None
        actor=after.piece_at(s)
        if actor.piece_type not in (chess.ROOK,chess.BISHOP,chess.QUEEN) or t not in attacks(after,s,actor.color):return None
        return dict(source=describe(after,current_ids,s),target=describe(after,current_ids,t))
    rows=[]
    for kind in KINDS:
        groups={event:[] for event in EVENTS}
        for key in sorted(prior):
            if key[0]!=kind:continue
            old=prior[key]
            if key in current:
                new=current[key]
                groups["retained"].append(dict(before=old,after=new,blocker_changed=old["blocker"]["id"]!=new["blocker"]["id"]))
            else:
                linked=active(key)
                if linked is not None:groups["activated"].append(dict(before=old,after=linked))
                else:groups["otherwise_ended"].append(dict(before=old,reason="endpoint-captured" if any(i not in current_squares for i in key[1:]) else "condition-changed-without-active-link"))
        for key in sorted(current.keys()-prior.keys()):
            if key[0]==kind:groups["introduced"].append(dict(after=current[key]))
        counts={k:len(v) for k,v in groups.items()}
        rows.append(dict(kind=kind,**counts,before=counts["retained"]+counts["activated"]+counts["otherwise_ended"],
                         after=counts["retained"]+counts["introduced"],
                         blocker_changed=sum(x["blocker_changed"] for x in groups["retained"]),
                         examples={k:v[:MAX_SAMPLES] for k,v in groups.items()}))
    return rows

class Potential:
    def __init__(self):
        self.coverage={s:0 for s in SOURCES}
        self.groups={k:{s:dict(counts={x:0 for x in (*EVENTS,"before","after","blocker_changed")},
                                 events={e:stats() for e in EVENTS}) for s in SOURCES} for k in KINDS}
    def observe(self,*,uid,digest,root,path,source,side,san,priority,changes):
        self.coverage[source]+=1
        for row in changes:
            g=self.groups[row["kind"]][source]
            for k in g["counts"]:g["counts"][k]+=row[k]
            for event in EVENTS:
                if row[event]:
                    evidence=dict(id=uid,root_ply=root,line=list(path),source=source,side=side,san=san,
                                  priority=priority,count=row[event],examples=row["examples"][event])
                    accumulate(g["events"][event],(digest,root),evidence)
    def result(self):
        def group(g):return dict(**g["counts"],events={e:finish(b) for e,b in g["events"].items()})
        return dict(version=1,coverage=dict(self.coverage),
                    groups=[dict(kind=k,**{s:group(self.groups[k][s]) for s in SOURCES}) for k in KINDS],
                    scope=SCOPE+" Totals sum states per admitted transition, not unique capabilities across games. Actual and imagined populations are separate and may overlap. Examples bounded; existing snapshot and replay limits apply.")
