const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const base=process.env.SEMANTIC_TEST_URL;
const evidence=process.env.SEMANTIC_EVIDENCE_DIR;
const mode=process.argv[2];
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
   const dst=start.squares.find(s=>s.square==='e4');
   await page.locator('#command').fill('Eva to '+dst.name);
   await page.locator('#voiceform button').click();
   assert.equal(await page.locator('#confirm').isEnabled(),true);
   assert.deepEqual(await get(),start);
   await page.locator('#confirm').click();
   await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('black to move'));
   assert.equal((await get()).history[0].uci,'e2e4');
   await page.locator('#labels').selectOption('none');
   assert.equal(await page.locator('#board').evaluate(el=>el.classList.contains('no-labels')),true);
   await page.setViewportSize({width:390,height:844});
   const box=await page.locator('#board').boundingBox();assert(box.width<=390&&Math.abs(box.width-box.height)<3);
   await page.screenshot({path:path.join(evidence,'mobile-2d.png'),fullPage:true});
  }else if(mode==='webgl'){
   await page.locator('#boardView').selectOption('3d');
   await page.waitForFunction(()=>document.querySelector('#viewStatus').textContent==='3D tabletop active',null,{timeout:25000});
   assert.equal(await page.locator('#threeLabels .character').count(),32);
   await page.locator('#top3d').click();
   await page.screenshot({path:path.join(evidence,'webgl-before.png')});
   // Move via the shared command controller while the actual 3D view is active.
   await page.locator('#command').fill('Eva to e4');await page.locator('#voiceform button').click();
   await page.locator('#confirm').click();
   await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('black to move'));
   assert.equal((await get()).history[0].uci,'e2e4');
   assert.equal(await page.locator('#threeLabels .character').count(),32);
   await page.screenshot({path:path.join(evidence,'webgl-after.png')});
   await page.locator('#flip3d').click();
   await page.locator('#boardView').selectOption('2d');
   await page.locator('#board [data-square="e4"] .token').waitFor();
   assert.equal((await get()).history.length,1);
   // Force genuine browser context loss and verify graceful fallback.
   await page.locator('#boardView').selectOption('3d');
   await page.waitForFunction(()=>document.querySelector('#viewStatus').textContent==='3D tabletop active');
   await page.locator('#threeCanvas').evaluate(c=>{
    const gl=c.getContext('webgl2');const ext=gl?.getExtension('WEBGL_lose_context');
    if(!ext)throw Error('No WebGL context loss extension');
    ext.loseContext();
   });
   await page.waitForFunction(()=>document.querySelector('#boardView').value==='2d');
   assert.equal((await get()).history.length,1);
  }else throw Error('Unknown test mode');
  assert.deepEqual(errors,[]);
  console.log(mode+' acceptance passed');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
