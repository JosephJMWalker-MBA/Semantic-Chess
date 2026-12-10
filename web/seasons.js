/* Optional browser-local practice plans, distinct from the ordinary journal. */
(function(root){
'use strict';
const PREFIX='semantic-chess.seasons.v1.',DAY=86400000,LIMIT=64;
const STAGES=Object.freeze([
 Object.freeze({name:'Rediscovery',mode:'recognition',wait:1}),
 Object.freeze({name:'Application',mode:'application',wait:2}),
 Object.freeze({name:'Independent transfer',mode:'mixed',wait:4}),
 Object.freeze({name:'Return to transfer',mode:'mixed',wait:23})
]);
const kinds=['fork','pin','discovery','coordination'],hex=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x);
function evidence(e){return e&&hex(e.id)&&Number.isInteger(e.root)&&e.root>=0&&e.root<400&&Array.isArray(e.line)&&e.line.length>=1&&e.line.length<=24&&e.line.every(m=>typeof m==='string'&&/^[a-h][1-8][a-h][1-8][qrbn]?$/.test(m))&&['actual','imagined'].includes(e.origin)&&kinds.includes(e.kind)}
function key(e){if(!evidence(e))throw Error('Invalid pattern evidence');return PREFIX+[e.id,e.root,e.origin,e.kind,e.line.join('.')].join(':')}
function observation(o,stage){return o&&o.mode===STAGES[stage].mode&&hex(o.position_id)&&Number.isInteger(o.variant)&&o.variant>=0&&o.variant<1000&&Number.isInteger(o.attempts)&&o.attempts>=0&&o.attempts<=10000&&typeof o.cued==='boolean'&&typeof o.revealed==='boolean'&&['recognized','transferred','different','revealed'].includes(o.outcome)&&
 (o.outcome==='revealed'?o.revealed:o.attempts>0)&&
 (o.outcome!=='recognized'||o.mode==='recognition')&&(o.outcome!=='transferred'||o.mode!=='recognition')&&
 Array.isArray(o.categories)&&o.categories.length<=4&&o.categories.every(k=>kinds.includes(k))}
function valid(plan){return plan&&plan.version===1&&evidence(plan.source)&&Number.isSafeInteger(plan.created)&&plan.created>=0&&Array.isArray(plan.reviews)&&plan.reviews.length<=4&&plan.reviews.every((o,i)=>observation(o,i)&&Number.isSafeInteger(o.at)&&o.at>=plan.created&&(i===0||o.at>=plan.reviews[i-1].at))&&
 (plan.reviews.length===4?plan.due===null:Number.isSafeInteger(plan.due)&&plan.due===(plan.reviews.at(-1)?.at??plan.created)+STAGES[plan.reviews.length].wait*DAY)}
function create(storage,{now=()=>Date.now()}={}){
 function keys(){const out=[];for(let i=0;i<storage.length;i++){const k=storage.key(i);if(k?.startsWith(PREFIX))out.push(k)}return out}
 function get(k){const raw=storage.getItem(k);if(raw===null)return null;const p=JSON.parse(raw);if(!valid(p)||key(p.source)!==k)throw Error('Invalid saved review plan; preserved.');return p}
 function list(){const entries=[];let invalid=0;for(const k of keys()){try{entries.push(get(k))}catch{invalid++}}entries.sort((a,b)=>(a.due??Infinity)-(b.due??Infinity)||a.created-b.created);return {entries,invalid}}
 function enroll(e){const k=key(e),old=get(k);if(old)return old;if(keys().length>=LIMIT)throw Error('Review plan capacity reached. Remove a plan first.');const created=now(),p={version:1,source:{id:e.id,root:e.root,line:[...e.line],origin:e.origin,kind:e.kind},created,due:created+DAY,reviews:[]};if(!valid(p))throw Error('Invalid review plan');storage.setItem(k,JSON.stringify(p));return p}
 function complete(e,expected,o){const k=key(e),p=get(k);if(!p||p.reviews.length!==expected||expected>=4)throw Error('Review plan changed; reopen it.');if(!observation(o,expected))throw Error('Complete an eligible exercise before recording a review.');
  const at=now(),next=expected+1;const row={mode:o.mode,position_id:o.position_id,variant:o.variant,attempts:o.attempts,cued:o.cued,revealed:o.revealed,outcome:o.outcome,categories:[...new Set(o.categories)],at};
  const updated={...p,reviews:[...p.reviews,row],due:next===4?null:at+STAGES[next].wait*DAY};if(!valid(updated))throw Error('Review date invalid; check system clock.');storage.setItem(k,JSON.stringify(updated));return updated}
 function remove(e){storage.removeItem(key(e))}
 return {list,enroll,complete,remove,get:e=>get(key(e))};
}
const api={create,STAGES,DAY,LIMIT};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticSeasons=Object.freeze(api);
})(typeof window!=='undefined'?window:globalThis);
