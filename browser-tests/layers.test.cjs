const test=require('node:test');const assert=require('node:assert/strict');const {presets,tileFlag,visible}=require('../web/layers.js');
test('play layers only mark occupied squares',()=>{assert(tileFlag(presets.play,{piece:{id:'a2'}}));assert(!tileFlag(presets.play,{piece:null}));assert.equal(presets.play.characters,'none');assert(presets.play.shields)});
test('classic and research remain distinct',()=>{assert(!tileFlag(presets.classic,{piece:{}}));assert(tileFlag(presets.research,{piece:null}));assert(!presets.classic.shields)});
test('hover selection is local',()=>{assert(visible('hover','e4','e4',null));assert(visible('hover','e4',null,'e4'));assert(!visible('none','e4','e4','e4'));assert(!visible('hover','e4','d4',null))});
