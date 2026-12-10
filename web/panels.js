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
function renderPatterns(parent,observatory){
 if(!parent)return;
 parent.replaceChildren();
 if(!observatory)return;
 addText(parent,'p',observatory.reason);
 if(!observatory.items.length){if(observatory.eligible)addText(parent,'p','No supported newly established patterns were recorded.');return}
 const controls=document.createElement('div');controls.className='pattern-controls';parent.append(controls);
 const label=addText(controls,'label','Pattern '),filter=document.createElement('select');label.append(filter);
 for(const [value,title] of [['all','All patterns'],['fork','Knight forks'],['pin','Absolute pins'],['discovery','Discovered attacks'],['coordination','Friendly protection']]){
  const option=addText(filter,'option',title);option.value=value;
 }
 const momentLabel=addText(controls,'label','Moment '),select=document.createElement('select');momentLabel.append(select);
 const toggle=addText(controls,'button','Show before move');toggle.type='button';toggle.className='action';
 const details=document.createElement('div');details.className='report-block';parent.append(details);
 let entries=[],before=false;
 const ns='http://www.w3.org/2000/svg',glyph={K:'♔',Q:'♕',R:'♖',B:'♗',N:'♘',P:'♙',k:'♚',q:'♛',r:'♜',b:'♝',n:'♞',p:'♟'};
 function svg(tag,attrs){const n=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);return n}
 function center(s){return [(s.charCodeAt(0)-97)*40+20,(8-Number(s[1]))*40+20]}
 function draw(){
  details.replaceChildren();const entry=entries[Number(select.value)];toggle.disabled=!entry;
  toggle.textContent=before?'Show after move':'Show before move';
  if(!entry){addText(details,'p','No recorded moments of this type.');return}
  const {moment,pattern}=entry;
  addText(details,'h3','Ply '+moment.ply+' · '+moment.side+' · '+moment.san+' · '+pattern.title);
  addText(details,'p',pattern.description);
  addText(details,'p',(before?'Before the committed move.':'After the committed move. Links: '+pattern.edges.map(e=>e.join(' → ')).join(', ')));
  const board=svg('svg',{viewBox:'0 0 320 320',class:'pattern-board',role:'img','aria-label':(before?'Before':'After')+' ply '+moment.ply+' '+moment.san});
  const position=before?moment.before:moment.after;
  for(let y=0;y<8;y++)for(let x=0;x<8;x++){
   const s=String.fromCharCode(97+x)+(8-y),p=position[s];
   board.append(svg('rect',{x:x*40,y:y*40,width:40,height:40,fill:(x+y)%2?'#6e817d':'#d8d1bd'}));
   if(p){const t=svg('text',{x:x*40+20,y:y*40+29,'text-anchor':'middle','font-size':30,fill:p===p.toUpperCase()?'#fff':'#192129',stroke:p===p.toUpperCase()?'#192129':'#d8d1bd','stroke-width':0.4});t.textContent=glyph[p];board.append(t)}
  }
  if(!before)for(const [a,b] of pattern.edges){const [x1,y1]=center(a),[x2,y2]=center(b);board.append(svg('line',{x1,y1,x2,y2,stroke:'#d68a13','stroke-width':4,'stroke-linecap':'round',opacity:0.8}));board.append(svg('circle',{cx:x2,cy:y2,r:7,fill:'none',stroke:'#d68a13','stroke-width':3}))}
  details.append(board);
 }
 function populate(){entries=observatory.items.flatMap(moment=>moment.patterns.map((pattern,patternIndex)=>({moment,pattern,patternIndex})).filter(e=>filter.value==='all'||e.pattern.kind===filter.value));select.replaceChildren();entries.forEach(({moment,pattern,patternIndex},i)=>{const option=addText(select,'option','Ply '+moment.ply+' · '+moment.san+' · '+pattern.title);option.value=i;option.dataset.ply=moment.ply;option.dataset.kind=pattern.kind;option.dataset.patternIndex=patternIndex});select.disabled=!entries.length;before=false;draw()}
 filter.onchange=populate;select.onchange=()=>{before=false;draw()};toggle.onclick=()=>{before=!before;draw()};populate();
}
function focusPattern(parent,{ply,kind,pattern_index}){
 const [filter,moments]=parent.querySelectorAll('select');if(!filter||!moments)return;
 filter.value=kind;filter.dispatchEvent(new Event('change'));
 const option=Array.from(moments.options).find(o=>Number(o.dataset.ply)===ply&&o.dataset.kind===kind&&Number(o.dataset.patternIndex)===pattern_index);
 if(option){moments.value=option.value;moments.dispatchEvent(new Event('change'));parent.scrollIntoView({block:'nearest'})}
}
const atlasNames={coordination:'Friendly protection',fork:'Knight fork attack',discovery:'Discovered attack',restriction:'Pinning piece → restricted piece',king_line:'Restricted piece → king',capture:'Capture'};
const atlasGlyph={K:'♔',Q:'♕',R:'♖',B:'♗',N:'♘',P:'♙',k:'♚',q:'♛',r:'♜',b:'♝',n:'♞',p:'♟'};
function renderAtlas(parent,atlas,onEvidence){
 if(!atlas)return;
 const section=document.createElement('section');section.className='report-block';section.dataset.relationshipAtlas='true';parent.append(section);
 addText(section,'h3','Relationship Atlas');addText(section,'p',atlas.reason);
 const controls=document.createElement('div');controls.className='pattern-controls';section.append(controls);
 function choice(labelText,options,attr){
  const label=addText(controls,'label',labelText+' '),select=document.createElement('select');select.dataset[attr]='true';label.append(select);
  for(const [v,t] of options){const o=addText(select,'option',t);o.value=v}return select;
 }
 const character=choice('Character',atlas.characters.map(c=>[c.id,c.name+' · '+c.side+' · '+c.id]),'atlasCharacter');
 const kind=choice('Relationship',[['all','All types'],...Object.entries(atlasNames)],'atlasKind');
 const direction=choice('Direction',[['both','Both directions'],['out','As source'],['in','As target']],'atlasDirection');
 const repeat=choice('Frequency',[['all','All observations'],['recurring','Across multiple records']],'atlasFrequency');
 const body=document.createElement('div');section.append(body);
 const evidencePanel=document.createElement('div');section.append(evidencePanel);
 const ns='http://www.w3.org/2000/svg';
 function svg(tag,attrs){const n=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);return n}
 function eventView(e){
  const event=atlas.events[e.event_key];if(!event)return;
  evidencePanel.replaceChildren();
  addText(evidencePanel,'h4','Record '+event.record_id.slice(0,8)+' · ply '+event.ply+' · '+event.san);
  if(event.capture)addText(evidencePanel,'p',event.capture.actor.name+' captured '+event.capture.victim.name+' on '+event.capture.square+'.');
  if(event.promotion)addText(evidencePanel,'p',event.promotion.character.name+' changed capability from '+event.promotion.character.capability+' to '+event.promotion.capability+'.');
  const button=addText(evidencePanel,'button','Show before move');button.type='button';button.className='action';button.dataset.atlasToggle='true';
  const boardHost=document.createElement('div');evidencePanel.append(boardHost);
  let before=false;
  function draw(){
   boardHost.replaceChildren();button.textContent=before?'Show after move':'Show before move';
   const board=svg('svg',{viewBox:'0 0 320 320',class:'pattern-board',role:'img','aria-label':(before?'Before':'After')+' recorded ply '+event.ply});
   const position=before?event.before:event.after;
   for(let y=0;y<8;y++)for(let x=0;x<8;x++){
    const square=String.fromCharCode(97+x)+(8-y),p=position[square];
    board.append(svg('rect',{x:x*40,y:y*40,width:40,height:40,fill:(x+y)%2?'#6e817d':'#d8d1bd'}));
    if(p){const t=svg('text',{x:x*40+20,y:y*40+29,'text-anchor':'middle','font-size':30,fill:p===p.toUpperCase()?'#fff':'#192129',stroke:p===p.toUpperCase()?'#192129':'#d8d1bd','stroke-width':0.4});t.textContent=atlasGlyph[p];board.append(t)}
    if(square===(before?event.source:event.destination))board.append(svg('rect',{x:x*40+2,y:y*40+2,width:36,height:36,fill:'none',stroke:'#d68a13','stroke-width':3}));
   }
   boardHost.append(board);
  }
  button.onclick=()=>{before=!before;draw()};draw();evidencePanel.scrollIntoView({block:'nearest'});
 }
 function evidence(host,examples){
  for(const e of examples){const b=addText(host,'button','Record '+e.record_id.slice(0,8)+' · ply '+e.ply+' · '+e.san);b.type='button';b.className='action';
   if(e.event_key){b.dataset.atlasEvent=e.event_key;b.onclick=()=>eventView(e)}
   else{b.dataset.atlasPattern='true';b.onclick=()=>onEvidence(e)}
  }
 }
 function graph(c,links){
  const peers=new Map();
  for(const l of links){const peer=l.source.id===c.id?l.target:l.source;peers.set(peer.id,(peers.get(peer.id)||0)+l.occurrences)}
  const all=[...peers].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0])),top=all.slice(0,8);
  if(!top.length)return;
  const plot=svg('svg',{viewBox:'0 0 400 300',class:'atlas-graph',role:'img','aria-label':'Selected character and '+top.length+' observed neighbors; counts and direction in the list below'});
  const positions=top.map(([id,n],i)=>{const angle=-Math.PI/2+2*Math.PI*i/top.length;return {id,n,x:200+135*Math.cos(angle),y:150+108*Math.sin(angle)}});
  for(const p of positions)plot.append(svg('line',{x1:200,y1:150,x2:p.x,y2:p.y,stroke:'#bba26a','stroke-width':Math.min(7,1+Math.log2(p.n+1))}));
  for(const p of [{id:c.id,x:200,y:150,n:null},...positions]){
   const node=atlas.characters.find(ch=>ch.id===p.id);
   plot.append(svg('circle',{cx:p.x,cy:p.y,r:24,fill:p.id===c.id?'#bba26a':'#384659',stroke:'#e5d4ac'}));
   const glyph=svg('text',{x:p.x,y:p.y+8,'text-anchor':'middle','font-size':28,fill:p.id===c.id?'#202734':'#fff'});glyph.textContent=atlasGlyph[node.initial];plot.append(glyph);
   const caption=svg('text',{x:p.x,y:p.y+38,'text-anchor':'middle','font-size':11,fill:'#f5e9d0'});caption.textContent=node.name+' · '+node.id;plot.append(caption);
  }
  body.append(plot);
  addText(body,'p','Graph shows '+top.length+' of '+all.length+' neighbors in the displayed filter. Width represents link observations; symbols show original capabilities. Direction and observed capabilities appear below.');
  const nav=document.createElement('div');nav.className='archive-tools';body.append(nav);
  for(const p of positions){const node=atlas.characters.find(ch=>ch.id===p.id),b=addText(nav,'button','Explore '+node.name+' ('+node.id+')');b.type='button';b.className='action';b.dataset.atlasNeighbor=node.id;b.onclick=()=>{character.value=node.id;draw()}}
 }
 function draw(){
  body.replaceChildren();evidencePanel.replaceChildren();
  const c=atlas.characters.find(ch=>ch.id===character.value);
  const links=c.link_ids.map(id=>atlas.links[id]).filter(l=>(kind.value==='all'||l.kind===kind.value)&&(direction.value==='both'||(direction.value==='out'?l.source.id===c.id:l.target.id===c.id))&&(repeat.value==='all'||l.records>=2));
  addText(body,'h4',c.name+' · '+c.id+' · '+c.side);
  addText(body,'p',c.link_total+' distinct typed links · '+c.link_occurrences+' link observations in the analyzed records. '+links.length+' shown by filter from '+c.link_ids.length+' retained links.');
  if(c.link_total>c.link_ids.length)addText(body,'p','The retained links are ranked by record count then frequency; omitted links are not included in these filters or graph.');
  graph(c,links);
  if(!links.length)addText(body,'p','No retained links match this filter.');
  for(const l of links){
   const block=document.createElement('div');block.className='atlas-link';block.dataset.atlasLink=l.kind;body.append(block);
   addText(block,'strong',l.source.name+' ('+l.source.id+', '+l.source.capability+') → '+l.target.name+' ('+l.target.id+', '+l.target.capability+')');
   addText(block,'p',atlasNames[l.kind]+' · '+l.occurrences+' observations across '+l.records+' records');evidence(block,l.examples);
  }
  addText(body,'h4','Capability transformations');
  if(!c.promotions.length)addText(body,'p','No recorded promotions for this character.');
  for(const p of c.promotions){const block=document.createElement('div');block.className='atlas-link';body.append(block);addText(block,'p',c.initial+' → '+p.capability+' · '+p.occurrences+' promotions across '+p.records+' records');evidence(block,p.examples)}
 }
 character.value='d1';
 for(const control of [character,kind,direction,repeat])control.onchange=draw;
 draw();
}
function renderMemory(parent,data,total,onEvidence){
 parent.replaceChildren();
 const {coverage,patterns,relationships}=data;
 addText(parent,'h3','Pattern memory');
 addText(parent,'p',data.reason);
 addText(parent,'p',coverage.included.length+' included of '+coverage.distinct+' selected · '+total+' completed snapshots listed · '+coverage.plies+' analyzed plies. Save a completed current game to include it. Latest saved snapshots first.');
 if(coverage.excluded.length)addText(parent,'p','Excluded: '+coverage.excluded.map(e=>e.id.slice(0,8)+' · '+e.reason).join('; '));
 function evidence(block,examples){for(const e of examples){const btn=addText(block,'button','Record '+e.record_id.slice(0,8)+' · ply '+e.ply+' · '+e.san);btn.type='button';btn.className='action';btn.dataset.memoryRecord=e.record_id;btn.dataset.memoryPly=e.ply;btn.dataset.memoryIndex=e.pattern_index;btn.onclick=()=>onEvidence(e)}}
 const names={fork:'Knight forks',pin:'Absolute pins',discovery:'Discovered attacks',coordination:'New friendly protection'};
 for(const p of patterns){
  const block=document.createElement('div');block.className='report-block';parent.append(block);
  addText(block,'strong',names[p.kind]);addText(block,'p',p.occurrences+' observations · '+p.records+' / '+coverage.included.length+' records');evidence(block,p.examples);
 }
 renderAtlas(parent,data.atlas,onEvidence);
 addText(parent,'h3','Recurring character relationships');
 addText(parent,'p','Same original character IDs and capabilities, in at least two selected records. '+relationships.length+' of '+data.relationship_total+' recurring links shown.');
 for(const rel of relationships){
  const block=document.createElement('div');block.className='report-block';parent.append(block);
  addText(block,'strong',rel.source.name+' ('+rel.source.id+', '+rel.source.capability+') → '+rel.target.name+' ('+rel.target.id+', '+rel.target.capability+')');
  addText(block,'p',names[rel.kind]+' · '+rel.occurrences+' links across '+rel.records+' records');evidence(block,rel.examples);
 }
}
function renderReport({reportStatus,reportBody,rows,chart,sides,promotions,definitions,investment,studies,patterns},data){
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
 renderPatterns(patterns,data.pattern_observatory);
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
 if(!event){addText(card,'strong',semantic?'A world of thirty-two characters':'A new game');addText(card,'p',semantic?'Choose a piece to begin. Each move changes a character’s location; its identity remains.':'Choose a piece to begin.');return}
 addText(card,'strong',semantic?event.actor.name+' · '+event.san:event.san);
 addText(card,'p',semantic?event.origin+' → '+event.destination:event.uci.slice(0,2)+' → '+event.uci.slice(2,4));
 // addText's return value is not part of the presentation contract.
 card.lastElementChild.classList.add('moment-route');
 if(semantic){addText(card,'p',event.uci.slice(0,2)+' → '+event.uci.slice(2,4));card.lastElementChild.classList.add('moment-detail');}
 if(event.captured&&semantic)addText(card,'p',event.captured.name+' was captured and leaves the board.');
 if(event.promotion)addText(card,'p','Promotion: '+event.promotion+(semantic?' · identity retained':''));
 if(event.rook&&semantic)addText(card,'p',event.rook.actor.name+' also travels to '+event.rook.destination+'.');
}

root.SemanticPanels=Object.freeze({renderArchive,renderReport,renderInspector,renderJourney,renderLedger,renderMemory,focusPattern});
})(window);
