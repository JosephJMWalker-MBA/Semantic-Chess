/* Local observational journal. Separate event keys prevent ordinary cross-tab append loss. */
(function(root){
'use strict';
const PREFIX='semantic-chess.learning-journal.v1.event.',PREF='semantic-chess.learning-journal.v1.enabled',LIMIT=2000,DAY=86400000;
const modes=['recall','application','transfer','mixed-transfer'];
const outcomes={open:['ready'],cue:['cued'],attempt:['illegal','different','recorded','related','transferred'],reveal:['revealed']};
const positive=new Set(['recorded','related','transferred']);
const judgmentPriorities={resolution:['mate','capture'],assignment:['center','flank'],preservation:['mobility','guarded']};
const judgmentOutcomes={declare:['declared'],attempt:['illegal','met','not-met'],compare:['viewed']};
function valid(e){
 const common=e&&typeof e.id==='string'&&/^[a-zA-Z0-9-]{1,100}$/.test(e.id)&&typeof e.run==='string'&&/^[a-zA-Z0-9-]{1,100}$/.test(e.run)&&Number.isSafeInteger(e.at)&&e.at>=0&&e.at<=8640000000000000&&Number.isSafeInteger(e.seq)&&e.seq>=0&&
 typeof e.position_id==="string"&&/^[a-f0-9]{64}$/.test(e.position_id);
 if(!common)return false;
 if(e.mode==="judgment")return Object.hasOwn(judgmentPriorities,e.case_id)&&judgmentPriorities[e.case_id].includes(e.priority)&&Object.hasOwn(judgmentOutcomes,e.action)&&judgmentOutcomes[e.action].includes(e.outcome);
 return /^[a-f0-9]{64}$/.test(e.record_id)&&Number.isSafeInteger(e.ply)&&e.ply>=1&&e.ply<=400&&Number.isSafeInteger(e.pattern_index)&&e.pattern_index>=0&&Number.isSafeInteger(e.variant)&&e.variant>=0&&modes.includes(e.mode)&&Object.hasOwn(outcomes,e.action)&&outcomes[e.action].includes(e.outcome);
}
function create(storage,{now=()=>Date.now(),id=()=>root.crypto.randomUUID()}={}){
 function keys(){const result=[];for(let i=0;i<storage.length;i++){const k=storage.key(i);if(k?.startsWith(PREFIX))result.push(k)}return result}
 function read(){
  const events=[];let invalid=0;
  for(const k of keys()){try{const e=JSON.parse(storage.getItem(k));if(!valid(e)||k!==PREFIX+e.id)throw Error();events.push(e)}catch{invalid++}}
  events.sort((a,b)=>a.at-b.at||a.run.localeCompare(b.run)||a.seq-b.seq||a.id.localeCompare(b.id));
  return {version:1,events,invalid};
 }
 function enabled(){return storage.getItem(PREF)!=='off'}
 function setEnabled(value){storage.setItem(PREF,value?'on':'off')}
 function append(fields){
  if(!enabled())return false;
  if(keys().length>=LIMIT)throw Error('Journal capacity reached. Export or clear to record more.');
  const e={...fields,id:id(),at:now()};
  if(!valid(e))throw Error('Invalid practice observation.');
  const key=PREFIX+e.id;if(storage.getItem(key)!==null)throw Error('Journal event collision.');
  storage.setItem(key,JSON.stringify(e));return true;
 }
 function clear(){for(const k of keys())storage.removeItem(k)}
 return {read,append,clear,enabled,setEnabled,newRun:()=>id()};
}
function summarize(events,now=Date.now()){
 const positions=new Map(),runs=new Map(),byMode=Object.fromEntries(modes.map(m=>[m,{opens:0,attempts:0,positive:0,reveals:0,cues:0}]));
 const judgment={declarations:0,illegal:0,decisions:0,met:0,notMet:0,comparisons:0,repeatedAfterComparison:0,byCase:{}};
 const exposed=new Set();
 for(const e of events){
  if(e.mode==='judgment'){
   const c=judgment.byCase[e.case_id]||(judgment.byCase[e.case_id]={declarations:0,decisions:0,met:0,notMet:0,comparisons:0});
   if(e.action==='declare'){judgment.declarations++;c.declarations++}
   if(e.action==='attempt'){if(e.outcome==='illegal')judgment.illegal++;else{judgment.decisions++;c.decisions++;if(exposed.has(e.position_id))judgment.repeatedAfterComparison++;if(e.outcome==='met'){judgment.met++;c.met++}else{judgment.notMet++;c.notMet++}}}
   if(e.action==='compare'){judgment.comparisons++;c.comparisons++;exposed.add(e.position_id)}
   continue;
  }
  const stats=byMode[e.mode],p=positions.get(e.position_id)||{opens:0,last:null,reviews:new Map()};
  positions.set(e.position_id,p);
  const run=runs.get(e.run)||{prior:p.opens,attempts:0,cued:false,revealed:false};
  if(e.action==='open'){p.opens++;stats.opens++;runs.set(e.run,run)}
  if(e.action==='cue'){stats.cues++;run.cued=true}
  if(e.action==='attempt'){stats.attempts++;run.attempts++;if(positive.has(e.outcome))stats.positive++}
  if(e.action==='reveal'){stats.reveals++;run.revealed=true}
  const key=[e.mode,e.record_id,e.ply,e.pattern_index,e.variant].join(':');
  const prev=p.reviews.get(key);
  const success=positive.has(e.outcome);
  const review={...e,prior_opens:run.prior,attempts:run.attempts,cued:run.cued,source_cued:e.mode!=='mixed-transfer',revealed:run.revealed,
   due:e.at+(success&&!run.cued&&!run.revealed?3:1)*DAY};
  if(e.action!=='open'||!prev)p.reviews.set(key,review);
  p.last=e;
 }
 const reviews=[...positions.values()].flatMap(p=>[...p.reviews.values()]).sort((a,b)=>a.due-b.due||a.position_id.localeCompare(b.position_id));
 return {positions:positions.size,byMode,judgment,reviews,due:reviews.filter(e=>e.due<=now)};
}
const api={create,summarize,valid,LIMIT};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticLearningJournal=Object.freeze(api);
})(typeof window!=='undefined'?window:globalThis);
