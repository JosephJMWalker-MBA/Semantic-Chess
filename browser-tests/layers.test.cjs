const test=require('node:test');const assert=require('node:assert/strict');const {presets,tileFlag,visible}=require('../web/layers.js');
test('play layers only mark occupied squares',()=>{assert(tileFlag(presets.play,{piece:{id:'a2'}}));assert(!tileFlag(presets.play,{piece:null}));assert.equal(presets.play.characters,'none');assert(presets.play.shields)});
test('classic and research remain distinct',()=>{assert(!tileFlag(presets.classic,{piece:{}}));assert(tileFlag(presets.research,{piece:null}));assert(!presets.classic.shields)});
test('hover selection is local',()=>{assert(visible('hover','e4','e4',null));assert(visible('hover','e4',null,'e4'));assert(!visible('none','e4','e4','e4'));assert(!visible('hover','e4','d4',null))});

const {normalize,load,save}=require('../web/layers.js');
test('preferences validate and isolate custom fields',()=>{
 const custom={...presets.play,intensity:24,coordinates:true};
 const actual=normalize({version:1,preset:'custom',layers:{...custom,unexpected:'ignore'}});
 assert.deepEqual(actual,{preset:'custom',layers:custom});
 assert.deepEqual(normalize({version:1,preset:'custom',layers:{...custom,intensity:100}}),{preset:'play',layers:presets.play});
 assert.deepEqual(normalize({version:2,preset:'research'}),{preset:'play',layers:presets.play});
 assert.equal(normalize({version:1,preset:'__proto__'}).preset,'play');
});
test('storage failure is nonfatal and named presets cannot be corrupted',()=>{
 const bad={getItem(){throw Error('blocked')},setItem(){throw Error('blocked')}};
 assert.equal(load(bad).preset,'play');assert.equal(save(bad,'play',presets.play),false);
 let value;const storage={getItem(){return value},setItem(k,v){value=v}};
 assert(save(storage,'research',{flags:'none'}));
 assert.deepEqual(load(storage),{preset:'research',layers:presets.research});
});
