const test=require('node:test'),assert=require('node:assert/strict');
const {committed,profiles,voices,eventMaterials,safeSuno,normalize,load,save,createEngine}=require('../web/soundscape.js');
test('committed event selection follows perspective and ignores review or stale snapshots',()=>{
 const before={revision:'a',history:[],turn:'white'},after={revision:'b',history:[{}]};
 assert.deepEqual(committed(before,after),['move']);
 const capture={...after,history:[{captured:{id:'a7'}}]};
 assert.deepEqual(committed(before,capture,'white'),['capture']);
 assert.deepEqual(committed(before,capture,'black'),['loss']);
 assert.deepEqual(committed(before,capture),['capture']);
 assert.deepEqual(committed(before,{...after,history:[{rook:{}}]}),['castle']);
 assert.deepEqual(committed(before,{...after,history:[{captured:{},promotion:'queen'}]},'black'),['loss','promotion']);
 assert.deepEqual(committed(before,before),[]);
 assert.deepEqual(committed(after,before),[]);
});
test('only safe Suno share links and bounded owner assignments',()=>{
 assert.equal(safeSuno('https://suno.com/s/example123?tracking=1'),'https://suno.com/s/example123');
 assert.equal(safeSuno('https://www.suno.com/song/abc-123/'),'https://suno.com/song/abc-123');
 for(const url of ['javascript:alert(1)','https://suno.com.evil.test/s/test','http://suno.com/s/test','https://user@suno.com/s/test','https://suno.com/api/test','https://suno.com:444/s/test'])assert.equal(safeSuno(url),null);
 const value=normalize({fr:{title:' Test ',url:'https://suno.com/s/example'},invalid:{title:'bad',url:'https://suno.com/s/example'},is:{title:'bad',url:'https://bad.test'}});
 assert.deepEqual(value,{fr:{title:'Test',url:'https://suno.com/s/example'}});
 let data;const storage={getItem:()=>data,setItem:(k,v)=>data=v};
 assert(save(storage,value));assert.deepEqual(load(storage),value);
 assert.deepEqual(load(null),{});assert.equal(save(null,value),false);
});
test('effects are opt-in and failures never propagate',async()=>{
 const unavailable=createEngine({makeContext:()=>{throw Error('blocked')}});
 assert.equal(unavailable.play('move'),false);assert.equal(await unavailable.enable(),false);
 let blocked=false,starts=0,stops=0;
 const param=()=>({value:0,setValueAtTime(){},linearRampToValueAtTime(){},exponentialRampToValueAtTime(){}});
 const context={state:'suspended',currentTime:0,destination:{},async resume(){this.state='running'},createGain(){return {gain:param(),connect(){},disconnect(){}}},createOscillator(){return {frequency:param(),connect(){},disconnect(){},start(){starts++},stop(){stops++}}}};
 const engine=createEngine({makeContext:()=>context,blocked:()=>blocked});
 assert.equal(await engine.enable(),true);assert.equal(engine.play('move'),true);assert.equal(starts,3);
 assert.deepEqual(engine.inspect(),{enabled:true,sequence:1,last:'move',lastMaterial:'neutral',lastContact:null});
 blocked=true;assert.equal(engine.play('capture'),false);blocked=false;
 engine.setVolume(0);assert.equal(engine.play('move'),false);engine.setVolume(.5);
 engine.mute();assert.equal(engine.play('move'),false);assert(stops>=3);
});

test('material profiles are distinct and bounded; mixed contact retains both identities',()=>{
 const neutral=voices('move','neutral'),heritage=voices('move','heritage'),deco=voices('move','deco'),porcelain=voices('move','porcelain');
 assert.equal(neutral[0].frequency,155);
 assert(heritage[0].frequency<neutral[0].frequency);
 assert(deco[0].frequency>neutral[0].frequency);
 assert(porcelain[0].frequency>deco[0].frequency);
 assert.deepEqual(voices('move','invalid'),neutral);
 for(const id of Object.keys(profiles))for(const cue of ['select','move','capture','loss','castle','promotion'])for(const v of voices(cue,id)){
  assert(v.frequency>=80&&v.frequency<=1200);assert(v.duration>0&&v.duration<.5);assert(v.strength>0&&v.strength<=.35);
 }
 assert.deepEqual(voices('castle','deco','porcelain').map(v=>v.material),['deco','porcelain']);
 assert.deepEqual(voices('capture','deco','porcelain').map(v=>v.material),['deco','porcelain','porcelain']);
});
test('capture perspective selects actor or victim material, promotion keeps actor, castle keeps both',()=>{
 const before={revision:'1',history:[],turn:'white'},get=id=>({a2:'deco',h7:'porcelain',h1:'heritage'})[id];
 const next={revision:'2',history:[{actor:{id:'a2'},captured:{id:'h7'},promotion:'queen'}]};
 assert.deepEqual(eventMaterials(before,next,'white',get),{primary:'deco',secondary:'porcelain',promotion:'deco'});
 assert.deepEqual(eventMaterials(before,next,'black',get),{primary:'porcelain',secondary:'deco',promotion:'deco'});
 assert.deepEqual(eventMaterials(before,next,'both',get),{primary:'deco',secondary:'porcelain',promotion:'deco'});
 assert.deepEqual(eventMaterials(before,{history:[{actor:{id:'a2'},rook:{actor:{id:'h1'}}}]},'both',get),{primary:'deco',secondary:'heritage',promotion:'deco'});
});
