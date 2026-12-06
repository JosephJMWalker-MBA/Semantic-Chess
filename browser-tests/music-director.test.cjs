const test=require('node:test'),assert=require('node:assert/strict');
const {destination,resolve,admissible,create,FADE_MS}=require('../web/music-director.js');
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
