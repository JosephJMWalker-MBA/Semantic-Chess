const test=require('node:test'),assert=require('node:assert/strict');
const {create,RequestError}=require('../web/transport.js');
const response=(status,data)=>({status,ok:status>=200&&status<300,json:async()=>data});
test('GET and POST preserve request contract and inject authoritative revision',async()=>{
 const calls=[];let revision='r1';
 const request=create({fetch:async(...args)=>{calls.push(args);return response(200,{ok:true})},getRevision:()=>revision,onConflict:()=>assert.fail('unexpected conflict')});
 assert.deepEqual(await request('/api/state'),{ok:true});
 assert.deepEqual(calls[0],['/api/state',{}]);
 revision='r2';
 const body=Object.freeze({uci:'e2e4',revision:'untrusted'});
 await request('/api/move',body);
 assert.equal(calls[1][1].method,'POST');
 assert.equal(calls[1][1].headers['Content-Type'],'application/json');
 assert.deepEqual(JSON.parse(calls[1][1].body),{uci:'e2e4',revision:'r2'});
 assert.equal(body.revision,'untrusted');
});
test('conflict emits snapshot and originating revision once, never retries',async()=>{
 const events=[];let count=0,revision='old';
 const request=create({fetch:async()=>{count++;revision='new';return response(409,{error:'Game changed',state:{revision:'server'}})},getRevision:()=>revision,onConflict:(...args)=>events.push(args)});
 await assert.rejects(request('/api/move',{}),e=>e instanceof RequestError&&e.status===409&&e.message==='Game changed');
 assert.deepEqual(events,[[{revision:'server'},'old']]);assert.equal(count,1);
});
test('network failure, malformed response and ordinary errors do not retry or emit conflicts',async()=>{
 for(const send of [async()=>{throw Error('network')},async()=>({status:200,ok:true,json:async()=>{throw Error('invalid')}}),async()=>response(400,{error:'Illegal move'}),async()=>response(500,null),async()=>response(409,{error:'No snapshot'})]){
  let count=0;const request=create({fetch:async(...args)=>{count++;return send(...args)},getRevision:()=> 'r',onConflict:()=>assert.fail('unexpected conflict')});
  await assert.rejects(request('/api/move',{uci:'e2e4'}));assert.equal(count,1);
 }
});
