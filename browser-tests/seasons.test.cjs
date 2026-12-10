const {test}=require('node:test'),assert=require('node:assert/strict');
const {create,DAY,STAGES,LIMIT}=require('../web/seasons.js');
function storage(){const m=new Map();return {get length(){return m.size},key:i=>[...m.keys()][i]??null,getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}}
const source={id:'a'.repeat(64),root:0,line:['g1f3'],origin:'imagined',kind:'coordination'};
test('explicit enrollment, explicit completion, relative cadence and restart',()=>{
 let now=1000;const store=storage(),s=create(store,{now:()=>now});
 assert.equal(s.list().entries.length,0);assert.equal(s.enroll(source).due,now+DAY);assert.equal(s.enroll(source).reviews.length,0);
 for(let i=0;i<4;i++){
  now+=DAY;
  const o={mode:STAGES[i].mode,position_id:'b'.repeat(64),variant:0,attempts:1,cued:i===2,revealed:false,outcome:i===0?'recognized':i===1?'different':'transferred',categories:i===1?[]:['coordination']};
  const p=s.complete(source,i,o);assert.equal(p.reviews.length,i+1);assert.equal(p.due,i===3?null:now+STAGES[i+1].wait*DAY);
  assert.throws(()=>s.complete(source,i,o),/changed/);
 }
 const r=create(store).get(source);assert.equal(r.reviews.length,4);assert.equal(r.reviews[2].cued,true);assert.equal(r.reviews[1].outcome,'different');s.remove(source);assert.equal(s.list().entries.length,0)
});
test('reject invalid observation and preserve corrupted data',()=>{
 const store=storage(),s=create(store,{now:()=>1000});s.enroll(source);
 assert.throws(()=>s.complete(source,0,{mode:'recognition',outcome:'ready'}),/eligible/);
 assert.equal(s.get(source).reviews.length,0);
 assert.throws(()=>s.enroll({...source,line:['bad']}),/Invalid/);
 const k=store.key(0);store.setItem(k,'invalid');assert.equal(s.list().invalid,1);assert.throws(()=>s.enroll(source));assert.equal(store.getItem(k),'invalid');
});
test('capacity refuses new plans without eviction',()=>{const s=create(storage(),{now:()=>1000});for(let i=0;i<LIMIT;i++)s.enroll({...source,root:i});assert.throws(()=>s.enroll({...source,root:LIMIT}),/capacity/);assert.equal(s.list().entries.length,LIMIT)});
