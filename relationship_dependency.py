"""Structural support and shared-obstruction observations, not strategic evaluation."""
import chess
from relationship_delta import identities,relationships
from relationship_potential import blocked,describe
from pattern_ecology import SOURCES,stats,accumulate,finish

BANDS=("none","one","multiple")
EVENTS=("support_lost","support_acquired","sole_to_multiple","multiple_to_sole","sole_replaced","shared_blocker_ended","shared_blocker_introduced","shared_blocker_retained")
MAX_SAMPLES=4
SCOPE=("Both colors and all occupied piece types. Support means distinct friendly sources in the existing pin-filtered occupied-square attack map, not guaranteed legal recapture or safety. "
       "A sole supporter is not necessarily indispensable; multiple supporters are not necessarily independent or sufficient. "
       "Compare surviving identities only; captured targets are counted separately. A shared blocker is an occupied piece obstructing at least two distinct one-obstruction slider rays, possibly for either color. "
       "Shared blocker retention means the same identity still obstructs at least two such rays, not necessarily the same rays. Ending may reflect changed endpoints or capture, not activation. "
       "No hypothetical removal, move search, causal dependency, strategic importance, or evaluation.")

def band(n):
    return BANDS[min(n,2)]

def support(board,ids):
    rows={uid:[] for uid in ids.values()}
    for key,points in relationships(board,ids).items():
        if key[0]=="protection":rows[key[2]].append(points[0])
    return rows

def obstructions(board,ids):
    rows={}
    for key,ray in blocked(board,ids).items():
        uid=chess.parse_square(ray["blocker"]["id"])
        rows.setdefault(uid,[]).append(dict(kind=key[0],**ray))
    return {uid:rays for uid,rays in rows.items() if len(rays)>=2}

def compare(before,after,move):
    prior_ids={sq:sq for sq in before.piece_map()}
    next_ids=identities(before,move)
    positions={uid:sq for sq,uid in next_ids.items()}
    old=support(before,prior_ids);new=support(after,next_ids)
    old_blockers=obstructions(before,prior_ids);new_blockers=obstructions(after,next_ids)
    matrix={a:{b:0 for b in BANDS} for a in BANDS}
    events={e:[] for e in EVENTS}
    for uid in sorted(new):
        a,b=old[uid],new[uid];x,y=band(len(a)),band(len(b))
        matrix[x][y]+=1
        event=None
        if a and not b:event="support_lost"
        elif not a and b:event="support_acquired"
        elif x=="one" and y=="multiple":event="sole_to_multiple"
        elif x=="multiple" and y=="one":event="multiple_to_sole"
        elif x==y=="one" and a[0]["id"]!=b[0]["id"]:event="sole_replaced"
        if event:
            events[event].append(dict(before=describe(before,prior_ids,uid),after=describe(after,next_ids,positions[uid]),
                                      before_supporters=a,after_supporters=b))
    for uid in sorted(old_blockers.keys()|new_blockers.keys()):
        a=old_blockers.get(uid,[]);b=new_blockers.get(uid,[])
        event="shared_blocker_retained" if a and b else "shared_blocker_ended" if a else "shared_blocker_introduced"
        events[event].append(dict(id=chess.square_name(uid),before=a[0]["blocker"] if a else None,
                                  after=b[0]["blocker"] if b else None,before_count=len(a),after_count=len(b),
                                  before_rays=a[:MAX_SAMPLES],after_rays=b[:MAX_SAMPLES],
                                  captured=uid not in positions))
    return dict(matrix=matrix,surviving=len(new),captured=len(old)-len(new),
                shared_before=len(old_blockers),shared_after=len(new_blockers),
                counts={k:len(v) for k,v in events.items()},examples={k:v[:MAX_SAMPLES] for k,v in events.items()})

class Dependency:
    def __init__(self):
        self.groups={s:dict(transitions=0,surviving=0,captured=0,shared_before=0,shared_after=0,
                            matrix={a:{b:0 for b in BANDS} for a in BANDS},
                            counts={e:0 for e in EVENTS},events={e:stats() for e in EVENTS}) for s in SOURCES}
    def observe(self,*,uid,digest,root,path,source,side,san,priority,changes):
        g=self.groups[source];g["transitions"]+=1
        for k in ("surviving","captured","shared_before","shared_after"):g[k]+=changes[k]
        for a in BANDS:
            for b in BANDS:g["matrix"][a][b]+=changes["matrix"][a][b]
        for event in EVENTS:
            n=changes["counts"][event];g["counts"][event]+=n
            if n:accumulate(g["events"][event],(digest,root),dict(id=uid,root_ply=root,line=list(path),source=source,side=side,san=san,priority=priority,count=n,examples=changes["examples"][event]))
    def result(self):
        return dict(version=1,groups={s:dict(**{k:v for k,v in g.items() if k!="events"},
                    events={e:finish(b) for e,b in g["events"].items()}) for s,g in self.groups.items()},
                    scope=SCOPE+" Counts sum per-transition observations, not distinct enduring dependencies. Actual and imagined populations remain separate and may overlap. Existing replay limits apply; examples bounded.")
