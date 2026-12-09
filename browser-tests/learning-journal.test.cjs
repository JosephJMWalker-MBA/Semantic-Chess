const {test}=require('node:test'),assert=require('node:assert/strict');
const {create,summarize,LIMIT}=require('../web/learning-journal.js');
function storage(){const m=new Map();return {get length(){return m.size},key:i=>[...m.keys()][i]??null,getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}}
const base={run:'run1',seq:0,position_id:'a'.repeat(64),record_id:'b'.repeat(64),ply:7,pattern_index:0,variant:0,mode:'recall'};
test('persist distinct observations, repeated exposure across modes, and assistance',()=>{
 const store=storage();let i=0,t=1000;const j=create(store,{now:()=>t++,id:()=>String(++i)});
 for(const [action,outcome] of [['open','ready'],['attempt','different'],['attempt','recorded']])j.append({...base,seq:i,action,outcome});
 const mixed={...base,run:'run2',mode:'mixed-transfer'};
 for(const [action,outcome] of [['open','ready'],['cue','cued'],['attempt','transferred']])j.append({...mixed,seq:i,action,outcome});
 const e=create(store).read().events,s=summarize(e,1000+4*86400000);
 assert.equal(e.length,6);assert.equal(s.positions,1);assert.equal(s.byMode.recall.attempts,2);
 assert.equal(s.byMode['mixed-transfer'].cues,1);assert.equal(s.due.length,2);
 const review=s.reviews.find(x=>x.mode==='mixed-transfer');assert.equal(review.prior_opens,1);assert.equal(review.cued,true);assert.equal(review.due-review.at,86400000);
 j.setEnabled(false);assert.equal(j.append({...base,action:'open',outcome:'ready'}),false);assert.equal(j.read().events.length,6);
 j.clear();assert.equal(j.read().events.length,0);assert.equal(j.enabled(),false);
});
test('judgment events share storage and preference without changing pattern review counts',()=>{
 const store=storage();let i=0,t=1000;const j=create(store,{now:()=>t++,id:()=>String(++i)});
 j.append({...base,action:'open',outcome:'ready'});
 const decision={run:'decision',seq:0,position_id:'a'.repeat(64),mode:'judgment',case_id:'resolution',priority:'mate'};
 j.append({...decision,action:'declare',outcome:'declared'});
 j.append({...decision,seq:1,action:'attempt',outcome:'met'});
 j.append({...decision,seq:2,action:'compare',outcome:'viewed'});
 j.append({...decision,run:'second',priority:'capture',action:'declare',outcome:'declared'});
 j.append({...decision,run:'second',seq:1,priority:'capture',action:'attempt',outcome:'not-met'});
 const s=summarize(j.read().events);assert.equal(s.reviews.length,1);assert.equal(s.judgment.decisions,2);
 assert.equal(s.judgment.met,1);assert.equal(s.judgment.notMet,1);assert.equal(s.judgment.repeatedAfterComparison,1);
 assert.throws(()=>j.append({...decision,priority:'guarded',action:'declare',outcome:'declared'}),/Invalid/);
 j.setEnabled(false);assert.equal(j.append({...decision,action:'declare',outcome:'declared'}),false);
});
test('invalid events preserved, capacity refusal and no silent replacement',()=>{
 const store=storage();let i=0;const j=create(store,{now:()=>1000,id:()=>String(++i)});
 for(let n=0;n<LIMIT;n++)j.append({...base,seq:n,action:'open',outcome:'ready'});
 assert.throws(()=>j.append({...base,action:'open',outcome:'ready'}),/capacity/);
 assert.equal(j.read().events.length,LIMIT);
 store.setItem('semantic-chess.learning-journal.v1.event.bad','garbled');assert.equal(j.read().invalid,1);
});
