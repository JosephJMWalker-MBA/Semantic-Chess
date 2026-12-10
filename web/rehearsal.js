/* Separate finished-game exercise: no live move requests or implicit reveal. */
(function(root){
'use strict';
const glyph={K:'♔',Q:'♕',R:'♖',B:'♗',N:'♘',P:'♙',k:'♚',q:'♛',r:'♜',b:'♝',n:'♞',p:'♟'};
const names={k:'king',q:'queen',r:'rook',b:'bishop',n:'knight',p:'pawn'};
function attach({dialog,getRevision,send,onClose}){
 const q=id=>dialog.querySelector('#rehearsal'+id),doc=dialog.ownerDocument;
 let revision=null,vaultId=null,focusPly=null,serial=0,pending=false,current=null,selected=null,revealed=false,attempted=false;
 function add(host,tag,value){const el=doc.createElement(tag);el.textContent=value;host.append(el);return el}
 function lock(value){pending=value;
  for(const id of ['Moment','Level','Reset'])q(id).disabled=value||!q('Moment').options.length;
  for(const id of ['Move','Promotion','Try'])q(id).disabled=value||!current||revealed;
  q('Reveal').disabled=value||!current||revealed;
  for(const b of q('Board').querySelectorAll('button'))b.disabled=value||revealed;
 }
 function board(host,pieces,side,interactive){
  host.replaceChildren();
  for(let y=0;y<8;y++)for(let x=0;x<8;x++){
   const square=String.fromCharCode(97+(side==='black'?7-x:x))+(side==='black'?y+1:8-y),p=pieces[square];
   const b=add(host,interactive?'button':'div',glyph[p]||'');b.className='academy-square '+((x+y)%2?'dark':'light')+(interactive&&selected===square?' chosen':'');b.dataset.square=square;
   if(p)b.dataset.side=p===p.toUpperCase()?'white':'black';
   b.setAttribute('aria-label',square+(p?' '+b.dataset.side+' '+names[p.toLowerCase()]:' empty'));
   if(interactive){b.type='button';b.disabled=pending||revealed;b.onclick=()=>{
    if(pending||revealed)return;
    if(!selected||b.dataset.side===side){selected=b.dataset.side===side?square:null;q('Move').value='';board(host,pieces,side,true);return}
    const actor=pieces[selected];q('Move').value=selected+square+(actor?.toLowerCase()==='p'&&square[1]===(side==='white'?'8':'1')?q('Promotion').value:'');
    selected=null;board(host,pieces,side,true);q('Move').focus();
   }}
  }
 }
 function clear(){current=null;selected=null;revealed=false;attempted=false;for(const id of ['Context','Cue','Board','Result'])q(id).replaceChildren();q('Move').value=''}
 function changes(host,row){if(!row.relationship_changes)return;const panel=add(host,'details','');panel.dataset.rehearsalChanges='true';add(panel,'summary','Relationships gained, retained and lost');for(const g of row.relationship_changes){add(panel,'p',g.label+' · gained '+g.gained+' · retained '+g.retained+' · lost '+g.lost);for(const e of g.lost_examples)add(panel,'p','Lost: '+e.before.map(p=>p.piece+' '+p.square).join(' → ')+' · '+e.reason);for(const e of g.gained_examples)add(panel,'p','Gained: '+e.after.map(p=>p.piece+' '+p.square).join(' → '))}add(panel,'p',row.relationship_scope)}
 function potential(host,row){if(!row.potential)return;const panel=add(host,'details','');panel.dataset.rehearsalPotential='true';add(panel,'summary','Intelligence of Potential · one-obstruction rays');
  const piece=p=>p.piece+' '+p.square,condition=e=>piece(e.source)+(e.blocker?' · blocked by '+piece(e.blocker):' · active link')+' → '+piece(e.target)+(e.pin_allows_ray===false?' · pin also restricts ray':'');
  for(const g of row.potential){add(panel,'h4',g.kind==='attack'?'Opposing attack':'Friendly protection');add(panel,'p',g.before+' before · '+g.after+' after · '+g.activated+' activated · '+g.otherwise_ended+' otherwise ended · '+g.introduced+' introduced · '+g.retained+' retained');
   for(const event of ['activated','otherwise_ended','introduced','retained'])for(const e of g.examples[event])add(panel,'p',event.replaceAll('_',' ')+': '+[e.before?condition(e.before):null,e.after?condition(e.after):null,e.reason||null].filter(Boolean).join(' | '));
  }add(panel,'p',row.potential_scope)}
 function dependency(host,row){if(!row.dependency)return;const panel=add(host,'details','');panel.dataset.rehearsalDependency='true';add(panel,'summary','Intelligence of Dependency · support and shared obstructions');
  const d=row.dependency,piece=p=>p.piece+' '+p.square;
  add(panel,'p',d.surviving+' surviving identities · '+d.captured+' captured · shared blockers '+d.shared_before+' → '+d.shared_after);
  for(const [before,after] of Object.entries(d.matrix))add(panel,'p','From '+before+' supporters: '+Object.entries(after).map(([b,n])=>b+' '+n).join(' · '));
  for(const [event,n] of Object.entries(d.counts)){add(panel,'h4',event.replaceAll('_',' ')+' · '+n);
   for(const e of d.examples[event]){if(e.before_supporters)add(panel,'p',piece(e.before)+' → '+piece(e.after)+' · supporters '+(e.before_supporters.map(piece).join(', ')||'none')+' → '+(e.after_supporters.map(piece).join(', ')||'none'));
    else{add(panel,'p',(e.before?piece(e.before):'not shared')+' → '+(e.after?piece(e.after):'not shared')+' · blocked rays '+e.before_count+' → '+e.after_count);for(const [phase,rays] of [['Before',e.before_rays],['After',e.after_rays]])for(const ray of rays)add(panel,'p',phase+': '+piece(ray.source)+' · blocked by '+piece(ray.blocker)+' → '+piece(ray.target));}}
  }add(panel,'p',row.dependency_scope)}
 function outcomeBoard(host,pieces,side){const box=add(host,'div','');box.className='rehearsal-result-board';board(box,pieces,side,false)}
 async function act(action,move){
  if(pending)return;
  const token=++serial,ply=Number(q('Moment').value),level=q('Level').value;
  if(action==='open')clear();
  lock(true);q('Status').textContent='Loading rehearsal…';
  try{
   const data=await send({revision,action,...(vaultId?{id:vaultId}:{}),...(action==='list'?{}:{ply,level}),...(action==='attempt'?{move}:{})});
   if(token!==serial||!dialog.open)return;
   if(getRevision()!==revision)throw Error('Game changed; close and reopen rehearsal.');
   if(action==='list'){
    q('Moment').replaceChildren();for(const item of data.items){const o=add(q('Moment'),'option','Before ply '+(item.ply+1)+' · '+item.side);o.value=String(item.ply)}
    lock(false);if(data.items.length){if(focusPly!==null){if(!data.items.some(x=>x.ply===focusPly)){q('Status').textContent='Requested decision no longer available.';return}q('Moment').value=String(focusPly);focusPly=null}await act('open');return}q('Status').textContent='No eligible recorded decisions in this completed game.';return;
   }
   if(action==='open'){
    current=data;q('Context').textContent=data.side+' to move'+(data.check?' · Check':'')+' · '+data.scope;
    if(data.purpose)add(q('Cue'),'p',data.purpose.title+' · '+data.purpose.question);
    else if(level!=='independent')add(q('Cue'),'p','No declared priority at this decision.');
    for(const question of data.questions||[])add(q('Cue'),'p',question);
    board(q('Board'),data.pieces,data.side,true);q('Status').textContent='Choose a move. The historical decision is hidden.';return;
   }
   if(data.status==='illegal'){q('Status').textContent='Illegal move. Try again.';return}
   const host=q('Result');
   if(action==='attempt'){
    attempted=true;host.replaceChildren();const a=data.attempt;
    add(host,'h3','Your examined move · '+a.san);outcomeBoard(host,a.pieces,data.side);
    add(host,'p',(a.capture?'Capture · ':'')+(a.checkmate?'Checkmate':a.stalemate?'Stalemate':(a.check?'Check · ':'')+a.legal_replies+' legal replies')+'. These are observed consequences, not a move grade.');
    for(const p of a.patterns||[])add(host,'p','Observed in your attempt: '+p.title+' · '+p.edges.map(e=>e.join(' → ')).join(', '));
    changes(host,a);potential(host,a);dependency(host,a);
    q('Status').textContent='Try another legal move, or explicitly reveal history.';return;
   }
   revealed=true;
   if(!attempted)host.replaceChildren();
   add(host,'h3','Historical decision · '+data.reference.san);outcomeBoard(host,data.reference.pieces,data.side);
   for(const p of data.reference.patterns||[])add(host,'p','Observed in recorded move: '+p.title+' · '+p.edges.map(e=>e.join(' → ')).join(', '));
   changes(host,data.reference);potential(host,data.reference);dependency(host,data.reference);
   if(data.historical.priority)add(host,'p','Final declared priority: '+data.historical.priority.title+(data.historical.priority.reflection?' · prior self-assessment: '+data.historical.priority.reflection:''));
   add(host,'p','Previously explored positions: '+data.historical.explored_count+'. Showing up to 12.');
   for(const l of data.historical.lines)add(host,'p','Imagined: '+(l.san.join(' · ')||'Root'));
   for(const scan of data.historical.scans)if(scan.best)add(host,'p','Past intelligence at '+(scan.san.join(' · ')||'Root')+' · '+scan.side+' · '+scan.best.san+' · depth '+scan.depth);
   q('Status').textContent='History revealed. Compare the evidence; no optimal-move claim.';
  }catch(e){if(token===serial&&dialog.open)q('Status').textContent=e.message}
  finally{if(token===serial&&dialog.open)lock(false)}
 }
 q('Moment').onchange=q('Level').onchange=()=>void act('open');q('Reset').onclick=()=>void act('open');
 q('Form').onsubmit=e=>{e.preventDefault();if(current&&!revealed)void act('attempt',q('Move').value.trim().toLowerCase())};
 q('Reveal').onclick=()=>{if(current&&!revealed)void act('reveal')};
 q('Close').onclick=()=>dialog.close();dialog.addEventListener('close',()=>{serial++;pending=false;clear();onClose()});
 return {open(rev,id=null,ply=null){if(dialog.open)return;revision=rev;vaultId=id;focusPly=ply;clear();q('Moment').replaceChildren();q('Level').value='independent';dialog.showModal();void act('list')}};
}
root.SemanticRehearsal=Object.freeze({attach});
})(window);
