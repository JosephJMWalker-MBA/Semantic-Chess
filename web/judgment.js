/* Authored case comparison. No live state transport or score. */
(function(root){
'use strict';
const glyph={K:'♔',Q:'♕',R:'♖',B:'♗',N:'♘',P:'♙',k:'♚',q:'♛',r:'♜',b:'♝',n:'♞',p:'♟'};
function attach({dialog,send,onClose}){
 const q=id=>dialog.querySelector('#judgment'+id),doc=dialog.ownerDocument;
 let cases=[],active=null,declared=null,chosen=null,committed=null,pending=false,token=0,history=[],fromLibrary=false,shownExamples=false,journal=null,runId=null,seq=0;
 try{journal=root.SemanticLearningJournal.create(root.localStorage)}catch{}
 function note(action,outcome){
  if(!journal)return;
  try{if(action==='declare'){runId=journal.enabled()?journal.newRun():null;seq=0}if(!runId)return;
   if(!journal.append({run:runId,seq:seq++,position_id:active.position_id,mode:'judgment',case_id:active.id,priority:declared,action,outcome}))runId=null;
  }catch(e){runId=null;q('JournalStatus').textContent='Decision practice continues; journal not saved: '+e.message}
 }
 function text(parent,tag,value){const e=doc.createElement(tag);e.textContent=value;parent.append(e);return e}
 function options(host,items){host.replaceChildren();for(const [v,label] of items){const o=text(host,'option',label);o.value=v}}
 function drawBoard(host,pieces,side,interactive){
  host.replaceChildren();
  for(let y=0;y<8;y++)for(let x=0;x<8;x++){
   const file=side==='black'?7-x:x,rank=side==='black'?y+1:8-y,square=String.fromCharCode(97+file)+rank,p=pieces[square],b=doc.createElement(interactive?'button':'div');
   b.className='academy-square '+((x+y)%2?'dark':'light')+(interactive&&chosen===square?' chosen':'');b.dataset.square=square;b.textContent=glyph[p]||'';b.setAttribute('aria-label',square+(p?' '+p:' empty'));
   if(p)b.dataset.side=p===p.toUpperCase()?'white':'black';
   if(interactive){b.type='button';b.disabled=pending||!declared||!!committed;b.onclick=()=>{if(pending||!declared||committed)return;if(p&&b.dataset.side===side){chosen=square;q('Move').value='';drawBoard(host,pieces,side,true)}else if(chosen){q('Move').value=chosen+square;chosen=null;drawBoard(host,pieces,side,true);q('Move').focus()}}}
   host.append(b);
  }
 }
 function lock(value){
  pending=value;q('Case').disabled=value;q('Priority').disabled=value||!active||!!declared;q('Declare').disabled=value||!active||!!declared;
  q('Move').disabled=q('Commit').disabled=value||!declared||!!committed;
  q('Compare').disabled=value||!committed||shownExamples;q('Reconsider').disabled=value||!declared;
  for(const b of q('Board').querySelectorAll('button'))b.disabled=value||!declared||!!committed;
 }
 function historyDraw(){
  const host=q('History');host.replaceChildren();
  if(!history.length)text(host,'p','No committed decisions in this visit.');
  for(const [i,e] of history.entries()){
   const p=text(host,'p',(i+1)+'. '+e.title+' · '+e.priority+' · '+e.san+' · '+(e.met?'declared criterion met':'declared criterion not met')+(e.examplesSeen?' · comparison examples viewed':''));
   p.dataset.judgmentHistory=String(i);
  }
 }
 function reset(){
  runId=null;declared=null;chosen=null;committed=null;shownExamples=false;q('Move').value='';q('Result').replaceChildren();q('Examples').replaceChildren();
  q('Declaration').textContent='No priority declared.';q('Status').textContent='Select a priority before choosing a move.';
  if(active){drawBoard(q('Board'),active.pieces,active.side,true);q('Context').textContent=active.context+' '+active.side+' to move.'}
  lock(false);
 }
 function choose(){
  active=cases.find(c=>c.id===q('Case').value)||null;
  if(active)options(q('Priority'),[['','Choose a priority'],...active.priorities.map(p=>[p.id,p.label])]);
  reset();
 }
 function report(host,result,heading){
  text(host,'h4',heading+' · '+result.san);
  for(const c of active.criteria){const v=result.values[c.id];text(host,'p',c.label+': '+(c.id==='retained'?String(v):v?'Yes':'No'))}
  text(host,'p','Legal opposing replies: '+result.legal_replies+(result.checkmate?' · Checkmate':result.stalemate?' · Stalemate':result.check?' · Check':''));
  if(result.counterexample)text(host,'p','Immediate legal capture example: '+result.counterexample);
  const b=doc.createElement('div');b.className='judgment-result-board';host.append(b);drawBoard(b,result.pieces,active.side,false);
 }
 async function submit(compare){
  if(!active||!declared||pending||(!compare&&committed)||(compare&&!committed))return;
  const current=++token,move=compare?committed.attempt.move:q('Move').value.trim().toLowerCase();
  lock(true);
  try{
   const data=await send('/api/judgment/attempt',{case_id:active.id,priority:declared,move,compare});
   if(current!==token||!dialog.open)return;
   if(data.status==='illegal'){note('attempt','illegal');q('Status').textContent='That move is illegal. Your declared priority is unchanged.';return}
   if(compare){
    note('compare','viewed');shownExamples=true;history[history.length-1].examplesSeen=true;historyDraw();q('Examples').replaceChildren();
    text(q('Examples'),'h3','Counterfactual examples');text(q('Examples'),'p','These are examples under stated criteria, not a recommendation or ranked best move.');
    for(const row of data.comparison){text(q('Examples'),'p',row.label+' · '+row.qualifying_count+' legal moves meet this criterion');report(q('Examples'),row.example,'Example')}
   }else{
    committed=data;note('attempt',data.met?'met':'not-met');
    const priority=active.priorities.find(p=>p.id===declared).label;
    history.push({title:active.title,priority,san:data.attempt.san,met:data.met,examplesSeen:false});
    historyDraw();q('Result').replaceChildren();report(q('Result'),data.attempt,'Committed decision');
    q('Status').textContent=data.met?'Declared criterion met.':'Declared criterion not met.';
   }
  }catch(e){if(current===token&&dialog.open)q('Status').textContent=e.message}
  finally{if(current===token)lock(false)}
 }
 q('Case').onchange=choose;
 q('Declare').onclick=()=>{if(!active||!q('Priority').value){q('Status').textContent='Choose a priority first.';return}declared=q('Priority').value;note('declare','declared');q('Declaration').textContent='Declared: '+active.priorities.find(p=>p.id===declared).label;q('Status').textContent='Choose your move; the declaration is locked for this decision.';lock(false)};
 q('Form').onsubmit=e=>{e.preventDefault();void submit(false)};
 q('Compare').onclick=()=>void submit(true);
 q('Reconsider').onclick=()=>{if(!pending)reset()};
 q('Close').onclick=()=>dialog.close();
 dialog.addEventListener('close',()=>{token++;pending=false;runId=null;onClose(fromLibrary)});
 return {async open(library=false){
  if(dialog.open)return;fromLibrary=library;runId=null;q('JournalStatus').textContent='Judgment observations follow the shared local Learning Journal recording preference.';history=[];cases=[];active=null;declared=null;committed=null;q('Board').replaceChildren();q('Result').replaceChildren();q('Examples').replaceChildren();q('Context').textContent='';q('Declaration').textContent='';q('Move').value='';options(q('Case'),[]);options(q('Priority'),[]);historyDraw();dialog.showModal();lock(true);q('Status').textContent='Loading authored cases…';
  const current=++token;
  try{const data=await send('/api/judgment');if(current!==token||!dialog.open)return;cases=data.cases;options(q('Case'),cases.map(c=>[c.id,c.title]));choose()}
  catch(e){if(current===token&&dialog.open){q('Status').textContent=e.message;lock(false)}}
 }};
}
root.SemanticJudgment=Object.freeze({attach});
})(window);
