/* Deterministic concise retelling, grounded in the displayed authoritative history. */
(function(root){
'use strict';
function retell(snapshot){
 if(!snapshot)return '';
 const events=snapshot.history||[];
 if(!events.length)return 'The board awaits its first journey. All thirty-two characters are in their starting places.';
 const lines=events.slice(-3).map(e=>{
  let line=e.actor.name+' leaves '+e.origin+' for '+e.destination;
  if(e.captured)line+='; '+e.captured.name+' leaves the board';
  if(e.promotion)line+='; '+e.actor.name+' gains '+e.promotion+' capabilities';
  if(e.rook)line+='; '+e.rook.actor.name+' arrives in '+e.rook.destination;
  return line+'.';
 });
 const active=snapshot.squares.filter(s=>s.piece).length;
 const close=snapshot.result?'The game ends '+snapshot.result+' — '+snapshot.termination+'.':snapshot.check?'The '+snapshot.turn+' king is in check.':snapshot.turn[0].toUpperCase()+snapshot.turn.slice(1)+' has the next decision.';
 return lines.join(' ')+' '+active+' characters remain. '+close;
}
const api=Object.freeze({retell});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticStory=api;
})(typeof window!=='undefined'?window:globalThis);
