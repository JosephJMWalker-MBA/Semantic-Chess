/* Display settings only. Layer presets never mutate a chess record. */
(function(root){
 const presets=Object.freeze({
  play:Object.freeze({flags:'occupied',shields:true,characters:'none',countries:'none',coordinates:false}),
  learn:Object.freeze({flags:'all',shields:true,characters:'hover',countries:'hover',coordinates:false}),
  research:Object.freeze({flags:'all',shields:true,characters:'always',countries:'always',coordinates:true}),
  classic:Object.freeze({flags:'none',shields:false,characters:'none',countries:'none',coordinates:true})
 });
 const tileFlag=(layers,square)=>layers.flags==='all'||(layers.flags==='occupied'&&!!square.piece);
 const visible=(mode,square,hover,selected)=>mode==='always'||(mode==='hover'&&(square===hover||square===selected));
 const api={presets,tileFlag,visible};
 if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticLayers=api;
})(typeof window!=='undefined'?window:globalThis);
