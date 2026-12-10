/* Isolated hypothetical board. No live move endpoint or automatic commitment. */
(function(root){
'use strict';
const glyph={K:'♔',Q:'♕',R:'♖',B:'♗',N:'♘',P:'♙',k:'♚',q:'♛',r:'♜',b:'♝',n:'♞',p:'♟'};
const MAX_NODES=96;
function attach({dialog,send,consult,declare,onBudget,getRevision,onAtmosphere=()=>'',onClose}){
 const q=id=>dialog.querySelector('#dream'+id),doc=dialog.ownerDocument;
 let revision=null,orientation='white',line=[],current=null,chosen=null,pending=false,serial=0,branches=new Map();
 const key=a=>a.join(' ');
 function text(parent,tag,value){const el=doc.createElement(tag);el.textContent=value;parent.append(el);return el}
 function lock(value){
  pending=value;
  q('Close').disabled=value;q('Back').disabled=value||!line.length;q('Root').disabled=value||!line.length;
  q('Scan').disabled=value||!current||!!current.result||(!current.scan&&current.remaining<=0);
  q('Scan').textContent=current?.scan?'Intelligence received':'Request intelligence';
  if(current?.scan)q('Scan').disabled=true;
  q('Try').disabled=q('Move').disabled=q('Promotion').disabled=value||!current?.legal?.length;
  for(const b of q('Board').querySelectorAll('button'))b.disabled=value;
  for(const b of q('Branches').querySelectorAll('button'))b.disabled=value||b.getAttribute('aria-current')==='true';
  q('Priority').disabled=value||!current;q('Declare').disabled=value||!current||!q('Priority').value;
  q('CouncilLevel').disabled=value;const independent=q('CouncilLevel').value==='independent';q('CouncilChoices').hidden=independent;for(const b of q('CouncilChoices').querySelectorAll('button'))b.disabled=value||!current||independent;
 }
 function board(){
  const host=q('Board');host.replaceChildren();if(!current)return;
  q('Selection').textContent=current.result?'This imagined line has ended. Step back or return to the root.':chosen?'Choose a highlighted destination for '+chosen+'.':'Choose a '+current.side+' piece, then a highlighted square. No real move will be made.';
  const origin=chosen||current.scan?.best.from_square;
  const markers=new Map();
  for(const m of current.scan?.moves||[])if(m.from_square===origin){const list=markers.get(m.to_square)||[];list.push(m.label);markers.set(m.to_square,list)}
  for(let y=0;y<8;y++)for(let x=0;x<8;x++){
   const sq=String.fromCharCode(97+(orientation==='black'?7-x:x))+(orientation==='black'?y+1:8-y),p=current.pieces[sq];
   const b=text(host,'button',glyph[p]||'');b.type='button';b.className=(x+y)%2?'dream-dark':'dream-light';b.dataset.square=sq;
   if(p)b.dataset.side=p===p.toUpperCase()?'white':'black';
   if(chosen===sq)b.classList.add('chosen');
   if(chosen&&current.legal.some(m=>m.startsWith(chosen+sq)))b.classList.add('dream-legal');
   const kinds=markers.get(sq)||[];let kind=null,label=null;
   if(kinds.includes('best')){kind='best';label='★'}else if(kinds.includes('near')){kind='near';label='≈'}else if(kinds.length&&kinds.every(k=>k==='blunder')){kind='blunder';label='×'}else if(kinds.some(k=>k==='blunder'||k==='missed-mate')){kind='mixed';label='!'}
   if(kind){const mark=text(b,'span',label);mark.className='intel-marker';mark.dataset.kind=kind;mark.setAttribute('aria-hidden','true')}
   b.setAttribute('aria-label',sq+(p?' '+p:' empty')+(kind?' intelligence '+kind:''));
   b.onclick=()=>{if(pending)return;
    if(chosen){const moves=current.legal.filter(m=>m.startsWith(chosen+sq));if(moves.length){const move=moves.length===1?moves[0]:moves.find(m=>m[4]===q('Promotion').value);if(move){void explore([...line,move]);return}}}
    chosen=current.legal.some(m=>m.startsWith(sq))?sq:null;board();
   };
  }
 }
 function drawBranches(){
  const host=q('Branches');host.replaceChildren();const list=text(host,'ul',''),parents=new Map();
  // Prefixes may be absent only after a failed or stale projection; attach to the nearest visited ancestor.
  const entries=[...branches.values()].sort((a,b)=>a.line.length-b.line.length);
  for(const entry of entries){let parent=entry.line.slice(0,-1);while(parent.length&&!parents.has(key(parent)))parent.pop();const container=entry.line.length?(parents.get(key(parent))||list):list;const row=text(container,'li','');const b=text(row,'button',entry.san.length?entry.san.at(-1):'Root');b.type='button';b.className='action';b.dataset.line=key(entry.line);b.setAttribute('aria-label',entry.san.length?'Visit '+entry.san.join(' · '):'Visit root');if(key(entry.line)===key(line))b.setAttribute('aria-current','true');b.onclick=()=>void explore(entry.line);const children=text(row,'ul','');children.dataset.depth=String(entry.line.length+1);parents.set(key(entry.line),children)}
  for(const child of host.querySelectorAll('ul:empty'))child.remove();
 }
 function atmosphere(){dialog.classList.toggle('still',q('Still').checked);q('AtmosphereStatus').textContent=onAtmosphere(q('Audio').value)||''}
 q('Audio').onchange=atmosphere;q('Still').onchange=atmosphere;
 function draw(){
  board();q('Line').textContent='Root'+(current.san.length?' → '+current.san.join(' · '):'');
  q('Status').textContent='Imagined '+current.side+' to move · '+current.remaining+' / 3 intelligence remaining'+(current.result?' · hypothetical result '+current.result:current.check?' · Check':'')+' · '+line.length+' / '+current.max_plies+' plies';
  q('Intel').replaceChildren();if(current.scan){text(q('Intel'),'p','Best evaluated for '+current.side+': '+current.scan.best.san+' · depth '+current.scan.depth+(current.scan.critical?' · narrow choice':'')+'.');text(q('Intel'),'p','★ best · ≈ near · × blunder · ! mixed or missed mate. Estimates only; select a piece for destinations.')}
  drawBranches();drawPriority();
  q('Move').value='';q('CouncilResponse').replaceChildren();lock(false);
 }
 async function explore(next,scan=false){
  if(pending)return;
  if(!branches.has(key(next))&&branches.size>=MAX_NODES){q('Status').textContent='Dream branch limit reached. Revisit an existing branch.';return}
  const token=++serial;lock(true);
  try{
   const data=await send({revision,line:next,scan});
   if(token!==serial||!dialog.open)return;
   if(data.revision!==revision||getRevision()!==revision)throw Error('Live position changed. Wake and reopen Dream.');
   current=data;line=data.line;chosen=null;branches.set(key(line),{line:[...line],san:[...data.san]});onBudget(revision,data.intelligence);draw();
  }catch(e){if(token===serial&&dialog.open){q('Status').textContent=e.message;lock(false)}}
 }
 function drawPriority(){
  const active=current?.priority;
  q('Priority').value=active?.priority||'';
  q('PriorityStatus').textContent=active?active.title+' · '+active.question:'No priority declared for this turn.';
  q('Declare').textContent=active?'Reconsider priority':'Declare priority';
 }
 q('Priority').onchange=()=>lock(pending);
 q('Declare').onclick=async()=>{
  if(pending||!current||!q('Priority').value)return;
  const token=++serial;lock(true);
  try{
   const data=await declare({revision,line:[...line],priority:q('Priority').value});
   if(token!==serial||!dialog.open)return;
   if(data.revision!==revision||getRevision()!==revision)throw Error('Position changed. Wake and reopen Dream.');
   current.priority=data.priority;drawPriority();
  }catch(e){if(token===serial&&dialog.open)q('PriorityStatus').textContent=e.message}
  finally{if(token===serial&&dialog.open)lock(false)}
 };
 async function ask(perspective){
  const level=q('CouncilLevel').value;
  if(pending||!current||level==='independent')return;
  const token=++serial,requested=[...line];lock(true);
  const host=q('CouncilResponse');host.textContent='Opening reflection…';
  try{
   const data=await consult({revision,line:requested,perspective,level});
   if(token!==serial||!dialog.open)return;
   if(data.revision!==revision||getRevision()!==revision||key(data.line)!==key(requested)||key(line)!==key(requested))throw Error('Position changed. Wake and reopen Dream.');
   const prompt=data.prompt;host.replaceChildren();text(host,'h4',prompt.title);text(host,'p',prompt.question);
   if(prompt.steps.length){const list=text(host,'ul','');for(const step of prompt.steps)text(list,'li',step)}
   text(host,'small',prompt.scope+' Intelligence remaining: '+data.remaining+' / 3.');
  }catch(e){if(token===serial&&dialog.open)host.textContent=e.message}
  finally{if(token===serial&&dialog.open)lock(false)}
 }
 q('CouncilLevel').onchange=()=>{q('CouncilResponse').replaceChildren();lock(false)};
 for(const b of q('CouncilChoices').querySelectorAll('[data-perspective]'))b.onclick=()=>void ask(b.dataset.perspective);
 q('Form').onsubmit=e=>{e.preventDefault();if(!current||pending)return;const uci=q('Move').value.trim().toLowerCase();if(!current.legal.includes(uci)){q('Status').textContent='Illegal hypothetical move.';return}void explore([...line,uci])};
 q('Back').onclick=()=>void explore(line.slice(0,-1));q('Root').onclick=()=>void explore([]);q('Scan').onclick=()=>void explore(line,true);q('Close').onclick=()=>{if(!pending)dialog.close()};
 dialog.addEventListener('cancel',e=>{if(pending)e.preventDefault()});
 dialog.addEventListener('close',()=>{serial++;pending=false;onAtmosphere('off');onClose()});
 return {open(rev,side){if(dialog.open)return;if(rev!==revision){branches=new Map();line=[];current=null}revision=rev;orientation=side;chosen=null;q('Board').replaceChildren();q('Intel').replaceChildren();q('Line').textContent='';q('Branches').replaceChildren();q('Status').textContent='Entering dream…';q('Selection').textContent='Opening your imagined board…';q('CouncilResponse').replaceChildren();q('PriorityStatus').textContent='';dialog.showModal();atmosphere();void explore(line)}};
}
root.SemanticDream=Object.freeze({attach});
})(window);
