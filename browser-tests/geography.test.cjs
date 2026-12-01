const test=require('node:test');
const assert=require('node:assert/strict');
const {cleanStats,selectTarget,makeQuestion}=require('../web/geography.js');
const items=['au','nz','fj','jp','de','us'].map(code=>({code,name:code}));
test('similar flags are preferred as distractors, choices unique',()=>{
 const q=makeQuestion(items,items[0],()=>.5);
 assert.equal(q.choices.length,4);
 assert.equal(new Set(q.choices.map(x=>x.code)).size,4);
 for(const code of ['au','nz','fj'])assert(q.choices.some(x=>x.code===code));
});
test('unseen first, then weaker accuracy, no repeat within a round',()=>{
 const stats=Object.fromEntries(items.map(x=>[x.code,{seen:5,correct:5}]));
 stats.au.correct=1;delete stats.jp;
 assert.equal(selectTarget(items,stats,new Set(),()=>.5).code,'jp');
 assert.equal(selectTarget(items,stats,new Set(['jp']),()=>.5).code,'au');
 assert.equal(selectTarget(items,stats,new Set(items.map(x=>x.code))),null);
});
test('invalid or unknown browser statistics are discarded',()=>{
 const v=cleanStats({au:{seen:2,correct:1},nz:{seen:1,correct:2},xx:{seen:1,correct:1}},items.map(x=>x.code));
 assert.deepEqual(Object.keys(v),['au']);
});
