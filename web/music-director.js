/* Local, user-authorized soundtrack mixer. File objects remain on this device.
   Two decks, serial transitions, bounded catalog; no rule or clock authority. */
(function(root){
'use strict';
const FADE_MS=3000,MAX_FILE=100*1024*1024,MAX_TOTAL=300*1024*1024,MAX_TRACKS=12;
function destination(snapshot){
 const last=snapshot?.history.at(-1);
 return last?snapshot.squares.find(s=>s.square===last.uci.slice(2,4))?.code||'general':'general';
}
const moods=Object.freeze(['calm','building','tense','resolution']);
function resolve(catalog,slot,mood='any'){
 return (moods.includes(mood)&&(catalog.get(slot+':'+mood)||catalog.get('general:'+mood)))||catalog.get(slot)||catalog.get('general')||null
}
function assignment(slot,mood){return slot==='sanctum'?'sanctum':moods.includes(mood)?slot+':'+mood:slot}
function atmosphereGain(mode){return mode==='silent'?0:(mode==='quiet'||mode==='sanctum') ? 0.35 : 1}
// Attenuation composes with the user's chosen volume and speech ducking.
function sceneGain(mode,finished=false){return atmosphereGain(mode)*(finished ? 0.65 : 1)}
function boardMood(snapshot){
 if(snapshot?.result)return 'resolution';
 if(snapshot?.check)return 'tense';
 if(!snapshot)return 'calm';
 const squares=new Map(snapshot.squares.map(s=>[s.square,s.piece]));
 const destinations=new Set();
 for(const move of snapshot.legal||[]){
  const from=move.slice(0,2),to=move.slice(2,4),actor=squares.get(from),victim=squares.get(to);
  if(victim||actor?.capability==='pawn'&&from[0]!==to[0])destinations.add(from+to);
 }
 return destinations.size>=4?'tense':destinations.size?'building':'calm';
}
function admissible(catalog,slot,file){
 if(typeof slot!=='string'||! /^(sanctum|(?:general|[a-z]{2}(?:-[a-z]{3})?)(?::(?:calm|building|tense|resolution))?)$/.test(slot)||!file||!Number.isFinite(file.size)||file.size<=0||file.size>MAX_FILE)return false;
 if(!(/\.(mp3|wav|ogg|m4a|aac|flac|opus)$/i.test(file.name)||file.type?.startsWith('audio/')))return false;
 const others=[...catalog.entries()].filter(([id])=>id!==slot);
 return others.length<MAX_TRACKS&&others.reduce((sum,[,t])=>sum+t.file.size,0)+file.size<=MAX_TOTAL;
}
function create({decks,makeUrl,revokeUrl,now=()=>performance.now(),schedule=fn=>setTimeout(fn,40),cancel=clearTimeout,onChange=()=>{}}){
 const entries=decks.map(media=>({media,track:null,url:null,mix:0}));
 let current=null,desired=null,playing=false,pending=false,version=0,timer=null,level=.35,duck=false,atmosphere=1,error='',fade=null;
 function inspect(){return {playing,current:current?.track?.slot||null,desired:desired?.slot||null,transitioning:pending,level,duck,atmosphere,error,volumes:entries.map(d=>d.media.volume)}}
 function notify(){onChange(inspect())}
 function volumes(){for(const d of entries)d.media.volume=Math.max(0,Math.min(1,d.mix*level*atmosphere*(duck?0:1)))}
 function release(d){d.media.pause();d.media.removeAttribute('src');d.media.load();if(d.url)revokeUrl(d.url);d.track=null;d.url=null;d.mix=0}
 function stop(){
  version++;if(timer!==null)cancel(timer);timer=null;fade=null;pending=false;playing=false;current=null;error='';
  for(const d of entries)release(d);volumes();notify();
 }
 function setVolume(value){level=Number.isFinite(value)?Math.max(0,Math.min(1,value)):.35;volumes();notify()}
 function setDuck(value){duck=!!value;volumes()}
 function setAtmosphere(value){atmosphere=Number.isFinite(value)?Math.max(0,Math.min(1,value)):1;volumes();notify()}
 function tick(token){
  timer=null;if(token!==version||!fade)return;
  const f=fade,p=Math.min(1,Math.max(0,(now()-f.start)/FADE_MS));
  if(f.from)f.from.mix=1-p;if(f.to)f.to.mix=p;volumes();
  if(p<1){timer=schedule(()=>tick(token));return}
  if(f.from)release(f.from);current=f.to;fade=null;pending=false;volumes();notify();
  if(playing&&desired!==current?.track&&(desired||current))void advance();
 }
 async function advance(){
  if(!playing||pending||desired===(current?.track||null))return;
  pending=true;error='';const token=version,from=current,target=desired,to=target?entries.find(d=>d!==from):null;
  notify();
  if(to){
   try{
    release(to);to.track=target;to.url=makeUrl(target.file);to.media.src=to.url;to.media.loop=true;to.mix=0;volumes();
    await to.media.play();
   }catch{
    if(token!==version)return;
    release(to);pending=false;error='Track could not play. Existing music is retained; press Start / retry to try again.';
    notify();return;
   }
   if(token!==version)return;
  }
  // Initial playback fades up from silence. Missing assignments fade to silence.
  fade={from,to,start:now()};tick(token);
 }
 function target(track){
  const changed=desired!==track;desired=track;notify();if(changed&&playing&&!pending)void advance();
 }
 async function start(){playing=true;error='';notify();await advance()}
 for(const d of entries)d.media.addEventListener?.('error',()=>{
  if(!d.track||!d.media.error)return;
  if(d===current&&!pending){
   release(d);current=null;error='Active track failed. Press Start / retry to try again.';volumes();notify();
  }
 });
 volumes();
 return Object.freeze({target,start,stop,setVolume,setDuck,setAtmosphere,inspect});
}
function attach({slot,moodSlot,mode,moodStatus,file,assign,remove,follow,volume,start,stop,status,inventory,decks,getLive,analyse}){
 const catalog=new Map(),doc=slot.ownerDocument;let rosterKey='',live=null,mood='calm',observed=null,analysisGeneration=0,source='board',sanctumMode='off';
 const mixer=create({decks,makeUrl:f=>URL.createObjectURL(f),revokeUrl:u=>URL.revokeObjectURL(u),onChange:draw});
 function draw(view){
  const text=id=>id?(catalog.get(id)?.file.name||id):'Silence';
  status.textContent=(view.error||(!view.playing?'Stopped — select Start to listen.':view.transitioning?'Crossfading to '+text(view.desired):'Playing: '+text(view.current)))+(live?.result?' · Concluding atmosphere: music softened.':'')+' · Files are local to this tab.';
  stop.disabled=!view.playing;start.disabled=view.playing&&!view.error; // Start also retries failed media
 }
 function choose(){
  const requested=follow.checked?destination(live):slot.value==='sanctum'?'general':slot.value;
  mixer.target(sanctumMode==='sanctum'&&catalog.has('sanctum')?catalog.get('sanctum'):resolve(catalog,requested,mode.value==='geography'?'any':mood));
 }
 function showMood(){
  moodStatus.textContent=mode.value==='geography'?'Geography only · no position analysis':mood[0].toUpperCase()+mood.slice(1)+' · '+source;
 }
 async function score(snapshot,token){
  const revision=snapshot.revision;
  for(let attempt=0;attempt<12;attempt++){
   if(token!==analysisGeneration||mode.value!=='engine'||live?.revision!==revision)return;
   let result;
   try{result=await analyse(revision)}catch{result=null}
   if(token!==analysisGeneration||mode.value!=='engine'||live?.revision!==revision)return;
   if(result?.revision===revision&&result.status==='pending'){
    await new Promise(r=>setTimeout(r,450));continue;
   }
   if(result?.revision===revision&&moods.includes(result.mood)&&result.status==='ready'){
    mood=result.mood;source=result.source==='engine'?'Stockfish-assisted':'board position';
   }else{mood=boardMood(snapshot);source='engine unavailable · board fallback'}
   showMood();choose();return;
  }
  if(token===analysisGeneration&&mode.value==='engine'&&live?.revision===revision){
   mood=boardMood(snapshot);source='analysis timed out · board fallback';showMood();choose();
  }
 }
 function updateMood(force=false){
  if(!live)return;
  const key=mode.value+':'+live.revision;
  if(!force&&observed===key)return;
  observed=key;const token=++analysisGeneration;
  mood=boardMood(live);source='board position';showMood();choose();
  if(mode.value==='engine'&&!live.result){
   source='awaiting Stockfish · board fallback';showMood();void score(live,token);
  }
 }
 function list(){
  inventory.replaceChildren();
  for(const [id,t] of catalog){const el=doc.createElement('div'),[place,band]=id.split(':');el.textContent=(slot.querySelector('option[value="'+place+'"]')?.textContent||place)+(band?' · '+band:'')+' · '+t.file.name;inventory.append(el)}
  if(!catalog.size)inventory.textContent='No assigned recordings.';
  moodSlot.disabled=slot.value==='sanctum';remove.disabled=!catalog.has(assignment(slot.value,moodSlot.value));
 }
 function observe(snapshot=getLive()){
  if(!snapshot)return;live=snapshot;
  const gain=sceneGain(sanctumMode,!!live.result);if(mixer.inspect().atmosphere!==gain)mixer.setAtmosphere(gain);
  const options=[...snapshot.squares].sort((a,b)=>a.name.localeCompare(b.name)).map(s=>[s.code,s.name]),key=JSON.stringify(options);
  if(key!==rosterKey){
   const old=slot.value;slot.replaceChildren(new Option('General fallback','general'),new Option('Sanctum · local recording','sanctum'));
   for(const [id,name] of options)slot.add(new Option(name,id));
   slot.value=old==='sanctum'||options.some(([id])=>id===old)?old:'general';rosterKey=key;list();
  }
  updateMood();choose();
 }
 assign.onclick=()=>{
  const f=file.files[0];
  const id=assignment(slot.value,moodSlot.value);
  if(!admissible(catalog,id,f)){status.textContent='Choose an audio file: maximum 100 MiB each, 12 tracks / 300 MiB total.';return}
  catalog.set(id,Object.freeze({slot:id,file:f}));file.value='';list();choose();
 };
 remove.onclick=()=>{catalog.delete(assignment(slot.value,moodSlot.value));list();choose()};
 moodSlot.onchange=list;
 mode.onchange=()=>{if(mode.value==='engine'&&!root.confirm('Engine-assisted music reveals information about the position. Use only for analysis-assisted play with both players aware. Enable?'))mode.value='geography';updateMood(true)};
 slot.onchange=()=>{list();if(!follow.checked)choose()};
 follow.onchange=choose;volume.oninput=()=>mixer.setVolume(Number(volume.value)/100);
 start.onclick=()=>{choose();void mixer.start()};stop.onclick=mixer.stop;
 mixer.setVolume(Number(volume.value)/100);list();
 function setSanctum(value){sanctumMode=['quiet','silent','sanctum'].includes(value)?value:'off';mixer.setAtmosphere(sceneGain(sanctumMode,!!live?.result));choose()}
 return Object.freeze({observe,stop:mixer.stop,duck:mixer.setDuck,setSanctum,inspect:()=>({...mixer.inspect(),mood,mode:mode.value,source,sanctumMode,sanctumAssigned:catalog.has('sanctum')})});
}
const api=Object.freeze({destination,resolve,assignment,boardMood,admissible,atmosphereGain,sceneGain,create,attach,FADE_MS});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticMusicDirector=api;
})(typeof window!=='undefined'?window:globalThis);
