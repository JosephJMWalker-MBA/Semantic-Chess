const test=require('node:test'),assert=require('node:assert/strict');
const {destination,resolve,assignment,boardMood,admissible,atmosphereGain,sceneGain,create,FADE_MS}=require('../web/music-director.js');
const track=(slot)=>({slot,file:{name:slot+'.wav',size:100,type:'audio/wav'}});
test('arrival routing, fallback and catalog bounds',()=>{
 const a=track('general'),b=track('ua'),c=new Map([['general',a],['ua',b]]);
 assert.equal(destination({history:[{uci:'e2e4'}],squares:[{square:'e4',code:'ua'}]}),'ua');
 assert.equal(destination({history:[],squares:[]}),'general');assert.equal(resolve(c,'ua'),b);assert.equal(resolve(c,'jp'),a);assert.equal(resolve(new Map(),'jp'),null);
 assert(admissible(c,'jp',track('jp').file));assert(!admissible(c,'__proto__',a.file));assert(!admissible(c,'jp',{name:'x.wav',size:101*1024*1024}));
 assert(!admissible(new Map([['a', {file:{size:300*1024*1024}}]]),'jp',a.file));
});
function harness(){
 let time=0,job=null,n=0;
 const revoked=[],deck=()=>({volume:0,src:'',paused:true,loop:false,async play(){if(this.fail)throw Error('blocked');this.paused=false},pause(){this.paused=true},load(){},removeAttribute(){this.src=''}});
 const decks=[deck(),deck()];
 const mixer=create({decks,makeUrl:()=>String(++n),revokeUrl:u=>revoked.push(u),now:()=>time,schedule:f=>{job=f;return 1},cancel:()=>{job=null}});
 return {mixer,decks,revoked,step(ms){time+=ms;const run=job;job=null;run?.()}};
}
test('serial crossfades, duck, fallback and stop release resources',async()=>{
 const {mixer,decks,revoked,step}=harness(),a=track('general'),b=track('ua'),c=track('is');
 mixer.target(a);assert(decks.every(d=>d.paused));await mixer.start();step(FADE_MS);assert.equal(mixer.inspect().current,'general');
 mixer.target(b);await Promise.resolve();step(FADE_MS/2);assert(Math.abs(decks[0].volume-.175)<1e-9);assert(Math.abs(decks[1].volume-.175)<1e-9);
 mixer.setDuck(true);assert(decks.every(d=>d.volume===0));mixer.setDuck(false);
 mixer.target(c);step(FADE_MS/2);await Promise.resolve();step(FADE_MS);assert.equal(mixer.inspect().current,'is');assert.equal(revoked.length,2);
 mixer.target(null);step(FADE_MS);assert.equal(mixer.inspect().current,null);assert(decks.every(d=>d.paused));mixer.stop();assert.equal(revoked.length,3);
});
test('rejected playback retains previous track and stop is safe',async()=>{
 const {mixer,decks,step}=harness();
 mixer.target(track('general'));await mixer.start();step(FADE_MS);
 decks[1].fail=true;mixer.target(track('ua'));await Promise.resolve();
 assert.equal(mixer.inspect().current,'general');assert.match(mixer.inspect().error,/could not play/);
 mixer.stop();assert(decks.every(d=>d.paused));assert.equal(mixer.inspect().playing,false);
});

test('position intensity routing prioritizes regional mood, then general mood, then geography',()=>{
 const g=track('general'),fr=track('fr'),gt=track('general:tense'),ft=track('fr:tense');
 const catalog=new Map([['general',g],['fr',fr],['general:tense',gt],['fr:tense',ft]]);
 assert.equal(resolve(catalog,'fr','tense'),ft);
 assert.equal(resolve(catalog,'jp','tense'),gt);
 assert.equal(resolve(catalog,'fr','calm'),fr);
 assert.equal(resolve(catalog,'fr'),fr);
 assert.equal(assignment('fr','any'),'fr');assert.equal(assignment('fr','tense'),'fr:tense');
 assert(admissible(catalog,'fr:calm',fr.file));assert(!admissible(catalog,'fr:unknown',fr.file));
 const squares=[{square:'e4',piece:{capability:'pawn'}},{square:'d5',piece:{capability:'pawn'}}];
 assert.equal(boardMood({squares,legal:['e4e5']}),'calm');
 assert.equal(boardMood({squares,legal:['e4d5']}),'building');
 assert.equal(boardMood({squares,legal:[],check:true}),'tense');
 assert.equal(boardMood({squares,legal:[],result:'1-0'}),'resolution');
});

test('Sanctum attenuation composes with speech duck and restores user volume',async()=>{
 const {mixer,decks,step}=harness();
 mixer.target(track('general'));mixer.setVolume(.6);mixer.setAtmosphere(atmosphereGain('quiet'));
 assert(decks.every(d=>d.paused));await mixer.start();step(FADE_MS);
 assert(Math.abs(decks[0].volume-.21)<1e-9);
 mixer.setDuck(true);assert(decks.every(d=>d.volume===0));
 mixer.setAtmosphere(atmosphereGain('off'));assert(decks.every(d=>d.volume===0));
 mixer.setDuck(false);assert(Math.abs(decks[0].volume-.6)<1e-9);
 mixer.setAtmosphere(atmosphereGain('silent'));assert(decks.every(d=>d.volume===0));
 mixer.setAtmosphere(1);assert.equal(mixer.inspect().level,.6);
 mixer.stop();mixer.setAtmosphere(.35);assert(decks.every(d=>d.paused));
 assert(admissible(new Map(),'sanctum',track('sanctum').file));assert(!admissible(new Map(),'sanctum:tense',track('sanctum').file));assert.equal(assignment('sanctum','tense'),'sanctum');
});

test('concluding atmosphere respects existing audio and does not start stopped tracks',async()=>{
 const {mixer,decks,step}=harness();mixer.target(track('general'));mixer.setVolume(.6);
 assert.equal(sceneGain('off',false),1);assert.equal(sceneGain('off',true),.65);assert.equal(sceneGain('silent',true),0);assert(Math.abs(sceneGain('quiet',true)-.2275)<1e-9);
 mixer.setAtmosphere(sceneGain('off',true));assert(decks.every(d=>d.paused));await mixer.start();step(FADE_MS);assert(Math.abs(decks[0].volume-.39)<1e-9);
 mixer.setDuck(true);mixer.setAtmosphere(sceneGain('off',false));assert(decks.every(d=>d.volume===0));mixer.setDuck(false);assert(Math.abs(decks[0].volume-.6)<1e-9);assert.equal(mixer.inspect().level,.6);
 mixer.stop();mixer.setAtmosphere(sceneGain('off',true));assert(decks.every(d=>d.paused));
});
