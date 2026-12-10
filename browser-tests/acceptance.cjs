const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const base=process.env.SEMANTIC_TEST_URL;
const evidence=process.env.SEMANTIC_EVIDENCE_DIR;
const mode=process.argv[2];
const conformance=require('./conformance.cjs');
const extensionFixture=require('./extension-fixture.cjs');
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try{
  const page=await browser.newPage({viewport:{width:1280,height:900},reducedMotion:'no-preference'});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  const pixel=Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jP2sAAAAASUVORK5CYII=','base64');
  await page.route('https://flagcdn.com/**',r=>r.fulfill({status:200,contentType:'image/png',body:pixel,headers:{'Access-Control-Allow-Origin':'*'}}));
  if(mode==='webgl'){
   // Use the exact package version in the production import, not a mock renderer.
   const build=path.resolve(__dirname,'../node_modules/three/build');
   await page.route('https://cdn.jsdelivr.net/npm/three@0.185.1/build/**',r=>{
    const name=new URL(r.request().url()).pathname.split('/').pop();
    if(!/^[\w.-]+\.js$/.test(name))return r.abort();
    return r.fulfill({path:path.join(build,name),contentType:'text/javascript',headers:{'Access-Control-Allow-Origin':'*'}});
   });
  }
  await page.goto(base);await page.locator('#board .tile').first().waitFor();
  const get=async()=>await (await page.request.get(base+'/api/state')).json();
  const start=await get();
  if(mode==='voice'){
   // Typed commands exercise the same parser and confirmation path as speech recognition.
   await page.locator('#boardTool').selectOption('voice');
   const dst=start.squares.find(s=>s.square==='e4');
   await page.locator('#command').fill('Eva to '+dst.name);
   await page.locator('#voiceform button').click();
   assert.equal(await page.locator('#confirm').isEnabled(),true);
   assert.deepEqual(await get(),start);
   await page.locator('#confirm').click();
   await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('black to move'));
   assert.equal((await get()).history[0].uci,'e2e4');
   await page.locator('#boardTool').selectOption('settings');
   await page.locator('#labels').selectOption('none');
   assert.equal(await page.locator('#board').evaluate(el=>el.classList.contains('no-labels')),true);
   await page.setViewportSize({width:390,height:844});
   const box=await page.locator('#board').boundingBox();assert(box.width<=390&&Math.abs(box.width-box.height)<3);
   await page.screenshot({path:path.join(evidence,'mobile-2d.png'),fullPage:true});
  }else if(mode==='webgl'){
   const cases=[];
   const verify=(snapshot,preset,name)=>conformance.check(page,snapshot,preset,name,cases);
   async function enter3d(){
    await page.locator('#layerPreset').selectOption('research');
    await page.locator('#boardView').selectOption('3d');
    await page.waitForFunction(()=>document.querySelector('#viewStatus').textContent==='3D tabletop active',null,{timeout:25000});
    await page.locator('#top3d').click();
    await page.locator('#threeCanvas').scrollIntoViewIfNeeded();
   }
   const character=id=>page.locator('#threeLabels .character[data-character-id="'+id+'"]');
   const country=square=>page.locator('#threeLabels .country[data-square="'+square+'"]');
   async function clickSquare(square){
    // The rendered overlay supplies screen coordinates, not a synthetic move.
    // A genuine browser pointer must pass through it to the canvas raycaster.
    const label=page.locator('#threeLabels .character[data-square="'+square+'"]');
    const target=await label.count()?label:country(square);
    const box=await target.boundingBox();assert(box,'Visible projected label for '+square);
    const x=box.x+box.width/2,y=box.y+box.height/2;
    await page.mouse.move(x,y);
    assert.match(await page.locator('#threeInfo').textContent(),new RegExp('(?:^| · )'+square+'(?: · |$)'),'Raycast hover must identify '+square);
    await page.mouse.click(x,y);
   }
   async function waitMove(uci,ply,turn){
    await page.waitForFunction(({ply,turn})=>document.querySelector('#activeSettings').textContent.includes(ply+' plies')&&document.querySelector('#status').textContent.includes(turn+' to move'),{ply,turn});
    const s=await get();assert.equal(s.history.length,ply);assert.equal(s.history.at(-1).uci,uci);return s;
   }
   async function move3d(uci,ply,turn){
    await clickSquare(uci.slice(0,2));await clickSquare(uci.slice(2,4));return waitMove(uci,ply,turn);
   }
   async function fixture(moves){
    const current=await get();
    const record=await (await page.request.get(base+'/api/export/json')).json();
    const response=await page.request.post(base+'/api/import',{data:{revision:current.revision,record:{...record,moves}}});
    assert.equal(response.status(),200,await response.text());
    await page.reload();await page.locator('#board .tile').first().waitFor();await enter3d();
   }
   await page.locator('#boardView').selectOption('3d');
   await page.waitForFunction(()=>document.querySelector('#viewStatus').textContent==='3D tabletop active',null,{timeout:25000});
   assert.equal(await page.locator('#threeLabels .character').count(),0);
   assert.equal(await page.locator('#threeLabels .country').count(),0);
   await page.screenshot({path:path.join(evidence,'webgl-play.png')});
   await verify(start,'play','initial-play');
   await page.locator('#boardTool').selectOption('collections');
   await page.locator('#collectionDefault').selectOption('deco');
   await page.locator('#collectionCharacter').selectOption('a2');
   await page.locator('#collectionOverride').selectOption('porcelain');
   let styles=await page.evaluate(()=>threeView.inspectAppearances());
   assert.deepEqual(styles.a2,{square:'a2',symbol:'P',collection:'porcelain',body:'#e3f1f7',trim:'#658bae',roughness:.17,metalness:.08});
   assert.deepEqual(styles.h7,{square:'h7',symbol:'p',collection:'deco',body:'#164842',trim:'#d4ae59',roughness:.26,metalness:.30});
   assert.equal(Object.values(styles).filter(x=>x.collection==='deco').length,31);
   assert.equal(await page.locator('#board [data-square="a2"] .token').getAttribute('data-collection'),'porcelain');
   await page.screenshot({path:path.join(evidence,'webgl-collector-studio.png')});
   assert.deepEqual(await get(),start);
   // The preference remains active through subsequent fixture reloads and promotion.
   await page.locator('#boardTool').selectOption('inspect');
   await page.locator('#boardTool').selectOption('settings');await page.locator('#locationStyle').selectOption('pole');
   await verify(start,'pole','initial-pole');
   await page.locator('#table3d').click();await page.screenshot({path:path.join(evidence,'webgl-flagpoles.png')});
   await page.locator('#layerPreset').selectOption('play');
   for(const preset of ['learn','classic','research']){
    await page.locator('#layerPreset').selectOption(preset);await verify(start,preset,'initial-'+preset);
   }
   await page.locator('#layerPreset').selectOption('custom');
   await page.locator('#shieldLayer').uncheck();await page.locator('#labels').selectOption('none');
   await page.locator('#flagIntensity').fill('24');await page.locator('#flagIntensity').dispatchEvent('change');
   await verify(start,'custom','initial-custom');
   assert.deepEqual(await get(),start);
   await page.locator('#boardTool').selectOption('inspect');
   await page.locator('#boardView').selectOption('2d');
   await enter3d();
   assert.equal(await page.locator('#threeLabels .character').count(),32);
   await page.screenshot({path:path.join(evidence,'webgl-before.png')});
   // Camera operations change projection but never the committed game.
   const initial=await get(),beforeZoom=await character('a2').boundingBox();
   await page.locator('#zoomIn3d').click();
   const afterZoom=await character('a2').boundingBox();assert(Math.abs(afterZoom.x-beforeZoom.x)>2);
   await page.locator('#zoomOut3d').click();
   await page.locator('#table3d').click();
   await page.screenshot({path:path.join(evidence,'webgl-tabletop.png')});
   await page.locator('#home3d').click();await page.locator('#top3d').click();
   await page.locator('#threeCanvas').scrollIntoViewIfNeeded();
   assert.deepEqual(await get(),initial);
   await clickSquare('e2');
   assert.equal((await get()).history.length,0,'Selecting a character must not commit a move');
   assert.equal(await page.locator('#board [data-square="e2"]').evaluate(el=>el.classList.contains('selected')),true);
   await clickSquare('e4');await waitMove('e2e4',1,'black');
   assert.equal(await character('e2').getAttribute('data-square'),'e4');
   await verify(await get(),'research','ordinary-move');
   await page.screenshot({path:path.join(evidence,'webgl-after.png')});
   await move3d('d7d5',2,'white');
   await move3d('e4d5',3,'black');
   assert.equal(await character('e2').getAttribute('data-square'),'d5');
   assert.equal(await character('d7').count(),0);
   assert.equal(await page.locator('#threeLabels .character').count(),31);
   const captureState=await get();await verify(captureState,'research','capture');
   await page.locator('#firstPly').click();await page.locator('#reviewNote').waitFor({state:'visible'});
   const historicalResponse=await page.request.post(base+'/api/review',{data:{revision:captureState.revision,ply:0}});
   assert.equal(historicalResponse.status(),200);await verify(await historicalResponse.json(),'research','review-initial');
   await page.locator('#livePly').click();await page.locator('#reviewNote').waitFor({state:'hidden'});
   await verify(captureState,'research','return-live');assert.deepEqual(await get(),captureState);
   await page.screenshot({path:path.join(evidence,'webgl-capture.png')});
   // Deterministically interrupt the animation at the status transition,
   // rather than depend on test-runner timing inside a 440 ms interval.
   await page.evaluate(()=>{
    window.__validationInterrupted=false;
    const status=document.querySelector('#status');
    const observer=new MutationObserver(()=>{
     if(!status.textContent.includes('is traveling'))return;
     observer.disconnect();window.__validationInterrupted=true;
     const select=document.querySelector('#boardView');
     select.value='2d';select.dispatchEvent(new Event('change',{bubbles:true}));
    });
    observer.observe(status,{childList:true,characterData:true,subtree:true});
   });
   await clickSquare('g8');await clickSquare('f6');await waitMove('g8f6',4,'white');
   assert.equal(await page.evaluate(()=>window.__validationInterrupted),true);
   await page.locator('#board [data-square="f6"] .token').waitFor({state:'visible'});
   assert.equal(await page.locator('#boardView').inputValue(),'2d');
   await enter3d();
   assert.equal(await character('g8').getAttribute('data-square'),'f6');
   // Castling: both persistent characters must land in their final squares.
   await fixture(['e2e4','e7e5','g1f3','b8c6','f1c4','g8f6']);
   await move3d('e1g1',7,'black');
   assert.equal(await character('e1').getAttribute('data-square'),'g1');
   assert.equal(await character('h1').getAttribute('data-square'),'f1');
   await verify(await get(),'research','castling');
   await page.screenshot({path:path.join(evidence,'webgl-castling.png')});
   // Promotion: choose a queen in the actual promotion prompt.
   await fixture(['a2a4','h7h5','a4a5','h5h4','a5a6','h4h3','a6b7','h3g2']);
   await clickSquare('b7');await clickSquare('a8');
   await page.locator('#promotionDialog').waitFor({state:'visible'});
   assert.equal((await get()).history.length,8);
   await page.locator('#promotionDialog [data-promote="q"]').click();
   await waitMove('b7a8q',9,'black');
   assert.equal(await character('a2').getAttribute('data-square'),'a8');
   assert.match(await character('a2').textContent(),/Alice ★/);
   assert.equal((await get()).squares.find(s=>s.square==='a8').piece.capability,'queen');
   styles=await page.evaluate(()=>threeView.inspectAppearances());
   assert.deepEqual(styles.a2,{square:'a8',symbol:'Q',collection:'porcelain',body:'#e3f1f7',trim:'#658bae',roughness:.17,metalness:.08});
   assert.equal(await page.locator('#board [data-square="a8"] .token').getAttribute('data-collection'),'porcelain');
   assert.equal(styles.a8,undefined,'captured rook removed from appearance inventory');
   await verify(await get(),'research','promotion');
   await page.screenshot({path:path.join(evidence,'webgl-promotion.png')});
   // Reduced motion still commits and synchronizes. Use a legal black move.
   await page.emulateMedia({reducedMotion:'reduce'});
   await clickSquare('e7');await clickSquare('e6');await waitMove('e7e6',10,'white');
   assert.equal(await character('e7').getAttribute('data-square'),'e6');
   await page.locator('#flip3d').click();
   await page.locator('#boardView').selectOption('2d');
   await page.locator('#board [data-square="a8"] .token').waitFor();
   assert.equal(await page.locator('#board .tile').first().getAttribute('data-square'),'h1','3D flip carries into 2D');
   const final=await get();assert.equal(final.history.length,10);
   await enter3d();
   await verify(final,'research','reentered-3d');
   await page.locator('#boardTool').selectOption('collections');await page.locator('#collectionReset').click();
   styles=await page.evaluate(()=>threeView.inspectAppearances());assert(Object.values(styles).every(x=>x.collection==='heritage'));assert.deepEqual(await get(),final);
   fs.writeFileSync(path.join(evidence,'renderer-conformance.json'),JSON.stringify({schema:3,cases},null,2)+'\n');
   const extension=await extensionFixture.exercise(page);
   fs.writeFileSync(path.join(evidence,'extension-admission.json'),JSON.stringify(extension,null,2)+'\n');
   assert.deepEqual(await get(),final);
   // Force genuine browser context loss and verify graceful fallback.
   await page.locator('#threeCanvas').evaluate(c=>{
    const gl=c.getContext('webgl2');const ext=gl?.getExtension('WEBGL_lose_context');
    if(!ext)throw Error('No WebGL context loss extension');
    ext.loseContext();
   });
   await page.waitForFunction(()=>document.querySelector('#boardView').value==='2d');
   assert.deepEqual(await get(),final);
   // Separate Journey fixture after conventional context-loss and conformance checks.
   const raw=await (await page.request.get(base+'/api/export/json')).json();
   const journeyRecord={...raw,version:2,policy:'journey-v1',moves:[],acknowledgments:[]};
   const ukraine=Object.keys(journeyRecord.layout).find(k=>journeyRecord.layout[k]==='ua');
   [journeyRecord.layout.e4,journeyRecord.layout[ukraine]]=[journeyRecord.layout[ukraine],journeyRecord.layout.e4];
   const imported=await page.request.post(base+'/api/import',{data:{revision:final.revision,record:journeyRecord}});assert.equal(imported.status(),200,await imported.text());
   await page.reload();await page.locator('#board .tile').first().waitFor();await enter3d();
   assert.equal(await page.locator('#threeLabels .context-cost').count(),2);
   assert.equal(await page.locator('#threeLabels .context-cost[data-square="e4"]').textContent(),'+15s');
   assert.equal(await page.locator('#board .context-cost').count(),2);
   const beforeJourney=await get();await clickSquare('e2');await clickSquare('e4');
   await page.locator('#journeyDialog').waitFor({state:'visible'});assert.deepEqual(await get(),beforeJourney);
   await page.locator('#journeyConfirm').click();await waitMove('e2e4',1,'black');
   assert.equal((await get()).journey.remaining.white,281);
   assert.equal(await page.locator('#threeLabels .context-cost').count(),2);
   await page.screenshot({path:path.join(evidence,'webgl-journey-context.png')});
   console.log('WebGL pointer selection, normal move, capture, interrupted journey, castling, promotion, reduced motion and context loss passed');
  }else throw Error('Unknown test mode');
  assert.deepEqual(errors,[]);
  console.log(mode+' acceptance passed');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
