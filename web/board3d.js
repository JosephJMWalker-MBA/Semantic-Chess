// Presentation-only WebGL renderer. No legal move logic lives here.
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.185.1/build/three.module.js';
import {planJourney,pose} from './journey.mjs';

const profiles={
 p:[[.32,0],[.34,.06],[.30,.13],[.20,.18],[.13,.34],[.18,.40],[.13,.43]],
 r:[[.34,0],[.35,.08],[.29,.15],[.22,.23],[.21,.48],[.31,.53],[.31,.66]],
 n:[[.34,0],[.35,.08],[.29,.15],[.23,.22],[.19,.30]],
 b:[[.34,0],[.35,.07],[.29,.15],[.17,.25],[.13,.48],[.24,.52],[.17,.57]],
 q:[[.35,0],[.36,.08],[.30,.16],[.18,.25],[.13,.55],[.24,.60],[.22,.66],[.32,.78]],
 k:[[.36,0],[.37,.08],[.31,.16],[.19,.26],[.14,.58],[.25,.64],[.22,.70],[.30,.79]]
};
const heights={p:.61,r:.72,n:.83,b:.88,q:.99,k:1.11};
const coord=s=>({x:s.charCodeAt(0)-97-3.5,z:8-Number(s[1])-3.5});
function mesh(geometry,material,x=0,y=0,z=0){
 const m=new THREE.Mesh(geometry,material);m.position.set(x,y,z);m.castShadow=true;m.receiveShadow=true;return m;
}
function model(type,appearance){
 const g=new THREE.Group();
 const {body,trim:trimColor,roughness,metalness}=appearance.material;
 const mat=new THREE.MeshStandardMaterial({color:body,roughness,metalness});
 const trim=new THREE.MeshStandardMaterial({color:trimColor,roughness:.38,metalness:.45});
 const path=profiles[type].map(([r,y])=>new THREE.Vector2(r,y));
 path.unshift(new THREE.Vector2(0,0));path.push(new THREE.Vector2(0,path.at(-1).y));
 g.add(mesh(new THREE.LatheGeometry(path,40),mat));
 const ring=mesh(new THREE.TorusGeometry(.30,.025,10,40),trim,0,.11);ring.rotation.x=Math.PI/2;g.add(ring);
 const ball=(r,y)=>g.add(mesh(new THREE.SphereGeometry(r,24,16),mat,0,y));
 if(type==='p')ball(.155,.47);
 if(type==='r'){
  for(let i=0;i<6;i++){const a=i*Math.PI/3;const m=mesh(new THREE.BoxGeometry(.16,.14,.16),mat,.23*Math.cos(a),.67,.23*Math.sin(a));m.rotation.y=-a;g.add(m)}
 }
 if(type==='b'){
  const top=mesh(new THREE.SphereGeometry(.20,24,16),mat,0,.68);top.scale.y=1.15;g.add(top);ball(.055,.86);
  const slit=mesh(new THREE.BoxGeometry(.034,.21,.022),trim,0,.70,.188);slit.rotation.z=-.5;g.add(slit);
 }
 if(type==='q'){
  for(let i=0;i<8;i++){const a=i*Math.PI/4;g.add(mesh(new THREE.ConeGeometry(.075,.17,12),mat,.25*Math.cos(a),.84,.25*Math.sin(a)))}
  ball(.095,.83);ball(.045,.97);
 }
 if(type==='k'){
  ball(.17,.79);g.add(mesh(new THREE.BoxGeometry(.075,.25,.075),trim,0,.98));
  g.add(mesh(new THREE.BoxGeometry(.23,.07,.075),trim,0,1.015));
 }
 if(type==='n'){
  const shape=new THREE.Shape();
  shape.moveTo(-.23,.27);shape.lineTo(-.19,.52);shape.lineTo(-.30,.66);shape.lineTo(-.10,.79);shape.lineTo(.04,.78);shape.lineTo(.11,.88);shape.lineTo(.18,.76);shape.quadraticCurveTo(.30,.62,.22,.43);shape.lineTo(.13,.27);shape.closePath();
  const head=mesh(new THREE.ExtrudeGeometry(shape,{depth:.18,bevelEnabled:true,bevelThickness:.025,bevelSize:.025,bevelSegments:3,steps:1}),mat,0,0,-.09);g.add(head);
  for(const side of [-1,1])g.add(mesh(new THREE.SphereGeometry(.027,12,8),trim,-.10,.68,side*.116));
 }
 return g;
}
export function createBoard3D({stage,canvas,labels,info,choose,fail,onHover=()=>{}}){
 const renderer=new THREE.WebGLRenderer({canvas,antialias:true,alpha:true});
 renderer.setPixelRatio(Math.min(devicePixelRatio||1,2));renderer.outputColorSpace=THREE.SRGBColorSpace;
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
 renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true;
 const scene=new THREE.Scene(), camera=new THREE.PerspectiveCamera(39,1,.1,100);
 scene.add(new THREE.HemisphereLight(0xeaf3ff,0x79706a,2.1));
 const key=new THREE.DirectionalLight(0xffffff,2.5);key.position.set(-4,10,6);key.castShadow=true;
 Object.assign(key.shadow.camera,{left:-7,right:7,top:7,bottom:-7,near:.5,far:30});key.shadow.mapSize.set(1024,1024);key.shadow.bias=-.0005;key.shadow.normalBias=.02;scene.add(key);
 const rim=new THREE.DirectionalLight(0xabc9ff,1.5);rim.position.set(5,5,-5);scene.add(rim);
 const base=mesh(new THREE.BoxGeometry(8.48,.34,8.48),new THREE.MeshStandardMaterial({color:0x343b43,roughness:.62,metalness:.12}),0,-.20);scene.add(base);
 const frameMaterial=new THREE.MeshStandardMaterial({color:0x8d7956,metalness:.45,roughness:.48});
 for(const side of [-1,1]){
  scene.add(mesh(new THREE.BoxGeometry(8.38,.065,.12),frameMaterial,0,-.015,side*4.09));
  scene.add(mesh(new THREE.BoxGeometry(.12,.065,8.14),frameMaterial,side*4.09,-.015,0));
 }
 const tiles=new Map(), pieces=new Map(), flagCache=new Map(), marks=new Map(), labelEntries=[];
 const loader=new THREE.TextureLoader();loader.setCrossOrigin('anonymous');
 let state=null,selected=null,semantic=true,mode='always',active=false,hover=null,raf=0,failed=false;
 let azimuth=0,elevation=1.03,distance=16.5;
 let motion=null,textureFrame=0;
 const reducedMotion=window.matchMedia('(prefers-reduced-motion: reduce)');
 const ray=new THREE.Raycaster(), ndc=new THREE.Vector2(), projected=new THREE.Vector3();
 const tileGeo=new THREE.PlaneGeometry(.985,.985);
 const plates=new Map(),poles=new Map();let layers={...window.SemanticLayers.presets.play},projection=null,collections=window.SemanticCollections.normalize(null);
 const shieldShape=new THREE.Shape();shieldShape.moveTo(-.18,.18);shieldShape.lineTo(.18,.18);shieldShape.lineTo(.16,-.07);shieldShape.quadraticCurveTo(.12,-.16,0,-.23);shieldShape.quadraticCurveTo(-.12,-.16,-.16,-.07);shieldShape.closePath();
 function shieldGeometry(){const geometry=new THREE.ShapeGeometry(shieldShape);const p=geometry.attributes.position,uv=geometry.attributes.uv;for(let i=0;i<p.count;i++)uv.setXY(i,(p.getX(i)+.18)/.36,(p.getY(i)+.23)/.41);return geometry}
 function mountShield(entry){
  const group=new THREE.Group();
  // A solid heraldic silhouette with an inset, undistorted flag rather than stretching
  // rectangular artwork to fill the pointed shield.
  const edge=new THREE.Mesh(new THREE.ExtrudeGeometry(shieldShape,{depth:.022,bevelEnabled:true,bevelThickness:.009,bevelSize:.009,bevelSegments:2,steps:1}),new THREE.MeshStandardMaterial({color:0xd4bc88,metalness:.4,roughness:.5}));
  const field=new THREE.Mesh(shieldGeometry(),new THREE.MeshStandardMaterial({color:0x38414b,roughness:.56,metalness:.12,side:THREE.DoubleSide}));
  field.scale.setScalar(.88);field.position.z=.033;
  const face=new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.MeshBasicMaterial({color:0xffffff,side:THREE.DoubleSide}));
  face.position.set(0,.043,.038);face.visible=false;
  group.add(edge,field,face);group.scale.setScalar(.88);entry.group.add(group);entry.shield=group;entry.face=face;
 }
 function setMap(material,texture){
  if(material.map!==texture){const hadMap=Boolean(material.map);material.map=texture;if(hadMap!==Boolean(texture))material.needsUpdate=true;}
 }
 function refreshShield(entry,spec){
  if(!entry.shield)mountShield(entry);entry.shieldSpec=spec;entry.shield.visible=!!spec;
  const tex=spec?flag(spec.code).texture:null;
  setMap(entry.face.material,tex||null);entry.face.visible=Boolean(tex);
  if(tex){const image=tex.image,ratio=(image.naturalWidth||image.width)/(image.naturalHeight||image.height);
   const aspect=Number.isFinite(ratio)&&ratio>0?ratio:1.5;
   const w=Math.min(.275,.145*aspect),h=w/aspect;entry.face.scale.set(w,h,1);
  }
 }
 function queueTexturePaint(){
  if(!active||!state||failed||textureFrame)return;
  textureFrame=requestAnimationFrame(()=>{textureFrame=0;if(active&&state&&!failed){paintTiles();repaintShields();draw()}});
 }
 function flag(code){
  if(!flagCache.has(code)){
   const record={texture:null,loading:true};flagCache.set(code,record);
   loader.load('https://flagcdn.com/w320/'+code+'.png',tex=>{
    tex.colorSpace=THREE.SRGBColorSpace;tex.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());record.texture=tex;record.loading=false;
    queueTexturePaint()
   },undefined,()=>{record.loading=false;record.error=true;queueTexturePaint()});
  }
  return flagCache.get(code);
 }
 for(let rank=1;rank<=8;rank++)for(let file=0;file<8;file++){
  const s=String.fromCharCode(97+file)+rank,{x,z}=coord(s);
  const tile=mesh(tileGeo,new THREE.MeshStandardMaterial({color:0xd5c4a5,roughness:.9}),x,0,z);tile.rotation.x=-Math.PI/2;tile.castShadow=false;tile.userData.square=s;scene.add(tile);tiles.set(s,tile);
  const plate=new THREE.Mesh(tileGeo,new THREE.MeshBasicMaterial({transparent:true,opacity:.36,depthWrite:false}));plate.rotation.x=-Math.PI/2;plate.position.set(x,.006,z);plate.visible=false;scene.add(plate);plates.set(s,plate);
  const mark=new THREE.Mesh(new THREE.RingGeometry(.36,.45,40),new THREE.MeshBasicMaterial({color:0x55ffad,side:THREE.DoubleSide,depthWrite:false}));mark.rotation.x=-Math.PI/2;mark.position.set(x,.022,z);mark.visible=false;scene.add(mark);marks.set(s,mark);
 }
 // Low-profile location marker, fixed to the square rather than the character.
 // Decorative objects are intentionally absent from raycast targets.
 const poleGeometry=new THREE.CylinderGeometry(.012,.016,.43,8),finialGeometry=new THREE.SphereGeometry(.025,8,6),bannerGeometry=new THREE.PlaneGeometry(1,1);
 function mountPole(square){
  const {x,z}=coord(square),group=new THREE.Group();group.position.set(x-.29,.006,z-.27);
  const metal=new THREE.MeshBasicMaterial({color:0xd6bf8d,transparent:true,depthWrite:false});
  const pole=new THREE.Mesh(poleGeometry,metal);pole.position.y=.215;
  const finial=new THREE.Mesh(finialGeometry,metal);finial.position.y=.445;
  const banner=new THREE.Mesh(bannerGeometry,new THREE.MeshBasicMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide}));
  banner.position.set(.14,.32,0);group.add(pole,finial,banner);scene.add(group);
  const entry={group,banner,metal};poles.set(square,entry);return entry;
 }
 function paintTiles(){
  for(const s of state.squares){
   const tile=tiles.get(s.square),plate=plates.get(s.square),spec=projection[s.square].plate,record=spec?flag(spec.code):null;
   const dark=(s.square.charCodeAt(0)-97+Number(s.square[1]))%2;
   tile.material.color.set(dark?0x65727c:0xc6c3b5);const poleMode=layers.locationStyle==='pole';
   setMap(plate.material,poleMode?null:record?.texture||null);plate.material.opacity=spec?.opacity??0;plate.visible=!poleMode&&Boolean(record?.texture);
   let marker=poles.get(s.square);
   if(poleMode&&spec){
    if(!marker)marker=mountPole(s.square);
    marker.group.visible=true;marker.metal.opacity=spec.opacity;
    const tex=record?.texture||null;setMap(marker.banner.material,tex);marker.banner.material.opacity=spec.opacity;marker.banner.visible=!!tex;
    if(tex){const image=tex.image,ratio=(image.naturalWidth||image.width)/(image.naturalHeight||image.height),aspect=Number.isFinite(ratio)&&ratio>0?ratio:1.5;
     const w=Math.min(.30,.19*aspect);marker.banner.scale.set(w,w/aspect,1);}
   }else if(marker){marker.group.visible=false;marker.banner.visible=false;setMap(marker.banner.material,null);}
  }
 }
 function repaintShields(){for(const entry of pieces.values())if(entry.shieldSpec)refreshShield(entry,entry.shieldSpec)}
 function removePiece(entry){scene.remove(entry.group);const geometries=new Set(),materials=new Set();entry.group.traverse(o=>{if(o.isMesh){geometries.add(o.geometry);materials.add(o.material)}});for(const geo of geometries)geo.dispose();for(const mat of materials)mat.dispose()}
 function makeLabel(text,kind,square,height,id=null,visibility='always'){
  const el=document.createElement('span');el.className='label3d '+kind;el.dataset.square=square;if(id)el.dataset.characterId=id;el.textContent=text;el.dataset.visibility=visibility;labels.append(el);labelEntries.push({el,kind,square,height,id,visibility});
 }
 function update(next,selection,flags,labelMode,located=null,nextLayers=window.SemanticLayers.presets.play,nextCollections=window.SemanticCollections.normalize(null)){
  cancelMotion();state=next;selected=selection;semantic=flags;mode=labelMode;layers=nextLayers;collections=nextCollections;hover=null;projection=window.SemanticProjection.projectBoard(state,{semantic,layers});
  paintTiles();const seen=new Set();
  for(const s of state.squares){
   const p=s.piece,{x,z}=coord(s.square),mark=marks.get(s.square);
   const legal=selected&&state.legal.some(m=>m.startsWith(selected+s.square));
   const last=state.history.at(-1)?.uci;
   const previous=last&&(last.slice(0,2)===s.square||last.slice(2,4)===s.square);
   const capture=legal&&(s.piece||state.squares.find(x=>x.square===selected)?.piece?.capability==='pawn'&&selected[0]!==s.square[0]);
   const checked=state.check&&p?.symbol===(state.turn==='white'?'K':'k');
   mark.visible=Boolean(checked||legal||selected===s.square||previous||located===s.square);
   mark.material.color.set(checked?0xef6b68:selected===s.square?0xffd05a:legal?(capture?0xffb86b:0x55ffad):located===s.square?0xd7a5ff:0x81c6ff);
   if(!p)continue;seen.add(p.id);let entry=pieces.get(p.id);const appearance=window.SemanticCollections.resolve(collections,p);
   if(entry&&(entry.symbol!==p.symbol||entry.collection!==appearance.id)){removePiece(entry);pieces.delete(p.id);entry=null}
   if(!entry){
    const group=model(p.symbol.toLowerCase(),appearance);scene.add(group);entry={group,symbol:p.symbol,collection:appearance.id};pieces.set(p.id,entry);
   }
   entry.group.scale.setScalar(1);entry.group.position.set(x,.025,z);entry.group.userData.square=s.square;refreshShield(entry,projection[s.square].shield);
  }
  for(const [id,entry] of pieces)if(!seen.has(id)){removePiece(entry);pieces.delete(id)}
  labels.replaceChildren();labelEntries.length=0;
  for(const c of state.journey?.conflict_locations||[])makeLabel('+'+c.context_seconds+'s','context-cost',c.square,.12);
  for(const s of state.squares){
   const visual=projection[s.square];
   if(visual.character)makeLabel(visual.character.text,'character',s.square,heights[s.piece.symbol.toLowerCase()]+.17,visual.character.id,visual.character.visibility);
   if(visual.country)makeLabel(visual.country.text,'country',s.square,.06,null,visual.country.visibility);if(visual.coordinate)makeLabel(visual.coordinate.text,'coordinate',s.square,.04);
  }
  renderer.shadowMap.needsUpdate=true;info.textContent='';draw();
 }
 // A canceled transition always resolves; the controller can render the committed state.
 function cancelMotion(){
  if(!motion)return;
  const m=motion;motion=null;cancelAnimationFrame(m.raf);clearTimeout(m.timer);
  for(const entry of pieces.values())entry.group.scale.setScalar(1);
  m.resolve();
 }
 function animate(next,style='character'){
  const plan=planJourney(state,next);
  if(!active||failed||reducedMotion.matches||!plan||document.hidden)return Promise.resolve();
  cancelMotion();
  return new Promise(resolve=>{
   const job={resolve,raf:0,timer:0};motion=job;
   const start=performance.now();
   const promotes=plan.movers.some(m=>m.promotion);
   const total=plan.duration+(promotes?260:0);
   // Bound completion even if requestAnimationFrame is throttled.
   job.timer=setTimeout(()=>{if(motion===job)cancelMotion()},total+250);
   let promoted=false;
   function frame(now){
    if(motion!==job)return;
    if(!active||failed||document.hidden||reducedMotion.matches){cancelMotion();return}
    const elapsed=now-start,t=Math.min(1,elapsed/plan.duration);
    for(const m of plan.movers){
     const entry=pieces.get(m.id);if(!entry)continue;
     const a=coord(m.from),b=coord(m.to),p=pose(m,t,style);
     entry.group.position.set(a.x+(b.x-a.x)*p.fraction,.025+p.lift,a.z+(b.z-a.z)*p.fraction);
    }
    for(const m of plan.captures){
     const entry=pieces.get(m.id);if(entry)entry.group.scale.setScalar(Math.max(.001,1-Math.max(0,(t-.48)/.52)));
    }
    if(promotes&&t===1){
     if(!promoted){
      promoted=true;
      for(const m of plan.movers.filter(m=>m.promotion)){
       const p=next.squares.find(s=>s.piece?.id===m.id)?.piece;
       if(!p)continue;
       const old=pieces.get(m.id);if(old)removePiece(old);
       const appearance=window.SemanticCollections.resolve(collections,p);
       const group=model(p.symbol.toLowerCase(),appearance);
       const {x,z}=coord(m.to);group.position.set(x,.025,z);group.userData.square=m.to;
       scene.add(group);const entry={group,symbol:p.symbol,collection:appearance.id};pieces.set(m.id,entry);refreshShield(entry,window.SemanticProjection.projectSquare(next.squares.find(s=>s.square===m.to),{semantic,layers}).shield);
       const label=labelEntries.find(l=>l.id===m.id);
       if(label){label.height=heights[p.symbol.toLowerCase()]+.17;label.el.textContent=p.name+' ★'}
      }
     }
     const pulse=Math.min(1,(elapsed-plan.duration)/260);
     for(const m of plan.movers.filter(m=>m.promotion))pieces.get(m.id)?.group.scale.setScalar(1+.23*Math.sin(Math.PI*pulse));
    }
    renderer.shadowMap.needsUpdate=true;draw();
    if(elapsed>=total){cancelMotion();return}
    job.raf=requestAnimationFrame(frame);
   }
   job.raf=requestAnimationFrame(frame);
  });
 }
 function placeCamera(){
  const r=distance*Math.cos(elevation);
  camera.position.set(r*Math.sin(azimuth),distance*Math.sin(elevation),r*Math.cos(azimuth));camera.lookAt(0,.08,0);camera.updateMatrixWorld();
 }
 function draw(){
  if(!active||failed)return;
  placeCamera();for(const marker of poles.values())if(marker.group.visible){marker.group.rotation.y=azimuth;marker.banner.quaternion.copy(camera.quaternion).premultiply(marker.group.quaternion.clone().invert());}for(const entry of pieces.values()){if(!entry.shield)continue;const shield=entry.shield;shield.position.set(.24*Math.cos(azimuth)+.25*Math.sin(azimuth),.27,-.24*Math.sin(azimuth)+.25*Math.cos(azimuth));shield.quaternion.copy(camera.quaternion);}renderer.render(scene,camera);
  drawLabels();
 }
 function drawLabels(){
  if(!active||failed)return;
  const w=stage.clientWidth,h=stage.clientHeight;
  for(const l of labelEntries){
   const {x,z}=coord(l.square);
   const group=l.id?pieces.get(l.id)?.group:null;
   projected.set(group?group.position.x:x,group?l.height+group.position.y-.025:l.height,group?group.position.z:z+(l.kind==='country'?.36:l.kind==='coordinate'?-.35:l.kind==='context-cost'?-.30:0)).project(camera);
   l.el.hidden=Boolean(group&&group.scale.x<.15)||projected.z>1||projected.z< -1||!window.SemanticLayers.visible(l.visibility,l.square,hover,selected);
   l.el.style.left=((projected.x*.5+.5)*w)+'px';l.el.style.top=((-.5*projected.y+.5)*h)+'px';
  }
 }
 function resize(){
  if(!active)return;const w=stage.clientWidth,h=stage.clientHeight;if(!w||!h)return;
  camera.aspect=w/h;camera.updateProjectionMatrix();renderer.setSize(w,h,false);draw();
 }
 const observer=new ResizeObserver(resize);observer.observe(stage);
 function hit(e){
  const r=canvas.getBoundingClientRect();ndc.set((e.clientX-r.left)/r.width*2-1,-(e.clientY-r.top)/r.height*2+1);ray.setFromCamera(ndc,camera);
  const targets=[...tiles.values(),...Array.from(pieces.values(),p=>p.group)];
  const hits=ray.intersectObjects(targets,true);
  for(const item of hits){let o=item.object,visible=true;while(o&&!o.userData.square){if(!o.visible){visible=false;break}o=o.parent}if(visible&&o?.visible&&o.userData.square)return o.userData.square}return null;
 }
 const pointers=new Map();let drag=false,down=null,pinch=0;
 canvas.addEventListener('pointerdown',e=>{if(!active)return;canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});if(pointers.size===1){drag=false;down={x:e.clientX,y:e.clientY}}else{drag=true;const p=[...pointers.values()];pinch=Math.hypot(p[0].x-p[1].x,p[0].y-p[1].y)}});
 canvas.addEventListener('pointermove',e=>{
  const prev=pointers.get(e.pointerId);
  if(prev){pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
   if(pointers.size===2){const p=[...pointers.values()],d=Math.hypot(p[0].x-p[1].x,p[0].y-p[1].y);if(pinch&&d)distance=THREE.MathUtils.clamp(distance*pinch/d,11,23);pinch=d;drag=true;if(hover){hover=null;onHover(null);info.textContent=''}draw();return}
   if(pointers.size===1&&down){if(Math.hypot(e.clientX-down.x,e.clientY-down.y)>5)drag=true;if(drag){if(hover){hover=null;onHover(null);info.textContent=''}azimuth-=(e.clientX-prev.x)*.009;elevation=THREE.MathUtils.clamp(elevation+(e.clientY-prev.y)*.006,.56,1.565);draw();return}}
  }
  const nextHover=hit(e);if(nextHover===hover)return;hover=nextHover;onHover(hover);const s=state?.squares.find(s=>s.square===hover);
  info.textContent=s?(semantic?(mode==='none'?'':s.name+' · '):'')+s.square+(s.piece?' · '+s.piece.name+' ('+s.piece.capability+')':''):'';
  canvas.style.cursor=hover?'pointer':'grab';drawLabels();
 });
 canvas.addEventListener('pointerup',e=>{if(!pointers.has(e.pointerId))return;const tap=!drag&&pointers.size===1;pointers.delete(e.pointerId);if(!pointers.size){down=null;pinch=0}if(tap&&!motion){const square=hit(e);if(square)choose(square)}});
 canvas.addEventListener('pointercancel',e=>{pointers.delete(e.pointerId);drag=true;down=null;pinch=0});
 canvas.addEventListener('pointerleave',()=>{hover=null;onHover(null);info.textContent='';drawLabels()});
 canvas.addEventListener('wheel',e=>{e.preventDefault();distance=THREE.MathUtils.clamp(distance*Math.exp(e.deltaY*.001),11,23);draw()},{passive:false});
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();failed=true;cancelAnimationFrame(textureFrame);textureFrame=0;cancelMotion();fail('WebGL context lost; reload to retry 3D. 2D remains playable.')});
 // Detached scalar inventory of the settled scene, not the projection input.
 // Useful for conformance checks; never exposes meshes, materials or state references.
 function inspectScene(){
  if(!active||failed||motion||!state)return null;
  const textureCode=map=>map?[...flagCache].find(([,r])=>r.texture===map)?.[0]??null:null;
  const rows=Object.fromEntries([...plates].map(([square,plate])=>{
   const marker=poles.get(square),banner=marker?.group.visible&&marker.banner.visible?marker.banner:null;
   return [square,{
    plate:plate.visible?{code:textureCode(plate.material.map),opacity:plate.material.opacity,style:'plate'}:banner?{code:textureCode(banner.material.map),opacity:banner.material.opacity,style:'pole'}:null,
    piece:null,shield:null,character:null,country:null,coordinate:null
   }];
  }));
  for(const [id,entry] of pieces){
   const square=entry.group.userData.square,row=rows[square];
   if(!row)throw Error('Scene piece without board square');
   const pos=coord(square);
   row.piece={id,symbol:entry.symbol,atSquare:Math.abs(entry.group.position.x-pos.x)<1e-6&&Math.abs(entry.group.position.z-pos.z)<1e-6};
   if(entry.shield?.visible)row.shield={code:textureCode(entry.face.material.map),artwork:entry.face.visible,attached:entry.shield.parent===entry.group};
  }
  for(const label of labelEntries){
   if(label.kind==='context-cost')continue; // separately verified Journey-only cost overlay
   const row=rows[label.el.dataset.square],kind=label.kind;
   if(!row||row[kind]!==null)throw Error('Duplicate or misplaced scene label');
   row[kind]={text:label.el.textContent,visibility:label.visibility,...(kind==='character'?{id:label.el.dataset.characterId}:{})};
  }
  return rows;
 }
 function inspectAppearances(){
  if(!active||failed||motion||!state)return null;
  return Object.fromEntries([...pieces].map(([id,entry])=>{const [body,trim]=entry.group.children;
   return [id,{square:entry.group.userData.square,symbol:entry.symbol,collection:entry.collection,body:'#'+body.material.color.getHexString(),trim:'#'+trim.material.color.getHexString(),roughness:body.material.roughness,metalness:body.material.metalness}];
  }));
 }
 return {update,animate,inspectScene,inspectAppearances,isFailed:()=>failed,setActive(on){active=on&&!failed;if(!active){cancelAnimationFrame(textureFrame);textureFrame=0;cancelMotion()}if(active){resize()}},setOrientation(black){azimuth=black?Math.PI:0;draw()},flip(){azimuth+=Math.PI;draw()},overhead(){elevation=1.565;draw()},tabletop(){elevation=.84;draw()},zoom(factor){distance=THREE.MathUtils.clamp(distance*factor,11,23);draw()},home(){azimuth=0;elevation=1.03;distance=16.5;draw()}};
}
