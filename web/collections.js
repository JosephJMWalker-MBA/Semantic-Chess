/* Source-controlled appearance catalog. Local preferences are not game records.
   No telemetry, entitlements, purchases, or network dependencies. */
(function(root){
'use strict';
const freezeSide=x=>Object.freeze({...x,gradient:Object.freeze(x.gradient)});
const pack=(id,name,description,light,dark)=>Object.freeze({id,name,description,light:freezeSide(light),dark:freezeSide(dark)});
const packs=Object.freeze({
 heritage:pack('heritage','Heritage','Warm ivory and slate with traditional metal trim.',
  {gradient:['#ffffff','#e8d9b8','#9f896a'],stroke:'#473a2c',body:'#f5e4c2',trim:'#9d783c',roughness:.32,metalness:.16},
  {gradient:['#788391','#26313e','#090e17'],stroke:'#e5e9ee',body:'#253043',trim:'#9fb6d1',roughness:.32,metalness:.16}),
 deco:pack('deco','Art Deco','Champagne enamel, deep teal and polished gold.',
  {gradient:['#fff9df','#e6cd94','#9e733c'],stroke:'#69501e',body:'#f1deb0',trim:'#bd8d36',roughness:.26,metalness:.30},
  {gradient:['#55958d','#164842','#102523'],stroke:'#eed399',body:'#164842',trim:'#d4ae59',roughness:.26,metalness:.30}),
 porcelain:pack('porcelain','Porcelain','Cool glazed whites, cobalt and silver accents.',
  {gradient:['#ffffff','#d8ebf5','#8aa9c3'],stroke:'#345779',body:'#e3f1f7',trim:'#658bae',roughness:.17,metalness:.08},
  {gradient:['#698ac5','#233d75','#111e41'],stroke:'#cbdffc',body:'#233d75',trim:'#b2c9e0',roughness:.17,metalness:.08})
});
const known=id=>typeof id==='string'&&Object.hasOwn(packs,id);
const characterId=id=>typeof id==='string'&&/^[a-h][1278]$/.test(id);
const key='semantic-chess.collections.v1';
function normalize(raw){
 const fallback=()=>Object.freeze({version:1,defaultPack:'heritage',overrides:Object.freeze({})});
 if(!raw||raw.version!==1||!known(raw.defaultPack))return fallback();
 const overrides={};
 if(raw.overrides&&typeof raw.overrides==='object'&&!Array.isArray(raw.overrides)){
  for(const [id,value] of Object.entries(raw.overrides))if(characterId(id)&&known(value))overrides[id]=value;
 }
 return Object.freeze({version:1,defaultPack:raw.defaultPack,overrides:Object.freeze(overrides)});
}
function load(storage){try{return normalize(JSON.parse(storage.getItem(key)))}catch{return normalize(null)}}
function save(storage,value){try{storage.setItem(key,JSON.stringify(normalize(value)));return true}catch{return false}}
function withDefault(value,id){if(!known(id))return value;return normalize({...value,defaultPack:id})}
function withOverride(value,id,choice){
 if(!characterId(id)||choice!==''&&!known(choice))return value;
 const overrides={...value.overrides};
 if(choice==='')delete overrides[id];else overrides[id]=choice;
 return normalize({...value,overrides});
}
function resolve(value,piece){
 const id=value.overrides[piece.id]||value.defaultPack;
 const pack=packs[id]||packs.heritage;
 return Object.freeze({id:pack.id,material:piece.symbol===piece.symbol.toUpperCase()?pack.light:pack.dark});
}
function attach({panel,defaultSelect,characterSelect,overrideSelect,description,status,reset,getPreferences,onChange}){
 const doc=panel.ownerDocument;
 const option=(parent,value,label)=>{const el=doc.createElement('option');el.value=value;el.textContent=label;parent.append(el)};
 for(const p of Object.values(packs)){option(defaultSelect,p.id,p.name);option(overrideSelect,p.id,p.name)}
 let rosterKey='';
 function render(snapshot){
  const value=getPreferences();
  if(snapshot){
   const next=snapshot.roster.map(p=>[p.id,p.name+' · '+p.side+(p.active?'':' · captured')]);
   const nextKey=JSON.stringify(next);
   if(nextKey!==rosterKey){
    const old=characterSelect.value;characterSelect.replaceChildren();option(characterSelect,'','Choose a character…');
    for(const [id,label] of next)option(characterSelect,id,label);
    if(next.some(([id])=>id===old))characterSelect.value=old;
    rosterKey=nextKey;
   }
  }
  defaultSelect.value=value.defaultPack;
  const id=characterSelect.value;
  overrideSelect.disabled=!id;overrideSelect.value=value.overrides[id]||'';
  description.textContent=packs[value.defaultPack].description;
  status.textContent=Object.keys(value.overrides).length+' individual appearance assignment(s).';
 }
 defaultSelect.addEventListener('change',()=>onChange(withDefault(getPreferences(),defaultSelect.value)));
 characterSelect.addEventListener('change',()=>render());
 overrideSelect.addEventListener('change',()=>onChange(withOverride(getPreferences(),characterSelect.value,overrideSelect.value)));
 reset.addEventListener('click',()=>onChange(normalize(null)));
 return Object.freeze({render});
}
const api=Object.freeze({packs,normalize,load,save,withDefault,withOverride,resolve,attach});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticCollections=api;
})(typeof window!=='undefined'?window:globalThis);
