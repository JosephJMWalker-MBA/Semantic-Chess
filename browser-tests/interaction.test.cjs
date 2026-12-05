const test=require('node:test'),assert=require('node:assert/strict');
const {canMove,createOffer,createOfferSlot,journeyPairs}=require('../web/interaction.js');
const snapshot=Object.freeze({revision:'r1',legal:Object.freeze(['e2e4','a7a8q','a7a8n']),result:null,computer_due:false});
test('move authorization uses supplied revision and legality, never creates new moves',()=>{
 assert(canMove({snapshot}));for(const flag of ['busy','reviewing','modal'])assert(!canMove({snapshot,[flag]:true}));
 assert(!canMove({snapshot:null}));assert(!canMove({snapshot:{...snapshot,result:'1-0'}}));assert(!canMove({snapshot:{...snapshot,computer_due:true}}));
 assert.equal(createOffer(snapshot,['e2e5']),null);assert.equal(createOffer(snapshot,[]),null);
 const list=['e2e4'];const offer=createOffer(snapshot,list);list[0]='e2e5';assert.deepEqual(offer.moves,['e2e4']);assert(Object.isFrozen(offer.moves));
});
test('offers are single use and fail closed on stale revision, review or lost legality',()=>{
 const slot=createOfferSlot();
 assert(slot.set(snapshot,['e2e4']));assert.equal(slot.take({snapshot}),'e2e4');assert.equal(slot.take({snapshot}),null);
 for(const context of [{snapshot:{...snapshot,revision:'r2'}},{snapshot,reviewing:true},{snapshot,busy:true},{snapshot:{...snapshot,legal:[]}}]){
  slot.set(snapshot,['e2e4']);assert.equal(slot.take(context),null);assert.equal(slot.take({snapshot}),null);
 }
 slot.set(snapshot,['e2e4']);slot.clear();assert.equal(slot.take({snapshot}),null);
});
test('promotion must resolve an offered legal capability',()=>{
 const slot=createOfferSlot();slot.set(snapshot,['a7a8q','a7a8n']);assert.equal(slot.take({snapshot}),null);
 slot.set(snapshot,['a7a8q','a7a8n']);assert.equal(slot.take({snapshot},'n'),'a7a8n');
 slot.set(snapshot,['a7a8q','a7a8n']);assert.equal(slot.take({snapshot},'r'),null);
});
test('journey plan handles both castling directions and ordinary moves',()=>{
 assert.deepEqual(journeyPairs({uci:'e2e4'}),[['e2','e4']]);
 assert.deepEqual(journeyPairs({uci:'e1g1',rook:{}}),[['e1','g1'],['h1','f1']]);
 assert.deepEqual(journeyPairs({uci:'e8c8',rook:{}}),[['e8','c8'],['a8','d8']]);
 assert.deepEqual(journeyPairs(null),[]);
});
