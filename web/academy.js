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
function courseFor(mode){return mode==='opening'?'opening':mode==='structure'?'structure':mode==='calculation'?'calculation':mode==='strategy'?'strategy':mode==='decision'?'decision':mode==='priority'?'priority':mode==='investment'?'investment':mode==='conversion'?'conversion':mode==='endgame'?'endgame':mode==='coordination'?'coordination':'tactics'}
// Authored conceptual invitations, not a new mastery scale or curriculum gate.
const WONDER=Object.freeze([
 Object.freeze({id:'fork-white',title:'Identity in motion',intro:'A knight remains a knight as its location changes. What new relationships can its movement establish?',reflection:'The piece changed location, not capability. Its new position connects it to different targets.'}),
 Object.freeze({id:'coordination-arabian',title:'Relationship',intro:'Discover how two different capabilities can work together.',reflection:'The rook and knight have different roles. Examine the recorded checking and supporting relationships.'}),
 Object.freeze({id:'discovery-white',title:'Potential',intro:'What becomes possible when an obstruction moves?',reflection:'The bishop moves; the rook’s existing capability reaches a new target. This is a geometric change, not a guaranteed material gain.'}),
 Object.freeze({id:'decision-outpost-guard',title:'Consequence',intro:'Can you develop one capability without surrendering an existing supporting relationship?',reflection:'Compare both stated criteria. An improvement on one objective need not satisfy another.'}),
 Object.freeze({id:'priority-knight-posts',title:'Purpose',intro:'Two destinations can serve different objectives. Choose what matters for this exercise before making a move.',reflection:'The declared priority was met under the stated local criteria; the other objective remains unmet this turn.'})
]);
const PATHWAYS=Object.freeze([
 Object.freeze({id:'foundations',title:'Tactical foundations',description:'Recognize recurring motifs and calculate every defense.',courses:Object.freeze(['tactics','calculation'])}),
 Object.freeze({id:'position',title:'Opening to strategy',description:'Connect move orders, pawn structures and positional improvement.',courses:Object.freeze(['opening','structure','strategy'])}),
 Object.freeze({id:'stewardship',title:'Stewardship and judgment',description:'Preserve relationships, choose priorities and account for expenditure.',courses:Object.freeze(['decision','priority','investment'])}),
 Object.freeze({id:'resolution',title:'Resolution',description:'Convert advantages, promote appropriately and coordinate mating techniques.',courses:Object.freeze(['conversion','endgame','coordination'])})
]);
function pathStudies(lessons,id){
 const path=PATHWAYS.find(p=>p.id===id);
 return path?path.courses.flatMap(course=>lessons.filter(x=>x.course===course)):[];
}
function pathProgress(lessons,progress,id){
 const studies=pathStudies(lessons,id);
 return {total:studies.length,completed:studies.filter(x=>progress[x.id]?.completed>0).length,
  unassisted:studies.filter(x=>progress[x.id]?.firstTry>0).length};
}
function recommendStudy(lessons,progress,id,current=null){
 const studies=pathStudies(lessons,id);
 if(!studies.length)return null;
 const unseen=studies.filter(x=>!progress[x.id]),assisted=studies.filter(x=>progress[x.id]&&!progress[x.id].firstTry);
 let pool=unseen.length?unseen:assisted.length?assisted:studies;
 const alternatives=pool.filter(x=>x.id!==current);
 if(alternatives.length)pool=alternatives;
 if(!unseen.length&&!assisted.length)pool=[...pool].sort((a,b)=>{
  const x=progress[a.id],y=progress[b.id];
  return x.firstTry/x.completed-y.firstTry/y.completed||x.completed-y.completed;
 });
 return {study:pool[0],reason:unseen.length?'unseen':assisted.length?'revisit':'review'};
}
function modeFor(course){return course==='tactics'?'guided':course}
function pawnGeometry(pieces){
 const pawns=Object.entries(pieces).filter(([,p])=>p==='P'||p==='p');
 const chains=[],isolated=[],files=[];
 for(const [square,p] of pawns){
  const file=square.charCodeAt(0)-97,rank=Number(square[1]),next=rank+(p==='P'?1:-1);
  for(const offset of [-1,1]){
   const f=file+offset;
   if(f>=0&&f<8&&next>=1&&next<=8){
    const to=String.fromCharCode(97+f)+next;
    if(pieces[to]===p)chains.push([square,to]);
   }
  }
  if(!pawns.some(([s,q])=>q===p&&Math.abs(s.charCodeAt(0)-square.charCodeAt(0))===1))isolated.push(square);
 }
 for(const file of 'abcdefgh'){
  const white=pawns.some(([s,p])=>s[0]===file&&p==='P'),black=pawns.some(([s,p])=>s[0]===file&&p==='p');
  if(!white||!black)files.push({file,kind:!white&&!black?'open':!white?'white':'black'});
 }
 return {chains,isolated,files};
}
function chooseStudy(lessons,progress,used,mode,rng=Math.random){
 const course=courseFor(mode),all=lessons.filter(x=>x.course===course);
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
 let lessons=[],lesson=null,selected=null,finished=false,pending=false,token=0,assisted=false,attempts=0,solved=0,used=new Set(),mode='guided',progress=Object.create(null),rawProgress={},step=0,position=null,clue='',trapView=false,displayPieces=null,displayArrows=[],branchNext=null,promotionMove=null,pathId='';
 try{rawProgress=JSON.parse(root.localStorage.getItem(storageKey)||'{}')}catch{}
 function svg(tag,attrs){const node=doc.createElementNS('http://www.w3.org/2000/svg',tag);for(const [k,v] of Object.entries(attrs))node.setAttribute(k,v);return node}
 // A separate read-only comparison; never change the interactive study board or progress.
 let wonder=null;
 const wonderPanel=q('academyWonder');
 function drawWonder(){
  wonderPanel.hidden=!wonder;dialog.classList.toggle('wonder-active',!!wonder);
  q('academyNext').hidden=!!wonder;
  if(!wonder){q('academyWonderStatus').textContent='';q('academyWonderReflection').textContent='';return}
  const item=WONDER[wonder.index];
  q('academyWonderStatus').textContent='Discovery '+(wonder.index+1)+' / '+WONDER.length+' · '+wonder.completed+' examined · '+wonder.skipped+' skipped';
  q('academyWonderTitle').textContent=item.title;q('academyWonderIntro').textContent=item.intro;
  q('academyWonderReflection').textContent=finished?item.reflection:'';
  q('academyWonderNext').textContent=wonder.index===WONDER.length-1?(finished?'Finish journey':'Skip and finish journey'):(finished?'Continue discovery':'Skip this discovery');
  q('academyWonderNext').disabled=pending;
 }
 function loadWonder(){
  const item=WONDER[wonder.index],target=lessons.find(x=>x.id===item.id);
  if(!target)throw Error('Guided discovery unavailable: '+item.title);
  pathId='';q('academyPath').value='';mode=modeFor(target.course);q('academyMode').value=mode;options();q('academyLesson').value=target.id;load(target.id);drawWonder();
 }
 function endWonder(){
  if(!wonder)return;
  const previous=wonder.previous;wonder=null;mode=previous.mode;pathId=previous.pathId;used=previous.used;
  q('academyMode').value=mode;q('academyPath').value=pathId;
  drawWonder();
 }
 q('academyWonderNext').onclick=()=>{
  if(!wonder||pending)return;
  if(finished)wonder.completed++;else wonder.skipped++;
  if(wonder.index===WONDER.length-1){dialog.close();return}
  wonder.index++;loadWonder();
 };
 let comparison=null,comparisonPhase='after',comparisonIndex=0;
 const comparisonPanel=q('academyDiscovery'),comparisonBoard=q('academyDiscoveryBoard'),comparisonLines=q('academyDiscoveryLines');
 function clearComparison(){
  comparison=null;comparisonPhase='after';comparisonIndex=0;comparisonPanel.hidden=true;comparisonPanel.open=false;
  comparisonBoard.replaceChildren();comparisonLines.replaceChildren();q('academyDiscoveryPatterns').replaceChildren();
  for(const id of ['academyDiscoveryCaption','academyDiscoveryDescription','academyDiscoveryEdges','academyDiscoveryScope'])q(id).textContent='';
 }
 function drawComparison(){
  if(!comparison||!comparisonPanel.open)return;
  const before=comparisonPhase==='before',pieces=comparison[comparisonPhase],pattern=comparison.patterns[comparisonIndex],side=comparison.side;
  comparisonBoard.replaceChildren();comparisonLines.replaceChildren();
  q('academyDiscoveryBefore').setAttribute('aria-pressed',String(before));q('academyDiscoveryAfter').setAttribute('aria-pressed',String(!before));
  q('academyDiscoveryCaption').textContent=(before?'Before: examine the position that preceded the move.':'After: examine the relationships established by the move.')+' · '+comparison.move.slice(0,2)+' → '+comparison.move.slice(2,4);
  const accessible=[];
  for(const square of order(side)){
   const p=pieces[square],[x,y]=coordinates(square,side),cell=doc.createElement('div');
   cell.className='academy-square '+((x+y)%2?'dark':'light');cell.dataset.square=square;cell.textContent=glyph[p]||'';cell.setAttribute('aria-hidden','true');
   if(p){cell.dataset.side=p===p.toUpperCase()?'white':'black';accessible.push(square+' '+cell.dataset.side+' '+names[p.toLowerCase()])}
   if(square===(before?comparison.move.slice(0,2):comparison.move.slice(2,4)))cell.dataset.moved='true';
   comparisonBoard.append(cell);
  }
  comparisonBoard.setAttribute('aria-label',(before?'Before':'After')+' study move. '+accessible.join('; '));
  const controls=q('academyDiscoveryPatterns');controls.replaceChildren();
  comparison.patterns.forEach((p,i)=>{const b=doc.createElement('button');b.type='button';b.className='action';b.textContent=p.title;b.dataset.patternIndex=i;b.setAttribute('aria-pressed',String(i===comparisonIndex));b.onclick=()=>{comparisonIndex=i;comparisonPhase='after';drawComparison();controls.querySelector('[data-pattern-index="'+i+'"]')?.focus({preventScroll:true})};controls.append(b)});
  q('academyDiscoveryDescription').textContent=before?'Compare the original position. The selected observation describes the completed move, not a suggested move.':pattern.description;
  q('academyDiscoveryEdges').textContent=before?'Switch to After the move to see the observed relationships.':pattern.edges.map(([a,b],i)=>a+(pattern.kind==='pin'&&i===1?' constrained to ':' → ')+b).join(' · ');
  q('academyDiscoveryScope').textContent=comparison.scope+(pattern.kind==='pin'?' Solid line: attack on intervening piece. Dashed line: restriction to king, not a direct attack.':'');
  if(before)return;
  for(const [i,[a,b]] of pattern.edges.entries()){
   const [x,y]=coordinates(a,side),[u,v]=coordinates(b,side),length=Math.hypot(u-x,v-y);
   if(!length)continue;
   const dx=(u-x)/length*.22,dy=(v-y)/length*.22;
   const restriction=pattern.kind==='pin'&&i===1;
   comparisonLines.append(svg('line',{x1:x+.5+dx,y1:y+.5+dy,x2:u+.5-dx,y2:v+.5-dy,
      stroke:pattern.kind==='coordination'?'#a5f1cf':'#ffe2a0','stroke-width':.13,'stroke-linecap':'round',
      'stroke-dasharray':restriction?'.16 .12':'none','data-edge':a+'-'+b,'data-relation':restriction?'restriction':pattern.kind==='coordination'?'protection':'attack'}));
  }
 }
 function admitComparison(data){clearComparison();if(!data||data.version!==1||!data.patterns?.length)return;comparison=data;comparisonPanel.hidden=false}
 comparisonPanel.addEventListener('toggle',()=>{if(comparisonPanel.open)drawComparison()});
 q('academyDiscoveryBefore').onclick=()=>{comparisonPhase='before';drawComparison()};
 q('academyDiscoveryAfter').onclick=()=>{comparisonPhase='after';drawComparison()};
 function render(pieces,arrows=[]){
  const focused=board.contains(doc.activeElement)?doc.activeElement.dataset.square:null;
  displayPieces=pieces;displayArrows=arrows;board.replaceChildren();overlay.replaceChildren();
  for(const square of order(lesson.side)){
   const p=pieces[square],button=doc.createElement('button'),[x,y]=coordinates(square,lesson.side);
   button.type='button';button.dataset.square=square;button.className='academy-square '+((x+y)%2?'dark':'light')+(selected===square?' chosen':'');
   button.textContent=glyph[p]||'';button.setAttribute('aria-label',square+(p?' '+(p===p.toUpperCase()?'white ':'black ')+names[p.toLowerCase()]:' empty'));
   if(p)button.dataset.side=p===p.toUpperCase()?'white':'black';
   button.disabled=finished||pending||!!branchNext||trapView||!!promotionMove||(mode==='priority'&&!q('academyPriority').value);button.onclick=()=>choose(square);board.append(button);
  }
  if(focused){const target=board.querySelector('[data-square="'+focused+'"]');if(target&&!target.disabled)target.focus({preventScroll:true})}
  if(mode==='structure'&&q('academyGeometry').value!=='off'){
   const g=pawnGeometry(pieces),kind=q('academyGeometry').value;
   if(kind==='files'){
    for(const f of g.files){
     const [x]=coordinates(f.file+'1',lesson.side);
     overlay.append(svg('rect',{x,y:0,width:1,height:8,fill:f.kind==='open'?'#e5aa32':f.kind==='white'?'#7fd5ef':'#ec91bc',opacity:.27,'data-file-kind':f.kind,'data-file':f.file}));
    }
    q('academyGeometrySummary').textContent=g.files.length?g.files.map(f=>f.file+' · '+(f.kind==='open'?'open':'half-open for '+f.kind)).join('; '):'No open or half-open files.';
   }else{
    for(const [a,b] of g.chains){
     const [x,y]=coordinates(a,lesson.side),[u,v]=coordinates(b,lesson.side);
     overlay.append(svg('line',{x1:x+.5,y1:y+.5,x2:u+.5,y2:v+.5,stroke:'#77d9e0','stroke-width':.13,'stroke-linecap':'round','data-chain':a+'-'+b}));
    }
    for(const square of g.isolated){
     const [x,y]=coordinates(square,lesson.side);
     overlay.append(svg('circle',{cx:x+.5,cy:y+.5,r:.41,fill:'none',stroke:'#ec91bc','stroke-width':.08,'data-isolated':square}));
    }
    q('academyGeometrySummary').textContent=g.chains.length+' pawn support links · '+(g.isolated.length?'isolated pawns: '+g.isolated.join(', '):'no isolated pawns');
   }
  }else q('academyGeometrySummary').textContent='';
  if(mode==='investment')for(const square of lesson.investment?.context_squares||[]){
   const [x,y]=coordinates(square,lesson.side);
   overlay.append(svg('rect',{x:x+.04,y:y+.04,width:.92,height:.92,fill:'none',stroke:'#e5aa32','stroke-width':.08,'data-context-square':square}));
  }
  const defs=svg('defs',{}),marker=svg('marker',{id:'academyArrowHead',viewBox:'0 0 10 10',refX:8,refY:5,markerWidth:5,markerHeight:5,orient:'auto-start-reverse'});
  marker.append(svg('path',{d:'M0 0L10 5L0 10Z',fill:'#e5aa32'}));defs.append(marker);overlay.append(defs);
  for(const [a,b] of arrows){const [x,y]=coordinates(a,lesson.side),[u,v]=coordinates(b,lesson.side);
   overlay.append(svg('line',{x1:x+.5,y1:y+.5,x2:u+.5,y2:v+.5,stroke:'#e5aa32','stroke-width':.10,'stroke-linecap':'round','marker-end':'url(#academyArrowHead)'}))}
 }
 function drawInvestment(info,report){
  const panel=q('academyInvestment');panel.replaceChildren();
  if(!info)return;
  const p=doc.createElement('p');p.textContent='Study budget: '+info.budget+' game seconds · '+info.policy+' · quotes only; no live time charged.';panel.append(p);
  if(info.preserve){const guard=doc.createElement('p');guard.textContent='Required: retain rook protection of a2.';panel.append(guard)}
  if(info.briefing){
   const note=doc.createElement('p');note.textContent='c1: Ukraine · +15 context seconds; c3: Canada · no surcharge in this frozen study map. Unlisted does not mean peaceful. Dated context: '+info.briefing.as_of+'. '+info.briefing.text+' ';
   const link=doc.createElement('a');link.href=info.briefing.source_url;link.target='_blank';link.rel='noopener noreferrer';link.textContent=info.briefing.source_title;note.append(link);panel.append(note);
  }
  if(!report)return;
  const r=report.attempt,qv=r.quote;
  const summary=doc.createElement('p');summary.textContent=r.san+': '+qv.travel_seconds+' travel + '+qv.context_seconds+' context = '+qv.total_seconds+' game seconds. '+(report.met?'Objective and minimum feasible cost met.':'Attempt not accepted; original board retained.');
  panel.append(summary);
  const status=doc.createElement('p');status.textContent='Rook pressure: '+(r.objective_met?'met':'not met')+' · preservation: '+(!report.preserve?'not required':r.preservation_met?'met':'not met')+' · budget: '+(r.within_budget?'within':'exceeded');panel.append(status);
  if(report.comparison){
   const table=doc.createElement('table');table.className='investment-comparison';
   const header=doc.createElement('tr');for(const label of ['Move','Travel','Context','Total','Guard','Budget']){const cell=doc.createElement('th');cell.textContent=label;header.append(cell)}table.append(header);
   for(const v of report.comparison){const tr=doc.createElement('tr');tr.dataset.move=v.move;const cost=v.quote;for(const value of [v.san,cost.travel_seconds,cost.context_seconds,cost.total_seconds,report.preserve?(v.preservation_met?'kept':'lost'):'—',v.within_budget?'within':'over']){const td=doc.createElement('td');td.textContent=value;tr.append(td)}table.append(tr)}
   panel.append(table);
  }
 }
 function drawConversion(info,report){
  const panel=q('academyConversion');panel.replaceChildren();if(!info)return;
  const initial=doc.createElement('p');initial.textContent=info.pieces_before+' pieces on the board · mate in one · minimize captures only among mating moves.';panel.append(initial);
  if(!report)return;
  const r=report.attempt;
  const outcome=doc.createElement('p');outcome.textContent=r.san+' · '+(r.checkmate?'Checkmate':r.stalemate?'Stalemate':r.check?'Check, not mate':'Not checkmate')+' · '+r.legal_replies+' legal replies';panel.append(outcome);
  const count=doc.createElement('p');count.textContent='Pieces: '+r.pieces_before+' → '+r.pieces_after+' · captures: '+r.capture+(report.met?' · objective met':' · attempted position only; original board retained');panel.append(count);
  if(report.met){const p=doc.createElement('p');p.textContent='Minimum necessary captures: '+report.minimum_captures+' · equally qualifying moves: '+report.equivalent_mates.join(', ');panel.append(p)}
 }
 function drawCoordination(info,report){
  const panel=q('academyCoordination');panel.replaceChildren();if(!info)return;
  const p=doc.createElement('p');p.textContent=info.defenses?'Complete all '+info.defenses+' legal defenses to the prescribed first move.':'Coordinate the specified pieces to deliver mate.';panel.append(p);
  if(!report)return;
  const add=value=>{const line=doc.createElement('p');line.textContent=value;panel.append(line)};
  const describe=items=>items.map(x=>x.piece+' '+x.square).join(', ');
  if(report.branch_total)add('Defenses completed: '+report.branch_done+' / '+report.branch_total);
  if(report.checkers){
   for(const c of report.checkers)add('Checking '+c.piece+' '+c.square+' · geometric support: '+(describe(c.support)||'none'));
   for(const s of report.adjacent)add(s.square+' · '+(s.occupied_by_defender?'occupied by defending side; ':'')+(describe(s.attackers)||'no geometric attacker on final board'));
   add('Legal replies: '+report.legal_replies+' · attacks shown on the final board, not hypothetical king-move legality.');
  }
 }
 function drawCriteria(criteria){
  const container=q('academyCriteria');container.replaceChildren();
  for(const c of criteria){
   const line=doc.createElement('p');line.className='decision-criterion';
   const compare=c.comparator==='at-most'?'≤':'≥',before=c.before==null?'':c.before+(c.after==null?' initially':' → ');
   line.textContent=(c.selected?'Declared · ':'')+c.label+': '+before+(c.after==null?'':c.after)+' · target '+compare+' '+c.threshold+(c.met==null?'':c.met?' · Met':' · Not met');
   if(c.met!=null)line.dataset.met=String(c.met);
   container.append(line);
  }
 }
 function drawPathways(){
  const panel=q('academyPathways');panel.replaceChildren();
  for(const path of PATHWAYS){
   const p=pathProgress(lessons,progress,path.id),row=doc.createElement('div');row.className='academy-path';row.dataset.path=path.id;
   const button=doc.createElement('button');button.type='button';button.className='action';button.textContent=path.title;button.setAttribute('aria-pressed',String(pathId===path.id));button.disabled=!p.total;
   button.onclick=()=>{pathId=path.id;q('academyPath').value=pathId;nextPath(null);q('academyPathOverview').open=false};
   const detail=doc.createElement('small');detail.textContent=path.description+' '+p.completed+'/'+p.total+' completed · '+p.unassisted+' with first-try unassisted completion.';
   const meter=doc.createElement('progress');meter.max=p.total||1;meter.value=p.completed;meter.setAttribute('aria-label',path.title+' completed studies');
   row.append(button,detail,meter);panel.append(row);
  }
  const active=PATHWAYS.find(p=>p.id===pathId);
  q('academyPathStatus').textContent=active?active.title+' · '+pathProgress(lessons,progress,pathId).completed+'/'+pathProgress(lessons,progress,pathId).total+' completed':'Free practice · choose any mode.';
  const rec=active?recommendStudy(lessons,progress,pathId,lesson?.id):null;
  q('academyNext').textContent=active?'Next in pathway':'Next study';
  q('academyRecommendation').textContent=rec?({unseen:'Next: an unvisited study',revisit:'Next: revisit a study without first-try unassisted completion',review:'Next: review a previously completed study'})[rec.reason]+' · '+rec.study.title:'';
 }
 function nextPath(current){
  const rec=recommendStudy(lessons,progress,pathId,current);
  if(!rec)return;
  mode=modeFor(rec.study.course);q('academyMode').value=mode;options();
  q('academyLesson').value=rec.study.id;load(rec.study.id);
 }
 function updateTotals(){q('academyTotals').textContent=solved+' first-try, unassisted solutions / '+attempts+' completed studies · this session';const values=Object.values(progress);q('academyLifetime').textContent=values.length+' / '+lessons.length+' distinct studies completed · '+values.reduce((n,p)=>n+p.firstTry,0)+' first-try unassisted completions across visits';drawPathways();}
 function record(id,first){const p=progress[id]||{completed:0,firstTry:0};if(p.completed<1000000){p.completed++;if(first)p.firstTry++;progress[id]=p}try{root.localStorage.setItem(storageKey,JSON.stringify(progress));q('academyStorage').textContent='Progress saved in this browser.'}catch{q('academyStorage').textContent='Storage unavailable; progress stays in this tab.'}}
 function load(id){
  lesson=lessons.find(x=>x.id===id);if(!lesson)return;
  clearComparison();
  q('academyStudySource').hidden=true;q('academyStudySource').textContent='';
  token++;promotionMove=null;q('academyPromotion').hidden=true;selected=null;finished=false;pending=false;assisted=false;let mistakes=0;lesson={...lesson,mistakes};step=0;position=lesson.pieces;clue=lesson.hint;trapView=false;branchNext=null;q('academyRetry').hidden=true;q('academyNextDefense').hidden=true;
  q('academyTitle').textContent=mode==='mixed'?'Recognize the pattern':lesson.title;
  q('academyGoal').textContent=lesson.side[0].toUpperCase()+lesson.side.slice(1)+' to move. '+(mode==='mixed'?'Find the intended tactical motif.':lesson.goal);
  q('academyPrefix').textContent=lesson.prefix_san.length?'Move order: '+lesson.prefix_san.join(' '):'';
  q('academyStructureTools').hidden=mode!=='structure';
  q('academyObjective').hidden=mode!=='strategy';
  q('academyCriteria').hidden=mode!=='decision'&&mode!=='priority';
  q('academyInvestment').hidden=mode!=='investment';drawInvestment(lesson.investment);
  q('academyConversion').hidden=mode!=='conversion';drawConversion(lesson.conversion);
  q('academyCoordination').hidden=mode!=='coordination';drawCoordination(lesson.coordination);
  q('academyEndgame').hidden=mode!=='endgame';q('academyEndgame').textContent=lesson.endgame?'Bounded objective · up to '+lesson.endgame.horizon+' learner moves. Promotion choices are explicit.':'';
  q('academyPriorityTools').hidden=mode!=='priority';
  q('academyPriority').replaceChildren(new Option('Choose a priority',''));
  for(const p of lesson.priorities||[])q('academyPriority').add(new Option(p.label,p.id));
  q('academyPriority').disabled=false;
  q('academyPriorityReport').textContent='';
  q('academyReconsider').hidden=true;
  drawCriteria(lesson.criteria||[]);
  q('academyObjective').textContent=lesson.objective_label?lesson.objective_label+': '+lesson.objective_before+' initially · target ≥ '+lesson.objective_threshold+'. Any legal quiet move meeting the objective counts.':'';
  q('academyGeometry').value='off';
  q('academyTransposition').textContent=lesson.paths?.length>1?'Alternate move order: '+lesson.paths[1].join(' ')+' · Same piece placement, side to move, castling and legal en passant.':'';
  q('academyTransposition').hidden=!(lesson.paths?.length>1);
  q('academyFeedback').textContent='Select a piece, then its destination.';
  q('academyHint').disabled=false;q('academyReveal').disabled=mode==='priority';q('academyNext').disabled=false;
  q('academyStep').textContent='Decision 1 / '+lesson.step_count;render(position);updateTotals();drawWonder();
 }
 function next(){
  if(pathId){nextPath(lesson?.id);return}
  const course=courseFor(mode);
  if(!lessons.some(x=>x.course===course&&!used.has(x.id)))used.clear();
  const candidate=chooseStudy(lessons,progress,used,mode);
  if(candidate){q('academyLesson').value=candidate.id;load(candidate.id)}
 }
 async function submit(move,reveal){
  if(!lesson||pending||finished||trapView||branchNext||promotionMove)return;
  const priority=mode==='priority'?q('academyPriority').value:null;
  if(mode==='priority'&&!priority)return;
  if(mode==='priority')q('academyPriority').disabled=true;
  const current=++token;pending=true;drawWonder();render(position);q('academyReveal').disabled=true;let resultArrows=[];
  try{
   const response=await fetch('/api/academy/attempt',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:lesson.id,move,reveal,step,priority})});
   const result=await response.json();if(current!==token||!dialog.open)return;
   if(!response.ok)throw Error(result.error||'Study unavailable');
   if(result.coordination_report)drawCoordination(lesson.coordination,result.coordination_report);
   if(result.endgame_report){const r=result.endgame_report;q('academyEndgame').textContent=(r.promotion?'Promotion: '+r.promotion+' · ':'')+(r.stalemate?'Stalemate':r.insufficient_material?'Insufficient material':r.met?'Objective met':'Objective not met')+' · '+r.legal_replies+' opposing legal replies.';}
   if(result.conversion_report)drawConversion(lesson.conversion,result.conversion_report);
   if(result.investment_report)drawInvestment(lesson.investment,result.investment_report);
   if(result.decision){drawCriteria(result.decision.criteria);}
   if(result.priority_report){const p=result.priority_report;drawCriteria(p.criteria);q('academyPriorityReport').textContent=p.dominated===true?'A different eligible move improves at least one objective without sacrificing the other.':p.dominated===false?'Not dominated among eligible moves on these two local criteria.':'Not an eligible candidate.';q('academyReconsider').hidden=false;}
   if(result.objective){const o=result.objective;q('academyObjective').textContent=o.label+': '+o.before+' → '+o.after+' · target ≥ '+o.threshold+' · '+(o.met?'Objective met': 'Objective not met (attempt only; board unchanged)');}
   if(result.status==='continue'){
    step=result.next_step;position=result.pieces;clue=result.next_hint;selected=null;resultArrows=result.arrows;
    q('academyStep').textContent='Decision '+(step+1)+' / '+lesson.step_count;
    q('academyFeedback').textContent=result.san+(result.reply_san?' · '+result.reply_san:'')+' — '+result.explanation+' Your move.';
   }else if(result.status==='branch-complete'){
    branchNext=result;selected=null;q('academyHint').disabled=true;q('academyNextDefense').hidden=false;
    q('academyStep').textContent='Defense '+result.branch_done+' / '+result.branch_total+' solved';
    q('academyFeedback').textContent=result.san+' — '+result.explanation;
    render(result.pieces,result.arrows);
   }else if(result.status==='trap'){
    lesson.mistakes++;trapView=true;selected=null;q('academyRetry').hidden=false;q('academyHint').disabled=true;
    q('academyFeedback').textContent=result.line.join(' · ')+' — '+result.message;
    render(result.refutation_pieces);
   }else if(result.status==='solved'||result.status==='revealed'){
    finished=true;used.add(lesson.id);attempts++;const first=!assisted&&!lesson.mistakes&&result.status==='solved';if(first)solved++;record(lesson.id,first);
    q('academyTitle').textContent=result.title;q('academyFeedback').textContent=result.san+' — '+result.explanation;q('academyStep').textContent='Study complete';
    selected=null;q('academyHint').disabled=true;render(result.pieces,result.arrows);admitComparison(result.relationship_study);updateTotals();
   }else{lesson.mistakes++;selected=null;q('academyFeedback').textContent=result.message}
  }catch(e){if(current===token)q('academyFeedback').textContent=e.message}
  finally{if(current===token){pending=false;if(!finished&&!trapView&&!branchNext){q('academyReveal').disabled=false;render(position,resultArrows)}drawWonder()}}
 }
 function choose(square){
  if(pending||finished||trapView||branchNext||promotionMove||!lesson||(mode==='priority'&&!q('academyPriority').value))return;
  const p=position[square],own=p&&(p===p.toUpperCase())===(lesson.side==='white');
  if(own){selected=selected===square?null:square;render(position);return}
  if(selected){const mover=position[selected];if((mover==='P'&&square[1]==='8')||(mover==='p'&&square[1]==='1')){promotionMove=selected+square;q('academyPromotion').hidden=false;q('academyReveal').disabled=true;render(position);return}void submit(selected+square,false);}
 }
 for(const button of q('academyPromotion').querySelectorAll('[data-promote]'))button.onclick=()=>{
  if(!promotionMove||pending||finished)return;
  const move=promotionMove+button.dataset.promote;promotionMove=null;q('academyPromotion').hidden=true;void submit(move,false);
 };
 q('academyCancelPromotion').onclick=()=>{if(!promotionMove)return;promotionMove=null;selected=null;q('academyPromotion').hidden=true;q('academyReveal').disabled=false;render(position)};
 q('academyPriority').onchange=()=>{if(mode!=='priority'||!lesson||pending||finished)return;selected=null;q('academyReveal').disabled=!q('academyPriority').value;render(position)};
 q('academyReconsider').onclick=()=>{if(mode==='priority'&&lesson&&!pending)load(lesson.id)};
 q('academyGeometry').onchange=()=>{if(displayPieces&&lesson){if(!finished&&q('academyGeometry').value!=='off')assisted=true;render(displayPieces,displayArrows)}};
 q('academyHint').onclick=()=>{if(!lesson||finished)return;assisted=true;q('academyFeedback').textContent=clue};
 q('academyReveal').onclick=()=>{assisted=true;void submit(null,true)};
 q('academyRetry').onclick=()=>{if(!trapView)return;trapView=false;q('academyRetry').hidden=true;q('academyReveal').disabled=false;q('academyHint').disabled=false;q('academyFeedback').textContent='Try again from the original decision.';render(position)};
 q('academyNextDefense').onclick=()=>{
  if(!branchNext||pending||!lesson)return;
  const result=branchNext;branchNext=null;if(lesson.coordination)drawCoordination(lesson.coordination,{branch_done:result.branch_done,branch_total:result.branch_total});step=result.next_step;position=result.next_pieces;clue=result.next_hint;selected=null;
  q('academyNextDefense').hidden=true;q('academyHint').disabled=false;q('academyReveal').disabled=false;
  q('academyStep').textContent='Decision '+(step+1)+' / '+lesson.step_count;
  q('academyFeedback').textContent='Return to the quiet key. Other defense: '+result.next_reply_san+'. Your move.';
  render(position);
 };
 q('academyNext').onclick=next;
 q('academyLesson').onchange=()=>load(q('academyLesson').value);
 function options(){
  const select=q('academyLesson'),course=courseFor(mode);
  select.replaceChildren();for(const x of lessons.filter(x=>x.course===course))select.add(new Option(x.title+' · '+x.side,x.id));
  select.disabled=mode==='mixed';q('academyLessonLabel').hidden=mode==='mixed';
 }
 q('academyMode').onchange=()=>{pathId='';q('academyPath').value='';mode=q('academyMode').value;used.clear();options();next()};
 q('academyPath').onchange=()=>{pathId=q('academyPath').value;used.clear();if(pathId)nextPath(null);else drawPathways()};
 q('academyResetProgress').onclick=()=>{if(!root.confirm('Clear all local Academy practice progress?'))return;progress=Object.create(null);rawProgress={};try{root.localStorage.removeItem(storageKey)}catch{};updateTotals()};
 q('academyClose').onclick=()=>dialog.close();
 dialog.addEventListener('close',()=>{token++;pending=false;clearComparison();endWonder()});
 return {async open({studyId=null,source='',guidedWonder=false}={}){
  if(!canOpen()||dialog.open)return;
  clearComparison();endWonder();
  q('academyStudySource').hidden=true;q('academyStudySource').textContent='';
  lesson=null;position=null;selected=null;board.replaceChildren();overlay.replaceChildren();q('academyTitle').textContent='Pattern practice';q('academyGoal').textContent='';q('academyPrefix').textContent='';q('academyStep').textContent='';
  for(const id of ['academyHint','academyReveal','academyNext','academyMode','academyLesson','academyPath'])q(id).disabled=true;
  q('academyPathways').replaceChildren();q('academyPathStatus').textContent='Loading curriculum…';q('academyRecommendation').textContent='';
  q('academyRetry').hidden=true;q('academyNextDefense').hidden=true;branchNext=null;q('academyStructureTools').hidden=true;q('academyObjective').hidden=true;q('academyCriteria').hidden=true;q('academyCriteria').replaceChildren();q('academyInvestment').hidden=true;q('academyInvestment').replaceChildren();q('academyConversion').hidden=true;q('academyConversion').replaceChildren();q('academyCoordination').hidden=true;q('academyCoordination').replaceChildren();q('academyEndgame').hidden=true;q('academyEndgame').textContent='';promotionMove=null;q('academyPromotion').hidden=true;q('academyPriorityTools').hidden=true;q('academyPriorityReport').textContent='';q('academyReconsider').hidden=true;q('academyGeometrySummary').textContent='';q('academyTransposition').hidden=true;displayPieces=null;displayArrows=[];dialog.showModal();q('academyFeedback').textContent='Loading studies…';
  const current=++token;
  try{
   const response=await fetch('/api/academy');const result=await response.json();if(!response.ok)throw Error(result.error||'Academy unavailable');if(token!==current||!dialog.open)return;
   lessons=result;progress=cleanProgress({...rawProgress,...progress},lessons.map(x=>x.id));rawProgress={};q('academyMode').disabled=false;q('academyPath').disabled=false;q('academyPath').value=pathId;options();
   if(guidedWonder){
    if(!WONDER.every(item=>lessons.some(x=>x.id===item.id)))throw Error('Guided discovery is unavailable. Return to the game or choose a practice mode.');
    wonder={index:0,completed:0,skipped:0,previous:{mode,pathId,used:new Set(used)}};used.clear();loadWonder();
   }else if(studyId){
    const target=lessons.find(x=>x.id===studyId);
    if(!target)throw Error('Related study unavailable. Choose a practice mode.');
    pathId='';q('academyPath').value='';mode=modeFor(target.course);q('academyMode').value=mode;options();q('academyLesson').value=target.id;load(target.id);
    q('academyStudySource').textContent=source;q('academyStudySource').hidden=!source;
   }else next();
  }catch(e){if(token===current)q('academyFeedback').textContent=e.message}
 }};
}
const api=Object.freeze({order,coordinates,cleanProgress,chooseStudy,pawnGeometry,courseFor,PATHWAYS,pathStudies,pathProgress,recommendStudy,modeFor,attach});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticAcademy=api;
})(typeof window!=='undefined'?window:globalThis);
