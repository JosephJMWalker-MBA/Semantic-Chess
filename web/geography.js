/* Independent flag recognition practice; no chess API writes. */
(function(root){
 'use strict';
 const groups=[['au','nz','fj'],['co','ve'],['id','pl','sg'],['ie','it','mx'],['nl','ru','py'],['hu','ir'],['no','is','dk','fi','se'],['eg','iq'],['ma','tr','tn'],['fr','nl','ru'],['at','lv'],['ar','uy'],['de','be']];
 const storageKey='semantic-chess.flag-practice.v1';
 function shuffle(values,rng=Math.random){
  const a=[...values];for(let i=a.length-1;i>0;i--){const j=Math.floor(rng()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a;
 }
 function cleanStats(raw,codes){
  const out=Object.create(null);
  for(const code of codes){const v=raw?.[code];if(v&&Number.isSafeInteger(v.seen)&&Number.isSafeInteger(v.correct)&&v.seen>=0&&v.correct>=0&&v.correct<=v.seen&&v.seen<1000000)out[code]={seen:v.seen,correct:v.correct}}
  return out;
 }
 function selectTarget(items,stats,used,rng=Math.random){
  const available=shuffle(items.filter(x=>!used.has(x.code)),rng);
  // Prefer unseen flags, then lower historical accuracy. No efficacy claim.
  const priority=x=>{const p=stats[x.code];return !p?.seen?2:1-p.correct/p.seen};
  available.sort((a,b)=>priority(b)-priority(a));
  return available[0]||null;
 }
 function makeQuestion(items,target,rng=Math.random){
  const related=new Set(groups.filter(g=>g.includes(target.code)).flat());
  const candidates=items.filter(x=>x.code!==target.code);
  const similar=shuffle(candidates.filter(x=>related.has(x.code)),rng);
  const others=shuffle(candidates.filter(x=>!related.has(x.code)),rng);
  return {target,choices:shuffle([target,...similar.slice(0,3),...others.slice(0,Math.max(0,3-similar.length))],rng)};
 }
 function attach(dialog,getLocations,canOpen){
  const q=id=>dialog.querySelector('#'+id);
  let items=[],stats=Object.create(null),used=new Set(),round=0,correct=0,current=null,answered=false,active=false,serial=0;
  const flag=q('quizFlag'),answers=q('quizAnswers'),feedback=q('quizFeedback'),next=q('quizNext'),progress=q('quizProgress');
  function load(){try{return JSON.parse(root.localStorage.getItem(storageKey)||'{}')}catch{return {}}}
  function save(){try{root.localStorage.setItem(storageKey,JSON.stringify(stats));q('quizStorage').textContent='Progress saved in this browser.'}catch{q('quizStorage').textContent='Browser storage unavailable; progress lasts only while this page is open.'}}
  function totals(){
   const known=Object.values(stats);const seen=known.reduce((n,p)=>n+p.seen,0),right=known.reduce((n,p)=>n+p.correct,0);
   q('quizTotals').textContent=known.filter(p=>p.seen>0).length+' / '+items.length+' flags practiced · '+(seen?Math.round(100*right/seen)+'% lifetime accuracy':'No answers yet');
  }
  function finish(){
   current=null;flag.hidden=true;answers.replaceChildren();next.textContent='Practice again';next.disabled=false;
   feedback.textContent='Round complete: '+correct+' correct out of '+round+'.';progress.textContent=round+' / '+Math.min(10,items.length);totals();next.focus();
  }
  function question(){
   const token=++serial;
   if(round>=Math.min(10,items.length)){finish();return}
   const target=selectTarget(items,stats,used);if(!target){finish();return}
   current=makeQuestion(items,target);answered=false;flag.hidden=false;flag.alt='Identify this flag';answers.replaceChildren();
   next.textContent='Next flag';next.disabled=true;feedback.textContent='Loading flag…';progress.textContent=(round+1)+' / '+Math.min(10,items.length);
   for(const choice of current.choices){const button=document.createElement('button');button.type='button';button.className='action quiz-choice';button.textContent=choice.name;button.dataset.code=choice.code;button.disabled=true;button.onclick=()=>answer(choice.code);answers.append(button)}
   function ready(){if(!active||token!==serial||answered)return;feedback.textContent='Which location does this flag represent?';for(const b of answers.children)b.disabled=false}
   function unavailable(){if(!active||token!==serial)return;feedback.textContent='Flag image unavailable. Retry without scoring.';next.disabled=false;next.textContent='Retry flag';for(const b of answers.children)b.disabled=true;current=null}
   // Assign handlers before changing src; cached images may already be complete.
   flag.onload=ready;flag.onerror=unavailable;flag.src='https://flagcdn.com/w320/'+target.code+'.png';
   if(flag.complete){if(flag.naturalWidth)ready();else unavailable()}
  }
  function answer(code){
   if(!active||!current||answered||!current.choices.some(c=>c.code===code)||!flag.naturalWidth)return;
   answered=true;round++;used.add(current.target.code);
   const right=code===current.target.code;if(right)correct++;
   const p=stats[current.target.code]||{seen:0,correct:0};p.seen++;if(right)p.correct++;stats[current.target.code]=p;save();totals();
   for(const b of answers.children){b.disabled=true;if(b.dataset.code===current.target.code)b.classList.add('quiz-correct');else if(b.dataset.code===code)b.classList.add('quiz-wrong')}
   flag.alt='Flag of '+current.target.name;
   feedback.textContent=right?'Correct — '+current.target.name+'.':'That flag represents '+current.target.name+'.';
   next.disabled=false;next.focus();
  }
  function start(){used=new Set();round=0;correct=0;question()}
  next.onclick=()=>{if(current===null&&round>=Math.min(10,items.length))start();else question()};
  q('quizClose').onclick=()=>dialog.close();
  q('quizReset').onclick=()=>{if(!root.confirm('Clear flag practice progress in this browser?'))return;stats=Object.create(null);save();totals();start()};
  dialog.addEventListener('close',()=>{active=false;serial++;flag.onload=null;flag.onerror=null});
  return {open(){
   if(!canOpen()||dialog.open)return;
   items=getLocations().map(({code,name})=>({code,name}));
   if(items.length<4)return;
   stats=cleanStats(load(),items.map(x=>x.code));active=true;dialog.showModal();totals();start();
  }};
 }
 const api={shuffle,cleanStats,selectTarget,makeQuestion,attach};
 if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticGeography=api;
})(typeof window!=='undefined'?window:globalThis);
