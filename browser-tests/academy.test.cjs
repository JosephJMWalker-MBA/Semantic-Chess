const test=require('node:test'),assert=require('node:assert/strict');
const {order,coordinates,cleanProgress,chooseStudy,pawnGeometry,PATHWAYS,pathStudies,pathProgress,recommendStudy,modeFor}=require('../web/academy.js');
test('both board orientations are complete and arrows map to their squares',()=>{
 for(const side of ['white','black']){
  const squares=order(side);assert.equal(new Set(squares).size,64);
  squares.forEach((s,i)=>assert.deepEqual(coordinates(s,side),[i%8,Math.floor(i/8)]));
 }
 assert.equal(order('white')[0],'a8');assert.equal(order('black')[0],'h1');
});

test('mixed practice prioritizes unseen then weaker studies, excludes openings',()=>{
 const studies=[{id:'a',course:'tactics'},{id:'b',course:'tactics'},{id:'c',course:'tactics'},{id:'o',course:'opening'}];
 const p=cleanProgress({a:{completed:3,firstTry:3},b:{completed:3,firstTry:1},c:{completed:2,firstTry:4},unknown:{completed:1,firstTry:1}},studies.map(x=>x.id));
 assert.equal(Object.keys(p).length,2);
 assert.equal(chooseStudy(studies,p,new Set(),'mixed',()=>0).id,'c');
 assert.equal(chooseStudy(studies,p,new Set(['c']),'mixed',()=>0).id,'b');
 assert.equal(chooseStudy(studies,p,new Set(),'opening').id,'o');
});

test('pawn structure identifies support direction, isolation and file ownership',()=>{
 const g=pawnGeometry({d4:'P',e5:'P',a2:'P',d5:'p',e6:'p',c8:'r'});
 assert.deepEqual(g.chains,[['d4','e5'],['e6','d5']]);
 assert.deepEqual(g.isolated,['a2']);
 assert.deepEqual(g.files.find(f=>f.file==='c'),{file:'c',kind:'open'});
 assert.deepEqual(g.files.find(f=>f.file==='a'),{file:'a',kind:'black'});
 assert(!g.files.some(f=>f.file==='d'));
 assert.equal(chooseStudy([{id:'p',course:'structure'}],{},new Set(),'structure').id,'p');
});

test('calculation mode selects only exhaustive-defense studies',()=>{
 const studies=[{id:'a',course:'tactics'},{id:'b',course:'calculation'},{id:'o',course:'opening'}];
 assert.equal(chooseStudy(studies,{},new Set(),'calculation').id,'b');
 assert.equal(chooseStudy(studies,{},new Set(),'mixed',()=>0).id,'a');
});

test('strategy mode is isolated from authored and calculation courses',()=>{const studies=[{id:'a',course:'tactics'},{id:'b',course:'strategy'},{id:'c',course:'calculation'}];assert.equal(chooseStudy(studies,{},new Set(),'strategy').id,'b')});

test('decision course is distinct from single-objective strategy',()=>{const studies=[{id:'a',course:'strategy'},{id:'b',course:'decision'}];assert.equal(chooseStudy(studies,{},new Set(),'decision').id,'b')});

test('priority course is separate from paired-objective studies',()=>{const studies=[{id:'a',course:'decision'},{id:'b',course:'priority'}];assert.equal(chooseStudy(studies,{},new Set(),'priority').id,'b')});

test('investment course remains isolated',()=>{const studies=[{id:'a',course:'priority'},{id:'b',course:'investment'}];assert.equal(chooseStudy(studies,{},new Set(),'investment').id,'b')});

test('conversion course selects dedicated studies',()=>{const studies=[{id:'a',course:'investment'},{id:'b',course:'conversion'}];assert.equal(chooseStudy(studies,{},new Set(),'conversion').id,'b')});

test('endgame course remains isolated',()=>{const studies=[{id:'a',course:'conversion'},{id:'b',course:'endgame'}];assert.equal(chooseStudy(studies,{},new Set(),'endgame').id,'b')});

test('coordination course is independent',()=>{assert.equal(chooseStudy([{id:'a',course:'endgame'},{id:'b',course:'coordination'}],{},new Set(),'coordination').id,'b')});

test('pathways cover each course once, not each practice mode',()=>{
 const courses=PATHWAYS.flatMap(p=>p.courses);
 assert.equal(courses.length,11);assert.equal(new Set(courses).size,11);
 assert.equal(modeFor('tactics'),'guided');assert.equal(modeFor('endgame'),'endgame');
 const studies=courses.map(course=>({id:course,course}));
 assert.equal(PATHWAYS.flatMap(p=>pathStudies(studies,p.id)).length,studies.length);
 assert.equal(recommendStudy(studies,{},'invalid'),null);
});
test('path recommendations cross courses and distinguish completion from unassisted',()=>{
 const studies=[{id:'s',course:'structure'},{id:'o1',course:'opening'},{id:'o2',course:'opening'},{id:'d',course:'decision'}];
 const p={o1:{completed:2,firstTry:0}};
 assert.deepEqual(pathProgress(studies,p,'position'),{total:3,completed:1,unassisted:0});
 assert.equal(recommendStudy(studies,p,'position').study.id,'o2');
 assert.equal(recommendStudy(studies,p,'position','o2').study.id,'s');
 p.o2={completed:1,firstTry:1};p.s={completed:1,firstTry:1};
 assert.equal(recommendStudy(studies,p,'position').reason,'revisit');
 assert.equal(recommendStudy(studies,p,'position').study.id,'o1');
 p.o1.firstTry=1;
 assert.equal(recommendStudy(studies,p,'position').reason,'review');
 assert.equal(recommendStudy(studies,p,'position').study.id,'o1');
 assert.equal(recommendStudy(studies,p,'position','o1').study.id,'o2');
});
