const test=require('node:test'),assert=require('node:assert/strict');
const {regions,prompt,favorites,queue}=require('../web/community.js');
const {retell}=require('../web/story.js');
test('composer includes all regional options and mood with personal significance',()=>{
 assert.equal(regions.length,12);
 const p=prompt({place:'East Africa',mood:'tense',style:'Solo piano',significance:'Family journeys'});
 assert.match(p,/East Africa/);assert.match(p,/Denser harmony/);assert.match(p,/Family journeys/);assert.match(p,/64 BPM/);
});
test('favorites filter and shuffle do not mutate catalog',()=>{
 const a='a'.repeat(32),b='b'.repeat(32),c='c'.repeat(32),tracks=[{id:a},{id:b},{id:c}];
 assert.deepEqual(favorites([a,a,'bad',b]),[a,b]);
 assert.deepEqual(queue(tracks,true,[b],true),[{id:b}]);assert.deepEqual(queue(tracks,false,[],true,()=>0),[{id:b},{id:c},{id:a}]);
 assert.deepEqual(tracks.map(t=>t.id),[a,b,c]);
});
test('story uses historical facts rather than invented motives',()=>{
 const snap={history:[{actor:{name:'Alice'},origin:'France',destination:'Japan',captured:{name:'Jack'},promotion:'queen'}],squares:[{piece:{}}],turn:'black',check:true};
 const story=retell(snap);
 assert.match(story,/Alice leaves France for Japan/);assert.match(story,/Jack leaves the board/);assert.match(story,/queen capabilities/);assert.match(story,/black king is in check/);
 assert.match(retell({...snap,history:[]}),/first journey/);
});
