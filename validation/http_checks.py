"""Run against a disposable server started by the harness, not a player's session."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import json
import os
from urllib.request import Request,urlopen
from urllib.error import HTTPError

BASE=os.environ["SEMANTIC_TEST_URL"]

def call(path,body=None,expect=200,origin=None):
    headers={"Content-Type":"application/json"}
    if origin:headers["Origin"]=origin
    req=Request(BASE+path,data=None if body is None else json.dumps(body).encode(),headers=headers)
    try:
        with urlopen(req,timeout=20) as response:
            status=response.status;raw=response.read()
    except HTTPError as exc:
        status=exc.code;raw=exc.read()
    assert status==expect,(path,status,raw[:300])
    return json.loads(raw)

def state():return call("/api/state")
def post(path,**body):return call(path,dict(revision=state()["revision"],**body))

def protocol():
    start=state()
    assert post('/api/vault',action='list')['entries']==[]
    assert post('/api/vault/patterns',ids=[])['coverage']['included']==[]
    call('/api/vault/transfer',dict(revision=start['revision'],id='bad',root=0,line=['g1f3'],origin='imagined',kind='coordination',mode='recognition',variant=0,action='open'),400)
    call('/api/vault/patterns',dict(revision='stale',ids=[]),409)
    call('/api/vault/patterns',dict(revision=start['revision'],ids=['bad']),400)
    call('/api/vault',dict(revision=start['revision'],action='save',confirm=True),400)
    call('/api/vault',dict(revision=start['revision'],action='delete',id='bad',confirm=False),400)
    call('/api/vault',dict(revision='stale',action='list'),409)
    call('/api/rehearsal',dict(revision=start['revision'],action='list'),400)
    call('/api/rehearsal',dict(revision='stale',action='list'),409)
    call('/api/council',dict(revision=start['revision'],line=[],perspective='wisdom',level='question'),400)
    call('/api/intelligence',dict(revision=start['revision']),400)
    call('/api/intelligence',dict(revision='stale'),409)
    assert state()==start
    offers=call('/api/challenges');assert len(offers['offers'])==4 and offers['active'] is None
    if offers['can_accept']:
        accepted=post('/api/challenges',action='accept',offer='steward',side='white')
        assert accepted['active']['outcome'] is None and not accepted['can_accept']
        assert state()==start
        call('/api/challenges',dict(revision='stale',action='cancel'),409)
        assert post('/api/challenges',action='cancel')['active'] is None
        assert state()==start
    cases=call('/api/judgment');assert len(cases['cases'])==3 and all('solution' not in c for c in cases['cases'])
    a=call('/api/judgment/attempt',dict(case_id='resolution',priority='mate',move='e1e8',compare=True))
    assert a['met'] and a['attempt']['checkmate'] and len(a['comparison'])==2
    b=call('/api/judgment/attempt',dict(case_id='resolution',priority='capture',move='e1e8'))
    assert not b['met'] and b['attempt']==a['attempt']
    call('/api/judgment/attempt',dict(case_id='resolution',move='e1e8'),400)
    call('/api/judgment/attempt',dict(case_id='resolution',priority='mate',move='e1e8',fen='bad'),400)
    assert state()==start
    studies=call('/api/academy');assert len(studies)==65 and all('solution' not in p for p in studies)
    assert call('/api/academy/attempt',dict(id='fork-white',move='d4d5'))['status']=='illegal'
    assert call('/api/academy/attempt',dict(id='fork-white',move='d4e6'))['status']=='solved'
    assert call('/api/academy/attempt',dict(id='smothered-black',reveal=True))['checkmate']
    assert call('/api/academy/attempt',dict(id='sequence-backrank-deflection',move='e7e8'))['status']=='continue'
    assert call('/api/academy/attempt',dict(id='sequence-backrank-deflection',move='e1e8',step=1))['checkmate']
    assert call('/api/academy/attempt',dict(id='sequence-scholars-defense',move='g8f6'))['status']=='trap'
    call('/api/academy/attempt',dict(id='sequence-backrank-deflection',reveal=True,step=2),400)
    assert call('/api/academy/attempt',dict(id='structure-french-chain',move='c7c5'))['status']=='solved'
    assert len(next(x for x in studies if x['id']=='structure-french-chain')['paths'])==2
    root=call('/api/academy/attempt',dict(id='branch-quiet-mate-white',move='b6g1'))
    assert root['branch_total']==2 and root['reply_san']=='Kh5'
    branch=call('/api/academy/attempt',dict(id='branch-quiet-mate-white',move='g1g5',step=1))
    assert branch['status']=='branch-complete' and branch['checkmate'] and branch['next_reply_san']=='Kh7'
    final=call('/api/academy/attempt',dict(id='branch-quiet-mate-white',move='g1g7',step=2))
    assert final['status']=='solved' and final['checkmate'] and final['branch_done']==2
    for move in ('c3d5','f4d5'):
        answer=call('/api/academy/attempt',dict(id='strategy-outpost',move=move))
        assert answer['status']=='solved' and answer['objective']['met']
    assert call('/api/academy/attempt',dict(id='strategy-counterplay',move='d2d4'))['status']=='retry'
    rejected=call('/api/academy/attempt',dict(id='decision-mobility-safety',move='a1b3'))
    assert rejected['status']=='retry' and rejected['decision']['counterexample']=='axb3'
    assert [c['met'] for c in rejected['decision']['criteria']]==[True,False]
    accepted=call('/api/academy/attempt',dict(id='decision-mobility-safety',move='a1c2'))
    assert accepted['status']=='solved' and accepted['decision']['met']
    call('/api/academy/attempt',dict(id='priority-knight-posts',move='c3d5'),400)
    for priority,move in [('center','c3d5'),('flank','c3b5')]:
        answer=call('/api/academy/attempt',dict(id='priority-knight-posts',move=move,priority=priority))
        assert answer['status']=='solved' and answer['priority_report']['met']
    wrong=call('/api/academy/attempt',dict(id='priority-knight-posts',move='c3b5',priority='center'))
    assert wrong['status']=='retry' and not wrong['priority_report']['dominated']
    expensive=call('/api/academy/attempt',dict(id='investment-context',move='a1c1'))
    assert expensive['status']=='retry' and expensive['investment_report']['attempt']['quote']['total_seconds']==19
    efficient=call('/api/academy/attempt',dict(id='investment-context',move='f3c3'))
    assert efficient['status']=='solved' and efficient['investment_report']['attempt']['quote']['total_seconds']==6
    mate=call('/api/academy/attempt',dict(id='conversion-full-board',move='d8h4'))
    assert mate['checkmate'] and mate['conversion_report']['attempt']['pieces_after']==32
    draw=call('/api/academy/attempt',dict(id='conversion-stalemate',move='g6f7'))
    assert draw['status']=='retry' and draw['conversion_report']['attempt']['stalemate']
    necessary=call('/api/academy/attempt',dict(id='conversion-necessary-capture',move='h5f7'))
    assert necessary['status']=='solved' and necessary['conversion_report']['minimum_captures']==1
    root=call('/api/academy/attempt',dict(id='endgame-escort-white',move='a6a7'))
    assert root['status']=='continue' and root['reply_san']=='Kh7'
    assert call('/api/academy/attempt',dict(id='endgame-escort-white',move='a7a8q',step=1))['status']=='solved'
    assert call('/api/academy/attempt',dict(id='endgame-underpromotion',move='c7c8q'))['endgame_report']['stalemate']
    assert call('/api/academy/attempt',dict(id='endgame-underpromotion',move='c7c8r'))['status']=='solved'
    arabian=call('/api/academy/attempt',dict(id='coordination-arabian',move='a7h7'))
    assert arabian['checkmate'] and arabian['coordination_report']['checkers'][0]['square']=='h7'
    root=call('/api/academy/attempt',dict(id='coordination-ladder',move='a5a7'))
    assert root['status']=='continue'
    assert call('/api/academy/attempt',dict(id='coordination-ladder',move='b6b8',step=1))['status']=='branch-complete'
    assert call('/api/academy/attempt',dict(id='coordination-ladder',move='b6b8',step=2))['status']=='solved'
    assert state()==start
    catalog=call('/api/community');assert len(catalog['requests'])==4 and catalog['tracks']==[]
    submission=dict(kind='track',title='Test-only recording',credit='Fixture',place='general',mood='calm',note='Test review',rights=True)
    call('/api/community/submit',dict(submission,status='approved'),400)
    call('/api/community/submit',submission,400,origin='https://invalid.example')
    pending=call('/api/community/submit',submission);assert pending['status']=='pending'
    assert call('/api/community')==catalog
    call('/api/community/audio/'+pending['id'],expect=404)
    call('/api/community/approve',dict(id=pending['id']),404)
    # Separate owner process uses the exact isolated validation database.
    import subprocess,sys,wave,tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as folder:
        audio=Path(folder)/"fixture.wav"
        with wave.open(str(audio),"wb") as f:
            f.setparams((1,2,8000,8000,"NONE","not compressed"))
            f.writeframes(bytes(16000))
        def moderate(*args,ok=True):
            result=subprocess.run([sys.executable,"-m","community",*args],capture_output=True,text=True,timeout=20)
            assert (result.returncode==0)==ok,result.stderr
        moderate("approve",pending["id"],"--file",str(audio),"--note","Missing owner attestations",ok=False)
        assert call('/api/community')==catalog
        moderate("approve",pending["id"],"--file",str(audio),"--confirm-listened","--confirm-rights","--note","Synthetic silent validation fixture")
        admitted=call('/api/community')['tracks']
        assert len(admitted)==1 and admitted[0]['id']==pending['id']
        from hashlib import sha256
        with urlopen(BASE+'/api/community/audio/'+pending['id'],timeout=20) as response:
            assert response.headers['Content-Type']=='audio/wav'
            assert response.read()==audio.read_bytes()
        assert admitted[0]['digest']==sha256(audio.read_bytes()).hexdigest()
        moderate("withdraw",pending["id"],"--note","Validation cleanup")
        assert call('/api/community')==catalog
        call('/api/community/audio/'+pending['id'],expect=404)
    assert state()==start
    call("/api/move",dict(revision=start["revision"],uci="e2e5"),400)
    call("/api/move",dict(revision=start["revision"],uci="e2e4"),400,origin="https://invalid.example")
    call("/api/move",dict(uci="e2e4"),409)
    call("/api/archive/load",dict(revision=start["revision"],id="../session"),400)
    assert state()==start
    after=post("/api/move",uci="e2e4")
    call("/api/move",dict(revision=start["revision"],uci="e7e5"),409)
    assert state()==after
    prior=post("/api/review",ply=0)
    assert prior["review_ply"]==0 and len(prior["history"])==0
    assert prior['investment_ledger']['plies']==0 and all(r['journeys']==0 for r in prior['investment_ledger']['characters'])
    call("/api/review",dict(revision=after["revision"],ply=2),400)
    assert state()==after
    report=post("/api/report")
    assert report["plies"]==1 and state()==after
    assert report["version"]==4 and report["investment_ledger"]==after["investment_ledger"]
    assert report["pattern_observatory"]["version"]==1
    assert not report["pattern_observatory"]["eligible"] and report["pattern_observatory"]["items"]==[]
    assert not report["study_recommendations"]["eligible"] and report["study_recommendations"]["items"]==[]
    record=call("/api/export/json")
    invalid=dict(record,moves=["e2e8"])
    call("/api/import",dict(revision=after["revision"],record=invalid),400)
    assert state()==after
    archived=post("/api/archive/save")
    uid=archived["id"]
    assert post("/api/report",archive_id=uid)==report
    memory=post("/api/pattern-memory",ids=[uid,uid])
    assert memory["coverage"]["distinct"]==1 and memory["coverage"]["included"]==[]
    assert memory["atlas"]["version"]==1 and len(memory["atlas"]["characters"])==32 and memory["atlas"]["links"]=={}
    assert memory["coverage"]["excluded"][0]["reason"]=="Unfinished record"
    call("/api/pattern-memory",dict(revision="stale",ids=[]),409)
    call("/api/pattern-memory",dict(revision=after["revision"],ids=["../bad"]),400)
    call("/api/personal-lab",dict(revision=after["revision"],record_id=uid,action="list"),400)
    call("/api/personal-lab",dict(revision="stale",record_id=uid,action="list"),409)
    call("/api/personal-lab",dict(revision=after["revision"],record_id="../bad",action="list"),400)
    assert state()==after
    fresh=post("/api/reset",seed=42)
    assert not fresh["history"]
    post("/api/archive/load",id=uid)
    assert call("/api/export/json")==record
    assert post("/api/report")==report
    restored=state()
    call("/api/archive/save",dict(revision=start["revision"]),409)
    call("/api/report",dict(revision=start["revision"]),409)
    call("/api/archive/load",dict(revision=restored["revision"],id="0"*64),400)
    assert state()==restored
    # Two clients racing with one revision: exactly one legal commit is allowed.
    fresh=post("/api/reset",seed=99)
    barrier=Barrier(2)
    def competing(uci):
        barrier.wait(timeout=5)
        body=dict(revision=fresh["revision"],uci=uci)
        req=Request(BASE+"/api/move",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"})
        try:
            with urlopen(req,timeout=20) as response:
                return response.status,json.loads(response.read())
        except HTTPError as exc:
            return exc.code,json.loads(exc.read())
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(competing,["e2e4","d2d4"]))
    assert sorted(code for code,_ in results)==[200,409],results
    winner=next(payload for code,payload in results if code==200)
    loser=next(payload for code,payload in results if code==409)
    assert state()==winner==loser["state"]
    assert len(winner["history"])==1
    # Journey mode is a separate portable ruleset with server-enforced acknowledgments.
    journey=post("/api/reset",seed=42,mode="journey-v1")
    record=call("/api/export/json")
    old=next(s for s,v in record["layout"].items() if v=="ua")
    record["layout"]["e4"],record["layout"][old]=record["layout"][old],record["layout"]["e4"]
    journey=post("/api/import",record=record)
    estimate=journey["journey"]["quotes"]["e2e4"]
    assert estimate["total_seconds"]==19
    call("/api/move",dict(revision=journey["revision"],uci="e2e4"),400)
    assert state()==journey
    landed=post("/api/move",uci="e2e4",acknowledgments=estimate["acknowledgments"])
    assert landed["journey"]["remaining"]=={"white":281,"black":300}
    ledger=landed["investment_ledger"];assert ledger["sides"]["white"]["charged_seconds"]==19
    eva=next(r for r in ledger["characters"] if r["id"]=="e2");assert eva["assessed_total_seconds"]==19 and eva["context_arrivals"]==1
    assert post("/api/review",ply=0)["journey"]["remaining"]["white"]==300
    assert post("/api/report")["journey"]["remaining"]["white"]==281
    saved=call("/api/export/json");uid=post("/api/archive/save")["id"]
    post("/api/reset",seed=42)
    loaded=post("/api/archive/load",id=uid)
    assert loaded["journey"]["remaining"]["white"]==281 and call("/api/export/json")==saved
    assert post("/api/undo")["journey"]["remaining"]["white"]==300
    classical=post("/api/reset",seed=42,mode="journey-classical-v1")
    assert classical["decision_clock"]["status"]=="ready" and classical["legal"]==[]
    call("/api/move",dict(revision=classical["revision"],uci="e2e4"),400)
    started=post("/api/clock/start")
    assert started["decision_clock"]["status"]=="running"
    call("/api/clock/start",dict(revision=started["revision"]),400)
    q=started["journey"]["quotes"]["e2e4"]
    moved=post("/api/move",uci="e2e4",acknowledgments=q["acknowledgments"])
    assert moved["decision_clock"]["active_side"]=="black"
    assert moved["history"][-1]["decision"]["after_ms"]==3630000-moved["history"][-1]["decision"]["elapsed_ms"]
    call("/api/undo",dict(revision=moved["revision"]),400)
    assert post("/api/review",ply=0)["decision_clock"]["status"]=="historical"
    print("HTTP legality, origin, revision, review/report, archive round trip, competing writers, Journey and Classical clock passed")

def stockfish():
    s=post('/api/reset',seed=42,opponent='stockfish',human_side='white',intelligence=True)
    assert s['intelligence']['remaining']==3
    scan=post('/api/intelligence')
    assert scan['remaining']==2 and scan['scan']['best']['uci'] in s['legal']
    assert len(scan['scan']['moves'])==len(s['legal'])
    assert post('/api/intelligence')==scan
    call('/api/decision-audit',dict(revision=s['revision']),400)
    call('/api/rehearsal',dict(revision=s['revision'],action='list'),400)
    dream=post('/api/dream',line=[]);assert dream['scan']==scan['scan'] and dream['remaining']==2
    priority=post('/api/discernment',line=[],priority='preservation');assert priority['priority']['priority']=='preservation'
    assert post('/api/dream',line=[])['priority']==priority['priority']
    call('/api/discernment/reflect',dict(revision=s['revision'],declaration_id=1,reflection='served'),400)
    council=post('/api/council',line=[],perspective='wisdom',level='guided');assert council['remaining']==2 and council['prompt']['steps'] and council['prompt']['phase']=='root'
    call('/api/council',dict(revision='stale',line=[],perspective='wisdom',level='question'),409)
    call('/api/council',dict(revision=s['revision'],line=[],perspective='wisdom',level='independent'),400)
    branch=post('/api/dream',line=['e2e4']);assert branch['side']=='black' and branch['remaining']==2 and branch['scan'] is None
    call('/api/dream',dict(revision=s['revision'],line=['e2e5']),400)
    assert state()['fen']==s['fen']
    assert state()['fen']==s['fen'] and state()['history']==s['history']
    nxt=post('/api/move',uci='e2e4');assert nxt['intelligence']['remaining']==2
    call('/api/intelligence',dict(revision=nxt['revision']),400)
    nxt=post('/api/computer');assert nxt['intelligence']['remaining']==2 and not nxt['intelligence']['cached']
    undo=post('/api/undo');assert undo['intelligence']['remaining']==2
    for side in ("white","black"):
        s=post("/api/reset",seed=42,opponent="stockfish",human_side=side,difficulty="casual")
        if side=="white":
            assert not s["computer_due"]
            s=post("/api/move",uci="e2e4")
        assert s["computer_due"]
        call("/api/move",dict(revision=s["revision"],uci=s["legal"][0]),400)
        nxt=post("/api/computer")
        assert nxt["history"][-1]["uci"] in s["legal"]
        assert not nxt["computer_due"]
        call("/api/computer",dict(revision=nxt["revision"]),400)
        assert state()==nxt
        if side=="black":
            assert not nxt["can_undo"]
            nxt=post("/api/move",uci=nxt["legal"][0])
            nxt=post("/api/computer")
        undo=post("/api/undo")
        assert len(undo["history"])==(1 if side=="black" else 0)
        assert undo["human_side"]==side
    # Explicit, read-only assisted score analysis uses a bounded detached worker.
    import time
    ready=post("/api/reset",seed=42)
    call("/api/score",dict(revision=ready["revision"]),400)
    call("/api/score",dict(revision="stale",mode="engine-assisted"),409)
    for _ in range(30):
        result=post("/api/score",mode="engine-assisted")
        if result["status"]!="pending":break
        time.sleep(.2)
    assert result["status"]=="ready" and result["source"]=="engine",result
    assert set(result)=={"revision","status","mood","source"}
    assert result["revision"]==ready["revision"] and result["mood"] in ("calm","building","tense")
    assert state()==ready
    print("Real UCI engine round trips, both allegiances, turn enforcement, undo and isolated score analysis passed")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("gate",choices=["protocol","stockfish"])
    args=parser.parse_args()
    globals()[args.gate]()
