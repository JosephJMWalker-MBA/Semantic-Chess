const test=require('node:test'),assert=require('node:assert/strict');
const {parse}=require('../web/commands.js');
const {describe}=require('../web/history.js');
const snapshot={squares:[{square:'e2',name:'Canada',piece:{name:'Eva'}},{square:'e4',name:'America',piece:null},{square:'e3',name:'Colombia',piece:null},{square:'a7',name:'Japan',piece:{name:'Alice'}},{square:'a8',name:'Germany',piece:null}],legal:['e2e4','e2e3','a7a8q','a7a8r','a7a8b','a7a8n']};
function freeze(x){if(x&&typeof x==='object'){Object.freeze(x);for(const v of Object.values(x))freeze(v)}return x}
freeze(snapshot);
test('command aliases, coordinates and speech homophone are deterministic',()=>{
 for(const raw of ['Eva to America','Move EVA to USA','Eva two United States of America','Eva to e4'])assert.equal(parse(raw,snapshot).move,'e2e4');
 assert.equal(parse('Eva to Columbia',snapshot).move,'e2e3');
 assert.equal(parse('Eva to e4',snapshot).source,'e2');
});
test('ambiguous promotion and illegal or unknown commands never produce a proposal',()=>{
 assert.match(parse('Alice to Germany',snapshot).error,/Specify promotion/);
 for(const [name,suffix] of [['queen','q'],['rook','r'],['bishop','b'],['knight','n']])assert.equal(parse('Alice to Germany as '+name,snapshot).move,'a7a8'+suffix);
 assert.match(parse('Alice to Germany promote to knight',snapshot).message,/a7a8n/);
 for(const raw of ['Eva to Germany','Eva to America as queen','Nobody to America','hello'])assert.equal(typeof parse(raw,snapshot).error,'string');
});
test('history descriptions preserve semantic detail and traditional notation',()=>{
 const event=freeze({actor:{name:'Alice'},origin:'Japan',destination:'Germany',captured:{name:'Rex'},promotion:'queen',san:'bxa8=Q'});
 assert.equal(describe(event,true),'Alice travels from Japan to Germany, capturing Rex · Self-actualized: queen (bxa8=Q)');
 assert.equal(describe(event,false),'bxa8=Q');
 assert.match(describe(freeze({actor:{name:'Henry'},origin:'Japan',destination:'Germany',rook:{actor:{name:'Leo'},destination:'Italy'},san:'O-O'}),true),/Leo travels to Italy/);
});
