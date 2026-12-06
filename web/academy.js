/* Separate study board; does not send moves to the live game. */
(function(root){
'use strict';
const glyph={K:'♔',Q:'♕',R:'♖',B:'♗',N:'♘',P:'♙',k:'♚',q:'♛',r:'♜',b:'♝',n:'♞',p:'♟'};
const names={k:'king',q:'queen',r:'rook',b:'bishop',n:'knight',p:'pawn'};
function coordinates(square,side){
 const x=square.charCodeAt(0)-97,y=8-Number(square[1]);
 return side==='black'?[7-x,7-y]:[x,y];
}
function order(side){
 return Array.from({length:64},(_,i)=>String.fromCharCode(97+(side==='black'?7-i%8:i%8))+(side==='black'?1+Math.floor(i/8):8-Math.floor(i/8)));
}
const storageKey='semantic-chess.academy.v1';
function cleanProgress(raw,ids){
 const out=Object.create(null);
 for(const id of ids){
  const v=raw?.[id];
  if(v&&Number.isSafeInteger(v.completed)&&Number.isSafeInteger(v.firstTry)&&v.completed>=1&&v.completed<=1000000&&v.firstTry>=0&&v.firstTry<=v.completed)out[id]={completed:v.completed,firstTry:v.firstTry};
 }
 return out;
}
function chooseStudy(lessons,progress,used,mode,rng=Math.random){
 const course=mode==='opening'?'opening':'tactics',all=lessons.filter(x=>x.course===course);
 const pool=all.filter(x=>!used.has(x.id));
 const candidates=pool.length?pool:all;
 if(mode!=='mixed')return candidates[0]||null;
 const weight=x=>!progress[x.id]?2:1-progress[x.id].firstTry/progress[x.id].completed;
 const max=Math.max(...candidates.map(weight));
 const weak=candidates.filter(x=>weight(x)===max);
 return weak[Math.floor(rng()*weak.length)]||null;
}
function attach({dialog,canOpen}){
 const q=id=>dialog.querySelector('#'+id),board=q('academyBoard'),overlay=q('academyArrows'),doc=dialog.ownerDocument;
 let lessons=[],lesson=null,selected=null,finished=false,pending=false,token=0,assisted=false,attempts=0,solved=0,used=new Set(),mode='guided',progress=Object.create(null),rawProgress={},step=0,position=null,clue='',trapView=false;
 try{rawProgress=JSON.parse(root.localStorage.getItem(storageKey)||'{}')}catch{}
 function svg(tag,attrs){const node=doc.createElementNS('http://www.w3.org/2000/svg',tag);for(const [k,v] of Object.entries(attrs))node.setAttribute(k,v);return node}
 function render(pieces,arrows=[]){
  board.replaceChildren();overlay.replaceChildren();
  for(const square of order(lesson.side)){
   const p=pieces[square],button=doc.createElement('button'),[x,y]=coordinates(square,lesson.side);
   button.type='button';button.dataset.square=square;button.className='academy-square '+((x+y)%2?'dark':'light')+(selected===square?' chosen':'');
   button.textContent=glyph[p]||'';button.setAttribute('aria-label',square+(p?' '+(p===p.toUpperCase()?'white ':'black ')+names[p.toLowerCase()]:' empty'));
   if(p)button.dataset.side=p===p.toUpperCase()?'white':'black';
   button.disabled=finished||pending;button.onclick=()=>choose(square);board.append(button);
  }
  const defs=svg('defs',{}),marker=svg('marker',{id:'academyArrowHead',viewBox:'0 0 10 10',refX:8,refY:5,markerWidth:5,markerHeight:5,orient:'auto-start-reverse'});
  marker.append(svg('path',{d:'M0 0L10 5L0 10Z',fill:'#e5aa32'}));defs.append(marker);overlay.append(defs);
  for(const [a,b] of arrows){const [x,y]=coordinates(a,lesson.side),[u,v]=coordinates(b,lesson.side);
   overlay.append(svg('line',{x1:x+.5,y1:y+.5,x2:u+.5,y2:v+.5,stroke:'#e5aa32','stroke-width':.10,'stroke-linecap':'round','marker-end':'url(#academyArrowHead)'}))}
 }
 function updateTotals(){q('academyTotals').textContent=solved+' first-try, unassisted solutions / '+attempts+' completed studies · this session';const values=Object.values(progress);q('academyLifetime').textContent=values.length+' / '+lessons.length+' distinct studies completed · '+values.reduce((n,p)=>n+p.firstTry,0)+' first-try unassisted completions across visits';}
 function record(id,first){const p=progress[id]||{completed:0,firstTry:0};if(p.completed<1000000){p.completed++;if(first)p.firstTry++;progress[id]=p}try{root.localStorage.setItem(storageKey,JSON.stringify(progress));q('academyStorage').textContent='Progress saved in this browser.'}catch{q('academyStorage').textContent='Storage unavailable; progress stays in this tab.'}}
 function load(id){
  lesson=lessons.find(x=>x.id===id);if(!lesson)return;
  token++;selected=null;finished=false;pending=false;assisted=false;let mistakes=0;lesson={...lesson,mistakes};step=0;position=lesson.pieces;clue=lesson.hint;trapView=false;q('academyRetry').hidden=true;
  q('academyTitle').textContent=mode==='mixed'?'Recognize the pattern':lesson.title;
  q('academyGoal').textContent=lesson.side[0].toUpperCase()+lesson.side.slice(1)+' to move. '+(mode==='mixed'?'Find the intended tactical motif.':lesson.goal);
  q('academyPrefix').textContent=lesson.course==='opening'?'Move order: '+lesson.prefix_san.join(' '):'';
  q('academyFeedback').textContent='Select a piece, then its destination.';
  q('academyHint').disabled=false;q('academyReveal').disabled=false;q('academyNext').disabled=false;
  q('academyStep').textContent='Decision 1 / '+lesson.step_count;render(position);updateTotals();
 }
 function next(){
  const course=mode==='opening'?'opening':'tactics';
  if(!lessons.some(x=>x.course===course&&!used.has(x.id)))used.clear();
  const candidate=chooseStudy(lessons,progress,used,mode);
  if(candidate){q('academyLesson').value=candidate.id;load(candidate.id)}
 }
 async function submit(move,reveal){
  if(!lesson||pending||finished||trapView)return;
  const current=++token;pending=true;render(position);q('academyReveal').disabled=true;let resultArrows=[];
  try{
   const response=await fetch('/api/academy/attempt',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:lesson.id,move,reveal,step})});
   const result=await response.json();if(current!==token||!dialog.open)return;
   if(!response.ok)throw Error(result.error||'Study unavailable');
   if(result.status==='continue'){
    step=result.next_step;position=result.pieces;clue=result.next_hint;selected=null;resultArrows=result.arrows;
    q('academyStep').textContent='Decision '+(step+1)+' / '+lesson.step_count;
    q('academyFeedback').textContent=result.san+(result.reply_san?' · '+result.reply_san:'')+' — '+result.explanation+' Your move.';
   }else if(result.status==='trap'){
    lesson.mistakes++;trapView=true;selected=null;q('academyRetry').hidden=false;q('academyHint').disabled=true;
    q('academyFeedback').textContent=result.line.join(' · ')+' — '+result.message;
    render(result.refutation_pieces);
   }else if(result.status==='solved'||result.status==='revealed'){
    finished=true;used.add(lesson.id);attempts++;const first=!assisted&&!lesson.mistakes&&result.status==='solved';if(first)solved++;record(lesson.id,first);
    q('academyTitle').textContent=result.title;q('academyFeedback').textContent=result.san+' — '+result.explanation;q('academyStep').textContent='Study complete';
    selected=null;q('academyHint').disabled=true;render(result.pieces,result.arrows);updateTotals();
   }else{lesson.mistakes++;selected=null;q('academyFeedback').textContent=result.message}
  }catch(e){if(current===token)q('academyFeedback').textContent=e.message}
  finally{if(current===token){pending=false;if(!finished&&!trapView){q('academyReveal').disabled=false;render(position,resultArrows)}}}
 }
 function choose(square){
  if(pending||finished||trapView||!lesson)return;
  const p=position[square],own=p&&(p===p.toUpperCase())===(lesson.side==='white');
  if(own){selected=selected===square?null:square;render(position);return}
  if(selected)void submit(selected+square,false);
 }
 q('academyHint').onclick=()=>{if(!lesson||finished)return;assisted=true;q('academyFeedback').textContent=clue};
 q('academyReveal').onclick=()=>{assisted=true;void submit(null,true)};
 q('academyRetry').onclick=()=>{if(!trapView)return;trapView=false;q('academyRetry').hidden=true;q('academyReveal').disabled=false;q('academyHint').disabled=false;q('academyFeedback').textContent='Try again from the original decision.';render(position)};
 q('academyNext').onclick=next;
 q('academyLesson').onchange=()=>load(q('academyLesson').value);
 function options(){
  const select=q('academyLesson'),course=mode==='opening'?'opening':'tactics';
  select.replaceChildren();for(const x of lessons.filter(x=>x.course===course))select.add(new Option(x.title+' · '+x.side,x.id));
  select.disabled=mode==='mixed';q('academyLessonLabel').hidden=mode==='mixed';
 }
 q('academyMode').onchange=()=>{mode=q('academyMode').value;used.clear();options();next()};
 q('academyResetProgress').onclick=()=>{if(!root.confirm('Clear all local Academy practice progress?'))return;progress=Object.create(null);rawProgress={};try{root.localStorage.removeItem(storageKey)}catch{};updateTotals()};
 q('academyClose').onclick=()=>dialog.close();
 dialog.addEventListener('close',()=>{token++;pending=false});
 return {async open(){
  if(!canOpen()||dialog.open)return;
  lesson=null;position=null;selected=null;board.replaceChildren();overlay.replaceChildren();q('academyTitle').textContent='Pattern practice';q('academyGoal').textContent='';q('academyPrefix').textContent='';q('academyStep').textContent='';
  for(const id of ['academyHint','academyReveal','academyNext','academyMode','academyLesson'])q(id).disabled=true;
  q('academyRetry').hidden=true;dialog.showModal();q('academyFeedback').textContent='Loading studies…';
  const current=++token;
  try{
   const response=await fetch('/api/academy');const result=await response.json();if(!response.ok)throw Error(result.error||'Academy unavailable');if(token!==current||!dialog.open)return;
   lessons=result;progress=cleanProgress({...rawProgress,...progress},lessons.map(x=>x.id));rawProgress={};q('academyMode').disabled=false;options();
   next();
  }catch(e){if(token===current)q('academyFeedback').textContent=e.message}
 }};
}
const api=Object.freeze({order,coordinates,cleanProgress,chooseStudy,attach});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticAcademy=api;
})(typeof window!=='undefined'?window:globalThis);
