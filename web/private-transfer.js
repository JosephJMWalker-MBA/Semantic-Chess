/* Detached authored recognition/application workspace. */
(function(root){
'use strict';
const glyph={K:'♔',Q:'♕',R:'♖',B:'♗',N:'♘',P:'♙',k:'♚',q:'♛',r:'♜',b:'♝',n:'♞',p:'♟'};
function attach({dialog,getRevision,send,onClose,completeReview}){
 const q=id=>dialog.querySelector('#privateTransfer'+id),doc=dialog.ownerDocument;
 let revision,source,variant=0,current=null,pending=false,serial=0,selected=null,revealed=false,season=null,review=null,recorded=false;
 function add(host,tag,value){const el=doc.createElement(tag);el.textContent=value;host.append(el);return el}
 const recognition=()=>q('Mode').value==='recognition';
 function lock(value){pending=value;const ready=!!current&&!revealed&&!recorded;
  q('Mode').disabled=value||!!season;q('Next').disabled=value||!current||current.variant_count<2||recorded;
  q('Season').hidden=!season;q('Complete').disabled=value||!season||!review?.outcome||recorded;
  q('Recognition').hidden=!recognition();q('Application').hidden=recognition();q('Before').hidden=!recognition()||!current;
  q('Cue').hidden=recognition()||q('Mode').value!=='mixed';q('Cue').disabled=value||!ready;
  q('Reveal').disabled=value||!ready;
  for(const id of ['Move','Promotion','Try','Category','Recognize'])q(id).disabled=value||!ready;
  for(const b of q('Board').querySelectorAll('button'))b.disabled=value||!ready;
 }
 function board(host,pieces,side,interactive){
  host.replaceChildren();for(let y=0;y<8;y++)for(let x=0;x<8;x++){
   const sq=String.fromCharCode(97+(side==='black'?7-x:x))+(side==='black'?y+1:8-y),p=pieces[sq];
   const b=add(host,interactive?'button':'div',glyph[p]||'');b.className='academy-square '+((x+y)%2?'dark':'light')+(interactive&&selected===sq?' chosen':'');b.dataset.square=sq;
   if(p)b.dataset.side=p===p.toUpperCase()?'white':'black';b.setAttribute('aria-label',sq+(p?' '+p:' empty'));
   if(interactive){b.type='button';b.onclick=()=>{if(pending||revealed)return;if(!selected||b.dataset.side===side){selected=b.dataset.side===side?sq:null;q('Move').value='';board(host,pieces,side,true);return}const actor=pieces[selected];q('Move').value=selected+sq+(actor?.toLowerCase()==='p'&&sq[1]===(side==='white'?'8':'1')?q('Promotion').value:'');selected=null;board(host,pieces,side,true);q('Move').focus()}}
  }
 }
 function clear(){current=null;selected=null;revealed=false;review=null;for(const id of ['BeforeBoard','Board','Result','Context'])q(id).replaceChildren();q('Move').value=''}
 function patterns(host,items){for(const p of items||[])add(host,'p',p.title+' · '+p.edges.map(pair=>pair.join(' → ')).join(', '))}
 async function act(action,fields={}){
  if(pending)return;const token=++serial,mode=q('Mode').value;if(action==='open')clear();lock(true);q('Status').textContent='Opening exercise…';
  try{
   const data=await send({revision,...source,mode,variant,action,...fields});if(token!==serial||!dialog.open)return;
   if(getRevision()!==revision)throw Error('Game changed; reopen from saved evidence.');
   if(data.status==='unavailable'){q('Status').textContent='No distinct authored position available for this motif.';return}
   if(action==='open'){current=data;review={mode,position_id:data.position_id,variant:data.variant,attempts:0,cued:false,revealed:false,outcome:null,categories:[]};if(season)q('SeasonStatus').textContent='Review '+(season.stage+1)+' of 4 · record only when ready. Moving to another position discards this unrecorded review.';q('Context').textContent=(data.objective?'Objective: '+data.objective+' · ':'')+'Position '+(data.variant+1)+' / '+data.variant_count+' · '+data.scope;q('BoardTitle').textContent=recognition()?'After the authored move':'Position · '+data.side+' to move';board(q('Board'),data.pieces,data.side,!recognition());if(recognition())board(q('BeforeBoard'),data.before,data.side,false);q('Status').textContent=recognition()?'Identify one newly established relationship.':'Choose a legal move.';return}
   const host=q('Result');host.replaceChildren();
   if(action==='cue'){if(review)review.cued=true;add(host,'p','Motif: '+data.cue+' · '+data.goal);q('Status').textContent='Cue requested.';return}
   if(action==='attempt'){
    if(review){review.attempts++;if(data.status!=='illegal'){review.outcome=data.status;review.categories=[...new Set((data.patterns||data.attempt?.patterns||[]).map(p=>p.kind))]}}
    if(recognition()){patterns(host,data.patterns);q('Status').textContent=data.status==='recognized'?'Recognized an observed relationship.':'That category was not newly established in this example. Try again or reveal.';return}
    if(data.status==='illegal'){q('Status').textContent='Illegal move. Try again.';return}
    add(host,'h3','Your move · '+data.attempt.san);const b=add(host,'div','');b.className='rehearsal-result-board';board(b,data.attempt.pieces,data.side,false);patterns(host,data.attempt.patterns);
    q('Status').textContent=data.status==='transferred'?'Target relationship established. No claim of optimal play.':'Legal move; target relationship not established. Try again or reveal.';return;
   }
   revealed=true;if(review){review.revealed=true;review.outcome=review.outcome||'revealed'}add(host,'h3','Authored evidence · '+data.reference.san);patterns(host,data.reference.patterns);if(data.reference.pieces){const b=add(host,'div','');b.className='rehearsal-result-board';board(b,data.reference.pieces,data.side,false)}add(host,'p','Academy study: '+data.study_id);q('Status').textContent='Evidence revealed; no automatic grade or credit.';
  }catch(e){if(token===serial&&dialog.open)q('Status').textContent=e.message}
  finally{if(token===serial&&dialog.open)lock(false)}
 }
 q('Complete').onclick=()=>{if(!season||!review?.outcome||recorded||pending)return;try{const result=completeReview(source,season.stage,review);recorded=true;q('SeasonStatus').textContent=result.due===null?'All four scheduled reviews recorded.':'Review recorded. Next suggested review: '+new Date(result.due).toLocaleDateString();lock(false)}catch(e){q('SeasonStatus').textContent=e.message}};
 q('Mode').onchange=()=>{variant=0;void act('open')};q('Next').onclick=()=>{if(current&&!pending){variant=(variant+1)%current.variant_count;void act('open')}};
 q('Recognition').onsubmit=e=>{e.preventDefault();if(current&&!revealed)void act('attempt',{category:q('Category').value})};
 q('Application').onsubmit=e=>{e.preventDefault();if(current&&!revealed)void act('attempt',{move:q('Move').value.trim().toLowerCase()})};
 q('Cue').onclick=()=>void act('cue');q('Reveal').onclick=()=>void act('reveal');q('Close').onclick=()=>dialog.close();dialog.addEventListener('close',()=>{serial++;pending=false;clear();onClose()});
 return {open(rev,evidence,plan=null){if(dialog.open)return;revision=rev;source=evidence;season=plan;recorded=false;variant=0;q('Mode').value=plan?.mode||'recognition';dialog.showModal();void act('open')}};
}
root.SemanticPrivateTransfer=Object.freeze({attach});
})(window);
