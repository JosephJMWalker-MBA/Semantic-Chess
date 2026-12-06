/* Pure presentation boundary: receives a read-only position and display options.
   The renderer never fetches, mutates game state, or interprets chess legality. */
(function(root){
'use strict';
const shapes={
 p:'M32 33 C23 33 18 26 18 18 A14 14 0 0 1 46 18 C46 26 41 33 32 33 Z M24 32 H40 L43 45 Q44 51 51 55 H13 Q20 51 21 45 Z',
 r:'M12 6 H23 V15 H27 V6 H37 V15 H41 V6 H52 V23 L45 30 H19 L12 23 Z M22 29 H42 L45 49 L51 55 H13 L19 49 Z',
 n:'M14 54 Q17 43 25 35 L15 39 L9 30 L23 12 L23 5 L34 12 Q48 13 51 28 L50 47 L55 55 Z M23 21 L29 19',
 b:'M32 4 C36 11 45 17 45 26 Q45 36 32 39 Q19 36 19 26 C19 17 28 11 32 4 Z M24 38 H40 L45 50 L51 55 H13 L19 50 Z M33 12 L26 25',
 q:'M11 15 L23 31 L32 12 L41 31 L53 15 L46 43 H18 Z M20 43 H44 L49 55 H15 Z M11 14 A3 3 0 1 0 10.9 14 Z M32 11 A3 3 0 1 0 31.9 11 Z M53 14 A3 3 0 1 0 52.9 14 Z',
 k:'M29 3 H35 V12 H44 V18 H35 V25 H29 V18 H20 V12 H29 Z M32 27 Q21 14 14 25 Q8 36 22 43 H42 Q56 36 50 25 Q43 14 32 27 Z M22 43 H42 L49 55 H15 Z'
};
function pieceToken(piece,square,shieldSpec,appearance){
 const white=piece.symbol===piece.symbol.toUpperCase(), id='shade-'+square;
 const token=document.createElement('span');token.className='token '+(white?'light':'dark');token.dataset.characterId=piece.id;token.dataset.symbol=piece.symbol;token.dataset.collection=appearance.id;
 const ns='http://www.w3.org/2000/svg', svg=document.createElementNS(ns,'svg');
 svg.setAttribute('viewBox','0 0 64 66');svg.setAttribute('class','piece-art');svg.setAttribute('aria-hidden','true');
 const fill=appearance.material.gradient;
 const stroke=appearance.material.stroke,trim=appearance.id==='heritage'?fill[0]:appearance.material.trim;
 svg.innerHTML='<defs><linearGradient id="'+id+'" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="'+fill[0]+'"/><stop offset=".45" stop-color="'+fill[1]+'"/><stop offset="1" stop-color="'+fill[2]+'"/></linearGradient></defs><ellipse cx="32" cy="62" rx="25" ry="3" fill="#000" opacity=".42"/><g fill="url(#'+id+')" stroke="'+stroke+'" stroke-width="1.6" stroke-linejoin="round"><path d="'+shapes[piece.symbol.toLowerCase()]+'"/><rect x="10" y="54" width="44" height="7" rx="2"/></g><path d="M15 56 H49" stroke="'+trim+'" stroke-width="1.1" opacity=".8"/>';
 token.append(svg);
 if(shieldSpec){const code=shieldSpec.code;const shield=document.createElement('span');shield.className='piece-shield';shield.dataset.code=code;shield.setAttribute('aria-hidden','true');const face=document.createElement('span');face.style.backgroundImage='url(https://flagcdn.com/w320/'+code+'.png)';shield.append(face);token.append(shield)}
 if(piece.self_actualized){const star=document.createElement('span');star.className='promotion-mark';star.textContent='★';star.setAttribute('aria-hidden','true');token.append(star)}
 return token;
}

function create({board,projectBoard,onChoose,onFocus,canClick}){
 const tiles=new Map(),contentKeys=new WeakMap();
 function render(snapshot,{semantic,layers,collectionPreferences,reviewing,flipped,selected,located,keyboardSquare,flat,dragEnabled}){
  const hadFocus=board.contains(document.activeElement);
  board.className='board '+(semantic?({hover:'hover-labels',none:'no-labels'}[layers.countries]||''):'');
  board.classList.toggle('flat',flat);
  board.classList.toggle('drag-enabled',dragEnabled);
  board.classList.toggle('plain',!semantic);
  board.classList.add('characters-'+layers.characters,'flags-'+layers.flags);
  board.style.setProperty('--flag-intensity',layers.intensity/100);
  const movable=new Set(snapshot.legal.map(m=>m.slice(0,2)));
  const destinations=new Set(selected?snapshot.legal.filter(m=>m.startsWith(selected)).map(m=>m.slice(2,4)):[]);
  const moving=snapshot.squares.find(s=>s.square===selected)?.piece;
  const last=snapshot.history.at(-1)?.uci;
  const projection=projectBoard(snapshot,{semantic,layers});
  const contexts=new Map((snapshot.journey?.conflict_locations||[]).map(x=>[x.square,x]));
  const order=flipped?[...snapshot.squares].reverse():snapshot.squares;
  for(const [index,s] of order.entries()){
   let t=tiles.get(s.square);
   if(!t){
    t=document.createElement('button');t.type='button';t.dataset.square=s.square;
    t.onclick=()=>{if(canClick())onChoose(t.dataset.square)};
    t.onfocus=()=>{onFocus(t.dataset.square);for(const x of board.children)x.tabIndex=x===t?0:-1};
    tiles.set(s.square,t);
   }
   t.className='tile';
   if(!reviewing&&!snapshot.result&&!snapshot.computer_due&&movable.has(s.square))t.classList.add('movable');
   t.tabIndex=s.square===keyboardSquare?0:-1;
   const pieceDescription=s.piece?' · '+s.piece.name+' ('+s.piece.capability+')':'';
   const context=contexts.get(s.square);
   const cost=selected&&snapshot.journey?Object.entries(snapshot.journey.quotes).find(([uci])=>uci.startsWith(selected+s.square))?.[1]:null;
   t.title=s.square+(semantic&&(layers.countries!=='none'||snapshot.journey)?' · '+s.name:'') +pieceDescription+(context?' · dated conflict briefing +'+context.context_seconds+'s':'')+(cost?' · '+cost.total_seconds+'s journey'+(cost.context_seconds?' · briefing required':''):'');
   t.setAttribute('aria-label',s.square+' · '+s.name+pieceDescription+(context?' · conflict briefing surcharge '+context.context_seconds+' seconds':''));
   if(s.square===located)t.classList.add('located');
   const parity=(s.square.charCodeAt(0)-97+Number(s.square[1]))%2;
   t.style.backgroundColor=parity?'#65727c':'#c6c3b5';
   const visual=projection[s.square],appearance=s.piece?window.SemanticCollections.resolve(collectionPreferences,s.piece):null;
   const key=JSON.stringify([s.code,s.name,s.piece,semantic,visual.plate?.code,layers.locationStyle,appearance?.id,context?.context_seconds,visual.shield,visual.character,visual.country,visual.coordinate]);
   if(contentKeys.get(t)!==key){
    t.replaceChildren();
    if(visual.plate){
     const plate=document.createElement('span');plate.className='tile-flag'+(layers.locationStyle==='pole'?' pole':'');plate.dataset.code=visual.plate.code;
     plate.style.backgroundImage='url(https://flagcdn.com/w320/'+visual.plate.code+'.png)';t.append(plate);
    }
    if(visual.coordinate){const c=document.createElement('span');c.className='coordinate';c.textContent=visual.coordinate.text;t.append(c)}
    if(s.piece){
     t.append(pieceToken(s.piece,s.square,visual.shield,appearance));
     if(visual.character){const n=document.createElement('span');n.className='name';n.dataset.characterId=visual.character.id;n.dataset.visibility=visual.character.visibility;n.textContent=visual.character.text;t.append(n)}
    }
    if(context){const marker=document.createElement('span');marker.className='context-cost';marker.textContent='+'+context.context_seconds+'s';marker.setAttribute('aria-hidden','true');t.append(marker)}
    const label=document.createElement('span');label.className='place';label.textContent=visual.country?.text||'';label.hidden=!visual.country;if(visual.country)label.dataset.visibility=visual.country.visibility;t.append(label);
    contentKeys.set(t,key);
   }
   const plate=t.querySelector('.tile-flag');if(plate&&visual.plate)plate.style.opacity=String(visual.plate.opacity);
   if(snapshot.check&&s.piece?.symbol===(snapshot.turn==='white'?'K':'k'))t.classList.add('in-check');
   if(last&&(last.slice(0,2)===s.square||last.slice(2,4)===s.square))t.classList.add('last');
   if(selected===s.square)t.classList.add('selected');
   if(destinations.has(s.square)){
    t.classList.add('legal');
    if(s.piece||moving?.capability==='pawn'&&selected[0]!==s.square[0])t.classList.add('capture');
   }
   if(board.children[index]!==t)board.insertBefore(t,board.children[index]||null);
  }
  if(hadFocus&&!board.hidden)tiles.get(keyboardSquare)?.focus({preventScroll:true});
 }
 return Object.freeze({render});
}
root.SemanticBoard2D=Object.freeze({create});
})(window);
