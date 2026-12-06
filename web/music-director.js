/* Local, user-authorized soundtrack mixer. File objects remain on this device.
   Two decks, serial transitions, bounded catalog; no rule or clock authority. */
(function(root){
'use strict';
const FADE_MS=3000,MAX_FILE=100*1024*1024,MAX_TOTAL=300*1024*1024,MAX_TRACKS=12;
function destination(snapshot){
 const last=snapshot?.history.at(-1);
 return last?snapshot.squares.find(s=>s.square===last.uci.slice(2,4))?.code||'general':'general';
}
function resolve(catalog,slot){return catalog.get(slot)||catalog.get('general')||null}
function admissible(catalog,slot,file){
 if(typeof slot!=='string'||! /^(general|[a-z]{2}(?:-[a-z]{3})?)$/.test(slot)||!file||!Number.isFinite(file.size)||file.size<=0||file.size>MAX_FILE)return false;
 if(!(/\.(mp3|wav|ogg|m4a|aac|flac|opus)$/i.test(file.name)||file.type?.startsWith('audio/')))return false;
 const others=[...catalog.entries()].filter(([id])=>id!==slot);
 return others.length<MAX_TRACKS&&others.reduce((sum,[,t])=>sum+t.file.size,0)+file.size<=MAX_TOTAL;
}
function create({decks,makeUrl,revokeUrl,now=()=>performance.now(),schedule=fn=>setTimeout(fn,40),cancel=clearTimeout,onChange=()=>{}}){
 const entries=decks.map(media=>({media,track:null,url:null,mix:0}));
 let current=null,desired=null,playing=false,pending=false,version=0,timer=null,level=.35,duck=false,error='',fade=null;
 function inspect(){return {playing,current:current?.track?.slot||null,desired:desired?.slot||null,transitioning:pending,level,duck,error,volumes:entries.map(d=>d.media.volume)}}
 function notify(){onChange(inspect())}
 function volumes(){for(const d of entries)d.media.volume=Math.max(0,Math.min(1,d.mix*level*(duck?0:1)))}
 function release(d){d.media.pause();d.media.removeAttribute('src');d.media.load();if(d.url)revokeUrl(d.url);d.track=null;d.url=null;d.mix=0}
 function stop(){
  version++;if(timer!==null)cancel(timer);timer=null;fade=null;pending=false;playing=false;current=null;error='';
  for(const d of entries)release(d);volumes();notify();
 }
 function setVolume(value){level=Number.isFinite(value)?Math.max(0,Math.min(1,value)):.35;volumes();notify()}
 function setDuck(value){duck=!!value;volumes()}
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
 return Object.freeze({target,start,stop,setVolume,setDuck,inspect});
}
function attach({slot,file,assign,remove,follow,volume,start,stop,status,inventory,decks,getLive}){
 const catalog=new Map(),doc=slot.ownerDocument;let rosterKey='',live=null;
 const mixer=create({decks,makeUrl:f=>URL.createObjectURL(f),revokeUrl:u=>URL.revokeObjectURL(u),onChange:draw});
 function draw(view){
  const text=id=>id?(catalog.get(id)?.file.name||id):'Silence';
  status.textContent=(view.error||(!view.playing?'Stopped — select Start to listen.':view.transitioning?'Crossfading to '+text(view.desired):'Playing: '+text(view.current)))+' · Files are local to this tab.';
  stop.disabled=!view.playing;start.disabled=view.playing&&!view.error; // Start also retries failed media
 }
 function choose(){
  const requested=follow.checked?destination(live):slot.value;
  mixer.target(resolve(catalog,requested));
 }
 function list(){
  inventory.replaceChildren();
  for(const [id,t] of catalog){const el=doc.createElement('div');el.textContent=(slot.querySelector('option[value="'+id+'"]')?.textContent||id)+' · '+t.file.name;inventory.append(el)}
  if(!catalog.size)inventory.textContent='No assigned recordings.';
  remove.disabled=!catalog.has(slot.value);
 }
 function observe(snapshot=getLive()){
  if(!snapshot)return;live=snapshot;
  const options=[...snapshot.squares].sort((a,b)=>a.name.localeCompare(b.name)).map(s=>[s.code,s.name]),key=JSON.stringify(options);
  if(key!==rosterKey){
   const old=slot.value;slot.replaceChildren(new Option('General fallback','general'));
   for(const [id,name] of options)slot.add(new Option(name,id));
   slot.value=options.some(([id])=>id===old)?old:'general';rosterKey=key;list();
  }
  choose();
 }
 assign.onclick=()=>{
  const f=file.files[0];
  if(!admissible(catalog,slot.value,f)){status.textContent='Choose an audio file: maximum 100 MiB each, 12 tracks / 300 MiB total.';return}
  catalog.set(slot.value,Object.freeze({slot:slot.value,file:f}));file.value='';list();choose();
 };
 remove.onclick=()=>{catalog.delete(slot.value);list();choose()};
 slot.onchange=()=>{list();if(!follow.checked)choose()};
 follow.onchange=choose;volume.oninput=()=>mixer.setVolume(Number(volume.value)/100);
 start.onclick=()=>{choose();void mixer.start()};stop.onclick=mixer.stop;
 mixer.setVolume(Number(volume.value)/100);list();
 return Object.freeze({observe,duck:mixer.setDuck,inspect:mixer.inspect});
}
const api=Object.freeze({destination,resolve,admissible,create,attach,FADE_MS});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticMusicDirector=api;
})(typeof window!=='undefined'?window:globalThis);
