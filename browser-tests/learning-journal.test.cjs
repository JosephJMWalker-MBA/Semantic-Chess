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
test('invalid events preserved, capacity refusal and no silent replacement',()=>{
 const store=storage();let i=0;const j=create(store,{now:()=>1000,id:()=>String(++i)});
 for(let n=0;n<LIMIT;n++)j.append({...base,seq:n,action:'open',outcome:'ready'});
 assert.throws(()=>j.append({...base,action:'open',outcome:'ready'}),/capacity/);
 assert.equal(j.read().events.length,LIMIT);
 store.setItem('semantic-chess.learning-journal.v1.event.bad','garbled');assert.equal(j.read().invalid,1);
});
