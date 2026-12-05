/* JSON transport only. The application owns state adoption and move authority. */
(function(root){
'use strict';
class RequestError extends Error{
 constructor(message,status){super(message);this.name='RequestError';this.status=status}
}
function create({fetch:send,getRevision,onConflict}){
 if(typeof send!=='function'||typeof getRevision!=='function'||typeof onConflict!=='function')throw new TypeError('Missing transport dependencies');
 return async function request(path,body){
  // No automatic retry: a lost response may follow an already-committed move.
  const revision=getRevision();
  const response=await send(path,body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...body,revision})});
  let data;
  try{data=await response.json()}catch{throw new RequestError('Server returned an unreadable response. Refresh before retrying a move.',response.status)}
  if(!response.ok){
   if(response.status===409&&data?.state)onConflict(data.state,revision);
   throw new RequestError(typeof data?.error==='string'?data.error:'Request failed ('+response.status+').',response.status);
  }
  return data;
 };
}
const api=Object.freeze({create,RequestError});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SemanticTransport=api;
})(typeof window!=='undefined'?window:globalThis);
