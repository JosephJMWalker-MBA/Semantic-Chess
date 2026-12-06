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
function committed(previous,next,perspective='both'){
 if(!previous||!next||next.history.length!==previous.history.length+1||previous.revision===next.revision)return [];
 const e=next.history.at(-1);
 const primary=e.captured?(perspective!=='both'&&perspective!==previous.turn?'loss':'capture'):e.rook?'castle':'move';
 return e.promotion?[primary,'promotion']:[primary];
}
function volume(x){return typeof x==='number'&&Number.isFinite(x)?Math.max(0,Math.min(1,x)):.5}
function createEngine({makeContext,blocked=()=>false}){
 let context=null,master=null,enabled=false,level=.5,sequence=0,last=null;
 const active=new Set();
 function stop(){for(const node of active){try{node.stop()}catch{}}active.clear()}
 async function enable(){
  if(enabled&&context?.state==='running')return true;
  try{
   if(!context){context=makeContext();master=context.createGain();master.gain.value=level*.36;master.connect(context.destination)}
   await context.resume();enabled=context.state==='running';return enabled;
  }catch{enabled=false;return false}
 }
 function mute(){enabled=false;stop()}
 function setVolume(value){level=volume(value);if(master)master.gain.value=level*.36}
 function play(name){
  if(!enabled||!context||context.state!=='running'||blocked()||!Object.hasOwn(cues,name)||level===0)return false;
  try{
   const start=context.currentTime+.008;
   for(const [frequency,duration,strength,offset] of cues[name]){
    const osc=context.createOscillator(),env=context.createGain(),t=start+offset;
    osc.type=frequency>300?'triangle':'sine';osc.frequency.setValueAtTime(frequency,t);
    osc.frequency.exponentialRampToValueAtTime(frequency*.76,t+duration);
    env.gain.setValueAtTime(.0001,t);env.gain.linearRampToValueAtTime(strength,t+.005);
    env.gain.exponentialRampToValueAtTime(.0001,t+duration);
    osc.connect(env);env.connect(master);active.add(osc);
    osc.onended=()=>{active.delete(osc);osc.disconnect();env.disconnect()};
    osc.start(t);osc.stop(t+duration+.015);
   }
   last=name;sequence++;return true;
  }catch{return false}
 }
 function commit(previous,next,perspective){
  const selected=committed(previous,next,perspective);
  if(selected.length)play(selected[0]);
  // A promotion cue follows the impact rather than sounding over it.
  if(selected[1]){const generation=sequence;setTimeout(()=>{if(enabled&&sequence===generation)play(selected[1])},240)}
 }
 return Object.freeze({enable,mute,setVolume,play,commit,inspect:()=>({enabled,sequence,last})});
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
function attach({enableButton,muteButton,volumeInput,perspective,preview,previewButton,effectStatus,fileInput,audio,loop,clearFile,musicStatus,
 slot,title,url,store,remove,link,linkStatus,getSnapshot,storage,blocked}){
 const doc=slot.ownerDocument;
 const engine=createEngine({makeContext:()=>new (root.AudioContext||root.webkitAudioContext)(),blocked});
 let owner=load(storage),objectUrl=null,rosterKey='',generation=0;
 const writeStatus=()=>{const e=engine.inspect();effectStatus.textContent=e.enabled?'Effects enabled.':'Effects off.';enableButton.disabled=e.enabled;muteButton.disabled=!e.enabled;previewButton.disabled=!e.enabled};
 enableButton.onclick=async()=>{const token=++generation;enableButton.disabled=true;await engine.enable();if(token!==generation){engine.mute();return}writeStatus();if(!engine.inspect().enabled)effectStatus.textContent='Audio unavailable or blocked by browser.'};
 muteButton.onclick=()=>{generation++;engine.mute();writeStatus()};
 volumeInput.oninput=()=>engine.setVolume(Number(volumeInput.value)/100);
 engine.setVolume(Number(volumeInput.value)/100);
 for(const [id,name] of Object.entries(names))preview.add(new Option(name,id));
 preview.value='move';previewButton.onclick=()=>engine.play(preview.value);writeStatus();
 function clear(){
  audio.pause();audio.removeAttribute('src');audio.load();if(objectUrl)URL.revokeObjectURL(objectUrl);objectUrl=null;fileInput.value='';musicStatus.textContent='No local soundtrack loaded.';
 }
 clearFile.onclick=clear;
 fileInput.onchange=()=>{
  const file=fileInput.files[0];if(!file)return;
  if(file.size>100*1024*1024||!(/\.(mp3|wav|ogg|m4a|aac|flac|opus)$/i.test(file.name)||file.type.startsWith('audio/'))){musicStatus.textContent='Select an audio file under 100 MiB.';return}
  audio.pause();if(objectUrl)URL.revokeObjectURL(objectUrl);
  objectUrl=URL.createObjectURL(file);audio.src=objectUrl;audio.loop=loop.checked;audio.volume=.35;
  musicStatus.textContent=file.name+' · press Play to listen; file stays on this device.';
 };
 audio.addEventListener('error',()=>{if(objectUrl)musicStatus.textContent='Audio format unavailable; choose another file.'});
 loop.onchange=()=>{audio.loop=loop.checked};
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
 return Object.freeze({render,select:()=>engine.play('select'),commit:(before,after)=>engine.commit(before,after,perspective.value),inspect:engine.inspect});
}
const api=Object.freeze({committed,createEngine,safeSuno,normalize,load,save,attach});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticSoundscape=api;
})(typeof window!=='undefined'?window:globalThis);
