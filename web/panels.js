/* Read-only DOM presentation. No requests or mutable application state. */
(function(root){
'use strict';
function renderArchive(archiveList,archiveStatus,data,{onResume,onReport}){
 archiveList.replaceChildren();
 for(const item of data.entries){
  const row=document.createElement('div');row.className='archive-row';
  const info=document.createElement('div'),title=document.createElement('strong'),detail=document.createElement('small');
  title.textContent=(item.result==='*'?'In progress':item.result)+' · '+item.plies+' plies';
  detail.textContent=new Date(item.saved_at).toLocaleString()+' · '+(item.opponent==='stockfish'?'Stockfish / '+item.human_side:'Two players')+' · Seed '+item.seed;
  info.append(title,detail);const load=document.createElement('button');load.type='button';load.className='action';load.textContent='Resume';load.dataset.archiveId=item.id;load.onclick=()=>onResume(item.id);const reportButton=document.createElement('button');reportButton.type='button';reportButton.className='action';reportButton.textContent='Report';reportButton.dataset.reportId=item.id;reportButton.onclick=()=>onReport(item.id);const actions=document.createElement('div');actions.className='archive-tools';actions.append(reportButton,load);row.append(info,actions);archiveList.append(row);
 }
 if(!data.entries.length)archiveList.textContent='No archived games yet.';
 archiveStatus.textContent=data.entries.length+' saved snapshots'+(data.unreadable?' · '+data.unreadable+' unreadable files preserved':'');
}

function addText(parent,tag,text){const el=document.createElement(tag);el.textContent=text;parent.append(el);return el}
function drawReportChart(svg,points){svg.replaceChildren();
 const ns='http://www.w3.org/2000/svg',make=(tag,attrs)=>{const el=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))el.setAttribute(k,v);svg.append(el);return el};
 const max=Math.max(5,...points.map(p=>Math.abs(p.balance))),last=Math.max(1,points.at(-1).ply);
 const x=p=>32+552*p/last,y=v=>90-68*v/max;
 for(const v of [max,0,-max]){
  make('line',{x1:32,x2:584,y1:y(v),y2:y(v),stroke:'#556174','stroke-dasharray':v===0?'none':'3 4'});
  const label=make('text',{x:4,y:y(v)+4,fill:'#c4c6ce','font-size':10});label.textContent=(v>0?'+':'')+v;
 }
 make('polyline',{points:points.map(p=>x(p.ply)+','+y(p.balance)).join(' '),fill:'none',stroke:'#e6bd70','stroke-width':2.5,'stroke-linejoin':'round'});
 make('circle',{cx:x(points.at(-1).ply),cy:y(points.at(-1).balance),r:3,fill:'#e6bd70'});
 const start=make('text',{x:32,y:172,fill:'#c4c6ce','font-size':11});start.textContent='Start';
 const end=make('text',{x:584,y:172,fill:'#c4c6ce','font-size':11,'text-anchor':'end'});end.textContent=points.at(-1).ply+' plies';
 svg.setAttribute('aria-label','Material balance, White minus Black: starts at zero, ends at '+points.at(-1).balance+' after '+points.at(-1).ply+' plies');
}
function characterDetails(parent,p,ledger){
 addText(parent,'strong',p.name+' · '+p.capability+' · '+(p.active?'Active':'Captured'));
 addText(parent,'p',p.initial_location+' → '+p.last_location+' · '+p.journeys+' journeys · '+p.grid_units+' grid units · '+p.distinct_locations+' distinct locations (including start) · '+p.captures+' captures');
 if(ledger.metered)addText(parent,'p',p.assessed_travel_seconds+' travel + '+p.assessed_context_seconds+' context = '+p.assessed_total_seconds+' assessed game seconds · '+p.context_arrivals+' context arrivals');
 else addText(parent,'p','Standard chess: no Journey time charged.');
 if(p.promotion_at_ply!==null)addText(parent,'p','Self-actualized at ply '+p.promotion_at_ply+'; identity retained.');
 if(p.captured_at_ply!==null){
  const captor=ledger.characters.find(x=>x.id===p.captured_by_id);
  addText(parent,'p','Captured at ply '+p.captured_at_ply+' by '+(captor?.name||p.captured_by_id)+'. History retained.');
 }
}
function renderLedger(select,card,snapshot){
 const ledger=snapshot.investment_ledger;
 if(!ledger){card.textContent='Character ledger unavailable.';return}
 const key=JSON.stringify(ledger.characters.map(p=>[p.id,p.name,p.active]));
 if(select.dataset.inventory!==key){
  const prior=select.value;select.replaceChildren();
  for(const p of ledger.characters){const option=document.createElement('option');option.value=p.id;option.textContent=p.name+' · '+p.side+(p.active?'':' · captured');select.append(option)}
  if(ledger.characters.some(p=>p.id===prior))select.value=prior;
  select.dataset.inventory=key;
 }
 const draw=()=>{card.replaceChildren();const p=ledger.characters.find(x=>x.id===select.value);if(p)characterDetails(card,p,ledger)};
 select.onchange=draw;draw();
}
function renderReport({reportStatus,reportBody,rows,chart,sides,promotions,definitions,investment,studies},data){
 reportStatus.textContent=(data.result==='*'?'In progress':data.result+' · '+data.termination)+' · '+data.plies+' plies · Seed '+data.seed;
 rows.replaceChildren();
 for(const [key,label] of [['plies','Turns taken'],['journeys','Character journeys'],['characters_moved','Characters moved (of 16)'],['distinct_destinations','Distinct destinations'],['captures','Captures'],['checks','Checks delivered'],['castles','Castling moves'],['minor_developed','Original minor pieces moved (of 4)'],['active_characters','Characters remaining'],['remaining_material','Remaining material'],['promotions','Self-actualizations']]){
  const tr=document.createElement('tr'),th=addText(tr,'th',label);th.scope='row';addText(tr,'td',data.sides.white[key]);addText(tr,'td',data.sides.black[key]);rows.append(tr);
 }
 drawReportChart(chart,data.material_timeline);
 sides.replaceChildren();
 for(const name of ['white','black']){
  const metric=data.sides[name],block=document.createElement('div');block.className='report-block';
  addText(block,'h3',name==='white'?'White journeys':'Black journeys');
  addText(block,'p','Most traveled: '+(metric.most_traveled.map(p=>p.name+' ('+p.journeys+')').join(', ')||'None yet'));
  addText(block,'p','Most visited: '+(metric.destinations.slice(0,5).map(p=>p.location+' ('+p.count+')').join(', ')||'None yet'));
  sides.append(block);
 }
 promotions.replaceChildren();
 if(!data.promotions.length)addText(promotions,'p','No self-actualizations in this record.');
 for(const p of data.promotions)addText(promotions,'p','Ply '+p.ply+' · '+p.name+' in '+p.location+' → '+p.capability+' capability');
 investment.replaceChildren();
 const ledger=data.investment_ledger;
 if(ledger){
  for(const side of ['white','black']){
   const m=ledger.sides[side];
   addText(investment,'p',side+' · '+m.journeys+' journeys · '+m.grid_units+' grid units · '+m.captured_characters+' captured characters'+(ledger.metered?' · '+m.assessed_seconds+'s assessed / '+m.charged_seconds+'s charged / '+m.uncharged_seconds+'s uncharged excess · '+m.captured_assessed_seconds+'s assessed on captured characters':' · no Journey charges'));
  }
  const table=document.createElement('table');table.className='report-table';
  const header=document.createElement('tr');for(const label of ['Character','Status','Journeys','Locations','Grid units','Captures','Assessed time']){const th=addText(header,'th',label);th.scope='col'}table.append(header);
  for(const p of ledger.characters){
   const tr=document.createElement('tr');tr.dataset.characterId=p.id;
   for(const value of [p.name+' · '+p.side+' · '+p.capability,p.active?'Active':'Captured',p.journeys,p.distinct_locations,p.grid_units,p.captures,ledger.metered?p.assessed_total_seconds+'s':'—'])addText(tr,'td',value);
   table.append(tr);
  }
  investment.append(table);
 }
 studies.replaceChildren();
 const related=data.study_recommendations;
 if(related){
  addText(studies,'p',related.reason);
  for(const item of related.items){
   const row=document.createElement('div');row.className='report-block';
   addText(row,'strong',item.title);addText(row,'p','Ply '+item.ply+(item.side?' · '+item.side:'')+' · '+item.reason);
   const button=addText(row,'button','Practice related study');button.type='button';button.className='action';button.dataset.studyId=item.id;studies.append(row);
  }
 }
 definitions.replaceChildren();
 for(const definition of Object.values(data.definitions))addText(definitions,'p',definition);
 addText(definitions,'p','Report schema v'+data.version+' · Record SHA-256: '+data.record_sha256);
 reportBody.hidden=false;
}

function renderInspector(card,snapshot,{square,semantic}){
 card.replaceChildren();
 const s=snapshot.squares.find(x=>x.square===square);
 if(!s){card.textContent='Select a character or square to inspect.';return}
 const p=s.piece,profile=p?snapshot.roster.find(x=>x.id===p.id):null;
 const heading=document.createElement('div');heading.className='inspector-heading';
 if(semantic){const flag=document.createElement('img');flag.src='https://flagcdn.com/w160/'+s.code+'.png';flag.alt='';heading.append(flag)}
 addText(heading,'strong',p?p.name:s.name);card.append(heading);
 addText(card,'p',s.name+' · '+s.square+(p?' · '+p.capability:' · Unoccupied'));
 if(profile){addText(card,'p',profile.side+' allegiance · '+profile.moves+' journeys · '+profile.captures+' captures');if(p.self_actualized)addText(card,'p','★ Self-actualized');const ledger=snapshot.investment_ledger,entry=ledger?.characters.find(x=>x.id===p.id);if(entry){addText(card,'p',entry.distinct_locations+' distinct locations · '+entry.grid_units+' grid units'+(ledger.metered?' · '+entry.assessed_total_seconds+' assessed game seconds':''));}}
}
function renderJourney(card,snapshot,semantic){
 const event=snapshot.history.at(-1);card.replaceChildren();
 if(!event){card.textContent='No moves yet.';return}
 addText(card,'strong',semantic?event.actor.name+' · '+event.san:event.san);
 addText(card,'p',semantic?event.origin+' → '+event.destination:event.uci.slice(0,2)+' → '+event.uci.slice(2,4));
 if(event.captured&&semantic)addText(card,'p','Captured '+event.captured.name);
 if(event.promotion)addText(card,'p','Promotion: '+event.promotion+(semantic?' · identity retained':''));
 if(event.rook&&semantic)addText(card,'p',event.rook.actor.name+' → '+event.rook.destination);
}

root.SemanticPanels=Object.freeze({renderArchive,renderReport,renderInspector,renderJourney,renderLedger});
})(window);
