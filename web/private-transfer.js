/* Detached authored recognition/application workspace. */
(function(root){
'use strict';
const glyph={K:'♔',Q:'♕',R:'♖',B:'♗',N:'♘',P:'♙',k:'♚',q:'♛',r:'♜',b:'♝',n:'♞',p:'♟'};
function attach({dialog,getRevision,send,onClose}){
 const q=id=>dialog.querySelector('#privateTransfer'+id),doc=dialog.ownerDocument;
 let revision,source,variant=0,current=null,pending=false,serial=0,selected=null,revealed=false;
 function add(host,tag,value){const el=doc.createElement(tag);el.textContent=value;host.append(el);return el}
 const recognition=()=>q('Mode').value==='recognition';
 function lock(value){pending=value;const ready=!!current&&!revealed;
  q('Mode').disabled=value;q('Next').disabled=value||!current||current.variant_count<2;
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
 function clear(){current=null;selected=null;revealed=false;for(const id of ['BeforeBoard','Board','Result','Context'])q(id).replaceChildren();q('Move').value=''}
 function patterns(host,items){for(const p of items||[])add(host,'p',p.title+' · '+p.edges.map(pair=>pair.join(' → ')).join(', '))}
 async function act(action,fields={}){
  if(pending)return;const token=++serial,mode=q('Mode').value;if(action==='open')clear();lock(true);q('Status').textContent='Opening exercise…';
  try{
   const data=await send({revision,...source,mode,variant,action,...fields});if(token!==serial||!dialog.open)return;
   if(getRevision()!==revision)throw Error('Game changed; reopen from saved evidence.');
   if(data.status==='unavailable'){q('Status').textContent='No distinct authored position available for this motif.';return}
   if(action==='open'){current=data;q('Context').textContent=(data.objective?'Objective: '+data.objective+' · ':'')+'Position '+(data.variant+1)+' / '+data.variant_count+' · '+data.scope;q('BoardTitle').textContent=recognition()?'After the authored move':'Position · '+data.side+' to move';board(q('Board'),data.pieces,data.side,!recognition());if(recognition())board(q('BeforeBoard'),data.before,data.side,false);q('Status').textContent=recognition()?'Identify one newly established relationship.':'Choose a legal move.';return}
   const host=q('Result');host.replaceChildren();
   if(action==='cue'){add(host,'p','Motif: '+data.cue+' · '+data.goal);q('Status').textContent='Cue requested.';return}
   if(action==='attempt'){
    if(recognition()){patterns(host,data.patterns);q('Status').textContent=data.status==='recognized'?'Recognized an observed relationship.':'That category was not newly established in this example. Try again or reveal.';return}
    if(data.status==='illegal'){q('Status').textContent='Illegal move. Try again.';return}
    add(host,'h3','Your move · '+data.attempt.san);const b=add(host,'div','');b.className='rehearsal-result-board';board(b,data.attempt.pieces,data.side,false);patterns(host,data.attempt.patterns);
    q('Status').textContent=data.status==='transferred'?'Target relationship established. No claim of optimal play.':'Legal move; target relationship not established. Try again or reveal.';return;
   }
   revealed=true;add(host,'h3','Authored evidence · '+data.reference.san);patterns(host,data.reference.patterns);if(data.reference.pieces){const b=add(host,'div','');b.className='rehearsal-result-board';board(b,data.reference.pieces,data.side,false)}add(host,'p','Academy study: '+data.study_id);q('Status').textContent='Evidence revealed; no automatic grade or credit.';
  }catch(e){if(token===serial&&dialog.open)q('Status').textContent=e.message}
  finally{if(token===serial&&dialog.open)lock(false)}
 }
 q('Mode').onchange=()=>{variant=0;void act('open')};q('Next').onclick=()=>{if(current&&!pending){variant=(variant+1)%current.variant_count;void act('open')}};
 q('Recognition').onsubmit=e=>{e.preventDefault();if(current&&!revealed)void act('attempt',{category:q('Category').value})};
 q('Application').onsubmit=e=>{e.preventDefault();if(current&&!revealed)void act('attempt',{move:q('Move').value.trim().toLowerCase()})};
 q('Cue').onclick=()=>void act('cue');q('Reveal').onclick=()=>void act('reveal');q('Close').onclick=()=>dialog.close();dialog.addEventListener('close',()=>{serial++;pending=false;clear();onClose()});
 return {open(rev,evidence){if(dialog.open)return;revision=rev;source=evidence;variant=0;q('Mode').value='recognition';dialog.showModal();void act('open')}};
}
root.SemanticPrivateTransfer=Object.freeze({attach});
})(window);
