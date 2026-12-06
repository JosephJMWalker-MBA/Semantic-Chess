/* Independent archived exercise board; no live move requests. */
(function(root){
'use strict';
const glyph={K:'♔',Q:'♕',R:'♖',B:'♗',N:'♘',P:'♙',k:'♚',q:'♛',r:'♜',b:'♝',n:'♞',p:'♟'};
const names={k:'king',q:'queen',r:'rook',b:'bishop',n:'knight',p:'pawn'};
function attach({dialog,request,onClose}){
 const q=id=>dialog.querySelector('#personalLab'+id),doc=dialog.ownerDocument;
 let serial=0,current=null,moments=[],selected=null,pending=false,finished=false,attempts=0,variant=0,cued=false;
 function text(parent,tag,value){const e=doc.createElement(tag);e.textContent=value;parent.append(e);return e}
 function options(select,items){select.replaceChildren();for(const [value,label] of items){const o=text(select,'option',label);o.value=value}}
 function isTransfer(){return ['transfer','mixed-transfer'].includes(q('Mode').value)}
 function lock(value){pending=value;q('Cue').hidden=q('Next').hidden=!isTransfer();q('Cue').disabled=value||!current||finished||cued;q('Next').disabled=value||!current||current.variant_count<=1;for(const id of ['Record','Moment','Mode','Move','Promotion','Submit','Reveal','Reset'])q(id).disabled=value||(['Move','Promotion','Submit','Reveal'].includes(id)&&(!current||finished))||(['Moment','Reset'].includes(id)&&!moments.length);for(const b of q('Board').querySelectorAll('button'))b.disabled=value||finished}
 function clear(){current=null;selected=null;finished=false;attempts=0;cued=false;q('Goal').textContent='';q('Context').textContent='';q('Board').replaceChildren();q('Result').replaceChildren();q('Move').value='';q('Status').textContent=''}
 function board(host,pieces,side,interactive){
  host.replaceChildren();
  for(let y=0;y<8;y++)for(let x=0;x<8;x++){
   const file=side==='black'?7-x:x,rank=side==='black'?y+1:8-y,square=String.fromCharCode(97+file)+rank,p=pieces[square];
   const b=doc.createElement(interactive?'button':'div');b.className='academy-square '+((x+y)%2?'dark':'light')+(interactive&&selected===square?' chosen':'');b.dataset.square=square;
   b.textContent=glyph[p]||'';b.setAttribute('aria-label',square+(p?' '+(p===p.toUpperCase()?'white ':'black ')+names[p.toLowerCase()]:' empty'));
   if(p)b.dataset.side=p===p.toUpperCase()?'white':'black';
   if(interactive){b.type='button';b.disabled=pending||finished;b.onclick=()=>{
    if(pending||finished)return;
    if(!selected||(p&&b.dataset.side===side)){if(p&&b.dataset.side===side){selected=square;q('Move').value='';board(host,pieces,side,true)}return}
    const origin=selected,actor=pieces[origin];
    q('Move').value=origin+square+(actor?.toLowerCase()==='p'&&(side==='white'?rank===8:rank===1)?q('Promotion').value:'');
    selected=null;board(host,pieces,side,true);q('Move').focus();
   }}
   host.append(b);
  }
 }
 function showPosition(data){current=data;selected=null;finished=false;attempts=0;q('Result').replaceChildren();q('Move').value='';
  q('Reveal').textContent=isTransfer()?'Reveal authored move':'Reveal recorded move';
  if(isTransfer()){
   q('Goal').textContent=data.mode==='transfer'?'Establish the same motif category in a separate authored position.':'Find a move establishing the hidden motif category. The source moment may be unrelated.';
   q('Context').textContent=data.side+' to move · authored position '+(data.variant+1)+' / '+data.variant_count+' · '+(data.check?'in check · ':'')+data.scope;
   q('Status').textContent='Choose a move or request a motif cue.';board(q('Board'),data.pieces,data.side,true);return;
  }
  q('Goal').textContent=(data.mode==='recall'?'Reproduce the recorded move that established: ':'Find a legal move establishing: ')+data.title+'.';
  q('Context').textContent=data.side+' to move · ply '+data.ply+' · '+(data.check?'in check · ':'')+'castling '+data.castling+' · en passant '+(data.en_passant||'none')+'. '+data.scope;
  q('Status').textContent='Choose a move on the board or enter its coordinates.';board(q('Board'),data.pieces,data.side,true);
 }
 async function send(action,move){
  const m=moments[Number(q('Moment').value)];if(!m)return;
  const token=++serial;lock(true);
  try{
   const data=await request('/api/personal-lab',{record_id:q('Record').value,action,ply:m.ply,pattern_index:m.pattern_index,mode:q('Mode').value,variant,...(move===undefined?{}:{move})});
   if(token!==serial||!dialog.open)return;
   if(action==='open'){if(data.status==='unavailable'){clear();q('Status').textContent='No independently admitted transfer position for this source.';return}showPosition(data);return}
   if(action==='cue'){cued=true;q('Goal').textContent=data.cue+' · '+data.goal;return}
   if(action==='attempt')attempts++;
   const result=q('Result');result.replaceChildren();
   if(data.status==='illegal'){q('Status').textContent='That move is not legal in this position. Attempts: '+attempts;return}
   const labels={transferred:'Target geometry established in the authored position.',recorded:'Recorded move reproduced.',related:'Related geometry established. This is not proof of equivalent strategic value.',different:'Legal alternative. '+(data.mode==='recall'?'It differs from the recorded move.':isTransfer()?'It does not establish the target geometry.':'It does not establish the selected pattern category.'),revealed:isTransfer()?'Authored move revealed.':'Recorded move revealed.'};
   q('Status').textContent=labels[data.status]+' Attempts: '+attempts+(isTransfer()?' · '+(cued?'Cue requested':data.mode==='transfer'?'Source motif known':'No explicit motif cue requested'):'');
   function outcome(title,out){
    text(result,'h4',title+' · '+out.san);const host=doc.createElement('div');host.className='personal-lab-result-board';result.append(host);board(host,out.pieces,data.side,false);
    for(const p of out.patterns||[out.pattern].filter(Boolean)){text(result,'p',p.description+' Links: '+p.edges.map(e=>e.join(' → ')).join(', '))}
   }
   if(data.attempt&&!data.reference)outcome('Your attempted position',data.attempt);
   if(data.reference)outcome(isTransfer()?'Authored reference position':'Recorded position',data.reference);
   // A related application is useful feedback, but the recorded answer stays hidden until explicit reveal.
   finished=data.status==='recorded'||data.status==='revealed'||data.status==='transferred';
   if(finished)board(q('Board'),current.pieces,current.side,true);
  }catch(e){if(token===serial&&dialog.open)q('Status').textContent=e.message}
  finally{if(token===serial)lock(false)}
 }
 async function load(){
  const token=++serial;clear();variant=0;moments=[];options(q('Moment'),[]);lock(true);
  if(!q('Record').value){q('Status').textContent='Save a completed game in the library first.';lock(false);return}
  try{
   const data=await request('/api/personal-lab',{record_id:q('Record').value,action:'list'});
   if(token!==serial||!dialog.open)return;
   moments=data.items;options(q('Moment'),moments.map((m,i)=>[String(i),'Ply '+m.ply+' · '+m.side+' · '+m.title]));
   if(moments.length){await send('open');return}
   q('Status').textContent='No supported pattern exercises in this record.';
  }catch(e){if(token===serial&&dialog.open)q('Status').textContent=e.message}
  finally{if(token===serial)lock(false)}
 }
 q('Record').onchange=load;q('Moment').onchange=q('Mode').onchange=()=>{variant=0;clear();void send('open')};q('Reset').onclick=()=>{clear();void send('open')};
 q('Next').onclick=()=>{if(!pending&&current){variant=(variant+1)%current.variant_count;clear();void send('open')}};
 q('Cue').onclick=()=>{if(!pending&&current&&!finished&&!cued)void send('cue')};
 q('Promotion').onchange=()=>{const v=q('Move').value;if(/^[a-h][1-8][a-h][18][qrbn]$/.test(v))q('Move').value=v.slice(0,4)+q('Promotion').value};
 q('Form').onsubmit=e=>{e.preventDefault();if(!pending&&!finished&&current)void send('attempt',q('Move').value.trim().toLowerCase())};
 q('Reveal').onclick=()=>{if(!pending&&!finished&&current)void send('reveal')};
 q('Close').onclick=()=>dialog.close();
 dialog.addEventListener('close',()=>{serial++;clear();moments=[];lock(false);onClose()});
 return {open(entries){clear();options(q('Record'),entries.map(e=>[e.id,e.id.slice(0,12)+' · '+e.plies+' plies · '+e.result]));dialog.showModal();void load()}};
}
root.SemanticPersonalLab=Object.freeze({attach});
})(window);
