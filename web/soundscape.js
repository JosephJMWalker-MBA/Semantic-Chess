/* Original procedural tactile cues, local soundtrack playback and owner links.
   Presentation only; no network audio fetch, game authority or telemetry. */
(function(root){
'use strict';
const cues=Object.freeze({
 select:[[420,.045,.12,0],[170,.035,.08,0]],
 move:[[155,.13,.30,0],[480,.065,.12,0],[245,.09,.09,.025]],
 capture:[[110,.18,.35,0],[320,.10,.17,0],[520,.07,.10,.035]],
 loss:[[150,.14,.24,0],[93,.23,.24,.065]],
 castle:[[155,.12,.25,0],[195,.12,.25,.12]],
 promotion:[[330,.19,.14,0],[495,.19,.12,.075],[660,.25,.10,.15]]
});
const names=Object.freeze({select:'Selection',move:'Landing',capture:'Capture',loss:'Character lost',castle:'Castling',promotion:'Self-actualization'});
// Original timbre studies, not measured acoustic models or samples.
// The neutral profile preserves the RC7 cue; pack profiles change resonance, not rules.
const profiles=Object.freeze({
 neutral:Object.freeze({name:'Neutral reference',pitch:1,decay:1,strength:1,upper:'triangle',bend:.76}),
 heritage:Object.freeze({name:'Heritage · warm resonance',pitch:.91,decay:.94,strength:.98,upper:'triangle',bend:.75}),
 deco:Object.freeze({name:'Art Deco · metallic resonance',pitch:1.22,decay:1.25,strength:.82,upper:'triangle',bend:.91}),
 porcelain:Object.freeze({name:'Porcelain · crisp resonance',pitch:1.65,decay:1.36,strength:.70,upper:'sine',bend:.97})
});
const profileId=id=>Object.hasOwn(profiles,id)?id:'neutral';
function voices(name,primary='neutral',secondary=null){
 if(!Object.hasOwn(cues,name))return [];
 return cues[name].map(([frequency,duration,strength,offset],i)=>{
  const alternate=(name==='castle'&&i===1)||(name==='capture'&&i>0)||(name==='loss'&&i===1);
  const material=profileId(alternate&&secondary?secondary:primary),p=profiles[material];
  return Object.freeze({frequency:frequency*p.pitch,duration:duration*p.decay,strength:strength*p.strength,offset,
   waveform:frequency>300?p.upper:'sine',bend:p.bend,material});
 });
}
function eventMaterials(previous,next,perspective,packFor){
 const e=next?.history?.at(-1);
 if(!e)return {primary:'neutral',secondary:null,promotion:'neutral'};
 const get=id=>id?profileId(packFor(id)):'neutral';
 const actor=get(e.actor?.id),victim=e.captured?get(e.captured.id):null;
 const loss=!!e.captured&&perspective!=='both'&&perspective!==previous?.turn;
 return {primary:loss?victim:actor,secondary:loss?actor:victim||(e.rook?get(e.rook.actor?.id):null),promotion:actor};
}
function committed(previous,next,perspective='both'){
 if(!previous||!next||next.history.length!==previous.history.length+1||previous.revision===next.revision)return [];
 const e=next.history.at(-1);
 const primary=e.captured?(perspective!=='both'&&perspective!==previous.turn?'loss':'capture'):e.rook?'castle':'move';
 return e.promotion?[primary,'promotion']:[primary];
}
function volume(x){return typeof x==='number'&&Number.isFinite(x)?Math.max(0,Math.min(1,x)):.5}
function createEngine({makeContext,blocked=()=>false}){
 let context=null,master=null,enabled=false,level=.5,sequence=0,last=null,lastMaterial=null,lastContact=null,promotionTimer=null;
 const active=new Set();
 function stop(){if(promotionTimer!==null)clearTimeout(promotionTimer);promotionTimer=null;for(const node of active){try{node.stop()}catch{}}active.clear()}
 async function enable(){
  if(enabled&&context?.state==='running')return true;
  try{
   if(!context){context=makeContext();master=context.createGain();master.gain.value=level*.36;master.connect(context.destination)}
   await context.resume();enabled=context.state==='running';return enabled;
  }catch{enabled=false;return false}
 }
 function mute(){enabled=false;stop()}
 function setVolume(value){level=volume(value);if(master)master.gain.value=level*.36}
 function play(name,material='neutral',contact=null){
  if(!enabled||!context||context.state!=='running'||blocked()||!Object.hasOwn(cues,name)||level===0)return false;
  try{
   stop();const start=context.currentTime+.008;
   for(const {frequency,duration,strength,offset,waveform,bend} of voices(name,material,contact)){
    const osc=context.createOscillator(),env=context.createGain(),t=start+offset;
    osc.type=waveform;osc.frequency.setValueAtTime(frequency,t);
    osc.frequency.exponentialRampToValueAtTime(frequency*bend,t+duration);
    env.gain.setValueAtTime(.0001,t);env.gain.linearRampToValueAtTime(strength,t+.005);
    env.gain.exponentialRampToValueAtTime(.0001,t+duration);
    osc.connect(env);env.connect(master);active.add(osc);
    osc.onended=()=>{active.delete(osc);osc.disconnect();env.disconnect()};
    osc.start(t);osc.stop(t+duration+.015);
   }
   last=name;lastMaterial=profileId(material);lastContact=contact?profileId(contact):null;sequence++;return true;
  }catch{return false}
 }
 function commit(previous,next,perspective,packFor=()=> 'neutral'){
  const selected=committed(previous,next,perspective);
  if(!selected.length)return;
  const material=eventMaterials(previous,next,perspective,packFor);
  const played=play(selected[0],material.primary,material.secondary);
  // The promotion cue follows the actual resonance of the contact.
  if(played&&selected[1]){
   const generation=sequence,delay=Math.ceil(1000*Math.max(...voices(selected[0],material.primary,material.secondary).map(v=>v.offset+v.duration)))+40;
   promotionTimer=setTimeout(()=>{promotionTimer=null;if(enabled&&sequence===generation)play(selected[1],material.promotion)},delay);
  }
 }
 return Object.freeze({enable,mute,setVolume,play,commit,interrupt:stop,inspect:()=>({enabled,sequence,last,lastMaterial,lastContact})});
}
const key='semantic-chess.owner-soundtrack.v1';
function safeSuno(raw){
 try{
  if(typeof raw!=='string'||raw.length>400)return null;
  const u=new URL(raw.trim());
  if(u.protocol!=='https:'||!['suno.com','www.suno.com'].includes(u.hostname)||u.port||u.username||u.password||
     !/^\/(?:song\/[A-Za-z0-9-]{1,100}|s\/[A-Za-z0-9_-]{1,100})\/?$/.test(u.pathname))return null;
  return 'https://suno.com'+u.pathname.replace(/\/$/,'');
 }catch{return null}
}
const validSlot=x=>typeof x==='string'&&/^(?:general|[a-z]{2}(?:-[a-z]{3})?)$/.test(x);
function normalize(raw){
 const out={};
 if(raw&&typeof raw==='object'&&!Array.isArray(raw))for(const [slot,value] of Object.entries(raw)){
  const url=safeSuno(value?.url);
  if(validSlot(slot)&&url&&typeof value.title==='string'&&value.title.trim()&&value.title.length<=120)out[slot]=Object.freeze({title:value.title.trim(),url});
 }
 return Object.freeze(out);
}
function load(storage){try{return normalize(JSON.parse(storage.getItem(key)))}catch{return normalize(null)}}
function save(storage,data){try{storage.setItem(key,JSON.stringify(normalize(data)));return true}catch{return false}}
function attach({enableButton,muteButton,volumeInput,perspective,preview,previewButton,effectStatus,materialMode,previewMaterial,
 slot,title,url,store,remove,link,linkStatus,getSnapshot,storage,blocked,packFor}){
 const doc=slot.ownerDocument;
 const engine=createEngine({makeContext:()=>new (root.AudioContext||root.webkitAudioContext)(),blocked});
 let owner=load(storage),rosterKey='',generation=0;
 const writeStatus=()=>{const e=engine.inspect();effectStatus.textContent=e.enabled?'Effects enabled.':'Effects off.';enableButton.disabled=e.enabled;muteButton.disabled=!e.enabled;previewButton.disabled=!e.enabled};
 enableButton.onclick=async()=>{const token=++generation;enableButton.disabled=true;await engine.enable();if(token!==generation){engine.mute();return}writeStatus();if(!engine.inspect().enabled)effectStatus.textContent='Audio unavailable or blocked by browser.'};
 muteButton.onclick=()=>{generation++;engine.mute();writeStatus()};
 volumeInput.oninput=()=>engine.setVolume(Number(volumeInput.value)/100);
 engine.setVolume(Number(volumeInput.value)/100);
 for(const [id,name] of Object.entries(names))preview.add(new Option(name,id));
 for(const [id,p] of Object.entries(profiles))previewMaterial.add(new Option(p.name,id));
 previewMaterial.value='heritage';preview.value='move';
 const materialFor=id=>materialMode.checked?profileId(packFor(id)):'neutral';
 previewButton.onclick=()=>engine.play(preview.value,previewMaterial.value);writeStatus();
 function showSlot(){
  const t=owner[slot.value];title.value=t?.title||'';url.value=t?.url||'';
  link.hidden=!t;if(t){link.href=t.url;link.textContent='Listen on Suno: '+t.title}else link.removeAttribute('href');
 }
 slot.onchange=showSlot;
 store.onclick=()=>{
  const target=safeSuno(url.value),name=title.value.trim();
  if(!target||!name||name.length>120||!validSlot(slot.value)){linkStatus.textContent='Enter a title and a valid https://suno.com/song/… or /s/… share link.';return}
  owner=normalize({...owner,[slot.value]:{title:name,url:target}});showSlot();linkStatus.textContent=save(storage,owner)?'Saved in this browser.':'Storage unavailable; link applies to this page.';
 };
 remove.onclick=()=>{const next={...owner};delete next[slot.value];owner=normalize(next);showSlot();linkStatus.textContent=save(storage,owner)?'Link removed.':'Link removed from this page.'};
 function render(snapshot=getSnapshot()){
  if(!snapshot)return;
  const choices=[...snapshot.squares].sort((a,b)=>a.name.localeCompare(b.name)).map(s=>[s.code,s.name]),nextKey=JSON.stringify(choices);
  if(nextKey!==rosterKey){
   const old=slot.value;slot.replaceChildren(new Option('General / reflection','general'));for(const [id,label] of choices)slot.add(new Option(label,id));
   slot.value=choices.some(([id])=>id===old)?old:'general';rosterKey=nextKey;showSlot();
  }
 }
 return Object.freeze({render,select:square=>{const p=getSnapshot()?.squares.find(s=>s.square===square)?.piece;if(p)engine.play('select',materialFor(p.id))},commit:(before,after)=>engine.commit(before,after,perspective.value,materialFor),interrupt:engine.interrupt,inspect:engine.inspect});
}
const api=Object.freeze({committed,profiles,voices,eventMaterials,createEngine,safeSuno,normalize,load,save,attach});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticSoundscape=api;
})(typeof window!=='undefined'?window:globalThis);
