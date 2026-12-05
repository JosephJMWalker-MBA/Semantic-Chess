/* Display settings only. Layer presets never mutate a chess record. */
(function(root){
 const presets=Object.freeze({
  play:Object.freeze({flags:'subdued',shields:true,characters:'none',countries:'none',coordinates:false,intensity:36,locationStyle:'plate'}),
  learn:Object.freeze({flags:'all',shields:true,characters:'hover',countries:'hover',coordinates:false,intensity:58,locationStyle:'plate'}),
  research:Object.freeze({flags:'all',shields:true,characters:'always',countries:'always',coordinates:true,intensity:58,locationStyle:'plate'}),
  classic:Object.freeze({flags:'none',shields:false,characters:'none',countries:'none',coordinates:true,intensity:58,locationStyle:'plate'})
 });
 const tileFlag=(layers,square)=>layers.flags==='all'||layers.flags==='subdued'||(layers.flags==='occupied'&&!!square.piece);
 const visible=(mode,square,hover,selected)=>mode==='always'||(mode==='hover'&&(square===hover||square===selected));
 const key='semantic-chess.layers.v1';
 function normalize(raw){
  const fallback=()=>({preset:'play',layers:{...presets.play}});
  if(!raw||raw.version!==1)return fallback();
  if(Object.hasOwn(presets,raw.preset))return {preset:raw.preset,layers:{...presets[raw.preset]}};
  if(raw.preset!=='custom'||!raw.layers)return fallback();
  const x=raw.layers;
  if(!['none','occupied','subdued','all'].includes(x.flags)||typeof x.shields!=='boolean'||typeof x.coordinates!=='boolean'||
     !['none','hover','always'].includes(x.characters)||!['none','hover','always'].includes(x.countries)||
     (x.locationStyle!==undefined&&!['plate','pole'].includes(x.locationStyle))||!Number.isInteger(x.intensity)||x.intensity<10||x.intensity>85)return fallback();
  return {preset:'custom',layers:{flags:x.flags,shields:x.shields,characters:x.characters,countries:x.countries,coordinates:x.coordinates,intensity:x.intensity,locationStyle:x.locationStyle??'plate'}};
 }
 function load(storage){try{return normalize(JSON.parse(storage.getItem(key)))}catch{return normalize(null)}}
 function save(storage,preset,layers){try{storage.setItem(key,JSON.stringify({version:1,preset,layers}));return true}catch{return false}}
 const api={presets,tileFlag,visible,normalize,load,save};
 if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticLayers=api;
})(typeof window!=='undefined'?window:globalThis);
