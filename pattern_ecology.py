"""Descriptive relationship counts over admitted private pattern transitions."""
from itertools import combinations
from pattern_memory import KINDS
from discernment import PRIORITIES

SOURCES=("actual","imagined")
CONTEXTS=(*PRIORITIES,"undeclared")
MAX_EXAMPLES=2

def stats():
    return dict(transitions=0,roots=set(),records=set(),examples=[])

def accumulate(bucket,root,evidence):
    bucket["transitions"]+=1
    bucket["roots"].add(root)
    bucket["records"].add(root[0])
    if len(bucket["examples"])<MAX_EXAMPLES:bucket["examples"].append(evidence)

def finish(bucket):
    return dict(transitions=bucket["transitions"],roots=len(bucket["roots"]),records=len(bucket["records"]),examples=bucket["examples"])

class Ecology:
    def __init__(self):
        self.coverage={s:stats() for s in SOURCES}
        self.pairs={pair:{s:stats() for s in SOURCES} for pair in combinations(KINDS,2)}
        self.context={p:{s:dict(total=stats(),motifs={k:stats() for k in KINDS}) for s in SOURCES} for p in CONTEXTS}

    def observe(self,*,uid,digest,root,path,source,side,san,priority,patterns):
        if priority not in CONTEXTS:raise ValueError("Invalid saved priority context.")
        # At most one event per motif on this transition, even if multiple
        # geometric observations share its category.
        kinds=[k for k in KINDS if any(p["kind"]==k for p in patterns)]
        evidence=dict(id=uid,root_ply=root,line=list(path),source=source,side=side,san=san,
                      priority=priority,kinds=kinds,
                      patterns=[dict(kind=p["kind"],title=p["title"],edges=p["edges"]) for p in patterns])
        root_id=(digest,root)
        # Coverage buckets need counts, not historical move examples.
        accumulate(self.coverage[source],root_id,None)
        context=self.context[priority][source]
        accumulate(context["total"],root_id,None)
        for kind in kinds:accumulate(context["motifs"][kind],root_id,evidence)
        for pair in combinations(kinds,2):accumulate(self.pairs[pair][source],root_id,evidence)

    def result(self):
        def totals(bucket):
            return {k:v for k,v in finish(bucket).items() if k!="examples"}
        return dict(version=1,
            coverage={s:totals(self.coverage[s]) for s in SOURCES},
            pairs=[dict(kinds=list(pair),**{s:finish(bucket[s]) for s in SOURCES}) for pair,bucket in self.pairs.items()],
            priorities=[dict(priority=p,**{s:dict(total=totals(self.context[p][s]["total"]),
                motifs=[dict(kind=k,**finish(self.context[p][s]["motifs"][k])) for k in KINDS]) for s in SOURCES}) for p in CONTEXTS],
            scope="Co-occurrence counts distinct admitted move transitions establishing both categories, not correlations or causal effects. Priority context is the final explicit non-superseded declaration at the real decision root, or undeclared; it may have been made after exploring an imagined move and is not attributed to the opponent. Imagined transitions include both sides and may overlap actual moves. Root denominators count roots with an admitted transition in that population. No outcome, skill, intent, priority achievement or learning inference. Coverage follows the selected snapshot and replay bounds; zero is not evidence of absence elsewhere.")
