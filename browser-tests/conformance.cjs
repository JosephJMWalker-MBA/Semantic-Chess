/* Independent expected inventory: does not call SemanticProjection or reuse its registry.
   Uses actual DOM and scene inventory after artwork has settled. */
const assert=require('node:assert/strict');
const policies={
 play:{semantic:true,flags:'subdued',shields:true,characters:'none',countries:'none',coordinates:false,intensity:36},
 learn:{semantic:true,flags:'all',shields:true,characters:'hover',countries:'hover',coordinates:false,intensity:58},
 research:{semantic:true,flags:'all',shields:true,characters:'always',countries:'always',coordinates:true,intensity:58},
 classic:{semantic:false,flags:'none',shields:false,characters:'none',countries:'none',coordinates:true,intensity:58},
 pole:{semantic:true,flags:'subdued',shields:true,characters:'none',countries:'none',coordinates:false,intensity:36,style:'pole'},
 custom:{semantic:true,flags:'all',shields:false,characters:'always',countries:'none',coordinates:true,intensity:24}
};
function expected(snapshot,preset){
 const p=policies[preset];assert(p);
 return Object.fromEntries(snapshot.squares.map(s=>{
  const piece=s.piece;
  return [s.square,{
   plate:p.semantic&&(p.flags==='all'||p.flags==='subdued'||p.flags==='occupied'&&piece)?{code:s.code,opacity:p.flags==='subdued'&&!piece?Math.min(.2,p.intensity/100):p.intensity/100,style:p.style||'plate'}:null,
   piece:piece?{id:piece.id,symbol:piece.symbol,atSquare:true}:null,
   shield:p.semantic&&p.shields&&piece?{code:s.code,artwork:true,attached:true}:null,
   character:p.semantic&&piece&&p.characters!=='none'?{text:piece.name+(piece.self_actualized?' ★':''),visibility:p.characters,id:piece.id}:null,
   country:p.semantic&&p.countries!=='none'?{text:s.name,visibility:p.countries}:null,
   coordinate:p.coordinates?{text:s.square,visibility:'always'}:null
  }];
 }));
}
async function check(page,snapshot,preset,caseName,evidence){
 const want=expected(snapshot,preset);
 // Inspect the hidden 2D board too: computed opacity and data attributes
 // do not depend on camera or board visibility.
 const dom=await page.evaluate(()=>Object.fromEntries([...document.querySelectorAll('#board .tile')].map(tile=>{
  const plate=tile.querySelector('.tile-flag'),piece=tile.querySelector('.token'),shield=tile.querySelector('.piece-shield'),name=tile.querySelector('.name'),country=tile.querySelector('.place:not([hidden])'),coord=tile.querySelector('.coordinate');
  const codeFromStyle=el=>el.style.backgroundImage.match(/\/w320\/([a-z-]+)\.png/)?.[1]??null;
  return [tile.dataset.square,{
   plate:plate?{code:codeFromStyle(plate),opacity:Number(getComputedStyle(plate).opacity),style:plate.classList.contains('pole')?'pole':'plate'}:null,
   piece:piece?{id:piece.dataset.characterId,symbol:piece.dataset.symbol,atSquare:piece.parentElement===tile}:null,
   shield:shield?{code:codeFromStyle(shield.firstElementChild),artwork:!!shield.firstElementChild.style.backgroundImage,attached:shield.parentElement===piece}:null,
   character:name?{text:name.textContent,visibility:name.dataset.visibility,id:name.dataset.characterId}:null,
   country:country?{text:country.textContent,visibility:country.dataset.visibility}:null,
   coordinate:coord?{text:coord.textContent,visibility:'always'}:null
  }];
 })));
 assert.deepEqual(dom,want,caseName+' 2D DOM inventory');
 // Texture arrival is asynchronous. Wait only for expected active artwork
 // to finish, then compare full scene inventory; absent or incorrect maps fail.
 const counts=Object.fromEntries(['plate','shield','character','country','coordinate'].map(k=>[k,Object.values(want).filter(s=>s[k]).length]));
 await page.waitForFunction(({plates,shields})=>{
  const scene=threeView?.inspectScene();if(!scene)return false;
  const rows=Object.values(scene);
  return rows.filter(s=>s.plate?.code).length===plates&&rows.filter(s=>s.shield?.artwork&&s.shield.code).length===shields;
 },{plates:counts.plate,shields:counts.shield},{timeout:15000});
 const scene=await page.evaluate(()=>threeView.inspectScene());
 assert.deepEqual(scene,want,caseName+' 3D scene inventory');
 const record={version:1,seed:snapshot.seed,opponent:snapshot.opponent,difficulty:snapshot.difficulty,human_side:snapshot.human_side,
  layout:Object.fromEntries(snapshot.squares.map(s=>[s.square,s.code])),moves:snapshot.history.map(e=>e.uci)};
 evidence.push({case:caseName,preset,ply:snapshot.history.length,checkedSquares:64,counts,record,dom,scene});
}
module.exports={check,expected};
