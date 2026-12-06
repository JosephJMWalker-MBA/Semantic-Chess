const test=require('node:test'),assert=require('node:assert/strict');
const {order,coordinates}=require('../web/academy.js');
test('both board orientations are complete and arrows map to their squares',()=>{
 for(const side of ['white','black']){
  const squares=order(side);assert.equal(new Set(squares).size,64);
  squares.forEach((s,i)=>assert.deepEqual(coordinates(s,side),[i%8,Math.floor(i/8)]));
 }
 assert.equal(order('white')[0],'a8');assert.equal(order('black')[0],'h1');
});
