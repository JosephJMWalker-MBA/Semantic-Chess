const test=require('node:test'),assert=require('node:assert/strict');
const {projectSquare,projectBoard,createRegistry,registry,channels}=require('../web/projection.js');
const {presets,tileFlag}=require('../web/layers.js');
const piece=Object.freeze({id:'a2',name:'Alice',symbol:'Q',self_actualized:true});
const occupied=Object.freeze({square:'a8',code:'gb-eng',name:'England',piece});
const empty=Object.freeze({square:'a2',code:'jp',name:'Japan',piece:null});
test('built-in layers reproduce presets and keep location separate from character identity',()=>{
 for(const [name,layers] of Object.entries(presets)){
  const semantic=name!=='classic';
  for(const square of [occupied,empty]){
   const p=projectSquare(square,{semantic,layers});
   assert.equal(!!p.plate,semantic&&tileFlag(layers,square));
   assert.equal(!!p.shield,semantic&&layers.shields&&!!square.piece);
   assert.equal(!!p.character,semantic&&!!square.piece&&layers.characters!=='none');
   assert.equal(!!p.country,semantic&&layers.countries!=='none');
   assert.equal(!!p.coordinate,layers.coordinates);
   if(p.shield)assert.equal(p.shield.code,square.code);
   if(p.character){assert.equal(p.character.id,'a2');assert.equal(p.character.text,'Alice ★')}
   if(p.plate)assert.equal(p.plate.opacity,layers.flags==='subdued'&&!square.piece?Math.min(.2,layers.intensity/100):layers.intensity/100);
  }
 }
});
test('board projection is immutable and contains no mutable game references',()=>{
 const snapshot=Object.freeze({squares:Object.freeze([occupied,empty]),revision:'r1',legal:['a8a7']});
 const result=projectBoard(snapshot,{semantic:true,layers:presets.research});
 assert(Object.isFrozen(result)&&Object.isFrozen(result.a8)&&Object.isFrozen(result.a8.shield));
 assert.deepEqual(Object.keys(result.a8),channels);
 assert.deepEqual(result,projectBoard(snapshot,{semantic:true,layers:presets.research}));
 assert.equal(result.a8.character.id,'a2');assert.equal(result.a2.character,null);
 assert.equal(result.revision,undefined);assert.equal(result.legal,undefined);
});
test('registry declares scalar inputs and canonical stacking order',()=>{
 const seen=[];
 const r=createRegistry([
  {id:'coords',channel:'coordinate',inputs:['square'],project:x=>{seen.push(x);assert(Object.isFrozen(x));return {text:x.square}}},
  {id:'flag',channel:'plate',inputs:['code'],project:x=>({code:x.code,opacity:.4})}
 ]);
 assert.deepEqual(r.descriptors.map(x=>x.id),['flag','coords']);
 const result=r.project({square:'a1',code:'us',revision:'secret',legal:[]});
 assert.deepEqual(seen,[{square:'a1'}]);assert.equal(result.plate.code,'us');
 assert.throws(()=>r.project({square:{value:'a1'},code:'us'}),/scalar/);
 assert.equal(registry.version,1);
});
test('duplicate channels, unknown inputs and malformed outputs fail closed',()=>{
 const valid={id:'flag',channel:'plate',inputs:['code'],project:x=>({code:x.code,opacity:.4})};
 for(const defs of [[valid,valid],[valid,{...valid,id:'other'}],[{...valid,channel:'unknown'}],[{...valid,inputs:['legal']}],[{...valid,inputs:['code','code']}]])
  assert.throws(()=>createRegistry(defs),/declaration/);
 for(const value of [{code:'../x',opacity:.4},{code:'us',opacity:1},{code:'us',opacity:.4,extra:'unsafe'},{}])
  assert.throws(()=>createRegistry([{...valid,project:()=>value}]).project({code:'us'}),/projection/);
});

test('diagnostic trace uses same validated evaluation and includes inactive inputs',()=>{
 const {inspectSquare,diagnose}=require('../web/projection.js');
 const options={semantic:true,layers:presets.play,preset:'play',reviewing:false};
 const trace=inspectSquare(occupied,options);
 assert.deepEqual(trace.projection,projectSquare(occupied,options));
 assert.deepEqual(trace.layers.map(x=>x.channel),channels);
 assert.equal(trace.layers.find(x=>x.channel==='character').output,null);
 assert.equal(trace.layers.find(x=>x.channel==='character').inputs.characterId,'a2');
 assert(Object.isFrozen(trace.layers)&&Object.isFrozen(trace.layers[0].inputs));
 const snapshot=Object.freeze({seed:42,history:Object.freeze([{}]),squares:Object.freeze([occupied,empty]),revision:'not exported',legal:['not exported']});
 const report=diagnose(snapshot,options,'a8');
 assert.deepEqual(report.projectedCounts,{plate:2,shield:1,character:0,country:0,coordinate:0});
 assert.deepEqual(report.square,trace);
 assert.equal(report.position.ply,1);assert.equal(report.position.characterId,'a2');
 assert(!JSON.stringify(report).includes('not exported'));
 assert.throws(()=>diagnose(snapshot,options,'z9'),/Unknown diagnostic square/);
});
test('inspection fails closed using same output validator as normal rendering',()=>{
 const r=createRegistry([{id:'bad',channel:'plate',inputs:['code'],project:()=>({code:'../bad',opacity:.4})}]);
 assert.throws(()=>r.inspect({code:'us'}),/Invalid projection/);
});

test('explicit additional channel schema is isolated from the production registry',()=>{
 const schema={id:'fixture-marker',keys:['id','square'],validate:x=>typeof x.id==='string'&&/^[a-h][1-8]$/.test(x.square)};
 const layer={id:'fixture-only',channel:'fixture-marker',inputs:['occupied','characterId','square'],project:x=>x.occupied?{id:x.characterId,square:x.square}:null};
 const r=createRegistry([layer],{extraChannels:[schema]});
 assert.equal(r.channels.at(-1),'fixture-marker');
 assert.equal(registry.channels.includes('fixture-marker'),false);
 const input={occupied:true,characterId:'e2',square:'e4'};
 const t=r.inspect(input);
 assert.deepEqual(t.projection['fixture-marker'],{id:'e2',square:'e4'});
 assert.deepEqual(t.layers[0].inputs,input);
 assert.equal(r.project({...input,occupied:false})['fixture-marker'],null);
 assert.throws(()=>createRegistry([layer]),/declaration/);
 assert.throws(()=>createRegistry([layer],{extraChannels:[schema,schema]}),/channel schema/);
 assert.throws(()=>createRegistry([],{extraChannels:[{...schema,id:'plate'}]}),/channel schema/);
 assert.throws(()=>createRegistry([{...layer,project:()=>({id:{nested:true},square:'e4'})}],{extraChannels:[{...schema,validate:()=>true}]}).project(input),/Invalid projection/);
});

test('subdued flags retain destinations while occupancy changes intensity',()=>{const options={semantic:true,layers:presets.play};assert.equal(projectSquare(empty,options).plate.opacity,.2);assert.equal(projectSquare(occupied,options).plate.opacity,.36);assert.equal(projectSquare(empty,{semantic:true,layers:{...presets.play,intensity:10}}).plate.opacity,.1);assert.equal(projectSquare(empty,{semantic:true,layers:{...presets.play,flags:'occupied'}}).plate,null)});
