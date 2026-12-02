const {chromium}=require('playwright');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true});
 try{
  const page=await browser.newPage({viewport:{width:1280,height:900}});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  // Deterministic test: external flag artwork is irrelevant to game legality.
  await page.route('https://flagcdn.com/**',route=>route.abort());
  await page.goto('http://127.0.0.1:8766');
  await page.locator('#board [data-square="e2"]').waitFor();
  assert.equal(await page.locator('#board .tile').count(),64);
  await page.locator('#board [data-square="e2"]').click();
  assert.equal(await page.locator('#board .legal').count(),2);
  await page.locator('#board [data-square="e4"]').click();
  await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('black to move'));
  await page.locator('#firstPly').click();
  await page.locator('#reviewNote').waitFor({state:'visible'});
  assert.equal(await page.locator('#board [data-square="e2"] .token').count(),1);
  assert.equal(await page.locator('#undo').isDisabled(),true);
  await page.locator('#livePly').click();
  await page.locator('#reviewNote').waitFor({state:'hidden'});
  assert.equal(await page.locator('#board [data-square="e4"] .token').count(),1);
  await page.locator('#flip2d').click();
  assert.equal(await page.locator('#board .tile').first().getAttribute('data-square'),'h1');
  await page.reload();await page.locator('#board [data-square="e4"] .token').waitFor();
  await page.locator('#undo').click();
  await page.locator('#board [data-square="e2"] .token').waitFor();
  // Use a valid test-only image to exercise the quiz, without depending on CDN uptime.
  await page.unroute('https://flagcdn.com/**');
  const pixel=Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jP2sAAAAASUVORK5CYII=','base64');
  await page.route('https://flagcdn.com/**',r=>r.fulfill({status:200,contentType:'image/png',body:pixel}));
  const before=await (await page.request.get('http://127.0.0.1:8766/api/state')).json();
  await page.locator('#flagPractice').click();
  await page.locator('#geographyDialog').waitFor({state:'visible'});
  await page.locator('#quizAnswers button:not([disabled])').first().waitFor();
  for(let i=0;i<10;i++){
   await page.locator('#quizAnswers button:not([disabled])').first().waitFor();
   const code=await page.locator('#quizFlag').evaluate(img=>img.src.split('/').at(-1).replace('.png',''));
   await page.locator('#quizAnswers button[data-code="'+code+'"]').click();
   assert.match(await page.locator('#quizFeedback').textContent(),/^Correct/);
   await page.locator('#quizNext').click();
  }
  assert.match(await page.locator('#quizFeedback').textContent(),/10 correct out of 10/);
  await page.locator('#quizClose').click();
  const after=await (await page.request.get('http://127.0.0.1:8766/api/state')).json();
  assert.deepEqual(after,before);
  await page.reload();await page.locator('#board [data-square="e2"] .token').waitFor();
  await page.locator('#flagPractice').click();
  assert.match(await page.locator('#quizTotals').textContent(),/10 \/ 64 flags practiced/);
  await page.keyboard.press('Escape');
  await page.locator('#geographyDialog').waitFor({state:'hidden'});
  // Archive a real game, replace it, then restore the exact semantic record.
  await page.locator('#board [data-square="e2"]').click();
  await page.locator('#board [data-square="e4"]').click();
  await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('black to move'));
  const saved=await (await page.request.get('http://127.0.0.1:8766/api/export/json')).json();
  await page.locator('#openArchive').click();
  await page.locator('#archiveSave').click();
  await page.locator('#archiveList button').first().waitFor();
  const uid=await page.locator('#archiveList button').first().getAttribute('data-archive-id');
  await page.locator('#archiveClose').click();
  page.on('dialog',d=>d.accept());
  await page.locator('#reset').click();
  await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('white to move'));
  await page.locator('#openArchive').click();
  await page.locator('[data-archive-id="'+uid+'"]').click();
  await page.locator('#archiveDialog').waitFor({state:'hidden'});
  assert.deepEqual(await (await page.request.get('http://127.0.0.1:8766/api/export/json')).json(),saved);
  await page.locator('#openArchive').click();
  const invalid={...saved,moves:['e2e8']};
  await page.locator('#archiveFile').setInputFiles({name:'bad.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(invalid))});
  await page.waitForFunction(()=>document.querySelector('#archiveStatus').textContent.includes('Illegal'));
  assert.deepEqual(await (await page.request.get('http://127.0.0.1:8766/api/export/json')).json(),saved);
  await page.locator('#archiveFile').setInputFiles({name:'valid.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(saved))});
  await page.locator('#archiveDialog').waitFor({state:'hidden'});
  assert.deepEqual(await (await page.request.get('http://127.0.0.1:8766/api/export/json')).json(),saved);
  assert.deepEqual(errors,[]);
  console.log('2D browser smoke passed: selection, move, review, flip, reload, undo.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
