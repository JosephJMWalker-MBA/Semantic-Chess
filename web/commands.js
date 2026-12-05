/* Pure text interpretation: returns a proposal, never commits it. */
(function(root){
'use strict';
const normalize=t=>t.toLowerCase().replace(/[^a-z0-9 ]/g,' ').replace(/ +/g,' ').trim();
const capabilities=Object.freeze({queen:'q',rook:'r',bishop:'b',knight:'n'});
function parse(raw,snapshot){
 const normalized=normalize(raw).replace(/^move /,'').replace(/\b(?:usa|united states(?: of america)?)\b/g,'america').replace(/\bcolumbia\b/g,'colombia');
 const m=normalized.match(/^(.+?) (?:to|two) (.+?)(?: (?:as|promote to) (queen|rook|bishop|knight))?$/);
 if(!m)return {error:'Use character name to country name, e.g. Eva to Japan.'};
 const src=snapshot.squares.find(s=>s.piece&&normalize(s.piece.name)===m[1]);
 const dst=snapshot.squares.find(s=>normalize(s.name)===m[2]||s.square===m[2]);
 if(!src||!dst)return {error:'Character or destination not recognized.'};
 let moves=snapshot.legal.filter(x=>x.startsWith(src.square+dst.square));
 if(m[3])moves=moves.filter(x=>x[4]===capabilities[m[3]]);
 if(moves.length!==1)return {error:moves.length?'Specify promotion: as queen, rook, bishop or knight.':'That move is not legal.'};
 const move=moves[0];
 return {move,source:src.square,destination:dst.square,message:'Confirm: '+src.piece.name+' → '+dst.name+(m[3]?' as '+m[3]:'')+' ('+move+')'};
}
const api=Object.freeze({parse});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticCommands=api;
})(typeof window!=='undefined'?window:globalThis);
