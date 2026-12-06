/* Curated links, not a player or an authoritative rules module.
   No third-party fetch, iframe, autoplay, ad interception, or telemetry. */
(function(root){
'use strict';
const tracks=Object.freeze([
 Object.freeze({id:'maison',title:'Emilio Piano ft. Lucie — Maison',videoId:'VNLrCWCv38Y',country:'fr',note:'French-language reflection on home; also offered as a general listening choice.'}),
 Object.freeze({id:'backbone',title:'KALEO — Backbone (LIVE at Breiðarmerkurjökull)',videoId:'bv5RuxhBEqk',country:'is',note:'Performance filmed in Iceland. A landscape-linked listening choice.'}),
 Object.freeze({id:'remembrance-reference',title:'Owner’s remembrance reference',videoId:'-KNHAXbH_nY',country:null,note:'Shared for reflection on families affected by war. Video title and playback not verified.'})
]);
const links=Object.freeze(tracks.map(t=>Object.freeze({...t,url:'https://www.youtube.com/watch?v='+t.videoId})));
function focus(snapshot,choice=''){
 if(!snapshot)return null;
 if(choice){const square=snapshot.squares.find(s=>s.code===choice);if(square)return square}
 const last=snapshot.history.at(-1);
 return last?snapshot.squares.find(s=>s.square===last.uci.slice(2,4))||null:null;
}
function recommendation(snapshot,choice=''){
 const square=focus(snapshot,choice);
 const context=square?snapshot.journey?.conflict_locations.find(x=>x.square===square.square)||null:null;
 const regional=square?links.filter(t=>t.country===square.code):[];
 return Object.freeze({square:square?Object.freeze({square:square.square,code:square.code,name:square.name}):null,
  regional:Object.freeze(regional),context,reflection:Object.freeze(links.filter(t=>t.id==='maison'||context&&t.id==='remembrance-reference'))});
}
function attach({select,title,regional,reflection,briefings,coverage,onLocate,getSnapshot}){
 const doc=select.ownerDocument;
 let key='';
 function add(parent,tag,text){const el=doc.createElement(tag);el.textContent=text;parent.append(el);return el}
 function addTrack(parent,t){
  const item=doc.createElement('div');item.className='soundtrack-track';
  const a=add(item,'a',t.title);a.href=t.url;a.target='_blank';a.rel='noopener noreferrer';
  add(item,'small',t.note);parent.append(item);
 }
 function render(snapshot=getSnapshot()){
  if(!snapshot)return;
  const next=[...snapshot.squares].sort((a,b)=>a.name.localeCompare(b.name)).map(s=>[s.code,s.name]),nextKey=JSON.stringify(next);
  if(key!==nextKey){const previous=select.value;select.replaceChildren(new Option('Follow latest arrival',''));for(const [id,label] of next)select.add(new Option(label,id));select.value=next.some(x=>x[0]===previous)?previous:'';key=nextKey}
  const result=recommendation(snapshot,select.value);
  title.textContent=result.square?result.square.name+' · '+result.square.square:'Before the first journey';
  regional.replaceChildren();reflection.replaceChildren();briefings.replaceChildren();
  if(!result.regional.length)add(regional,'p','No curated regional track yet. This is an open catalog, not a judgment about a place.');
  for(const t of result.regional)addTrack(regional,t);
  for(const t of result.reflection)if(!result.regional.some(r=>r.id===t.id))addTrack(reflection,t);
  if(!reflection.children.length)add(reflection,'p','Choose silence, or continue the selected regional track.');
  const j=snapshot.journey;
  coverage.textContent=j?j.coverage:'Conflict costs are active only in Journey mode.';
  for(const item of j?.conflict_locations||[]){
   const b=j.briefings[item.briefing],row=doc.createElement('div');row.className='context-location';
   const button=add(row,'button',item.country+' · '+item.square+' · +'+item.context_seconds+'s');button.type='button';button.className='action';button.onclick=()=>onLocate(item.square);
   if(b){add(row,'small','Briefing dated '+b.as_of);const a=add(row,'a','Read source');a.href=b.source_url;a.target='_blank';a.rel='noopener noreferrer'}
   briefings.append(row);
  }
 }
 select.addEventListener('change',()=>render());
 return Object.freeze({render});
}
const api=Object.freeze({tracks:links,focus,recommendation,attach});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticSoundtrack=api;
})(typeof window!=='undefined'?window:globalThis);
