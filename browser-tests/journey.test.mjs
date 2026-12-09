import test from 'node:test';
import assert from 'node:assert/strict';
import {planJourney,pose} from '../web/journey.mjs';
function snap(entries,history=[]){
 const board=['a1','b1','c1','d1','e1','f1','g1','h1','a2','a8','b8','e4','e5','d5','d6'];
 return {seed:42,history,squares:board.map((square,i)=>({square,code:'flag'+i,piece:entries[square]||null}))};
}
const p=(id,symbol)=>({id,symbol});
const event=(id,uci)=>({actor:{id},uci});
test('persistent identity slides to the authoritative destination',()=>{
 const plan=planJourney(snap({a2:p('a2','P')}),snap({e4:p('a2','P')},[event('a2','a2e4')]));
 assert.deepEqual(plan.movers,[{id:'a2',from:'a2',to:'e4',kind:'p',promotion:false}]);
 assert.equal(pose(plan.movers[0],0).fraction,0);assert.equal(pose(plan.movers[0],1).fraction,1);
});
test('castling moves both identities; en passant removes the actual captured identity',()=>{
 let plan=planJourney(snap({e1:p('king','K'),h1:p('rook','R')}),snap({g1:p('king','K'),f1:p('rook','R')},[event('king','e1g1')]));
 assert.equal(plan.movers.length,2);
 plan=planJourney(snap({e5:p('eva','P'),d5:p('sam','p')}),snap({d6:p('eva','P')},[event('eva','e5d6')]));
 assert.deepEqual(plan.captures,[{id:'sam',square:'d5'}]);
});
test('promotion keeps ID and detects new capability',()=>{
 const plan=planJourney(snap({a2:p('jack','p')}),snap({a1:p('jack','q')},[event('jack','a2a1q')]));
 assert.equal(plan.movers[0].promotion,true);assert.equal(plan.movers[0].id,'jack');
 assert(pose({kind:'n'},.5).lift>pose({kind:'p'},.5).lift);
});
test('review, reset, changed layout and non-contiguous history do not animate',()=>{
 const a=snap({a2:p('jack','P')}),b=snap({e4:p('jack','P')},[event('jack','a2e4')]);
 assert.equal(planJourney(b,a),null);assert.equal(planJourney(a,a),null);
 b.squares[0].code='different';assert.equal(planJourney(a,b),null);
 b.squares[0].code=a.squares[0].code;b.history.push(event('other','e7e5'));assert.equal(planJourney(a,b),null);
});

test('character bounce settles at destination without extending journey duration',()=>{
 for(const kind of ['p','n','b','r','q','k']){
  assert.deepEqual(pose({kind},0),{fraction:0,lift:0});
  assert.deepEqual(pose({kind},1),{fraction:1,lift:0});
  assert(pose({kind},.9).lift>0);
  assert.equal(pose({kind},.9).fraction,1);
 }
 assert(pose({kind:'n'},.4).lift>pose({kind:'k'},.4).lift);
 assert(pose({kind:'n'},.9,'glide').fraction<1);
});
