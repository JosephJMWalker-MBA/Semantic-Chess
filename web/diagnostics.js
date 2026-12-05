/* Local inspection only. No game requests, storage or network telemetry. */
(function(root){
'use strict';
function create({details,select,summary,rows,exportButton,getContext,diagnose}){
 const doc=details.ownerDocument;
 let evidence=null;
 const names={plate:'Location plate',shield:'Location shield',character:'Character label',country:'Country label',coordinate:'Coordinates'};
 const add=(parent,tag,value)=>{const el=doc.createElement(tag);el.textContent=value;parent.append(el);return el};
 function render(){
  if(!details.open)return;
  const context=getContext();
  if(!context?.snapshot){evidence=null;summary.textContent='No position loaded.';rows.replaceChildren();exportButton.disabled=true;return}
  const {snapshot,options,followSquare}=context;
  const square=select.value||followSquare||'e2';
  try{
   evidence=diagnose(snapshot,options,square);
   const position=evidence.position;
   summary.textContent=(options.reviewing?'Review':'Live')+' · Ply '+position.ply+' · '+position.square+' · '+position.country+' · '+options.preset+' · Contract v'+evidence.contractVersion;
   rows.replaceChildren();
   for(const trace of evidence.square.layers){
    const block=doc.createElement('details');block.className='diagnostic-channel';block.dataset.channel=trace.channel;
    block.dataset.projected=String(trace.output!==null);
    const caption=add(block,'summary',names[trace.channel]||trace.id);
    add(caption,'small',(trace.output===null?'Not projected':'Projected')+' · '+evidence.projectedCounts[trace.channel]+' / 64 squares');
    add(block,'p',trace.id+' · '+trace.channel);
    add(block,'h4','Declared inputs');add(block,'pre',JSON.stringify(trace.inputs,null,2));
    add(block,'h4','Validated output');add(block,'pre',JSON.stringify(trace.output,null,2));
    rows.append(block);
   }
   exportButton.disabled=false;
  }catch(error){
   evidence=null;summary.textContent='Projection diagnostic unavailable: '+error.message;rows.replaceChildren();exportButton.disabled=true;
  }
 }
 // Separate read-only square selector: inspecting a legal destination never makes a move.
 for(let rank=8;rank>=1;rank--)for(const file of 'abcdefgh'){
  const option=doc.createElement('option');option.value=file+rank;option.textContent=file+rank;select.append(option);
 }
 select.addEventListener('change',render);
 details.addEventListener('toggle',render);
 exportButton.addEventListener('click',()=>{
  if(!details.open)return;
  render();if(!evidence)return;
  const url=URL.createObjectURL(new Blob([JSON.stringify(evidence,null,2)+'\n'],{type:'application/json'}));
  const a=doc.createElement('a');a.href=url;a.download='semantic-projection-ply-'+evidence.position.ply+'-'+evidence.position.square+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
 });
 return Object.freeze({render});
}
root.SemanticDiagnostics=Object.freeze({create});
})(window);
