// Pure presentation plan: compare authoritative snapshots by persistent identity.
export function planJourney(before,after){
 if(!before||!after||before.seed!==after.seed||
    before.history.length+1!==after.history.length||
    before.history.some((e,i)=>e.uci!==after.history[i].uci))return null;
 const old=new Map(before.squares.filter(s=>s.piece).map(s=>[s.piece.id,s]));
 const next=new Map(after.squares.filter(s=>s.piece).map(s=>[s.piece.id,s]));
 if(before.squares.some((s,i)=>s.square!==after.squares[i]?.square||s.code!==after.squares[i]?.code))return null;
 const event=after.history.at(-1), movers=[], captures=[];
 if(!event?.actor||!old.has(event.actor.id)||!next.has(event.actor.id))return null;
 for(const [id,s] of old){
  const n=next.get(id);
  if(!n){captures.push({id,square:s.square});continue}
  if(s.square!==n.square||s.piece.symbol!==n.piece.symbol)
   movers.push({id,from:s.square,to:n.square,kind:s.piece.symbol.toLowerCase(),promotion:s.piece.symbol!==n.piece.symbol});
 }
 if([...next.keys()].some(id=>!old.has(id)))return null;
 if(!movers.some(m=>m.id===event.actor.id))return null;
 return {movers,captures,duration:440};
}
export const ease=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t)};
export function pose(m,t){
 const f=ease(t);
 return {fraction:f,lift:Math.sin(Math.PI*f)*(m.kind==='n'?.66:.11)};
}
