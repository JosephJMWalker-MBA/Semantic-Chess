/* Versioned, source-controlled semantic projection contract.
   Trusted application code only: not a sandbox for third-party scripts. */
(function(root){
'use strict';
const VERSION=1;
const fields=Object.freeze(['square','code','country','occupied','characterId','characterName','promoted','semantic','flags','shields','characters','countries','coordinates','intensity']);
const channels=Object.freeze(['plate','shield','character','country','coordinate']);
const flagCode=x=>typeof x==='string'&&/^[a-z]{2}(?:-[a-z]{3})?$/.test(x);
const text=x=>typeof x==='string'&&x.length>0&&x.length<=128;
const labelMode=x=>x==='hover'||x==='always';
const validators=Object.freeze({
 plate:x=>flagCode(x.code)&&Number.isFinite(x.opacity)&&x.opacity>=.1&&x.opacity<=.85,
 shield:x=>flagCode(x.code),
 character:x=>text(x.text)&&text(x.id)&&labelMode(x.visibility),
 country:x=>text(x.text)&&labelMode(x.visibility),
 coordinate:x=>typeof x.text==='string'&&/^[a-h][1-8]$/.test(x.text)
});
const outputFields=Object.freeze({plate:['code','opacity'],shield:['code'],character:['text','id','visibility'],country:['text','visibility'],coordinate:['text']});
function createRegistry(definitions,{extraChannels=[]}={}){
 // Explicit source-controlled channel schemas, never runtime/user registration.
 // Extra channels append to the canonical composition order and cannot replace
 // built-ins. Their output must be a flat, validated scalar object.
 const order=[...channels],schemas=new Map(channels.map(k=>[k,{keys:outputFields[k],validate:validators[k]}]));
 for(const spec of extraChannels){
  if(!spec||typeof spec.id!=='string'||! /^[a-z][a-z0-9-]*$/.test(spec.id)||schemas.has(spec.id)||
     !Array.isArray(spec.keys)||!spec.keys.length||new Set(spec.keys).size!==spec.keys.length||
     spec.keys.some(k=>typeof k!=='string'||! /^[a-z][a-zA-Z0-9]*$/.test(k)||['constructor','prototype'].includes(k))||
     typeof spec.validate!=='function')throw new TypeError('Invalid or duplicate channel schema');
  order.push(spec.id);schemas.set(spec.id,{keys:Object.freeze([...spec.keys]),validate:spec.validate});
 }
 const ids=new Set(),used=new Set();
 const entries=definitions.map(d=>{
  if(!d||typeof d.id!=='string'||!/^[a-z][a-z0-9-]*$/.test(d.id)||ids.has(d.id)||
    !schemas.has(d.channel)||used.has(d.channel)||!Array.isArray(d.inputs)||
    new Set(d.inputs).size!==d.inputs.length||d.inputs.some(k=>!fields.includes(k))||typeof d.project!=='function')
   throw new TypeError('Invalid or duplicate semantic layer declaration');
  ids.add(d.id);used.add(d.channel);
  return Object.freeze({id:d.id,channel:d.channel,inputs:Object.freeze([...d.inputs]),project:d.project});
 }).sort((a,b)=>order.indexOf(a.channel)-order.indexOf(b.channel));
 function evaluate(source,trace){
  const result=Object.fromEntries(order.map(k=>[k,null]));
  for(const entry of entries){
   const input={};
   for(const key of entry.inputs){
    const value=source[key];
    if(value!==null&&(!['string','boolean','number'].includes(typeof value)||(typeof value==='number'&&!Number.isFinite(value))))throw new TypeError('Layer input must be a declared scalar: '+key);
    input[key]=value;
   }
   Object.freeze(input);
   const value=entry.project(input);
   if(value!==null){
    const {keys,validate}=schemas.get(entry.channel);
    if(!value||typeof value!=='object'||Array.isArray(value)||Object.keys(value).length!==keys.length||
       keys.some(k=>!Object.hasOwn(value,k)))throw new TypeError('Invalid projection: '+entry.id);
    const clean=Object.freeze(Object.fromEntries(keys.map(k=>[k,value[k]])));
    if(Object.values(clean).some(v=>v!==null&&(!['string','boolean','number'].includes(typeof v)||(typeof v==='number'&&!Number.isFinite(v))))||
       !validate(clean))throw new TypeError('Invalid projection: '+entry.id);
    result[entry.channel]=clean;
   }
   if(trace)trace.push(Object.freeze({id:entry.id,channel:entry.channel,inputs:input,output:result[entry.channel]}));
  }
  return Object.freeze(result);
 }
 function project(source){return evaluate(source,null)}
 function inspect(source){
  const trace=[],projection=evaluate(source,trace);
  return Object.freeze({projection,layers:Object.freeze(trace)});
 }
 return Object.freeze({version:VERSION,channels:Object.freeze(order),descriptors:Object.freeze(entries.map(({id,channel,inputs})=>Object.freeze({id,channel,inputs}))),project,inspect});
}
const registry=createRegistry([
 {id:'location-plate',channel:'plate',inputs:['semantic','flags','occupied','code','intensity'],project:x=>x.semantic&&(x.flags==='all'||x.flags==='subdued'||x.flags==='occupied'&&x.occupied)?{code:x.code,opacity:x.flags==='subdued'&&!x.occupied?Math.min(.2,x.intensity/100):x.intensity/100}:null},
 {id:'location-shield',channel:'shield',inputs:['semantic','shields','occupied','code'],project:x=>x.semantic&&x.shields&&x.occupied?{code:x.code}:null},
 {id:'character-label',channel:'character',inputs:['semantic','occupied','characters','characterName','characterId','promoted'],project:x=>x.semantic&&x.occupied&&x.characters!=='none'?{text:x.characterName+(x.promoted?' ★':''),id:x.characterId,visibility:x.characters}:null},
 {id:'country-label',channel:'country',inputs:['semantic','countries','country'],project:x=>x.semantic&&x.countries!=='none'?{text:x.country,visibility:x.countries}:null},
 {id:'coordinate-label',channel:'coordinate',inputs:['coordinates','square'],project:x=>x.coordinates?{text:x.square}:null}
]);
function squareInputs(square,{semantic,layers}){
 const p=square.piece;
 return {square:square.square,code:square.code,country:square.name,occupied:!!p,
  characterId:p?.id??null,characterName:p?.name??null,promoted:!!p?.self_actualized,
  semantic:!!semantic,flags:layers.flags,shields:layers.shields,characters:layers.characters,
  countries:layers.countries,coordinates:layers.coordinates,intensity:layers.intensity};
}
function projectSquare(square,options){return registry.project(squareInputs(square,options))}
function inspectSquare(square,options){return registry.inspect(squareInputs(square,options))}
function projectBoard(snapshot,options){
 // A fresh result for the displayed snapshot; no reference to authority or history.
 return Object.freeze(Object.fromEntries(snapshot.squares.map(s=>[s.square,projectSquare(s,options)])));
}
function diagnose(snapshot,options,square){
 const target=snapshot.squares.find(s=>s.square===square);
 if(!target)throw new RangeError('Unknown diagnostic square');
 const board=projectBoard(snapshot,options);
 const counts=Object.freeze(Object.fromEntries(channels.map(channel=>[channel,Object.values(board).filter(p=>p[channel]!==null).length])));
 const trace=inspectSquare(target,options);
 return Object.freeze({schema:1,contractVersion:VERSION,position:Object.freeze({seed:snapshot.seed,ply:snapshot.history.length,square:target.square,country:target.name,characterId:target.piece?.id??null}),
  display:Object.freeze({preset:options.preset,semantic:!!options.semantic,reviewing:!!options.reviewing,locationStyle:options.layers.locationStyle??'plate'}),projectedCounts:counts,square:trace});
}
const api=Object.freeze({VERSION,channels,createRegistry,registry,projectSquare,inspectSquare,projectBoard,diagnose});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticProjection=api;
})(typeof window!=='undefined'?window:globalThis);
