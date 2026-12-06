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
function attach({dialog,canOpen}){
 const q=id=>dialog.querySelector('#'+id),board=q('academyBoard'),overlay=q('academyArrows'),doc=dialog.ownerDocument;
 let lessons=[],lesson=null,selected=null,finished=false,pending=false,token=0,assisted=false,attempts=0,solved=0,used=new Set(),mode='guided';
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
 function updateTotals(){q('academyTotals').textContent=solved+' first-try, unassisted solutions / '+attempts+' completed studies · this session';}
 function load(id){
  lesson=lessons.find(x=>x.id===id);if(!lesson)return;
  token++;selected=null;finished=false;pending=false;assisted=false;let mistakes=0;lesson={...lesson,mistakes};
  q('academyTitle').textContent=mode==='mixed'?'Recognize the pattern':lesson.title;
  q('academyGoal').textContent=lesson.side[0].toUpperCase()+lesson.side.slice(1)+' to move. '+(mode==='mixed'?'Find the intended tactical motif.':lesson.goal);
  q('academyFeedback').textContent='Select a piece, then its destination.';
  q('academyHint').disabled=false;q('academyReveal').disabled=false;q('academyNext').disabled=false;
  render(lesson.pieces);updateTotals();
 }
 function next(){
  const options=lessons.filter(x=>!used.has(x.id));
  if(!options.length){used.clear();q('academyFeedback').textContent='Starting another practice round.'}
  const pool=options.length?options:lessons;
  const candidate=mode==='mixed'?pool[Math.floor(Math.random()*pool.length)]:pool[0];
  if(candidate){q('academyLesson').value=candidate.id;load(candidate.id)}
 }
 async function submit(move,reveal){
  if(!lesson||pending||finished)return;
  const current=++token;pending=true;render(lesson.pieces);q('academyReveal').disabled=true;
  try{
   const response=await fetch('/api/academy/attempt',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:lesson.id,move,reveal})});
   const result=await response.json();if(current!==token||!dialog.open)return;
   if(!response.ok)throw Error(result.error||'Study unavailable');
   if(result.status==='solved'||result.status==='revealed'){
    finished=true;used.add(lesson.id);attempts++;if(!assisted&&!lesson.mistakes&&result.status==='solved')solved++;
    q('academyTitle').textContent=result.title;q('academyFeedback').textContent=result.san+' — '+result.explanation;
    selected=null;q('academyHint').disabled=true;render(result.pieces,result.arrows);updateTotals();
   }else{lesson.mistakes++;selected=null;q('academyFeedback').textContent=result.message}
  }catch(e){if(current===token)q('academyFeedback').textContent=e.message}
  finally{if(current===token){pending=false;if(!finished){q('academyReveal').disabled=false;render(lesson.pieces)}}}
 }
 function choose(square){
  if(pending||finished||!lesson)return;
  const p=lesson.pieces[square],own=p&&(p===p.toUpperCase())===(lesson.side==='white');
  if(own){selected=selected===square?null:square;render(lesson.pieces);return}
  if(selected)void submit(selected+square,false);
 }
 q('academyHint').onclick=()=>{if(!lesson||finished)return;assisted=true;q('academyFeedback').textContent=lesson.hint};
 q('academyReveal').onclick=()=>{assisted=true;void submit(null,true)};
 q('academyNext').onclick=next;
 q('academyLesson').onchange=()=>load(q('academyLesson').value);
 q('academyMode').onchange=()=>{mode=q('academyMode').value;used.clear();q('academyLesson').disabled=mode==='mixed';next()};
 q('academyClose').onclick=()=>dialog.close();
 dialog.addEventListener('close',()=>{token++;pending=false});
 return {async open(){
  if(!canOpen()||dialog.open)return;dialog.showModal();q('academyFeedback').textContent='Loading studies…';
  const current=++token;
  try{
   const response=await fetch('/api/academy');if(!response.ok)throw Error('Academy unavailable');
   const result=await response.json();if(token!==current||!dialog.open)return;
   lessons=result;q('academyLesson').replaceChildren();for(const x of lessons)q('academyLesson').add(new Option(x.title+' · '+x.side,x.id));
   next();
  }catch(e){if(token===current)q('academyFeedback').textContent=e.message}
 }};
}
const api=Object.freeze({order,coordinates,attach});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticAcademy=api;
})(typeof window!=='undefined'?window:globalThis);
