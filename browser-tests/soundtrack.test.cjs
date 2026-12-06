const test=require('node:test'),assert=require('node:assert/strict');
const {tracks,focus,recommendation}=require('../web/soundtrack.js');
const snapshot={squares:[{square:'e4',code:'is',name:'Iceland'},{square:'a1',code:'fr',name:'France'},{square:'b2',code:'ua',name:'Ukraine'},{square:'d4',code:'jp',name:'Japan'}],history:[{uci:'e2e4'}],journey:{conflict_locations:[{square:'b2',context_seconds:15}]}};
test('follows latest arrival; explicit browsing overrides and never mutates board',()=>{
 const before=JSON.stringify(snapshot);
 assert.equal(focus(snapshot).code,'is');assert.equal(focus(snapshot,'fr').square,'a1');
 assert.equal(recommendation(snapshot).regional[0].id,'backbone');
 assert.equal(recommendation(snapshot,'fr').regional[0].id,'maison');
 assert.equal(recommendation(snapshot,'jp').regional.length,0);
 assert.equal(recommendation(snapshot,'ua').reflection.at(-1).id,'remembrance-reference');
 assert.equal(recommendation({...snapshot,journey:undefined},'ua').context,null);
 assert.equal(focus({...snapshot,history:[]}),null);
 assert.equal(JSON.stringify(snapshot),before);
});
test('links are explicit standard watch URLs and nothing autoplays',()=>{
 assert.equal(tracks.length,3);
 for(const t of tracks){const url=new URL(t.url);assert.equal(url.origin,'https://www.youtube.com');assert.equal(url.pathname,'/watch');assert.match(url.searchParams.get('v'),/^[A-Za-z0-9_-]{11}$/);assert.equal([...url.searchParams].length,1);assert(Object.isFrozen(t))}
});
