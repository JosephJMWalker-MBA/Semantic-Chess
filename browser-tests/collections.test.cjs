const test=require('node:test'),assert=require('node:assert/strict');
const {packs,normalize,load,save,withDefault,withOverride,resolve}=require('../web/collections.js');
test('three immutable collections and default heritage',()=>{
 assert.deepEqual(Object.keys(packs),['heritage','deco','porcelain']);
 const p=normalize(null);assert.equal(p.defaultPack,'heritage');assert(Object.isFrozen(p.overrides));
 for(const pack of Object.values(packs)){assert(Object.isFrozen(pack.light.gradient));assert.notEqual(pack.light.body,pack.dark.body)}
});
test('assignments follow character identity not square or capability',()=>{
 const base=withDefault(normalize(null),'deco'),prefs=withOverride(base,'a2','porcelain');
 assert.deepEqual(base.overrides,{});
 for(const symbol of ['P','Q','N','R','B'])assert.equal(resolve(prefs,{id:'a2',symbol,square:'a8'}).id,'porcelain');
 assert.equal(resolve(prefs,{id:'h7',symbol:'p'}).material.body,'#164842');
 assert.equal(resolve(withOverride(prefs,'a2',''),{id:'a2',symbol:'Q'}).id,'deco');
 assert.equal(resolve(withDefault(prefs,'heritage'),{id:'a2',symbol:'P'}).id,'porcelain');
});
test('unknown packs and untrusted preference keys are excluded',()=>{
 const prefs=normalize(JSON.parse('{"version":1,"defaultPack":"deco","overrides":{"a2":"porcelain","e4":"deco","h7":"unknown","__proto__":"deco","constructor":"deco"}}'));
 assert.deepEqual(prefs.overrides,{a2:'porcelain'});assert.equal(normalize({version:2,defaultPack:'deco'}).defaultPack,'heritage');
 assert.equal(withOverride(prefs,'e4','deco'),prefs);assert.equal(withDefault(prefs,'unknown'),prefs);
});
test('browser-local persistence and denied storage',()=>{
 let value;const storage={getItem(){return value},setItem(k,v){value=v}};
 const prefs=withOverride(withDefault(normalize(null),'porcelain'),'h8','deco');
 assert(save(storage,prefs));assert.deepEqual(load(storage),prefs);
 const blocked={getItem(){throw Error('blocked')},setItem(){throw Error('blocked')}};
 assert.equal(load(blocked).defaultPack,'heritage');assert.equal(save(blocked,prefs),false);
});
