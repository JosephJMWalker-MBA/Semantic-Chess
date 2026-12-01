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
  assert.deepEqual(errors,[]);
  console.log('2D browser smoke passed: selection, move, review, flip, reload, undo.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
