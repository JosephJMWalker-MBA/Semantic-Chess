/* Community workshop and approved local playlist; no moderation capability. */
(function(root){
'use strict';
const regions=Object.freeze([['general','Universal / no regional association'],['northern-europe','Northern Europe'],['western-europe','Western Europe'],['eastern-europe','Eastern Europe'],['east-africa','East Africa'],['west-africa','West Africa'],['east-asia','East Asia'],['south-asia','South Asia'],['middle-east','Middle East'],['south-america','South America'],['north-america','North America'],['oceania','Oceania']]);
const moods=Object.freeze({any:'Flexible instrumentation and restrained dynamics.',calm:'Sparse felt piano, delicate strings, spacious phrasing and minimal rhythm.',building:'Pulsing strings, subtle rhythmic development and increasingly layered harmonies.',tense:'Denser harmony, restrained low strings and rhythmic urgency without panic.',resolution:'Release harmonic tension, simplify the arrangement and conclude with a reflective motif.'});
function prompt({place,mood,style,significance}){
 return 'Instrumental adaptive soundtrack for Semantic Chess. '+(place==='Universal / no regional association'?'Universal chamber-music theme.':'Thoughtfully researched musical inspiration: '+place+'. Avoid cultural caricature.')+' '+style+'. Recurring melodic motif, D minor, 64 BPM. '+(moods[mood]||moods.any)+' '+(significance?'Personal creative inspiration: '+significance.trim()+'. ':'')+'No vocals, abrupt transitions, or excessive percussion. Spacious dynamics and loop-friendly ending. Original composition; do not imitate existing recordings.';
}
function favorites(raw){return [...new Set(Array.isArray(raw)?raw.filter(x=>typeof x==='string'&&/^[0-9a-f]{32}$/.test(x)):[])].slice(0,500)}
function queue(tracks,only,favs,shuffle,rng=Math.random){
 const list=tracks.filter(t=>!only||favs.includes(t.id)).slice();
 if(shuffle)for(let i=list.length-1;i>0;i--){const j=Math.floor(rng()*(i+1));[list[i],list[j]]=[list[j],list[i]]}
 return list;
}
function attach({panel,getSnapshot,storage,onMusicStart}){
 const $=id=>panel.querySelector('#'+id),doc=panel.ownerDocument;
 const place=$('composePlace'),mood=$('composeMood'),style=$('composeStyle'),meaning=$('composeMeaning'),output=$('composePrompt');
 const status=$('communityStatus'),requests=$('bountyList'),tracks=$('approvedTracks'),audio=$('communityAudio');
 let catalog={requests:[],tracks:[]},fav=[],key='',loaded=false,serial=0,currentQueue=[],index=0,objectUrl=null,abort=null,active=false,duck=false,atmosphere=1;
 try{fav=favorites(JSON.parse(storage.getItem('semantic-chess.community.favorites.v1')))}catch{}
 function el(tag,text){const e=doc.createElement(tag);e.textContent=text;return e}
 function refreshPrompt(){output.value=prompt({place:place.selectedOptions[0]?.textContent||regions[0][1],mood:mood.value,style:style.value,significance:meaning.value})}
 function render(snapshot=getSnapshot()){
  if(!snapshot)return;
  const countries=[...snapshot.squares].sort((a,b)=>a.name.localeCompare(b.name)).map(s=>[s.code,s.name]);
  const options=[...regions,...countries],next=JSON.stringify(options);
  if(key!==next){const old=place.value;place.replaceChildren();for(const [id,label] of options)place.add(new Option(label,id));place.value=options.some(x=>x[0]===old)?old:'general';key=next;refreshPrompt()}
 }
 for(const input of [place,mood,style,meaning])input.addEventListener('input',refreshPrompt);
 $('copyCompose').onclick=async()=>{try{await navigator.clipboard.writeText(output.value);status.textContent='Prompt copied.'}catch{output.select();status.textContent='Select and copy the generated prompt.'}};
 function show(){
  requests.replaceChildren();tracks.replaceChildren();
  for(const r of catalog.requests){
   const card=el('article','');card.className='community-item';card.append(el('strong',r.title),el('small',r.place+' · '+r.mood+' · '+r.credit),el('p',r.note));
   const b=el('button','Compose for this request');b.type='button';b.className='action';
   b.onclick=()=>{place.value=r.place;mood.value=r.mood;meaning.value=r.note.slice(0,500);$('contributionBounty').value=r.id;$('contributionKind').value='track';syncKind();refreshPrompt();output.focus()};
   card.append(b);requests.append(card);
  }
  for(const t of catalog.tracks){
   const card=el('article','');card.className='community-item';card.append(el('strong',t.title),el('small',t.credit+' · '+t.place+' · '+t.mood),el('p',t.note));
   const b=el('button',fav.includes(t.id)?'Remove favorite':'Add favorite');b.type='button';b.className='action';
   b.onclick=()=>{fav=fav.includes(t.id)?fav.filter(id=>id!==t.id):favorites([...fav,t.id]);try{storage.setItem('semantic-chess.community.favorites.v1',JSON.stringify(fav))}catch{}show()};
   const play=el('button','Play recording');play.type='button';play.className='action';play.onclick=()=>start([t]);
   card.append(b,play);tracks.append(card);
  }
  if(!catalog.tracks.length)tracks.append(el('p','No recordings approved yet.'));
  $('playlistCount').textContent=catalog.tracks.length+' approved · '+catalog.tracks.filter(t=>fav.includes(t.id)).length+' favorites';
 }
 async function reload(){
  try{const r=await fetch('/api/community');if(!r.ok)throw Error('Catalog unavailable');catalog=await r.json();loaded=true;show();status.textContent='Local catalog refreshed.'}
  catch{status.textContent='Could not load community catalog.'}
 }
 function syncKind(){const track=$('contributionKind').value==='track';$('trackFields').hidden=!track;if(!track)$('contributionBounty').value=''}
 $('contributionKind').onchange=syncKind;syncKind();
 $('refreshCommunity').onclick=()=>void reload();
 $('submitContribution').onclick=async()=>{
  const kind=$('contributionKind').value,track=kind==='track',button=$('submitContribution');
  button.disabled=true;
  try{
   const body={kind,title:$('contributionTitle').value,credit:$('contributionCredit').value,place:place.value,mood:mood.value,note:$('contributionNote').value,
    link:track?$('contributionLink').value:'',rights:track&&$('contributionRights').checked,bounty:track?$('contributionBounty').value||null:null};
   const r=await fetch('/api/community/submit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}),result=await r.json();
   if(!r.ok)throw Error(result.error||'Submission failed');
   status.textContent='Submitted for owner review. Pending ID: '+result.id;
   $('contributionTitle').value='';$('contributionNote').value='';$('contributionLink').value='';$('contributionRights').checked=false;
  }catch(e){status.textContent=e.message}finally{button.disabled=false}
 };
 function clearAudio(){audio.pause();audio.removeAttribute('src');audio.load();if(objectUrl)URL.revokeObjectURL(objectUrl);objectUrl=null}
 function stop(){serial++;abort?.abort();abort=null;active=false;currentQueue=[];index=0;clearAudio();$('playlistStatus').textContent='Community playlist stopped.'}
 function setVolume(){audio.volume=duck?0:Number($('communityVolume').value)/100*atmosphere}
 $('communityVolume').oninput=setVolume;
 async function playNext(){
  const token=++serial;abort?.abort();clearAudio();
  const t=currentQueue[index];
  if(!active||!t){stop();return}
  abort=new AbortController();$('playlistStatus').textContent='Loading '+t.title+'…';
  try{
   const r=await fetch('/api/community/audio/'+encodeURIComponent(t.id),{signal:abort.signal});if(!r.ok)throw Error('Recording unavailable');
   const blob=await r.blob();if(token!==serial||!active)return;
   objectUrl=URL.createObjectURL(blob);audio.src=objectUrl;setVolume();await audio.play();
   if(token===serial&&active)$('playlistStatus').textContent=t.title+' · '+t.credit+' · '+(index+1)+'/'+currentQueue.length;
  }catch(e){if(token===serial&&active){stop();$('playlistStatus').textContent='Playback stopped: '+e.message}}
 }
 function start(list){
  stop();if(!list.length){$('playlistStatus').textContent='No approved recordings match this playlist.';return}
  onMusicStart();currentQueue=list;index=0;active=true;void playNext();
 }
 audio.onended=()=>{if(active){index++;void playNext()}};
 $('playCommunity').onclick=()=>start(queue(catalog.tracks,$('favoritesOnly').checked,fav,$('shuffleCommunity').checked));
 $('nextCommunity').onclick=()=>{if(active){index++;void playNext()}};
 $('stopCommunity').onclick=stop;
 setVolume();show();
 return Object.freeze({render,open:()=>{if(!loaded)void reload()},stop,duck:value=>{duck=!!value;setVolume()},setAtmosphere:value=>{atmosphere=Number.isFinite(value)?Math.max(0,Math.min(1,value)):1;setVolume()}});
}
const api=Object.freeze({regions,moods,prompt,favorites,queue,attach});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticCommunity=api;
})(typeof window!=='undefined'?window:globalThis);
