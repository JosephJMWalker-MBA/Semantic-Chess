// Isolated, deterministic observational benchmark. No test-only code in production.
const {chromium}=require('playwright');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const base=process.env.SEMANTIC_TEST_URL,out=process.env.SEMANTIC_EVIDENCE_DIR;
function summarize(samples){
 const s=[...samples].sort((a,b)=>a-b),n=s.length;
 return {count:n,median_ms:n%2?s[(n-1)/2]:(s[n/2-1]+s[n/2])/2,p95_ms:s[Math.ceil(.95*n)-1],min_ms:s[0],max_ms:s.at(-1),samples_ms:samples};
}
(async()=>{
 const fixture=JSON.parse(fs.readFileSync(path.join(out,'fixture.json'),'utf8'));
 const browser=await chromium.launch({headless:true,args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try{
  const page=await browser.newPage({viewport:{width:1280,height:900},reducedMotion:'reduce'});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  const pixel=Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jP2sAAAAASUVORK5CYII=','base64');
  await page.route('https://flagcdn.com/**',r=>r.fulfill({status:200,contentType:'image/png',body:pixel,headers:{'Access-Control-Allow-Origin':'*'}}));
  const build=path.resolve(__dirname,'../node_modules/three/build');
  await page.route('https://cdn.jsdelivr.net/npm/three@0.185.1/build/**',r=>{
   const name=new URL(r.request().url()).pathname.split('/').pop();
   if(!/^[\w.-]+\.js$/.test(name))return r.abort();
   return r.fulfill({path:path.join(build,name),contentType:'text/javascript',headers:{'Access-Control-Allow-Origin':'*'}});
  });
  const get=async()=>await (await page.request.get(base+'/api/state')).json();
  const output={schema:1,environment:{browser:browser.version(),viewport:[1280,900],device_pixel_ratio:1,renderer:'Chromium SwiftShader software WebGL; placeholder flags; reduced motion'},workloads:{}};
  await page.goto(base);await page.locator('#board .tile').first().waitFor();
  for(const ply of [0,40,80]){
   const current=await get();
   const response=await page.request.post(base+'/api/import',{data:{revision:current.revision,record:{...fixture,moves:fixture.moves.slice(0,ply)}}});
   assert.equal(response.status(),200,await response.text());
   await page.reload();await page.locator('#board .tile').first().waitFor();
   const before=await get(),src=fixture.moves[ply].slice(0,2);
   // Synchronous DOM click dispatch, excluding network and paint. Includes
   // selection/controller work and DOM reconciliation, not physical pointer latency.
   const selection=await page.evaluate(src=>{
    const tile=document.querySelector('#board [data-square="'+src+'"]'),samples=[];
    for(let i=0;i<33;i++){const t=performance.now();tile.click();const elapsed=performance.now()-t;if(i>=3)samples.push(elapsed)}
    return samples;
   },src);
   assert.deepEqual(await get(),before);
   const moves=[];
   // One continuous 10-ply window. Timed from programmatic selection to
   // visible committed history count, using the actual HTTP controller.
   for(let i=ply;i<ply+10;i++){
    const uci=fixture.moves[i];
    assert.equal(uci.length,4,'Benchmark fixture must avoid modal promotion in these windows');
    const elapsed=await page.evaluate(async({uci,next})=>{
     const started=performance.now();
     document.querySelector('#board [data-square="'+uci.slice(0,2)+'"]').click();
     document.querySelector('#board [data-square="'+uci.slice(2,4)+'"]').click();
     await new Promise((resolve,reject)=>{
      function check(){if(document.querySelector('#activeSettings').textContent.includes(' · '+next+' plies ·'))resolve();
       else if(performance.now()-started>10000)reject(Error('Move completion timeout'));else requestAnimationFrame(check)}
      check();
     });
     return performance.now()-started;
    },{uci,next:i+1});
    assert.equal((await get()).history.at(-1).uci,uci);
    moves.push(elapsed);
   }
   output.workloads[ply]={selection_dispatch:summarize(selection),move_to_visible_commit:summarize(moves)};
  }
  await page.locator('#boardView').selectOption('3d');
  await page.waitForFunction(()=>document.querySelector('#viewStatus').textContent==='3D tabletop active',null,{timeout:25000});
  const before=await get();
  const camera=await page.evaluate(()=>{
   const samples=[],buttons=[document.querySelector('#top3d'),document.querySelector('#table3d')];
   for(let i=0;i<23;i++){const t=performance.now();buttons[i%2].click();const elapsed=performance.now()-t;if(i>=3)samples.push(elapsed)}
   return samples;
  });
  assert.deepEqual(await get(),before);
  output.workloads.webgl={camera_dispatch:summarize(camera)};
  assert.deepEqual(errors,[]);
  fs.writeFileSync(path.join(out,'browser.json'),JSON.stringify(output,null,2)+'\n');
  console.log('Browser benchmark:',JSON.stringify(Object.fromEntries(Object.entries(output.workloads).map(([k,v])=>[k,Object.fromEntries(Object.entries(v).map(([n,s])=>[n,s.median_ms]))]))));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
