/* History presentation, independent of controller state and networking. */
(function(root){
'use strict';
function describe(e,semantic){
 if(!semantic)return e.san;
 return e.actor.name+' travels from '+e.origin+' to '+e.destination+(e.captured?', capturing '+e.captured.name:'')+(e.promotion?' · Self-actualized: '+e.promotion:'')+(e.rook?' · '+e.rook.actor.name+' travels to '+e.rook.destination:'')+' ('+e.san+')';
}
function render(log,history,{ply,semantic,reviewing,onReview}){
 while(log.children.length>history.length)log.lastElementChild.remove();
 for(const [index,e] of history.entries()){
  let li=log.children[index],entry;
  if(!li){li=document.createElement('li');entry=document.createElement('button');entry.type='button';li.append(entry);log.append(li)}
  else entry=li.firstElementChild;
  entry.onclick=()=>onReview(index+1);
  const current=String(index+1===ply);
  if(entry.getAttribute('aria-current')!==current)entry.setAttribute('aria-current',current);
  const description=describe(e,semantic);
  if(entry.textContent!==description)entry.textContent=description;
 }
 if(!reviewing)log.scrollTop=log.scrollHeight;
}
const api=Object.freeze({describe,render});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticHistory=api;
})(typeof window!=='undefined'?window:globalThis);
