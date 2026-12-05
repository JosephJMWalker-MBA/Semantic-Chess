/* Test-only channel. Detached DOM and Three scene adapters, never production UI. */
const assert=require('node:assert/strict');
async function exercise(page){
 const evidence=await page.evaluate(async()=>{
  const THREE=await import('https://cdn.jsdelivr.net/npm/three@0.185.1/build/three.module.js');
  const {createRegistry,registry}=window.SemanticProjection;
  const extraChannels=[{id:'fixture-marker',keys:['characterId','square'],validate:x=>typeof x.characterId==='string'&&/^[a-h][1-8]$/.test(x.square)}];
  const r=createRegistry([
   {id:'fixture-plate',channel:'plate',inputs:['occupied','code'],project:x=>x.occupied?{code:x.code,opacity:.36}:null},
   {id:'fixture-marker',channel:'fixture-marker',inputs:['semantic','occupied','characterId','square'],project:x=>x.semantic&&x.occupied?{characterId:x.characterId,square:x.square}:null}
  ],{extraChannels});
  // Minimal adapters deliberately do not touch the live renderer, input handlers,
  // storage, server or existing scene. Reconcile the same synthetic layer twice.
  const host=document.createElement('div'),group=new THREE.Group();
  const cases=[];
  for(const [name,source] of [
   ['enabled',{semantic:true,occupied:true,characterId:'e2',square:'e2',code:'jp'}],
   ['relocated',{semantic:true,occupied:true,characterId:'e2',square:'e4',code:'de'}],
   ['disabled',{semantic:false,occupied:true,characterId:'e2',square:'e4',code:'de'}],
   ['empty',{semantic:true,occupied:false,characterId:null,square:'e4',code:'de'}]
  ]){
   const trace=r.inspect(source),marker=trace.projection['fixture-marker'];
   host.replaceChildren();group.clear();
   if(marker){
    const node=document.createElement('span');node.dataset.characterId=marker.characterId;node.dataset.square=marker.square;host.append(node);
    const object=new THREE.Object3D();object.userData={...marker};object.position.set(marker.square.charCodeAt(0)-100.5,0,4.5-Number(marker.square[1]));group.add(object);
   }
   const dom=[...host.children].map(n=>({characterId:n.dataset.characterId,square:n.dataset.square}));
   const scene=group.children.map(n=>({characterId:n.userData.characterId,square:n.userData.square,position:n.position.toArray()}));
   cases.push({name,source,trace,dom,scene});
  }
  return {schema:1,channelOrder:r.channels,productionChannels:registry.channels,cases};
 });
 assert.deepEqual(evidence.productionChannels,['plate','shield','character','country','coordinate']);
 assert.deepEqual(evidence.channelOrder,[...evidence.productionChannels,'fixture-marker']);
 for(const [i,item] of evidence.cases.entries()){
  const expected=i<2?[{characterId:'e2',square:i===0?'e2':'e4'}]:[];
  assert.deepEqual(item.dom,expected);
  assert.deepEqual(item.scene,expected.map(x=>({...x,position:[.5,0,i===0?2.5:.5]})));
  assert.deepEqual(item.trace.projection['fixture-marker'],expected[0]||null);
 }
 return evidence;
}
module.exports={exercise};
