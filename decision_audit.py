"""Session-local evidence of explored lines and successful intelligence, not inferred intent."""
from copy import deepcopy
from hashlib import sha256
from archive import canonical

MAX_LINES=512
MAX_COUNCIL=256

class DecisionAudit:
    def __init__(self):
        self.lines={}
        self.scans=[]
        self.council={}
        self.declarations=[]
        self.reflections={}
        self.omitted=0
        self.omitted_council=0
    def explore(self,revision,ply,data):
        key=(revision,tuple(data["line"]))
        if key in self.lines:return
        if len(self.lines)>=MAX_LINES:
            self.omitted+=1
            return
        self.lines[key]=dict(revision=revision,ply=ply,line=list(data["line"]),san=list(data["san"]),superseded=False)
    def scanned(self,revision,ply,line,san,side,scan,source):
        # Only successful new requests are recorded. Copy compact evaluated facts.
        self.scans.append(dict(revision=revision,ply=ply,line=list(line),san=list(san),side=side,
            best=deepcopy(scan.get("best")),depth=scan.get("depth"),critical=scan.get("critical"),
            source=source,superseded=False))
    def consulted(self,revision,ply,data,prompt):
        key=(revision,tuple(data["line"]),prompt["id"],prompt["level"])
        if key in self.council:return
        if len(self.council)>=MAX_COUNCIL:
            self.omitted_council+=1
            return
        self.council[key]=dict(revision=revision,ply=ply,line=list(data["line"]),san=list(data["san"]),
            prompt_id=prompt["id"],perspective=prompt["perspective"],level=prompt["level"],
            question=prompt["question"],steps=list(prompt["steps"]),superseded=False)
    def current_priority(self,revision):
        return next((deepcopy(x) for x in reversed(self.declarations) if x["revision"]==revision and not x["superseded"]),None)
    def declare(self,revision,ply,data,priority):
        from discernment import describe,MAX_DECLARATIONS
        description=describe(priority)
        previous=self.current_priority(revision)
        if previous and previous["priority"]==priority:return previous
        if len(self.declarations)>=MAX_DECLARATIONS:raise ValueError("Priority history is full; continue without changing it.")
        entry=dict(id=len(self.declarations)+1,revision=revision,ply=ply,line=list(data["line"]),san=list(data["san"]),
                   **description,superseded=False)
        self.declarations.append(entry)
        return deepcopy(entry)
    def reflect(self,game,declaration_id,reflection):
        from discernment import REFLECTIONS
        if not game.result_info()[0]:raise ValueError("Reflection is available after the game ends.")
        if type(declaration_id) is not int or not 1<=declaration_id<=len(self.declarations):raise ValueError("Unknown declaration.")
        row=self.declarations[declaration_id-1]
        if row["superseded"] or self.current_priority(row["revision"])["id"]!=declaration_id or row["ply"]>=len(game.history):
            raise ValueError("Reflect on the final applicable priority for a committed decision.")
        if reflection is None:self.reflections.pop(declaration_id,None)
        elif isinstance(reflection,str) and reflection in REFLECTIONS:self.reflections[declaration_id]=reflection
        else:raise ValueError("Unknown self-assessment.")
    def priority_report(self,game):
        from discernment import REFLECTIONS
        out=[]
        latest={x["revision"]:x["id"] for x in self.declarations if not x["superseded"]}
        for entry in self.declarations:
            row=self.compare(entry,game.history)
            final=latest.get(entry["revision"])==entry["id"] and not entry["superseded"]
            row["final_priority"]=final
            row["decision"]=None if entry["superseded"] or entry["ply"]>=len(game.history) else dict(uci=game.history[entry["ply"]]["uci"],san=game.history[entry["ply"]]["san"])
            row["reflectable"]=bool(final and row["decision"])
            reflection=self.reflections.get(entry["id"])
            row["reflection"]=reflection
            row["reflection_label"]=REFLECTIONS.get(reflection)
            out.append(row)
        return out
    def undo(self,ply):
        for item in [*self.lines.values(),*self.scans,*self.council.values(),*self.declarations]:
            if item["ply"]>=ply:item["superseded"]=True
    @staticmethod
    def compare(item,history):
        row=deepcopy(item)
        row["actual"]=None
        row["matching_plies"]=None
        row["best_played"]=None
        if item["superseded"]:return row
        start=item["ply"];line=item["line"]
        future=history[start:start+max(1,len(line)+1)]
        row["actual"]=[dict(uci=e["uci"],san=e["san"]) for e in future]
        matched=0
        for expected,event in zip(line,future):
            if expected!=event["uci"]:break
            matched+=1
        row["matching_plies"]=matched
        best=item.get("best")
        if best and matched==len(line) and len(future)>len(line):
            row["best_played"]=future[len(line)]["uci"]==best["uci"]
        return row
    def report(self,game,remaining):
        result,termination=game.result_info()
        if not result:raise ValueError("Decision audit is available after the game ends.")
        return dict(version=1,record_sha256=sha256(canonical(game.record())).hexdigest(),
            result=result,termination=termination,remaining=remaining,successful_scans=len(self.scans),
            lines=[self.compare(x,game.history) for x in self.lines.values()],
            scans=[self.compare(x,game.history) for x in self.scans],omitted_line_visits=self.omitted,
            council=[self.compare(x,game.history) for x in self.council.values()],omitted_council_visits=self.omitted_council,
            priorities=self.priority_report(game),
            scope="Recorded hypothetical positions, successful intelligence requests, Council prompt deliveries and explicit player declarations/self-assessments only. Not proof of attention, unexpressed intent, causation, or move quality. Superseded decisions are not compared with the final record. Session-local, not archived.")
