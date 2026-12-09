/* UI gesture/animation lifecycle, and revision-bound move offers.
   No fetch, state adoption, or independent chess adjudication. */
(function(root){
'use strict';
function canMove({snapshot,busy=false,reviewing=false,modal=false}){
 return !!snapshot&&!busy&&!reviewing&&!modal&&!snapshot.result&&!snapshot.computer_due;
}
function createOffer(snapshot,moves){
 if(!snapshot||typeof snapshot.revision!=='string'||!Array.isArray(moves)||!moves.length||
    moves.some(m=>!snapshot.legal.includes(m)))return null;
 return Object.freeze({revision:snapshot.revision,moves:Object.freeze([...new Set(moves)])});
}
function createOfferSlot(){
 let current=null;
 return Object.freeze({
  set(snapshot,moves){current=createOffer(snapshot,moves);return current!==null},
  clear(){current=null},
  take(context,capability=null){
   const offer=current;current=null;
   if(!offer||!canMove(context)||context.snapshot.revision!==offer.revision)return null;
   const moves=offer.moves.filter(m=>context.snapshot.legal.includes(m)&&(capability===null||m[4]===capability));
   return moves.length===1?moves[0]:null;
  }
 });
}
function journeyPairs(event){
 const uci=event?.uci;if(typeof uci!=='string'||uci.length<4)return [];
 const pairs=[[uci.slice(0,2),uci.slice(2,4)]];
 if(event.rook){const rank=uci[1],kingSide=uci[2]==='g';pairs.push([(kingSide?'h':'a')+rank,(kingSide?'f':'d')+rank])}
 return pairs;
}
// Fixed-duration cosmetic keyframes. Endpoints match the original ghost transform.
function movementFrames(from,to,size,kind,style='character'){
 const at=(f,lift=0,sx=1,sy=1,offset=f)=>({left:(from.x+(to.x-from.x)*f)+'px',top:(from.y+(to.y-from.y)*f)+'px',transform:'translate(-50%,-50%) translateY('+(-lift)+'px) scale('+sx+','+sy+')',offset});
 if(style!=='character')return [at(0),at(1)];
 const amplitudes={p:.11,n:.29,b:.06,r:.075,q:.10,k:.045};
 const h=Math.max(0,Math.min(120,size))*(amplitudes[kind]??.08);
 const squash=kind==='r'?.06:kind==='n'?.035:.018;
 return [at(0),at(.52,h,1,1,.48),at(1,0,1+squash,1-squash,.76),at(1,h*.23,1,1,.87),at(1,0,1,1,1)];
}
function create({board,getContext,onSelect,onDrop,dragEnabled,motionEnabled,motionStyle=()=> 'character'}){
let drag=null,suppressClick=false,motion2dJob=null;
function tileAt(x,y){
 const tile=document.elementFromPoint(x,y)?.closest('.tile');return tile&&board.contains(tile)?tile:null;
}
function ghostFor(tile,kind){
 const token=tile?.querySelector('.token');if(!token)return null;
 const box=tile.getBoundingClientRect(),ghost=document.createElement('div');
 ghost.className=kind;ghost.setAttribute('aria-hidden','true');
 const art=token.cloneNode(true);
 // Avoid duplicate gradient IDs while the original token is still in the DOM.
 for(const el of art.querySelectorAll('[id]')){
  const old=el.id,newId=kind+'-'+old;el.id=newId;
  for(const child of art.querySelectorAll('[fill]'))if(child.getAttribute('fill')==='url(#'+old+')')child.setAttribute('fill','url(#'+newId+')');
 }
 ghost.append(art);Object.assign(ghost.style,{width:box.width+'px',height:box.height+'px',left:(box.left+box.width/2)+'px',top:(box.top+box.height/2)+'px'});
 document.body.append(ghost);return {ghost,box};
}
function clearDrag(){
 if(!drag)return;
 const d=drag;drag=null;d.ghost?.remove();board.classList.remove('drag-active');
 for(const tile of board.querySelectorAll('.drag-source,.drag-target'))tile.classList.remove('drag-source','drag-target');
 if(board.hasPointerCapture(d.pointerId))board.releasePointerCapture(d.pointerId);
}
function blockNextClick(){suppressClick=true;setTimeout(()=>{suppressClick=false},0)}
board.addEventListener('pointerdown',e=>{
 const {snapshot,allowed}=getContext();
 if(!e.isPrimary||e.button!==0||!allowed||!dragEnabled())return;
 const tile=e.target.closest('.tile'),square=tile?.dataset.square;
 if(!square||!snapshot.legal.some(m=>m.startsWith(square)))return;
 drag={pointerId:e.pointerId,square,x:e.clientX,y:e.clientY,revision:snapshot.revision,active:false,ghost:null,target:null};
});
board.addEventListener('pointermove',e=>{
 if(!drag||drag.pointerId!==e.pointerId)return;
 const {snapshot,allowed}=getContext();
 if(!allowed||drag.revision!==snapshot.revision){clearDrag();return}
 if(!drag.active){
  if(Math.hypot(e.clientX-drag.x,e.clientY-drag.y)<7)return;
  const d=drag;drag=null;onSelect(d.square);drag=d;
  const source=board.querySelector('[data-square="'+d.square+'"]'),visual=ghostFor(source,'drag-ghost');
  if(!visual){clearDrag();return}
  drag.active=true;drag.ghost=visual.ghost;source.classList.add('drag-source');board.classList.add('drag-active');board.setPointerCapture(e.pointerId);
 }
 e.preventDefault();drag.ghost.style.left=e.clientX+'px';drag.ghost.style.top=e.clientY+'px';
 const tile=tileAt(e.clientX,e.clientY);if(tile===drag.target)return;
 drag.target?.classList.remove('drag-target');drag.target=tile;tile?.classList.add('drag-target');
});
board.addEventListener('pointerup',e=>{
 if(!drag||drag.pointerId!==e.pointerId)return;
 const d=drag;if(!d.active){clearDrag();return}
 e.preventDefault();const target=tileAt(e.clientX,e.clientY)?.dataset.square;
 clearDrag();blockNextClick();
 const {snapshot,allowed}=getContext();
 if(!target||target===d.square||!allowed||snapshot.revision!==d.revision)return;
 const moves=snapshot.legal.filter(m=>m.startsWith(d.square+target));
 if(moves.length)onDrop(moves);
});
board.addEventListener('pointercancel',e=>{if(drag?.pointerId===e.pointerId)clearDrag()});
board.addEventListener('lostpointercapture',e=>{if(drag?.pointerId===e.pointerId)clearDrag()});
window.addEventListener('pointerup',e=>{if(drag&&!drag.active&&e.pointerId===drag.pointerId)clearDrag()});
window.addEventListener('blur',clearDrag);
function cancel2dMotion(){
 if(!motion2dJob)return;
 const job=motion2dJob;motion2dJob=null;clearTimeout(job.timer);
 for(const visual of job.visuals){visual.animation?.cancel();visual.ghost.remove();visual.token.style.opacity=''}
 job.resolve();
}
function animate2d(next,before){
 if(board.hidden||!motionEnabled()||window.matchMedia('(prefers-reduced-motion: reduce)').matches||document.hidden)return Promise.resolve();
 cancel2dMotion();
 const pairs=journeyPairs(next.history.at(-1));
 const visuals=[];
 try{for(const [from,to] of pairs){
  const source=board.querySelector('[data-square="'+from+'"]'),target=board.querySelector('[data-square="'+to+'"]');
  const token=source?.querySelector('.token'),visual=target&&ghostFor(source,'journey-ghost');
  if(!visual||!token)continue;
  const box=target.getBoundingClientRect();token.style.opacity='0';visual.token=token;visuals.push(visual);
  const kind=before?.squares.find(s=>s.square===from)?.piece?.symbol?.toLowerCase();
  visual.animation=visual.ghost.animate(movementFrames({x:visual.box.left+visual.box.width/2,y:visual.box.top+visual.box.height/2},{x:box.left+box.width/2,y:box.top+box.height/2},box.width,kind,motionStyle()),{duration:230,easing:'cubic-bezier(.2,.7,.2,1)',fill:'forwards'});
 }}catch(error){for(const visual of visuals){visual.animation?.cancel();visual.ghost.remove();visual.token.style.opacity=''}throw error}
 if(!visuals.length)return Promise.resolve();
 return new Promise(resolve=>{motion2dJob={visuals,resolve,timer:setTimeout(cancel2dMotion,260)}});
}
window.addEventListener('resize',cancel);
window.addEventListener('scroll',cancel2dMotion,{passive:true});
document.addEventListener('visibilitychange',()=>{if(document.hidden)cancel()});
function cancel(){clearDrag();cancel2dMotion()}
return Object.freeze({cancel,animate:animate2d,canClick:()=>!suppressClick});

}
const api=Object.freeze({canMove,createOffer,createOfferSlot,journeyPairs,movementFrames,create});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticInteraction=api;
})(typeof window!=='undefined'?window:globalThis);
