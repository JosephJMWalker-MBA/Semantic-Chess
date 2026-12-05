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
function createRegistry(definitions){
 const ids=new Set(),used=new Set();
 const entries=definitions.map(d=>{
  if(!d||typeof d.id!=='string'||!/^[a-z][a-z0-9-]*$/.test(d.id)||ids.has(d.id)||
    !channels.includes(d.channel)||used.has(d.channel)||!Array.isArray(d.inputs)||
    new Set(d.inputs).size!==d.inputs.length||d.inputs.some(k=>!fields.includes(k))||typeof d.project!=='function')
   throw new TypeError('Invalid or duplicate semantic layer declaration');
  ids.add(d.id);used.add(d.channel);
  return Object.freeze({id:d.id,channel:d.channel,inputs:Object.freeze([...d.inputs]),project:d.project});
 }).sort((a,b)=>channels.indexOf(a.channel)-channels.indexOf(b.channel));
 function project(source){
  const result=Object.fromEntries(channels.map(k=>[k,null]));
  for(const entry of entries){
   const input={};
   for(const key of entry.inputs){
    const value=source[key];
    if(value!==null&&!['string','boolean','number'].includes(typeof value))throw new TypeError('Layer input must be a declared scalar: '+key);
    input[key]=value;
   }
   const value=entry.project(Object.freeze(input));
   if(value===null)continue;
   const keys=outputFields[entry.channel];
   if(!value||typeof value!=='object'||Object.keys(value).length!==keys.length||
      keys.some(k=>!Object.hasOwn(value,k))||!validators[entry.channel](value))
    throw new TypeError('Invalid projection: '+entry.id);
   result[entry.channel]=Object.freeze(Object.fromEntries(keys.map(k=>[k,value[k]])));
  }
  return Object.freeze(result);
 }
 return Object.freeze({version:VERSION,descriptors:Object.freeze(entries.map(({id,channel,inputs})=>Object.freeze({id,channel,inputs}))),project});
}
const registry=createRegistry([
 {id:'location-plate',channel:'plate',inputs:['semantic','flags','occupied','code','intensity'],project:x=>x.semantic&&(x.flags==='all'||x.flags==='occupied'&&x.occupied)?{code:x.code,opacity:x.intensity/100}:null},
 {id:'location-shield',channel:'shield',inputs:['semantic','shields','occupied','code'],project:x=>x.semantic&&x.shields&&x.occupied?{code:x.code}:null},
 {id:'character-label',channel:'character',inputs:['semantic','occupied','characters','characterName','characterId','promoted'],project:x=>x.semantic&&x.occupied&&x.characters!=='none'?{text:x.characterName+(x.promoted?' ★':''),id:x.characterId,visibility:x.characters}:null},
 {id:'country-label',channel:'country',inputs:['semantic','countries','country'],project:x=>x.semantic&&x.countries!=='none'?{text:x.country,visibility:x.countries}:null},
 {id:'coordinate-label',channel:'coordinate',inputs:['coordinates','square'],project:x=>x.coordinates?{text:x.square}:null}
]);
function projectSquare(square,{semantic,layers}){
 const p=square.piece;
 return registry.project({square:square.square,code:square.code,country:square.name,occupied:!!p,
  characterId:p?.id??null,characterName:p?.name??null,promoted:!!p?.self_actualized,
  semantic:!!semantic,flags:layers.flags,shields:layers.shields,characters:layers.characters,
  countries:layers.countries,coordinates:layers.coordinates,intensity:layers.intensity});
}
function projectBoard(snapshot,options){
 // A fresh result for the displayed snapshot; no reference to authority or history.
 return Object.freeze(Object.fromEntries(snapshot.squares.map(s=>[s.square,projectSquare(s,options)])));
}
const api=Object.freeze({VERSION,channels,createRegistry,registry,projectSquare,projectBoard});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticProjection=api;
})(typeof window!=='undefined'?window:globalThis);
