const test=require('node:test'),assert=require('node:assert/strict');
const {order,coordinates,cleanProgress,chooseStudy}=require('../web/academy.js');
test('both board orientations are complete and arrows map to their squares',()=>{
 for(const side of ['white','black']){
  const squares=order(side);assert.equal(new Set(squares).size,64);
  squares.forEach((s,i)=>assert.deepEqual(coordinates(s,side),[i%8,Math.floor(i/8)]));
 }
 assert.equal(order('white')[0],'a8');assert.equal(order('black')[0],'h1');
});

test('mixed practice prioritizes unseen then weaker studies, excludes openings',()=>{
 const studies=[{id:'a',course:'tactics'},{id:'b',course:'tactics'},{id:'c',course:'tactics'},{id:'o',course:'opening'}];
 const p=cleanProgress({a:{completed:3,firstTry:3},b:{completed:3,firstTry:1},c:{completed:2,firstTry:4},unknown:{completed:1,firstTry:1}},studies.map(x=>x.id));
 assert.equal(Object.keys(p).length,2);
 assert.equal(chooseStudy(studies,p,new Set(),'mixed',()=>0).id,'c');
 assert.equal(chooseStudy(studies,p,new Set(['c']),'mixed',()=>0).id,'b');
 assert.equal(chooseStudy(studies,p,new Set(),'opening').id,'o');
});
