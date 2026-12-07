/* ================= STORY SCENES: the Starfall Ark. Every part you bring home is built on the drydock in front of you ================= */
const QI=t=>QUESTS.findIndex(q=>q.t==t);
const past=t=>{const k=typeof t=='number'?t:QI(t);return k>=0&&S&&(S.q>k||(S.q==k&&qDone(QUESTS[k])))};
const GEMC={Bloom:'#ff6fb8',Reef:'#2affd0',Flame:'#ff7a1a',Frost:'#8ad8ff',Shadow:'#b46aff'};
const GEMN=['Bloom','Reef','Flame','Frost','Shadow'];
const V3=(x,y,z)=>new T3.Vector3(x,y,z),ez=k=>k<.5?2*k*k:1-(-2*k+2)**2/2;
const lerpV=(a,b,k,h=0)=>V3(a.x+(b.x-a.x)*k,a.y+(b.y-a.y)*k+Math.sin(k*Math.PI)*h,a.z+(b.z-a.z)*k);
const pChest=()=>V3(P.x,P.y+1.25,P.z);
const yawFrom=(fx,fz,tx,tz)=>Math.atan2(fx-tx,fz-tz);
document.body.insertAdjacentHTML('beforeend','<div id="lbT"></div><div id="lbB"></div><div id="cap" class="fs" hidden></div>');
{const st=document.createElement('style');st.textContent=`#lbT,#lbB{position:fixed;left:0;right:0;height:0;background:#000;z-index:60;transition:height .45s;pointer-events:none}#lbT{top:0}#lbB{bottom:0}
body.cut #lbT,body.cut #lbB{height:10vh}
body.cut #msg,body.cut #hud,body.cut #quest,body.cut #btns,body.cut #touch,body.cut #hint,body.cut #buffs,body.cut #np,body.cut #toast,body.cut #chatlog{visibility:hidden!important}
#cap{position:fixed;left:50%;bottom:calc(10vh + 12px);transform:translateX(-50%);z-index:61;width:max-content;max-width:min(760px,92vw);text-align:center;font-size:20px;line-height:1.35;pointer-events:none}
#cap b{color:#7a3a10;margin-right:6px}`;document.head.appendChild(st)}
function caption(who,t){const c=$('#cap');if(!t){c.hidden=true;return}c.innerHTML=(who?`<b>${who}:</b>`:'')+t;c.hidden=false}

/* ---- engine: steps of {t, go(), up(k,dt), cap:[who,text]} with a free camera ---- */
let CUT=null,ARMS=0,LANT_OVER=null,ARK_OVER=null;const CC={pos:V3(0,0,0),look:V3(0,0,0),tp:V3(0,0,0),tl:V3(0,0,0),sp:2.4};const SOBJ=[];
function camTo(px,py,pz,lx,ly,lz,sp){CC.tp.set(px,py,pz);CC.tl.set(lx,ly,lz);CC.sp=sp||2.4}
function orbit(x,y,z,dist,yaw,pitch,sp){camTo(x+Math.sin(yaw)*Math.cos(pitch)*dist,y+Math.sin(pitch)*dist,z+Math.cos(yaw)*Math.cos(pitch)*dist,x,y,z,sp)}
const _rc=new T3.Raycaster();
function houseHit(o,dir,dist){const H=(Wd&&Wd.houses)||[],T=(Wd&&Wd.trees)||[],th=Wd&&Wd.i==5?2:1.6;for(let d=.8;d<dist;d+=.4){const px=o.x+dir.x*d,py=o.y+dir.y*d,pz=o.z+dir.z*d;for(const b of (Wd&&Wd.bigT)||[])if(py<15&&Math.hypot(px-b.x,pz-b.z)<b.r)return true;if(py>6)continue;for(const h of H)if(py<4.5&&px>h.x-.4&&px<h.x1+1.4&&pz>h.y-.4&&pz<h.y1+1.4)return true;
  for(const t of T)if(Math.hypot(px-t.x,pz-t.z)<(py-t.y>th?1.3:.4))return true}return false}
function orbitC(x,y,z,dist,yaw,pitch,sp){const occ=((Wd&&Wd.occ)||[]).concat(YACHT&&YACHT.parent?[YACHT]:[]),o=V3(x,y,z);for(const d of[0,.6,-.6,1.2,-1.2,1.8,-1.8,2.5,-2.5,3.14]){const yw=yaw+d,dir=V3(Math.sin(yw)*Math.cos(pitch),Math.sin(pitch),Math.cos(yw)*Math.cos(pitch));_rc.set(o,dir);_rc.far=dist;_rc.camera=camera;
  const hit=_rc.intersectObjects(occ,true).find(h=>h.distance>.4);if(!hit&&!houseHit(o,dir,dist))return orbit(x,y,z,dist,yw,pitch,sp)}return orbit(x,y,z,dist,yaw,Math.min(1.2,pitch+.6),sp)}
function sAdd(o){scene.add(o);SOBJ.push(o);return o}
function playScene(steps,done){if(CUT)return false;if(D)closeDlg();if(M)closeMenu();CUT={steps,i:-1,t:0,done};CC.pos.copy(camera.position);CC.look.copy(camLook);CC.tp.copy(CC.pos);CC.tl.copy(CC.look);
  document.body.classList.add('cut');$('#fishui').hidden=true;BM.v=0;P.vx=P.vz=0;nextStep();return true}
function nextStep(){CUT.i++;CUT.t=0;const st=CUT.steps[CUT.i];if(!st)return endScene();if(st.cap)caption(st.cap[0],st.cap[1]);if(st.go)st.go()}
function endScene(){const d=CUT.done,qd=CUT.q||[];CUT=null;setTimeout(()=>{for(const a of qd)say(...a)},300);ARMS=0;caption('');document.body.classList.remove('cut');for(const o of SOBJ.splice(0))scene.remove(o);camPos.copy(CC.pos);camLook.copy(CC.look);hud();renderQuest();if(d)d()}
function cutTick(dt){if(!CUT)return;const st=CUT.steps[CUT.i];CUT.t+=dt;if(st&&st.up)st.up(Math.min(1,CUT.t/st.t),dt);if(CUT&&st===CUT.steps[CUT.i]&&CUT.t>=st.t)nextStep()}
function cutSkip(){if(!CUT)return;const st=CUT.steps[CUT.i];if(st&&CUT.t<st.t-.05)CUT.t=st.t-.02}

/* ---- props ---- */
const GEMG=new T3.OctahedronGeometry(.16,0);
const halo=(col,s,op=.75)=>{const h=new T3.Sprite(new T3.SpriteMaterial({map:ROUND,color:col,transparent:true,opacity:op,blending:T3.AdditiveBlending,depthWrite:false}));h.scale.setScalar(s);return h};
function gemObj(col,s=1){const g=new T3.Group(),m=new T3.Mesh(GEMG,new T3.MeshBasicMaterial({color:col}));m.scale.set(s,s*1.45,s);g.add(m);
  const w=new T3.Mesh(GEMG,new T3.MeshBasicMaterial({color:'#ffffff'}));w.scale.set(s*.45,s*.65,s*.45);w.position.set(-.03*s,.05*s,.08*s);g.add(w);
  const h=halo(col,1.3*s);g.add(h);g.userData.m=m;g.userData.h=h;return g}
function chestObj(c1='#9a6a3a',c2='#c8a040'){const g=new T3.Group(),b=mesh(new T3.BoxGeometry(.7,.42,.48),mat(c1));b.position.y=.21;g.add(b);
  for(const x of[-.26,.26]){const s=mesh(new T3.BoxGeometry(.07,.44,.5),mat(c2));s.position.set(x,.21,0);g.add(s)}
  const lid=new T3.Group();lid.position.set(0,.42,-.24);const l=mesh(new T3.BoxGeometry(.72,.16,.5),mat(dk(c1,.1)));l.position.set(0,.08,.24);lid.add(l);const lk=mesh(new T3.BoxGeometry(.12,.14,.05),mat(c2));lk.position.set(0,0,.5);lid.add(lk);g.add(lid);g.userData.lid=lid;return g}
function conchObj(){const g=new T3.Group(),c=mesh(new T3.ConeGeometry(.16,.46,9),mat('#ffb3c6'));c.rotation.z=Math.PI/2;g.add(c);const s=mesh(new T3.SphereGeometry(.15,10,8),mat('#ffd6e0'));s.position.x=.16;s.scale.set(.7,1,1);g.add(s);g.add(halo('#7ad7ff',1.4,.6));return g}
function bookObj(c1='#4a2a6a',c2='#ffd23f'){const g=new T3.Group(),b=mesh(new T3.BoxGeometry(.4,.08,.3),mat(c1));g.add(b);const p=mesh(new T3.BoxGeometry(.37,.06,.27),mat('#f2e8c8'));p.position.y=.02;g.add(p);
  const s=mesh(new T3.BoxGeometry(.08,.02,.08),mat(c2));s.position.set(0,.05,0);g.add(s);return g}
function compassObj(s=1){const g=new T3.Group(),b=mesh(new T3.CylinderGeometry(.22*s,.24*s,.08*s,16),mat('#c8a040'));g.add(b);const f=new T3.Mesh(new T3.CylinderGeometry(.18*s,.18*s,.02*s,16),new T3.MeshBasicMaterial({color:'#d8f4ff'}));f.position.y=.045*s;g.add(f);
  const n=new T3.Group();n.position.y=.06*s;const a=new T3.Mesh(new T3.BoxGeometry(.03*s,.015*s,.3*s),new T3.MeshBasicMaterial({color:'#e8382a'}));a.position.z=.0;n.add(a);g.add(n);g.userData.needle=n;
  const r=mesh(new T3.TorusGeometry(.05*s,.015*s,5,10),mat('#c8a040'));r.position.set(0,0,-.27*s);r.rotation.x=Math.PI/2;g.add(r);g.add(halo('#ffe066',1.1*s,.55));return g}
function eggObj(s=1){const g=new T3.Group(),e=new T3.Mesh(new T3.SphereGeometry(.3*s,18,14),new T3.MeshPhongMaterial({color:'#bcd4ff',emissive:'#2a4ad0',emissiveIntensity:.3,shininess:80}));e.scale.set(1,1.3,1);g.add(e);
  for(let k=0;k<12;k++){const a=k*2.4,y=Math.sin(k*1.7)*.8,c=Math.sqrt(1-y*y),d=new T3.Mesh(new T3.SphereGeometry(.03*s,5,4),new T3.MeshBasicMaterial({color:k%3?'#ffffff':'#ffe066'}));d.position.set(Math.cos(a)*c*.29*s,y*.38*s,Math.sin(a)*c*.29*s);g.add(d)}
  const h=halo('#8ab4ff',1.5*s,.4);g.add(h);g.userData.e=e;g.userData.h=h;return g}
function logObj(){const g=new T3.Group(),l=mesh(new T3.CylinderGeometry(.22,.26,2.4,9),mat('#7a4a32'));l.rotation.z=Math.PI/2;g.add(l);for(const x of[-1.2,1.2]){const c=new T3.Mesh(new T3.CircleGeometry(.22,10),new T3.MeshBasicMaterial({color:'#ffb3d1',side:T3.DoubleSide}));c.position.x=x+(x>0?.01:-.01);c.rotation.y=Math.PI/2;g.add(c)}
  g.add(halo('#ffb3d1',2.4,.5));return g}
function rudderObj(){const g=new T3.Group(),p=mesh(new T3.BoxGeometry(.08,1,.6),mat('#2a2a32'));g.add(p);const e=new T3.Mesh(new T3.BoxGeometry(.1,1.02,.06),new T3.MeshBasicMaterial({color:'#ff6a1a'}));e.position.z=-.31;g.add(e);
  const t=mesh(new T3.CylinderGeometry(.04,.04,1.4,6),mat('#3a3a44'));t.position.set(0,.3,.3);g.add(t);g.add(halo('#ff7a1a',1.6,.5));return g}
function heartObj(s=1){const g=new T3.Group(),c=new T3.Mesh(new T3.IcosahedronGeometry(.32*s,1),new T3.MeshBasicMaterial({color:'#ffb040'}));g.add(c);const sh=new T3.Mesh(new T3.IcosahedronGeometry(.4*s,0),new T3.MeshBasicMaterial({color:'#ff4a10',wireframe:true}));g.add(sh);
  const h=halo('#ff7a1a',2.4*s,.8);g.add(h);g.userData.sh=sh;return g}
const VEX_L={shirt:'#5a2a7a',pants:'#2a1a3a',hair:'#f4f0e8',skin:'#e8c0a0',top:'coat',inner:'#f4efe4',legs:'jeans',boots:'#1a1010',hatT:'tricorn',hat:'#c8a040',hairT:'swoop',btn:'#ffd23f',shades:1,scarf:'#ffd23f'};
let VEX=null;function vex(){if(!VEX){VEX=makeChar(VEX_L);VEX.userData={walk:0}}return VEX}
function walkActor(a,from,to,k,dt,sp){const p=lerpV(from,to,k);a.root.position.copy(p);a.root.rotation.y=Math.atan2(to.x-from.x,to.z-from.z);a.walk=(a.walk||0)+dt*sp*2.9;animChar(a,a.walk,k<1?sp:0,clockT,null,0,dt)}
const handPos=a=>{const h=a.elR.getWorldPosition(V3(0,0,0));h.y-=.25;return h};
const YSAIL=new T3.MeshPhongMaterial({color:'#fff8e8',side:T3.DoubleSide});
function makeYacht(){const g=new T3.Group(),B=new Batch();
  B.add(GEO.box,m4(0,.25,0,0,0,0,1.9,.95,5),'#f4efe4',.02);B.add(GEO.box,m4(0,.25,2.6,0,Math.PI/4,0,1.3,.93,1.3),'#f4efe4',.02);
  B.add(GEO.box,m4(0,.75,0,0,0,0,1.7,.1,5),'#8a5a30',.03);B.add(GEO.box,m4(0,1.2,-1.6,0,0,0,1.4,.85,1.6),'#5a2a7a',.02);B.add(GEO.box,m4(0,1.66,-1.6,0,0,0,1.5,.08,1.7),'#ffd23f',0);
  B.add(GEO.box,m4(0,.72,0,0,0,0,1.95,.14,5.05),'#ffd23f',0);B.add(GEO.box,m4(0,.05,0,0,0,0,1.96,.12,5.06),'#ffd23f',0);
  B.add(GEO.cyl,m4(0,3.6,.5,0,0,0,.09,5.8,.09),'#c8a040',0);B.add(GEO.cyl,m4(0,1.1,3.3,1.2,0,0,.06,2.4,.06),'#c8a040',0);
  const m=B.build(VCM,true,true);g.add(m);addOutline(m,.03);
  for(const[z,y,w,h]of[[.62,3.9,2.6,2.6]]){const s=new T3.Mesh(new T3.PlaneGeometry(w,h,4,4),YSAIL);const p=s.geometry.attributes.position;for(let k=0;k<p.count;k++)p.setZ(k,Math.cos(p.getX(k)/w*3)*.25);s.geometry.computeVertexNormals();s.position.set(0,y,z);s.rotation.y=Math.PI/2;s.castShadow=true;g.add(s)}
  const v=new T3.Mesh(new T3.CircleGeometry(.6,16),new T3.MeshBasicMaterial({color:'#ffd23f',side:T3.DoubleSide}));v.position.set(.06,4,.62);v.rotation.y=Math.PI/2;g.add(v);
  const f=new T3.Mesh(new T3.PlaneGeometry(.8,.45),new T3.MeshBasicMaterial({color:'#7a3aaa',side:T3.DoubleSide}));f.position.set(0,6.4,.1);f.rotation.y=Math.PI/2;g.add(f);g.userData.flag=f;return g}
let YACHT=null;const yachtObj=()=>YACHT||(YACHT=makeYacht());

/* ---- world props: the lighthouse, the Ark drydock, the temple, the caldera, the yacht ---- */
function findSpot(W,px,pz,rad){const C=[];for(let z=2;z<W.h-2;z++)for(let x=2;x<W.w-2;x++)C.push([x,z,Math.hypot(x+.5-px,z+.5-pz)]);C.sort((a,b)=>a[2]-b[2]);
  for(const[x,z]of C){let ok=true;for(let dz=-rad;dz<=rad&&ok;dz++)for(let dx=-rad;dx<=rad&&ok;dx++){const t=W.get(x+dx,z+dz);if(t!=GRASS&&t!=SAND)ok=false}if(!ok)continue;const cx=x+.5,cz=z+.5;
    if((W.trees||[]).some(t=>Math.hypot(t.x-cx,t.z-cz)<rad+1.3)||(W.props||[]).some(p=>Math.hypot(p.x-cx,p.z-cz)<rad+(p.r||1))||W.npcs.some(n=>Math.hypot(n.tx-cx,n.ty-cz)<rad+3)||W.houses.some(h=>Math.hypot(h.cx-cx,h.cz-cz)<rad+3.5))continue;return{x:cx,z:cz,y:finalH(W,cx,cz)}}return null}
function buildLantern(W,grp){const I=ISL[0],sp=findSpot(W,I.cx+12,I.cy-5,1);if(!sp)return;const g=new T3.Group(),B=new Batch(),y=sp.y;g.position.set(sp.x,0,sp.z);g.rotation.y=Math.atan2(I.cx-sp.x,I.cy-sp.z);
  B.add(GEO.cyl,m4(0,y+.2,0,0,0,0,1.45,.5,1.45),'#8f887a',.05);B.add(rug(new T3.CylinderGeometry(.8,1,1,12,3),.03,2),m4(0,y+2.75,0,0,0,0,1.05,5,1.05),'#f1ebdd',.02);
  B.add(GEO.cyl,m4(0,y+1.6,0,0,0,0,1.05,.45,1.05),'#c8382a',0);B.add(GEO.cyl,m4(0,y+3.65,0,0,0,0,.97,.45,.97),'#c8382a',0);
  B.add(GEO.box,m4(0,y+.85,1.0,0,0,0,.6,1.1,.14),'#5a3a24',0);B.add(GEO.box,m4(0,y+1.45,1.04,0,0,0,.7,.1,.1),'#3a3a44',0);
  for(const h of[2.6,4.3])B.add(GEO.box,m4(0,y+h,.93-(h-2.6)*.05,0,0,0,.3,.42,.08),'#2a3a4a',0);
  B.add(GEO.cyl,m4(0,y+5.35,0,0,0,0,1.2,.2,1.2),'#3a3a44',0);for(let k=0;k<10;k++){const a=k/10*6.283;B.add(GEO.cyl,m4(Math.cos(a)*1.12,y+5.62,Math.sin(a)*1.12,0,0,0,.03,.4,.03),'#3a3a44',0)}
  for(let k=0;k<6;k++){const a=k/6*6.283;B.add(GEO.box,m4(Math.cos(a)*.6,y+6,Math.sin(a)*.6,0,-a,0,.06,1.05,.06),'#2a2a30',0)}
  B.add(GEO.cyl,m4(0,y+6.55,0,0,0,0,.72,.12,.72),'#2a2a30',0);
  const m=B.build(VCM,true,true);g.add(m);addOutline(m,.04);
  const rail=new T3.Mesh(new T3.TorusGeometry(1.12,.03,5,30),bmat('#3a3a44'));rail.rotation.x=Math.PI/2;rail.position.y=y+5.8;g.add(rail);
  const roof=mesh(new T3.ConeGeometry(.86,.9,10),mat('#c8382a'),true);roof.position.y=y+7.05;g.add(roof);const fin=mesh(new T3.SphereGeometry(.12,8,6),mat('#ffd23f'));fin.position.y=y+7.6;g.add(fin);
  const glass=new T3.Mesh(new T3.CylinderGeometry(.62,.62,1.05,12,1,true),new T3.MeshPhongMaterial({color:'#bfe8ff',transparent:true,opacity:.28,shininess:120,side:T3.DoubleSide,depthWrite:false}));glass.position.y=y+6;g.add(glass);
  const lamp=new T3.Mesh(new T3.SphereGeometry(.28,14,10),new T3.MeshBasicMaterial({color:'#3a3a44'}));lamp.position.y=y+6;g.add(lamp);
  const hl=halo('#ffffff',4,0);hl.position.y=y+6;g.add(hl);
  const socks=[];for(let k=0;k<5;k++){const a=k/5*6.283+.3,s=gemObj('#3a3a44',.8);s.position.set(Math.cos(a)*.92,y+5.62,Math.sin(a)*.92);s.userData.h.visible=false;g.add(s);
    const ped=mesh(new T3.CylinderGeometry(.09,.12,.16,6),mat('#3a3a44'));ped.position.set(Math.cos(a)*.92,y+5.48,Math.sin(a)*.92);g.add(ped);socks.push(s)}
  const beam=new T3.Group();beam.position.y=y+6;for(const s of[1,-1]){const b=new T3.Mesh(new T3.CylinderGeometry(.2,2.2,22,14,1,true),new T3.MeshBasicMaterial({color:'#ffffff',transparent:true,opacity:0,blending:T3.AdditiveBlending,depthWrite:false,side:T3.DoubleSide,fog:false}));b.rotation.z=s*Math.PI/2;b.position.x=s*11;b.raycast=()=>{};beam.add(b)}g.add(beam);hl.raycast=()=>{};glass.raycast=()=>{};
  grp.add(g);(W.occ||(W.occ=[])).push(g);W.props.push({x:sp.x,z:sp.z,r:1.55});W.lant={x:sp.x,z:sp.z,y,g,lamp,halo:hl,socks,beam,glass,top:V3(sp.x,y+6,sp.z)}}
function lanternGems(){return LANT_OVER||GEMN}
const _lc=new T3.Color(),_lc2=new T3.Color();
function tickLantern(dt){const L=Wd&&Wd.lant;if(!L||!S)return;const gs=lanternGems(),n=gs.length;
  L.socks.forEach((s,k)=>{const nm=GEMN[k],on=gs.includes(nm);s.userData.m.material.color.set(on?GEMC[nm]:'#3a3a44');s.userData.h.visible=on;s.rotation.y+=dt*(on?1.5:.2)});
  if(n){_lc.set('#000000');for(const nm of gs)_lc.add(_lc2.set(GEMC[nm]));_lc.multiplyScalar(1/n).lerp(_lc2.set('#ffffff'),.25+n*.08)}else _lc.set('#3a3a44');
  L.lamp.material.color.copy(_lc);L.glass.material.color.copy(n?_lc:_lc2.set('#bfe8ff'));L.glass.material.emissive.copy(n?_lc:_lc2.set('#000000')).multiplyScalar(n?.55:0);L.glass.material.opacity=n?.5+n*.06:.28;L.halo.material.color.copy(_lc);L.halo.material.opacity=n?.55+n*.09+Math.sin(clockT*3)*.05:0;L.halo.scale.setScalar(3+n*1.1);
  L.beam.visible=n>0;L.beam.rotation.y+=dt*(.35+n*.08);for(const b of L.beam.children){b.material.color.copy(_lc);b.material.opacity=n?.05+n*.03:0}}

/* the Ark: built part by part on a drydock on Blossom Cove's shore */
const ARKP=['cradle','compass','keel','ribs','planks','rudder','mast','sails','engine','figurehead','nest','egg'];
const arkT=u=>Math.max(.06,Math.pow(Math.max(0,1-Math.pow(Math.abs(u-.5)*2,2.4)),.55)*(u>.5?1-(u-.5)*.35:1));
function shellGeo(L,R,H,n=18,m=10){const pos=[],idx=[];for(let i=0;i<=n;i++){const u=i/n,z=(u-.5)*L,t=arkT(u);for(let j=0;j<=m;j++){const a=j/m*Math.PI;pos.push(Math.cos(a)*R*t,-Math.sin(a)*H*Math.max(t,.3),z)}}
  for(let i=0;i<n;i++)for(let j=0;j<m;j++){const a=i*(m+1)+j,b=a+m+1;idx.push(a,b,a+1,b,b+1,a+1)}const g=new T3.BufferGeometry();g.setAttribute('position',new T3.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals();return g}
function arkSpot(W,HD=7,TC=1){const S3=W.spawn3||(W.boat?{x:W.boat.x,z:W.boat.y}:null),I=ISL[0],C=[],land=t=>t==GRASS||t==SAND||t==PATH||t==TREE,wat=t=>t==DEEP||t==SHAL;
  for(let z=3;z<W.h-3;z++)for(let x=3;x<W.w-3;x++){let ok=true;for(let dz=-2;dz<=2&&ok;dz++)for(let dx=-2;dx<=2&&ok;dx++)if(!land(W.get(x+dx,z+dz)))ok=false;if(!ok)continue;const cx=x+.5,cz=z+.5;
    if(W.houses.some(h=>Math.hypot((h.cx!=null?h.cx:(h.x+h.x1)/2+.5)-cx,(h.cz!=null?h.cz:(h.y+h.y1)/2+.5)-cz)<HD)||W.npcs.some(n=>Math.hypot(n.tx-cx,n.ty-cz)<4.5)||(W.props||[]).some(p=>Math.hypot(p.x-cx,p.z-cz)<(p.r>1?6:2.6))||(S3&&Math.hypot(S3.x-cx,S3.z-cz)<6))continue;
    let wx=0,wz=0,n=0;for(let dz=-6;dz<=6;dz++)for(let dx=-6;dx<=6;dx++){const t=W.get(x+dx,z+dz);if(t===undefined||wat(t)){const d=Math.hypot(dx,dz);if(d<=6){wx+=dx/(d||1);wz+=dz/(d||1);n++}}}if(!n)continue;
    const l=Math.hypot(wx,wz)||1;C.push({x:cx,z:cz,ox:wx/l,oz:wz/l,sc:n})}
  C.sort((a,b)=>b.sc-a.sc);
  for(const c of C){const ry=Math.atan2(c.ox,c.oz);if(TC&&(W.trees||[]).some(t=>{const rx=t.x-c.x,rz=t.z-c.z,al=rx*c.ox+rz*c.oz,pe=Math.abs(-rx*c.oz+rz*c.ox);return Math.abs(al)<(TC>1?3.6:4)&&pe<(TC>1?1.5:2.2)}))continue;
    let ok=true;for(let u=-3.4;u<=3.4&&ok;u+=.5)for(const w of[-1.2,0,1.2]){const tx=c.x+c.ox*u-c.oz*w,tz=c.z+c.oz*u+c.ox*w;if(!land(W.get(Math.floor(tx),Math.floor(tz))))ok=false}if(!ok)continue;
    return{x:c.x,z:c.z,ox:c.ox,oz:c.oz,ry}}return null}
function siteReserve(W,px,pz,HD,CR){const land=t=>t==GRASS||t==SAND||t==PATH||t==TREE;let best=null,bd=1e9;for(let z=3;z<W.h-3;z++)for(let x=3;x<W.w-3;x++){let ok=true;for(let dz=-2;dz<=2&&ok;dz++)for(let dx=-2;dx<=2&&ok;dx++)if(!land(W.get(x+dx,z+dz)))ok=false;if(!ok)continue;const cx=x+.5,cz=z+.5;
    if(W.houses.some(h=>Math.hypot((h.x+h.x1)/2+.5-cx,(h.y+h.y1)/2+.5-cz)<HD)||W.npcs.some(n=>Math.hypot(n.tx-cx,n.ty-cz)<4.5)||(W.boat&&Math.hypot(W.boat.x-cx,W.boat.y-cz)<7))continue;const d=Math.hypot(cx-px,cz-pz);if(d<bd){bd=d;best={x:cx,z:cz}}}
  if(best)for(let z=-CR;z<=CR;z++)for(let x=-CR;x<=CR;x++){if(Math.hypot(x,z)>CR)continue;const tx=Math.floor(best.x)+x,tz=Math.floor(best.z)+z,t=W.get(tx,tz);if(t==TREE||t==ROCK)W.set(tx,tz,GRASS)}return best}
function arkReserve(W){const sp=arkSpot(W,7.5,0)||arkSpot(W,5.5,0)||arkSpot(W,4,0);if(!sp)return null;for(let u=-4.2;u<=4.2;u+=.4)for(let w=-2.2;w<=2.2;w+=.4){const x=Math.floor(sp.x+sp.ox*u-sp.oz*w),z=Math.floor(sp.z+sp.oz*u+sp.ox*w),t=W.get(x,z);if(t==TREE||t==ROCK)W.set(x,z,GRASS)}return sp}
function buildArk(W,grp){const s0=W.arkSp||arkSpot(W,5.5,2)||arkSpot(W,4,0),I=ISL[0];let sp=s0,ox,oz,ry;if(!sp){sp=findSpot(W,I.cx-I.rx*.6,I.cy,1);if(!sp)return;ox=sp.x-I.cx;oz=sp.z-I.cy;const ol=Math.hypot(ox,oz)||1;ox/=ol;oz/=ol;ry=Math.atan2(ox,oz)}else{ox=sp.ox;oz=sp.oz;ry=sp.ry;sp={x:sp.x,z:sp.z,y:finalH(W,sp.x,sp.z)}}
  const g=new T3.Group();g.position.set(sp.x,sp.y,sp.z);g.rotation.y=ry;const parts={},P_=k=>{const p=new T3.Group();g.add(p);parts[k]=p;return p},W2=c=>mat(c);
  {const p=P_('cradle');for(const z of[-2.2,-.75,.75,2.2]){for(const x of[-1.3,1.3]){const o=mesh(new T3.BoxGeometry(.16,1.5,.16),W2('#7a5232'));o.position.set(x,.75,z);p.add(o)}const c=mesh(new T3.BoxGeometry(2.8,.16,.22),W2('#6a4428'));c.position.set(0,.34,z);p.add(c);
      for(const x of[-1,1]){const b=mesh(new T3.BoxGeometry(.12,.12,.9),W2('#8a6040'));b.position.set(x*1.2,1.2,z);b.rotation.x=.4*x;p.add(b)}}
    for(const x of[-.55,.55]){const r=mesh(new T3.BoxGeometry(.18,.12,8.4),W2('#5a3a22'));r.position.set(x,.06,.8);p.add(r)}
    const ped=mesh(new T3.CylinderGeometry(.1,.16,1.1,7),W2('#6a4428'));ped.position.set(2.2,.55,-2.4);p.add(ped);const top=mesh(new T3.CylinderGeometry(.3,.3,.08,10),W2('#8a6040'));top.position.set(2.2,1.12,-2.4);p.add(top)}
  {const p=P_('compass'),c=compassObj(1.2);c.position.set(2.2,1.22,-2.4);p.add(c);parts.compass.userData.c=c}
  {const p=P_('keel'),k=mesh(new T3.BoxGeometry(.24,.3,6.4),W2('#8a5438'));k.position.y=.5;p.add(k);const st=mesh(new T3.BoxGeometry(.22,1.9,.24),W2('#8a5438'));st.position.set(0,1.25,3.35);st.rotation.x=.3;p.add(st);
    const sp2=mesh(new T3.BoxGeometry(.22,1.5,.24),W2('#8a5438'));sp2.position.set(0,1.05,-3.2);sp2.rotation.x=-.15;p.add(sp2)}
  {const p=P_('ribs');for(let k=0;k<9;k++){const u=.1+k/8*.8,z=(u-.5)*6.4,t=arkT(u),r=mesh(new T3.TorusGeometry(1,.06,5,14,Math.PI),W2(k%2?'#ff8a9a':'#ffa8b4'));r.rotation.z=Math.PI;r.scale.set(t,Math.max(t,.3)*1.1,1);r.position.set(0,1.6,z);p.add(r)}}
  {const p=P_('planks'),m2=mat('#d8e2e6').clone();m2.side=T3.DoubleSide;const sh=mesh(shellGeo(6.6,1.02,1.12),m2);sh.position.y=1.62;p.add(sh);addOutline(sh,.02);
    for(const yy of[1.35,1.05]){const st=mesh(shellGeo(6.62,1.035,.02,18,2),mat('#9aaab4'));st.visible=false;p.add(st)}
    const dck=mesh(new T3.BoxGeometry(1.75,.08,5.3),W2('#b89a72'));dck.position.set(0,1.5,-.15);p.add(dck);const rim=mesh(new T3.BoxGeometry(2.08,.1,.1),W2('#8a6a4a'));rim.position.set(0,1.62,-3.1);p.add(rim)}
  {const p=P_('rudder'),r=rudderObj();r.position.set(0,.85,-3.45);p.add(r)}
  {const p=P_('mast'),m1=mesh(new T3.CylinderGeometry(.08,.11,5.4,8),W2('#7a5232'));m1.position.set(0,4.15,.7);p.add(m1);const m2b=mesh(new T3.CylinderGeometry(.06,.09,3.8,8),W2('#7a5232'));m2b.position.set(0,3.3,-1.5);p.add(m2b);
    for(const[y,z,w]of[[6.2,.7,2.8],[2.2,.7,2.6],[4.9,-1.5,2],[1.8,-1.5,1.8]]){const yd=mesh(new T3.BoxGeometry(w,.08,.08),W2('#6a4428'));yd.position.set(0,y,z);p.add(yd)}
    const bw=mesh(new T3.CylinderGeometry(.05,.06,2.4,6),W2('#7a5232'));bw.position.set(0,2.2,4);bw.rotation.x=1.15;p.add(bw)}
  {const p=P_('sails'),sm=new T3.MeshBasicMaterial({color:'#f2ecff',side:T3.DoubleSide,transparent:true,opacity:.94});for(const[y,z,w,h]of[[4.3,.78,2.2,3.3],[3.4,-1.42,1.6,2.5]]){const s=new T3.Mesh(new T3.PlaneGeometry(w,h,6,4),sm);const pp=s.geometry.attributes.position;for(let k=0;k<pp.count;k++)pp.setZ(k,Math.cos(pp.getX(k)/w*2.6)*.3);s.position.set(0,y,z);p.add(s);
      const h2=halo('#c8b4ff',w*1.8,.3);h2.position.set(0,y,z+.2);p.add(h2)}parts.sails.userData.m=sm}
  {const p=P_('engine'),core=heartObj(1.1);core.position.set(0,2.35,-2.4);p.add(core);for(const r of[0,1]){const t=mesh(new T3.TorusGeometry(.58,.06,6,22),mat('#c8a040'));t.position.copy(core.position);t.rotation.set(r?Math.PI/2:0,r?0:.6,0);p.add(t);core.userData['r'+r]=t}
    const pl=mesh(new T3.CylinderGeometry(.14,.2,.9,8),mat('#c8a040'));pl.position.set(0,1.85,-2.4);p.add(pl);const ex=new T3.Mesh(new T3.ConeGeometry(.3,.8,10,1,true),new T3.MeshBasicMaterial({color:'#ffb040',side:T3.DoubleSide}));ex.rotation.x=Math.PI/2;ex.position.set(0,1.15,-3.75);p.add(ex);
    for(const sx of[-1,1]){const f=mesh(new T3.BoxGeometry(1.2,.06,.7),mat('#c8a040'));f.position.set(sx*1.45,1.4,-2.2);f.rotation.z=sx*-.25;p.add(f)}parts.engine.userData.core=core}
  {const p=P_('figurehead'),wg=new T3.Group(),b=mesh(new T3.SphereGeometry(.26,12,9),mat('#ffd23f',{emissive:'#5a3a00'}));b.scale.set(1,.9,2.1);wg.add(b);const tl=mesh(new T3.BoxGeometry(.6,.05,.22),mat('#ffd23f'));tl.position.z=-.58;tl.rotation.x=.4;wg.add(tl);
    for(const sx of[-1,1]){const fn=mesh(new T3.BoxGeometry(.3,.04,.14),mat('#ffd23f'));fn.position.set(sx*.28,-.08,.1);fn.rotation.z=sx*.5;wg.add(fn)}wg.position.set(0,1.85,3.55);wg.rotation.x=-.45;p.add(wg)}
  {const p=P_('nest'),n=mesh(new T3.TorusGeometry(.42,.13,7,16),mat('#a08050'));n.rotation.x=Math.PI/2;n.position.set(0,1.62,-.6);p.add(n);for(let k=0;k<10;k++){const t=mesh(new T3.BoxGeometry(.5,.03,.03),mat('#c8a060'));t.position.set(Math.cos(k)*.4,1.66,-.6+Math.sin(k)*.4);t.rotation.y=k*1.3;p.add(t)}}
  {const p=P_('egg'),e=eggObj(1.15);e.position.set(0,1.95,-.6);p.add(e);parts.egg.userData.e=e}
  for(const k in parts)parts[k].userData.y0=parts[k].position.y;
  grp.add(g);for(const u of[-2.4,0,2.4])W.props.push({x:sp.x+ox*u,z:sp.z+oz*u,r:1.5});
  W.ark={x:sp.x,z:sp.z,y:sp.y,ry,o:V3(ox,0,oz),p:V3(-oz,0,ox),g,parts,home:V3(sp.x,sp.y,sp.z)}}
function arkState(){const s=new Set();QUESTS.forEach((q,k)=>{if(!past(k))return;for(const p of q.ark||[])s.add(p);for(const p of q.arkOff||[])s.delete(p)});return s}
function tickArk(dt){const A=Wd&&Wd.ark;if(!A||!S)return;const st=ARK_OVER||arkState();for(const k of ARKP)A.parts[k].visible=st.has(k);
  const c=A.parts.compass.userData.c;if(c)c.userData.needle.rotation.y=Math.sin(clockT*.7)*.3+2.2;const sm=A.parts.sails.userData.m;sm.color.setHSL(.72,.6,.9+Math.sin(clockT*2)*.04);
  const core=A.parts.engine.userData.core;if(core){core.userData.r0.rotation.y+=dt*1.6;core.userData.r1.rotation.z+=dt*1.2;core.userData.sh.rotation.y-=dt;core.children[2].material.opacity=.6+Math.sin(clockT*5)*.15}
  const e=A.parts.egg.userData.e;if(e){e.rotation.y+=dt*.6;e.userData.h.material.opacity=.32+Math.sin(clockT*3)*.1}}

/* the overgrown temple in the Verdant Tangle */
function buildTemple(W,grp){const I=ISL[5],sp=(W.siteSp&&{x:W.siteSp.x,z:W.siteSp.z,y:finalH(W,W.siteSp.x,W.siteSp.z)})||findSpot(W,I.cx+5,I.cy-4,2)||findSpot(W,I.cx,I.cy,1);if(!sp)return;const S3=W.spawn3||(W.boat?{x:W.boat.x,z:W.boat.y}:{x:I.cx,z:I.cy+9}),y=sp.y,dx=S3.x-sp.x,dz=S3.z-sp.z,ry=Math.atan2(dx,dz);
  const g=new T3.Group(),TSC=1.4;g.position.set(sp.x,y,sp.z);g.rotation.y=ry;g.scale.setScalar(TSC);const B=new Batch();
  for(const[h,w]of[[.55,3.4],[1.05,2.7],[1.55,2]]){B.add(GEO.box,m4(0,h-.25,-.4,0,0,0,w,.5,w),'#7a8a6a',.05)}B.add(GEO.box,m4(0,2.15,-.4,0,0,0,1.3,.7,1.3),'#6a7a5a',.04);B.add(GEO.box,m4(0,2.6,-.4,0,0,0,1.5,.18,1.5),'#8a9a6a',.03);
  for(let k=0;k<4;k++)B.add(GEO.box,m4(0,.1+k*.25,1.3+.0-k*.22,0,0,0,.9,.2,.4),'#8a9a7a',.03);
  for(const sx of[-1,1]){B.add(GEO.box,m4(sx*.62,1.2,1,0,0,0,.24,1.5,.24),'#6a7a5a',.03);B.add(GEO.sph,m4(sx*1.5,.65,.95,0,0,0,.32),'#3a8a2a',.06);B.add(GEO.sph,m4(sx*.95,1.25,.5,0,0,0,.28),'#2f7a24',.06)}
  B.add(GEO.box,m4(0,1.98,1,0,0,0,1.5,.22,.3),'#6a7a5a',.03);
  for(let k=0;k<16;k++){const a=k*.9,r2=1.2+(k%3)*.4;B.add(GEO.ico,m4(Math.cos(a)*r2,.3+(k%4)*.5,-.4+Math.sin(a)*r2,k,k,0,.28,.18,.28),['#2f7a24','#3f9a34','#277a24'][k%3])}
  const m=B.build(VCM,true,true);g.add(m);addOutline(m,.03);
  const glow=halo('#ffe8a0',2.2,0);glow.position.set(0,1.15,.95);g.add(glow);
  const door=mesh(new T3.BoxGeometry(1,1.45,.16),mat('#5a6a4a'));door.position.set(0,.98,1.02);g.add(door);const rune=new T3.Mesh(new T3.CircleGeometry(.22,12),new T3.MeshBasicMaterial({color:'#8affd0'}));rune.position.set(0,1.1,1.11);g.add(rune);
  const vines=[];for(let k=0;k<7;k++){const v=mesh(new T3.CylinderGeometry(.035,.035,1.5,5),mat('#2f8a24'));v.position.set(-.45+k*.15,1.2,1.15);v.rotation.z=Math.sin(k*2.1)*.15;g.add(v);vines.push(v)}
  const ped=mesh(new T3.CylinderGeometry(.22,.3,.45,8),mat('#8a9a7a'));ped.position.set(0,.22,2.55);g.add(ped);const egg=eggObj(1.1);egg.position.set(0,.85,2.55);g.add(egg);
  grp.add(g);(W.occ||(W.occ=[])).push(g);W.props.push({x:sp.x-Math.sin(ry)*.5,z:sp.z-Math.cos(ry)*.5,r:2.9});
  const wp=(lx,ly,lz)=>{const v=V3(lx,ly,lz).multiplyScalar(TSC);v.applyAxisAngle(V3(0,1,0),ry);return V3(sp.x+v.x,y+v.y,sp.z+v.z)};
  W.temple={x:sp.x,z:sp.z,y,ry,g,door,rune,vines,egg,glow,wp,ped:wp(0,0,2.55),front:wp(0,0,3.7),top:wp(0,2.8,-.4)}}
function tickTemple(dt){const T=Wd&&Wd.temple;if(!T||!S||CUT)return;const open=past('The Overgrown Temple'),eggOn=open&&!past('The Egg Thief');
  T.door.position.y=open?-.6:.98;T.rune.visible=!open;for(const v of T.vines)v.visible=!open;T.glow.material.opacity=open?.45+Math.sin(clockT*2)*.1:0;T.egg.visible=eggOn;if(eggOn){T.egg.rotation.y+=dt*.7;T.egg.position.y=.85+Math.sin(clockT*1.6)*.06}}

/* the caldera on the Cinder Sea */
function buildCaldera(W,grp){const I=ISL[6],sp=(W.siteSp&&{x:W.siteSp.x,z:W.siteSp.z,y:finalH(W,W.siteSp.x,W.siteSp.z)})||findSpot(W,I.cx+4,I.cy+2,1)||findSpot(W,I.cx,I.cy,1);if(!sp)return;const g=new T3.Group(),B=new Batch(),E=new Batch();g.position.set(sp.x,sp.y,sp.z);
  for(let k=0;k<11;k++){const a=k/11*6.28;B.add(GEO.dode,m4(Math.cos(a)*1.15,.15,Math.sin(a)*1.15,k,a,0,.38,.42,.38),k%2?'#1a1418':'#2a2024',.05)}
  B.add(GEO.cyl,m4(0,-.02,0,0,0,0,1.15,.1,1.15),'#1a1416');const m=B.build(VCM,true,true);g.add(m);
  const pool=new T3.Mesh(new T3.CylinderGeometry(.85,.85,.04,20),new T3.MeshBasicMaterial({color:'#ff6a1a'}));pool.position.y=.08;g.add(pool);const hl=halo('#ff6a1a',3.4,.5);hl.position.y=.4;g.add(hl);
  grp.add(g);W.props.push({x:sp.x,z:sp.z,r:1.5});W.cald={x:sp.x,z:sp.z,y:sp.y,g,pool,hl,pt:0}}
function tickCaldera(dt){const C=Wd&&Wd.cald;if(!C)return;C.pool.material.color.setHSL(.05+Math.sin(clockT*1.3)*.015,1,.52+Math.sin(clockT*2.2)*.05);C.hl.material.opacity=.4+Math.sin(clockT*2.2)*.12;C.pt-=dt;
  if(C.pt<=0){C.pt=.35;puff(C.x+(Math.random()-.5),C.y+.3,C.z+(Math.random()-.5),Math.random()<.5?'#3a2a2a':'#5a4040',.45,2.5,2,1.6);if(Math.random()<.4)burst(C.x,C.y+.3,C.z,'#ffb040',3,1.6,.6)}}

/* the Baron's golden yacht */
function placeYacht(W){const I=ISL[W.i];W.obs=W.obs||[];let dx=0,dz=-1;if(W.volc){dx=I.cx-W.volc[0];dz=I.cy-W.volc[2];const l=Math.hypot(dx,dz)||1;dx/=l;dz/=l}let d=2;while(heightAt(W.i,I.cx+dx*d,I.cy+dz*d)>-1.3&&d<60)d+=.5;d+=5;
  W.yacht={x:I.cx+dx*d,z:I.cy+dz*d,r:3.5,ox:dx,oz:dz,ry:Math.atan2(dx,dz)+Math.PI/2};W.obs.push({x:W.yacht.x,z:W.yacht.z,r:2.6})}
function yachtHere(){if(!Wd||!Wd.yacht||!S)return false;const sp=Wd.i==3?['Fire for the Rudder','The Stolen Compass']:Wd.i==6?['Into the Cinder Sea','Snatch the Egg']:null;if(!sp)return false;
  const a=QI(sp[0]),b=QI(sp[1]);return S.q>=a&&!past(b)}
function storyProps(W,grp){if(W.i==0){buildLantern(W,grp);buildArk(W,grp)}if(W.i==3||W.i==6)placeYacht(W);if(W.i==5)buildTemple(W,grp);if(W.i==6)buildCaldera(W,grp)}
function tickProps(dt){if(!S||!Wd)return;tickLantern(dt);tickArk(dt);tickTemple(dt);tickCaldera(dt);
  const want=yachtHere();if(want&&!CUT){const g=yachtObj();if(!g.parent)scene.add(g);g.position.set(Wd.yacht.x,waveY(Wd.yacht.x,Wd.yacht.z,clockT)-.05,Wd.yacht.z);g.rotation.set(Math.sin(clockT*.9)*.03,Wd.yacht.ry,Math.sin(clockT*1.1)*.04)}
  else if(YACHT&&YACHT.parent&&!CUT)scene.remove(YACHT);
  if(!CUT){if(want){const m=vex();if(!m.root.parent)scene.add(m.root);const g=YACHT,c=Math.cos(g.rotation.y),sn=Math.sin(g.rotation.y);m.root.position.set(g.position.x-.4*c-1.2*sn,g.position.y+.82,g.position.z+.4*sn-1.2*c);m.root.rotation.y=g.rotation.y+Math.PI;animChar(m,0,0,clockT,null,0,dt,true)}else if(VEX&&VEX.root.parent)scene.remove(VEX.root)}}

/* ---- the scenes ---- */
const SCF={};
function receiveSteps(o,col,label){let a;return[{t:1,go(){a=o.position.clone();ARMS=1},up(k){o.position.copy(lerpV(a,pChest(),ez(k),.8));o.scale.setScalar(Math.max(.05,1-.7*k))}},
  {t:.7,go(){o.visible=false;burst(P.x,P.y+1.4,P.z,col,22,2.6,1.1);tune(FAN[4]);if(label)caption('',label)}}]}
const toShore=(i,x,z,dx,dz)=>{for(let d=0;d<40;d+=.5){const xx=x+dx*d,zz=z+dz*d;if(heightAt(i,xx,zz)<.05)return V3(xx,finalH(Wd,xx,zz),zz)}return V3(x,0,z)};
SCF.dig=function(x,z){const y=finalH(Wd,x,z),ch=chestObj('#9a6a3a','#c8a040'),it=compassObj(1.6);let dg=0;{const a=Math.atan2(P.x-x,P.z-z);if(free(x+Math.sin(a)*1.3,z+Math.cos(a)*1.3)){P.x=x+Math.sin(a)*1.3;P.z=z+Math.cos(a)*1.3}}const yw=yawFrom(P.x,P.z,x,z)+1.3;
  ch.rotation.y=Math.atan2(P.x-x,P.z-z);
  playScene([{t:1.5,cap:['','You dig where the golden beam shines...'],go(){P.rot=Math.atan2(x-P.x,z-P.z);orbitC(x,y+.6,z,6,yw,.45)},up(k,dt){if(Math.floor(k*5)!=dg){dg=Math.floor(k*5);bp(140,.08,'triangle',.05);for(let j=0;j<3;j++)puff(x,y+.1,z,'#8a6a4a',.7,1,.8,1.5)}}},
    {t:1.6,go(){ch.position.set(x,y-.6,z);sAdd(ch)},up(k){ch.position.y=y-.6+ez(k)*.62;ch.rotation.z=Math.sin(k*44)*.05*(1-k);if(Math.random()<.3)puff(x+(Math.random()-.5),y+.05,z+(Math.random()-.5),'#8a6a4a',.5,1,.6,.8)}},
    {t:.7,go(){tune([523,659,784]);burst(x,y+.5,z,'#ffd23f',24,3,1.2)},up(k){ch.userData.lid.rotation.x=-ez(k)*1.9}},
    {t:2,cap:['','The Tidewright Compass! Its needle spins... then points far out to sea.'],go(){it.position.set(x,y+.4,z);sAdd(it);orbitC(x,y+1.2,z,5,yw,.32)},up(k){it.position.y=y+.4+ez(k)*1.6;it.rotation.x=.5;it.userData.needle.rotation.y=k<.6?k*40:24+Math.sin(k*20)*.2}},
    ...receiveSteps(it,'#ffd23f','The Tidewright Compass is yours.')],()=>{msg('TIDEWRIGHT COMPASS<br>It points to fallen stars','#ffd23f',2600);qEvent('dig');save()})};
SCF.islet=function(l){const q=qCur(),x=l.cx,z=l.cz,y=.75,led=q.obj=='ledger',ch=chestObj(led?'#4a2a6a':'#9a6a3a',led?'#ffd23f':'#c8a040'),it=led?bookObj():conchObj(),yw=yawFrom(P.x,P.z,x,z)+.5;
  ch.position.set(x,y,z);ch.rotation.y=Math.atan2(P.x-x,P.z-z);l.chest.visible=false;P.rot=Math.atan2(x-P.x,z-P.z);
  const nm=led?"The Baron's ledger":'The Conch of Tides';
  playScene([{t:1.3,go(){sAdd(ch);orbit(x,y+.4,z,5,yw,.4)}},
    {t:.8,go(){tune([523,659,784]);burst(x,y+.5,z,led?'#ffd23f':'#7ad7ff',20,2.6,1.1)},up(k){ch.userData.lid.rotation.x=-ez(k)*1.9}},
    {t:1.9,cap:['',led?'A purple ledger with a gold V on the cover...':'A pink conch, humming softly...'],go(){it.position.set(x,y+.3,z);sAdd(it)},up(k){it.position.y=y+.3+ez(k)*1.3;it.rotation.y+=.05;if(!led&&Math.random()<.15)bp(660+Math.random()*200,.06,'sine',.02)}},
    ...receiveSteps(it,led?'#ffd23f':'#7ad7ff',nm+' is yours.')],()=>{msg((led?"THE BARON'S LEDGER<br>His plans, in his own hand":'THE CONCH OF TIDES<br>It hums softly in your hands'),led?'#ffd23f':'#7ad7ff',2600);qEvent('islet');save()})};
SCF.tree=function(){const T=Wd.bigTree,bx=BM.x,bz=BM.z,dx=bx-T.x,dz=bz-T.z,dl=Math.hypot(dx,dz)||1,w=V3(T.x+dx/dl*5.6,0,T.z+dz/dl*5.6),lg=logObj(),rings=[],ys=Math.atan2(dx/dl,dz/dl)+Math.PI/2;let rk=0;
  playScene([{t:2.2,cap:['','The Conch of Tides begins to sing...'],go(){orbit((T.x+bx)/2,3.5,(T.z+bz)/2,26,ys,.24)},
      up(k,dt){rk+=dt;if(rk>.35){rk=0;const r=sAdd(new T3.Mesh(new T3.TorusGeometry(1,.05,5,40),new T3.MeshBasicMaterial({color:'#7ad7ff',transparent:true,opacity:.8,blending:T3.AdditiveBlending,depthWrite:false})));r.rotation.x=Math.PI/2;r.position.set(bx,.7,bz);rings.push(r);bp(523+rings.length*60,.12,'sine',.03)}
        for(const r of rings){const s=r.scale.x+dt*7;r.scale.set(s,s,s);r.material.opacity=Math.max(0,.8-s/14)}}},
    {t:2.2,cap:['','The old blossom tree wakes up and shakes!'],go(){orbit(T.x+dx/dl*2,5,T.z+dz/dl*2,24,ys,.2)},up(k){if(T.g){T.g.rotation.z=Math.sin(k*70)*.11*(1-k*.4);T.g.rotation.x=Math.cos(k*53)*.08*(1-k*.4)}if(Math.random()<.5){const a=Math.random()*6.28,d=Math.random()*3.5;burst(T.x+Math.cos(a)*d,7.5+Math.random()*2,T.z+Math.sin(a)*d,'#ffb3d1',3,2.2,1.6)}if(Math.random()<.1)bp(90+Math.random()*40,.06,'triangle',.05)}},
    {t:1.5,cap:['','A great bough of Heartwood breaks loose!'],go(){if(T.g)T.g.rotation.set(0,0,0);lg.position.set(T.x,7.6,T.z);lg.scale.setScalar(1.9);sAdd(lg);bp(80,.3,'sawtooth',.05);orbit((T.x+w.x)/2,3,(T.z+w.z)/2,16,ys,.2,1.6)},up(k){const a=V3(T.x,7.6,T.z);lg.position.copy(lerpV(a,V3(w.x,0,w.z),k*k,1.5));lg.rotation.z=k*2.2;lg.rotation.y=k}},
    {t:1.4,go(){orbit(w.x,1.2,w.z,10,ys+.4,.25,2);splashAt(w.x,w.z,2.6);splashAt(w.x,w.z,1.4);burst(w.x,.3,w.z,'#ffffff',26,3,1);bp(200,.2,'sawtooth',.04)},up(k){lg.position.y=-.3+ez(k)*.45+Math.sin(clockT*3)*.05;lg.rotation.z=Math.PI*.7*(1-k)}},
    {t:.6,cap:['','Heartwood! Not a single knot.']},...receiveSteps(lg,'#ffb3d1','You tow the Heartwood Bough behind your boat.')],()=>{msg('HEARTWOOD BOUGH<br>Bring it to Brine','#ffb3d1',2600);qEvent('sailto');save()})};
SCF.snag=function(){const q=qCur(),g=yachtObj(),Y=Wd.yacht,Gp=V3(Y.x,0,Y.z),mo=vex(),isEgg=q&&q.obj=='egg',it=isEgg?eggObj(1.1):compassObj(1.4),cage=isEgg?new T3.Mesh(new T3.CylinderGeometry(.5,.5,1.1,8,1,true),new T3.MeshBasicMaterial({color:'#ffd23f',wireframe:true})):null;
  const line=new T3.Line(new T3.BufferGeometry().setFromPoints([V3(0,0,0),V3(0,0,0)]),new T3.LineBasicMaterial({color:'#ffffff'})),yw=Math.atan2(Y.ox,Y.oz)+.5;
  const deck=V3(Gp.x,1.25,Gp.z),rod=()=>V3(P.x+Math.sin(P.rot)*.9,P.y+2.2,P.z+Math.cos(P.rot)*.9);let a;
  playScene([{t:2.4,cap:['',isEgg?"The egg glows inside a gold cage on the Baron's deck. Everyone is asleep...":"The compass gleams on the Baron's deck. His crew is snoring..."],go(){scene.add(g);g.position.set(Gp.x,0,Gp.z);g.rotation.set(0,Y.ry,0);mo.root.position.set(Gp.x-1.2*Math.sin(Y.ry),.8,Gp.z-1.2*Math.cos(Y.ry));mo.root.rotation.y=Y.ry+Math.PI;sAdd(mo.root);it.position.copy(deck);sAdd(it);if(cage){cage.position.set(deck.x,deck.y-.1,deck.z);sAdd(cage)}P.rot=Math.atan2(Gp.x-P.x,Gp.z-P.z);orbit((P.x+Gp.x)/2,2,(P.z+Gp.z)/2,14,yw,.38)},up(k,dt){it.rotation.y+=.04;animChar(mo,0,0,clockT,null,0,dt,true)}},
    {t:1.2,cap:['','Easy... easy...'],go(){sAdd(line);bp(320,.1,'triangle')},up(k){const r=rod(),e=lerpV(r,deck,ez(k),1);line.geometry.setFromPoints([r,e])}},
    {t:1.3,cap:['','Got it!'],go(){a=deck.clone();bp(700,.08);if(cage)cage.scale.set(1,.2,1)},up(k){const p=lerpV(a,pChest(),ez(k),2);it.position.copy(p);line.geometry.setFromPoints([rod(),p])}},
    {t:1.8,cap:['Baron Vex',isEgg?'MY STAR! Come back here, you smelly little fisherman!':'My compass! Guards! GUARDS! Oh, they are all asleep.'],go(){line.visible=false;it.visible=false;burst(P.x,P.y+1.4,P.z,isEgg?'#8ab4ff':'#ffd23f',20,2.5,1);tune(FAN[4]);mo.root.rotation.y=Math.atan2(P.x-mo.root.position.x,P.z-mo.root.position.z)},up(k,dt){mo.root.position.y=.8+Math.abs(Math.sin(k*18))*.25;animChar(mo,0,0,clockT,'show',0,dt)}},
    {t:3.2,cap:['',isEgg?'The yacht lurches away across the lava, its gold paint bubbling.':'The golden yacht hauls anchor and flees north.'],go(){orbit(Gp.x,2,Gp.z,22,yw,.35)},up(k,dt){const d=V3(Y.ox,0,Y.oz).multiplyScalar(ez(k)*30);g.position.set(Gp.x+d.x,waveY(Gp.x,Gp.z,clockT)-.05,Gp.z+d.z);g.rotation.y=Y.ry+ez(Math.min(1,k*2))*(-Math.PI/2);mo.root.position.set(g.position.x,.8,g.position.z);if(isEgg&&Math.random()<.3)puff(g.position.x,1,g.position.z,'#5a4040',.5,2,1.5,1)}}],
    ()=>{scene.remove(g);msg(isEgg?'STAR WHALE EGG<br>Snatched back!':'TIDEWRIGHT COMPASS<br>Stolen back!',isEgg?'#8ab4ff':'#ffd23f',2600);qEvent('sailto');save()})};

/* building the Ark: each part drops into place with sparks and hammering */
const ARKCAP={cradle:'The cradle beams thunk into place.',compass:'The Tidewright Compass takes its post, pointing past every chart.',keel:'The Heartwood keel slides into the cradle.',ribs:'The coral ribs curl up from the keel like fingers.',
  planks:'Frostpine planks hug the ribs. She has a hull!',rudder:'The Ironfire Rudder swings into place, glowing.',mast:'Up goes the mast!',sails:'The moonsilk sails unfurl and shine.',engine:'The Magma Heart drops into the Star Engine. It hums!',figurehead:'A golden star whale for the bow.',nest:'A soft nest on the deck...',egg:'...and the egg, warm and safe inside it.'};
function arkCamYaw(A){const hd=sg=>{const yw=A.ry+sg*1.0,cx=A.x+Math.sin(yw)*11,cz=A.z+Math.cos(yw)*11;return Math.min(...Wd.houses.map(h=>Math.hypot((h.cx!=null?h.cx:(h.x+h.x1)/2+.5)-cx,(h.cz!=null?h.cz:(h.y+h.y1)/2+.5)-cz)),99)+(heightAt(0,cx,cz)<0?4:0)};return A.ry+(hd(1)>=hd(-1)?1:-1)}
function arkSteps(q){const A=Wd.ark,yw=arkCamYaw(A),c=V3(A.x,A.y+1.6,A.z);let hit=0;const st=[{t:1.2,cap:['Brine','Easy now. Bring it in!'],go(){ARK_OVER=arkState();for(const p of q.ark||[])ARK_OVER.delete(p);P.rot=Math.atan2(A.x-P.x,A.z-P.z);orbitC(c.x,c.y,c.z,11,yw,.32)}}];
  (q.ark||[]).forEach((p,i)=>st.push({t:p=='compass'||p=='nest'?1.3:1.9,cap:['',ARKCAP[p]],go(){ARK_OVER.add(p);hit=0;bp(330+i*60,.1,'triangle',.04);if(i==1)orbitC(c.x,c.y+.6,c.z,9.5,yw+(yw>A.ry?-.5:.5),.4)},
    up(k,dt){const g=A.parts[p];g.position.y=g.userData.y0+(1-ez(Math.min(1,k*1.3)))*4;hit+=dt;if(k>.7&&hit>.22){hit=0;const u=(Math.random()-.5)*5.6,wp=V3(A.x+A.o.x*u,A.y+1.2+Math.random()*1.2,A.z+A.o.z*u);burst(wp.x,wp.y,wp.z,'#ffd23f',6,2,.5);bp(1100+Math.random()*300,.04,'square',.04)}if(k>=1)g.position.y=g.userData.y0}}));
  st.push({t:2.4,cap:['',q.done2||'Another piece of the Ark!'],go(){burst(c.x,c.y+1,c.z,'#ffffff',30,3.5,1.2);tune(FAN[4])},up(k){orbitC(c.x,c.y,c.z,12+k*2,yw+(yw>A.ry?1:-1)*(.3-k*.6),.3+k*.1,1.4)}});return st}
function arkDone(){const A=Wd.ark;for(const k in A.parts)A.parts[k].position.y=A.parts[k].userData.y0;ARK_OVER=null;qEvent('act');save()}
SCF.act=function(q){(SCF[q.sc]||SCF.ark)(q)};
SCF.ark=function(q){playScene(arkSteps(q),arkDone)};
function vexGrab(objF,from,label,flee){const mo=vex(),y=yachtObj();let o,sh,ys,yp;return[
  {t:1.8,cap:['???',label[0]],go(){sh=flee.shore;yp=flee.yacht;scene.add(y);y.position.set(yp.x,0,yp.z);y.rotation.set(0,flee.ry,0);mo.root.position.copy(sh);mo.root.visible=true;sAdd(mo.root);orbitC((sh.x+from.x)/2,from.y+1.2,(sh.z+from.z)/2,11,flee.cy,.32)},up(k,dt){walkActor(mo,sh,from,ez(k),dt,2.6)}},
  {t:1.3,cap:['Baron Vex',label[1]],go(){o=sAdd(objF());o.position.copy(from);o.position.y+=1.2;if(flee.grab)flee.grab();bp(200,.15,'sawtooth',.04)},up(k,dt){o.position.lerp(handPos(mo),ez(k));animChar(mo,0,0,clockT,'show',0,dt)}},
  {t:2.2,cap:['',label[2]],up(k,dt){walkActor(mo,from,sh,k,dt,6);o.position.copy(handPos(mo));orbitC(mo.root.position.x,1.6,mo.root.position.z,10,flee.cy+.5,.35,4)}},
  {t:.9,go(){bp(500,.1,'sine')},up(k,dt){const to=V3(yp.x,1.0,yp.z);mo.root.position.copy(lerpV(sh,to,ez(k),2.4));o.position.copy(handPos(mo))}},
  {t:3,cap:['Baron Vex',label[3]],go(){o.visible=false},up(k,dt){const d=V3(flee.o.x,0,flee.o.z).multiplyScalar(ez(k)*24);y.position.set(yp.x+d.x,waveY(yp.x,yp.z,clockT)-.05,yp.z+d.z);mo.root.position.set(y.position.x,.9,y.position.z);animChar(mo,0,0,clockT,'show',0,dt);
    orbit(yp.x,1.8,yp.z,16,flee.cy,.3,1.6)}},
  {t:.3,go(){scene.remove(y)}}]}
SCF.ribs=function(q){const A=Wd.ark,ped=A.parts.compass.userData.c.getWorldPosition(V3(0,0,0)),sh=toShore(0,A.x,A.z,A.o.x,A.o.z),yp=V3(sh.x+A.o.x*5,0,sh.z+A.o.z*5);ped.y=A.y;
  playScene([...arkSteps(q),...vexGrab(()=>compassObj(1.3),ped,["Magnificent! A genuine Tidewright compass. It would look lovely in my collection.","Baron Vex Galloway, at your service. Do write!","The Baron sprints for the shore!","Ta-ta, shipwright! I'll send you a postcard from the star!"],{shore:sh,yacht:yp,ry:A.ry+Math.PI/2,o:A.o,cy:A.ry+1.2,grab(){ARK_OVER.delete('compass')}})],arkDone)};
function seaward(){const L=Wd.lant,I=ISL[0],dx=L.x-I.cx,dz=L.z-I.cy,d=Math.hypot(dx,dz)||1;return{o:V3(dx/d,0,dz/d),p:V3(-dz/d,0,dx/d)}}
SCF.starfall=function(){const L=Wd.lant,{o,p}=seaward(),g=yachtObj(),mo=vex(),hit=V3(L.x+o.x*95+p.x*24,0,L.z+o.z*95+p.z*24),from=V3(L.x+o.x*40-p.x*60,48,L.z+o.z*40-p.z*60);
  const cm=new T3.Sprite(new T3.SpriteMaterial({map:ROUND,color:'#ffffff',transparent:true,blending:T3.AdditiveBlending,depthWrite:false,fog:false})),tr=[];cm.scale.setScalar(9);let fl,ys;
  for(let k=0;k<26;k++){const s=new T3.Sprite(new T3.SpriteMaterial({map:ROUND,color:k<6?'#ffffff':k<14?'#8ad8ff':'#6a8aff',transparent:true,opacity:1-k/26,blending:T3.AdditiveBlending,depthWrite:false,fog:false}));s.scale.setScalar(8-k*.26);tr.push(s)}
  const path=k=>lerpV(from,hit,k*k*.6+k*.4),cam=()=>camTo(L.x-o.x*2,L.y+11.5,L.z-o.z*2,L.x+o.x*60,16,L.z+o.z*60,1.4);
  playScene([{t:2,cap:['','Night falls. You race up to the lighthouse and look out to sea...'],go(){DUSKT=1;P.rot=Math.atan2(o.x,o.z);orbitC(L.x,L.y+3,L.z,11,yawFrom(P.x,P.z,L.x,L.z)+.4,.2)}},
    {t:3.6,cap:['','A falling star!'],go(){cam();sAdd(cm);for(const s of tr)sAdd(s);bp(1600,1.2,'sine',.02)},up(k){const c=path(k);cm.position.copy(c);tr.forEach((s,j)=>s.position.copy(path(Math.max(0,k-j*.012))));if(Math.random()<.6)burst(c.x,c.y,c.z,'#bfe8ff',3,3,1.2);cm.scale.setScalar(9+Math.sin(clockT*30)*1.2)}},
    {t:1.8,cap:['','It plunges into the sea, far past the edge of the charts!'],go(){cm.visible=false;for(const s of tr)s.visible=false;fl=sAdd(new T3.Sprite(new T3.SpriteMaterial({map:ROUND,color:'#ffffff',transparent:true,blending:T3.AdditiveBlending,depthWrite:false,fog:false})));fl.position.set(hit.x,4,hit.z);bp(45,1,'sawtooth',.07);shake=.25;tune([262,330,392,523])},
      up(k){fl.scale.setScalar(10+k*60);fl.material.opacity=1-k;fl.material.color.setHSL(.6-k*.1,.8,.8)}},
    {t:3.8,cap:['','...and a golden yacht races out of the harbor after it.'],go(){ys=V3(L.x+o.x*16-p.x*14,0,L.z+o.z*16-p.z*14);scene.add(g);sAdd(mo.root);camTo(L.x+o.x*2+p.x*3,L.y+10,L.z+o.z*2+p.z*3,ys.x+o.x*10,1,ys.z+o.z*10,1.4)},
      up(k,dt){const q2=lerpV(ys,V3(ys.x+o.x*30+p.x*10,0,ys.z+o.z*30+p.z*10),ez(k));g.position.set(q2.x,waveY(q2.x,q2.z,clockT)-.05,q2.z);g.rotation.y=Math.atan2(o.x*30+p.x*10,o.z*30+p.z*10)-Math.PI/2;mo.root.position.set(q2.x,.9,q2.z);mo.root.rotation.y=g.rotation.y+Math.PI/2;animChar(mo,0,0,clockT,'show',0,dt);if(Math.random()<.4)splashAt(q2.x-o.x*2,q2.z-o.z*2,.6)}},
    {t:.4,go(){scene.remove(g);DUSKT=0}}],()=>{DUSKT=0;qEvent('act');save()})};
SCF.forge=function(){const n=Wd.npcs.find(n=>n.id=='ember'),f=n.face||0,A=V3(n.wx+Math.sin(f)*1.1,0,n.wz+Math.cos(f)*1.1);A.y=finalH(Wd,A.x,A.z);
  const anv=new T3.Group();{const b=mesh(new T3.BoxGeometry(.5,.35,.35),mat('#3a3a44'));b.position.y=.18;anv.add(b);const t=mesh(new T3.BoxGeometry(.8,.18,.32),mat('#4a4a56'));t.position.y=.44;anv.add(t);const h=mesh(new T3.ConeGeometry(.12,.3,6),mat('#4a4a56'));h.rotation.z=Math.PI/2;h.position.set(.52,.44,0);anv.add(h)}
  anv.position.copy(A);anv.rotation.y=f+Math.PI/2;const ru=rudderObj();let hit=-1;const yw=yawFrom(P.x,P.z,A.x,A.z)+.8;
  playScene([{t:1.2,cap:['Ember','Ash ore, a fire heart, and a whole lot of hitting.'],go(){sAdd(anv);P.rot=Math.atan2(A.x-P.x,A.z-P.z);n.ch.root.rotation.y=Math.atan2(A.x-n.wx,A.z-n.wz);orbitC(A.x,A.y+.9,A.z,5.5,yw,.3)}},
    {t:3,up(k){const ph=(k*7)%1,h=Math.floor(k*7);n.ch.armR.rotation.x=ph<.55?-2.7+ph/.55*.3:-2.4+((ph-.55)/.45)*1.9;n.ch.armL.rotation.x=-.6;n.ch.elR.rotation.x=-.3;n.rot=n.ch.root.rotation.y=Math.atan2(A.x-n.wx,A.z-n.wz);
      if(h!=hit&&ph>.6){hit=h;burst(A.x,A.y+.6,A.z,'#ffb060',16,3.2,.6);burst(A.x,A.y+.6,A.z,'#ff5a1a',8,2,.5);bp(1200+Math.random()*200,.05,'square',.05);shake=.06}}},
    {t:2,cap:['','The Ironfire Rudder!'],go(){ru.position.set(A.x,A.y+.7,A.z);sAdd(ru);tune([392,523,659,784])},up(k){ru.position.y=A.y+.7+ez(k)*1.2;ru.rotation.y+=.04;if(Math.random()<.4)burst(ru.position.x,ru.position.y,ru.position.z,'#ffb060',2,1.4,.5)}},
    ...receiveSteps(ru,'#ff7a1a','The Ironfire Rudder is yours.')],()=>{msg('IRONFIRE RUDDER<br>It steers through anything','#ff7a1a',2600);qEvent('act');save()})};
SCF.temple=function(){const T=Wd.temple,yw=T.ry+.35,F=T.wp(0,1.1,1.1);
  playScene([{t:1.6,cap:['Tala','Squeeze the Sunfruit on the vines. All of it!'],go(){T.door.position.y=.98;T.rune.visible=true;for(const v of T.vines){v.visible=true;v.scale.y=1}P.rot=Math.atan2(F.x-P.x,F.z-P.z);orbitC(F.x,F.y,F.z,7,yw,.22)},up(k){if(Math.random()<.4)burst(F.x+(Math.random()-.5),F.y+Math.random()*.6,F.z,'#ffb020',3,1.6,.7)}},
    {t:2,cap:['','The vines shrivel and slither away!'],up(k){T.vines.forEach((v,i)=>{v.scale.y=Math.max(.01,1-ez(Math.min(1,k*1.4-i*.05)));v.position.y=1.2+(1-v.scale.y)*.7});if(Math.random()<.15)bp(200+Math.random()*100,.05,'triangle',.03)}},
    {t:2.2,cap:['','The stone door grinds open...'],go(){for(const v of T.vines)v.visible=false;T.rune.visible=false;shake=.12},up(k){T.door.position.y=.98-ez(k)*1.6;if(Math.random()<.5)puff(F.x+(Math.random()-.5)*1.2,F.y-.6,F.z+(Math.random()-.5)*.4,'#a89a80',.6,1.2,1,.5);if(Math.random()<.1)bp(60,.15,'sawtooth',.04)}},
    {t:2.2,cap:['','Golden light pours out of the dark!'],go(){tune([262,330,392,523,659])},up(k){T.glow.material.opacity=ez(k)*.9;T.glow.scale.setScalar(2+k*5);if(Math.random()<.5)burst(F.x,F.y,F.z,'#ffe8a0',3,2.5,1)}},
    {t:3,cap:['','Something round and glowing floats out of the temple...'],go(){T.egg.visible=true;T.egg.position.set(0,1,.4);orbitC(T.ped.x,T.ped.y+1,T.ped.z,6,yw+.5,.25)},up(k){T.egg.position.z=.4+ez(k)*2.15;T.egg.position.y=1+Math.sin(k*Math.PI)*.6-k*.15;T.egg.rotation.y+=.05;T.glow.scale.setScalar(7-k*4)}},
    {t:2.6,cap:['Tala',"That's no star..."],go(){orbitC(T.ped.x,T.ped.y+.9,T.ped.z,3.4,yw+.2,.15,1.4)},up(k){T.egg.userData.e.scale.set(1+Math.sin(k*20)*.03,1.3-Math.sin(k*20)*.03,1);if(k>.5&&Math.random()<.05)bp(880,.05,'sine',.03)}}],()=>{qEvent('act');save()})};
SCF.theft=function(){const T=Wd.temple,mo=vex(),y=yachtObj(),I=ISL[5];let sx=T.ped.x-I.cx,sz=T.ped.z-I.cy;const sl=Math.hypot(sx,sz)||1;sx/=sl;sz/=sl;const sh=toShore(5,T.ped.x,T.ped.z,sx,sz),yp=V3(sh.x+sx*5,0,sh.z+sz*5),ry=Math.atan2(sx,sz)+Math.PI/2,eg=T.wp(0,.85,2.55);let o,a;
  playScene([{t:1.3,cap:['','You reach for the egg. It hums warmly...'],go(){P.rot=Math.atan2(T.ped.x-P.x,T.ped.z-P.z);ARMS=1;orbitC(T.ped.x,T.ped.y+1,T.ped.z,7,T.ry+.6,.3);scene.add(y);y.position.set(yp.x,0,yp.z);y.rotation.set(0,ry,0)}},
    {t:1.3,cap:['Baron Vex','Allow me!'],go(){ARMS=0;sAdd(mo.root);mo.root.visible=true;bp(400,.2,'sine',.04)},up(k,dt){mo.root.position.copy(lerpV(T.top,V3(T.ped.x+Math.sin(T.ry+1.6)*.8,T.ped.y,T.ped.z+Math.cos(T.ry+1.6)*.8),ez(k),1.6));animChar(mo,0,0,clockT,'show',0,dt)}},
    {t:1,go(){T.egg.visible=false;o=sAdd(eggObj(1.1));o.position.copy(eg)},up(k,dt){o.position.lerp(handPos(mo),ez(k));mo.root.rotation.y=Math.atan2(P.x-mo.root.position.x,P.z-mo.root.position.z)}},
    {t:1.6,cap:['Baron Vex','A star for my collection! Finders keepers!'],go(){a=mo.root.position.clone()},up(k,dt){walkActor(mo,a,sh,k,dt,6);o.position.copy(handPos(mo));orbitC(mo.root.position.x,1.6,mo.root.position.z,10,T.ry+1.4,.35,4)}},
    {t:.9,up(k){mo.root.position.copy(lerpV(sh,V3(yp.x,1,yp.z),ez(k),2.4));o.position.copy(handPos(mo))}},
    {t:3.2,cap:['Baron Vex','Toodle-oo! Do give my regards to the jungle!'],go(){o.visible=false},up(k,dt){const d=V3(sx,0,sz).multiplyScalar(ez(k)*26);y.position.set(yp.x+d.x,waveY(yp.x,yp.z,clockT)-.05,yp.z+d.z);camTo(sh.x-sx*3,sh.y+4.5,sh.z-sz*3,y.position.x,1.2,y.position.z,2.2);mo.root.position.set(y.position.x,.9,y.position.z);animChar(mo,0,0,clockT,'show',0,dt)}},
    {t:.3,go(){scene.remove(y)}}],()=>{msg('THE EGG<br>was stolen!','#ff6b6b',2800);qEvent('act');save()})};
SCF.caldera=function(){const C=Wd.cald,yw=yawFrom(P.x,P.z,C.x,C.z)+.6,egg=eggObj(1.1),col=new T3.Mesh(new T3.CylinderGeometry(.5,.8,1,12,1,true),new T3.MeshBasicMaterial({color:'#ff7a1a',side:T3.DoubleSide,transparent:true,opacity:.95})),ht=heartObj(1.3);let a;
  playScene([{t:1.5,cap:['Kael','Hold the egg over the fire. Trust it.'],go(){P.rot=Math.atan2(C.x-P.x,C.z-P.z);egg.position.copy(pChest());sAdd(egg);ARMS=1;orbitC(C.x,C.y+1.2,C.z,8,yw,.28)}},
    {t:2,cap:['','The caldera rumbles...'],up(k){shake=.05+k*.15;if(Math.random()<.6)puff(C.x+(Math.random()-.5)*1.6,C.y+.3,C.z+(Math.random()-.5)*1.6,'#3a2a2a',.6,2,2,2);if(Math.random()<.1)bp(50+Math.random()*30,.2,'sawtooth',.05);egg.position.copy(pChest())}},
    {t:2.2,cap:['','A pillar of lava bursts into the sky!'],go(){col.position.set(C.x,C.y,C.z);sAdd(col);tune([196,262,330]);orbitC(C.x,C.y+3,C.z,14,yw,.42)},up(k){const h=ez(Math.min(1,k*2))*12;col.scale.set(1,h,1);col.position.y=C.y+h/2;if(Math.random()<.8)burst(C.x,C.y+h*Math.random(),C.z,Math.random()<.5?'#ffb040':'#ff4a10',3,3,.8);shake=.2}},
    {t:2.4,cap:['','The Magma Heart rises from the fire!'],go(){ht.position.set(C.x,C.y+.5,C.z);sAdd(ht);orbitC(C.x,C.y+2,C.z,9,yw,.32)},up(k){const h=12*(1-ez(k));col.scale.set(1-k*.6,Math.max(.01,h),1-k*.6);col.position.y=C.y+h/2;ht.position.y=C.y+.5+ez(k)*2.6;ht.rotation.y+=.05;ht.scale.setScalar(.5+k*.6+Math.sin(clockT*12)*.04);shake=.05}},
    {t:1.8,cap:['','It wraps the egg in a warm golden glow.'],go(){a=ht.position.clone();col.visible=false},up(k){const e=pChest();ht.position.copy(lerpV(a,V3(e.x,e.y+.4,e.z),ez(k),.6));egg.position.copy(e);egg.userData.h.material.color.set('#8ab4ff').lerp(_lc2.set('#ffb040'),k);egg.userData.h.scale.setScalar(1.8+k*1.4)}},
    {t:.8,go(){egg.visible=false;ht.visible=false;burst(P.x,P.y+1.4,P.z,'#ffb040',30,3,1.2);tune(FAN[5]);caption('','The Magma Heart and the egg are yours.')}}],()=>{msg('MAGMA HEART<br>The egg is warm again','#ffb040',2600);qEvent('act');save()})};
function makeWhale(sc,glow){const g=new T3.Group(),mb=c=>new T3.MeshLambertMaterial({color:c,emissive:c,emissiveIntensity:.45,fog:false});
  const b=new T3.Mesh(new T3.SphereGeometry(1,22,14),mb('#2a4ad0'));b.scale.set(1.15,1,3.1);g.add(b);const be=new T3.Mesh(new T3.SphereGeometry(1,18,12),mb('#9ac4ff'));be.scale.set(.95,.62,2.7);be.position.set(0,-.38,.15);g.add(be);
  const tail=new T3.Group();tail.position.z=-2.9;g.add(tail);const ts=new T3.Mesh(new T3.SphereGeometry(.5,12,8),mb('#2a4ad0'));ts.scale.set(.9,.6,2);ts.position.z=-.6;tail.add(ts);
  for(const sx of[-1,1]){const f=new T3.Mesh(new T3.SphereGeometry(.5,10,6),mb('#3a5ae0'));f.scale.set(1.9,.18,.8);f.position.set(sx*.8,0,-1.35);f.rotation.y=sx*.45;tail.add(f);
    const p=new T3.Mesh(new T3.SphereGeometry(.5,10,6),mb('#3a5ae0'));p.scale.set(1.6,.14,.7);p.position.set(sx*1.25,-.45,.9);p.rotation.set(0,sx*-.5,sx*-.45);g.add(p);
    const e=new T3.Mesh(new T3.SphereGeometry(.12,8,6),new T3.MeshBasicMaterial({color:'#ffffff',fog:false}));e.position.set(sx*.82,.05,2.1);g.add(e)}
  for(let k=0;k<(glow?46:18);k++){const a=k*2.399,y=Math.sin(k*1.3)*.85,c=Math.sqrt(1-y*y),s=new T3.Sprite(new T3.SpriteMaterial({map:ROUND,color:k%4?'#ffffff':'#ffe066',transparent:true,blending:T3.AdditiveBlending,depthWrite:false,fog:false}));
    s.position.set(Math.cos(a)*c*1.18,y*1.02,(k/(glow?46:18)-.5)*5.4);s.scale.setScalar(.18+(k%3)*.08);g.add(s)}
  const h=new T3.Sprite(new T3.SpriteMaterial({map:ROUND,color:'#6a8aff',transparent:true,opacity:glow?.4:.5,blending:T3.AdditiveBlending,depthWrite:false,fog:false}));h.scale.setScalar(glow?11:8);g.add(h);
  g.scale.setScalar(sc);g.userData.tail=tail;return g}
SCF.launch=function(){const A=Wd.ark,home=A.home.clone(),o=A.o,p=A.p,sh=toShore(0,A.x,A.z,o.x,o.z),wat=V3(sh.x+o.x*3,0,sh.z+o.z*3),sea=V3(wat.x+o.x*26,0,wat.z+o.z*26),sky=V3(sea.x+o.x*14,26,sea.z+o.z*14);
  const mom=makeWhale(3,true),kid=makeWhale(.32,false),eg=A.parts.egg.userData.e;let fw=0,eggW,kp;const g=A.g,side=arkCamYaw(A);
  const setG=v=>{g.position.copy(v)};
  playScene([{t:2.2,cap:['Gil','Knock out the chocks! Let her go!'],go(){ARK_OVER=arkState();ARK_OVER.add('egg');orbitC(A.x,A.y+2,A.z,13,side,.3)},up(k){if(k>.5){A.parts.cradle.rotation.z=0;A.parts.cradle.position.y=-(k-.5)*.4}if(Math.random()<.2)bp(900+Math.random()*300,.04,'square',.03)}},
    {t:2.6,cap:['','The Starfall Ark slides down the slipway...'],go(){ARK_OVER.delete('cradle');ARK_OVER.delete('compass');bp(90,1,'sawtooth',.04)},up(k){const q=lerpV(home,V3(wat.x,0,wat.z),ez(k));q.y=home.y+(-.75-home.y)*ez(k);setG(q);g.rotation.x=Math.sin(k*Math.PI)*.12;orbit(q.x,1.8,q.z,14,side+.3,.25,2);if(k>.8)splashAt(q.x,q.z,1.5)}},
    {t:3.4,cap:['','...and sails out to sea under glowing moonsilk.'],go(){g.rotation.x=0;splashAt(wat.x,wat.z,3);burst(wat.x,.4,wat.z,'#ffffff',30,3,1)},up(k){const q=lerpV(wat,sea,ez(k));setG(V3(q.x,-.75+waveY(q.x,q.z,clockT),q.z));g.rotation.z=Math.sin(clockT*1.3)*.04;orbit(q.x,2.2,q.z,16,side+.5-k*.6,.22,1.6);if(Math.random()<.5)splashAt(q.x-o.x*3,q.z-o.z*3,.6)}},
    {t:3.6,cap:['','The Star Engine roars to life... and the Ark FLIES!'],go(){DUSKT=.85;tune([262,392,523,784]);burst(sea.x-o.x*2.4,1.6,sea.z-o.z*2.4,'#ffb040',40,4,1.2);splashAt(sea.x,sea.z,4)},up(k){const q=lerpV(sea,sky,ez(k));setG(q);g.rotation.x=-.25*Math.sin(k*Math.PI);
        const t=V3(q.x-o.x*2.6,q.y+2,q.z-o.z*2.6);if(Math.random()<.9)burst(t.x,t.y-.8,t.z,Math.random()<.5?'#ffb040':'#fff0c0',2,1.5,.8);camTo(sea.x-o.x*12-p.x*10,3+k*12,sea.z-o.z*12-p.z*10,q.x,q.y+1,q.z,1.8)}},
    {t:4,cap:['','Something enormous glides down out of the stars...'],go(){sAdd(mom);mom.rotation.y=Math.atan2(-p.x,-p.z);kp=V3(sky.x+p.x*16,sky.y+22,sky.z+p.z*16);tune([196,247,294,392]);camTo(sky.x-o.x*16+p.x*6,sky.y+2,sky.z-o.z*16+p.z*6,sky.x+p.x*5,sky.y+6,sky.z+p.z*5,1.4)},
      up(k){const q=lerpV(kp,V3(sky.x+p.x*9,sky.y+6,sky.z+p.z*9),ez(k));mom.position.copy(q);mom.userData.tail.rotation.x=Math.sin(clockT*2)*.3;setG(V3(sky.x,sky.y+Math.sin(clockT*1.5)*.2,sky.z));if(Math.random()<.4)burst(q.x+(Math.random()-.5)*10,q.y+(Math.random()-.5)*4,q.z+(Math.random()-.5)*10,'#ffffff',1,1,1.5)}},
    {t:2.8,cap:['','The egg cracks open!'],go(){eggW=eg.getWorldPosition(V3(0,0,0));orbit(eggW.x,eggW.y+.4,eggW.z,6,side+.4,.35,1.4)},up(k){eg.scale.setScalar(1+Math.sin(k*40)*.06*k+k*.25);eg.rotation.z=Math.sin(k*30)*.15*k;if(Math.random()<k)burst(eggW.x,eggW.y,eggW.z,'#bfe0ff',2,1.4,.6);if(Math.random()<.08)bp(1200+Math.random()*600,.04,'sine',.03)}},
    {t:2.4,cap:['','A baby Star Whale!'],go(){eg.visible=false;eg.scale.setScalar(1);eg.rotation.z=0;ARK_OVER.delete('egg');burst(eggW.x,eggW.y,eggW.z,'#ffffff',50,3.5,1.4);tune(FAN[5]);sAdd(kid);kid.position.copy(eggW);kid.rotation.y=Math.atan2(p.x,p.z)},up(k){kid.position.y=eggW.y+ez(k)*2;kid.userData.tail.rotation.x=Math.sin(clockT*6)*.4;kid.rotation.z=Math.sin(clockT*3)*.15}},
    {t:3.4,cap:['','It swims up to its mother, and the sky lights up.'],go(){kp=kid.position.clone();camTo(sky.x-o.x*18+p.x*4,sky.y+5,sky.z-o.z*18+p.z*4,sky.x+p.x*7,sky.y+6,sky.z+p.z*7,1.4)},up(k,dt){kid.position.copy(lerpV(kp,V3(mom.position.x-p.x*.5,mom.position.y+3.4,mom.position.z-p.z*.5),ez(k),2));kid.userData.tail.rotation.x=Math.sin(clockT*6)*.4;mom.userData.tail.rotation.x=Math.sin(clockT*2)*.3;fw+=dt;if(fw>.3){fw=0;firework()}}},
    {t:3.8,cap:['','Together, they swim home among the stars.'],go(){kp=mom.position.clone();tune([523,659,784,1047])},up(k,dt){const d=V3(p.x*40+o.x*20,40,p.z*40+o.z*20).multiplyScalar(ez(k));mom.position.set(kp.x+d.x,kp.y+d.y,kp.z+d.z);mom.rotation.x=-.5*k;kid.position.set(mom.position.x,mom.position.y+3.4-k,mom.position.z);kid.rotation.x=-.5*k;
        mom.userData.tail.rotation.x=Math.sin(clockT*2.4)*.35;kid.userData.tail.rotation.x=Math.sin(clockT*6)*.4;if(Math.random()<.6)burst(mom.position.x,mom.position.y,mom.position.z,'#ffffff',2,2,1.6);fw+=dt;if(fw>.25){fw=0;firework()}}},
    {t:3.2,cap:['','The Starfall Ark drifts home to Blossom Cove, light as a feather.'],go(){DUSKT=0;mom.visible=kid.visible=false;orbitC(home.x,home.y+2,home.z,16,arkCamYaw(A),.35,1.2)},up(k){const q=lerpV(sky,home,ez(k),6);setG(q);g.rotation.x=0;if(k>.9)ARK_OVER.add('cradle')}},
    {t:1.6,go(){setG(home);ARK_OVER.add('cradle');ARK_OVER.add('compass');for(let k=0;k<8;k++)setTimeout(firework,k*170)}}],
    ()=>{DUSKT=0;setG(home);g.rotation.set(0,A.ry,0);A.parts.cradle.position.y=A.parts.cradle.userData.y0;arkDone()})};

/* ---- night falls for the big moments: dim the sky and lights, bring out the stars ---- */
let DUSK=0,DUSKT=0,_fogB=null;const STARS=(()=>{const n=500,pos=new Float32Array(n*3);for(let k=0;k<n;k++){const a=Math.random()*6.283,y=.08+Math.random()*.92,c=Math.sqrt(1-y*y);pos.set([Math.cos(a)*c*300,y*300,Math.sin(a)*c*300],k*3)}
  const g=new T3.BufferGeometry();g.setAttribute('position',new T3.BufferAttribute(pos,3));const m=new T3.Points(g,new T3.PointsMaterial({color:'#ffffff',size:2.2,sizeAttenuation:false,transparent:true,opacity:0,fog:false,depthWrite:false}));m.visible=false;m.frustumCulled=false;scene.add(m);return m})();
{const _f=tickFX;tickFX=function(dt){_f(dt);DUSK+=(DUSKT-DUSK)*(1-Math.exp(-dt*1.6));if(DUSK<.003&&!DUSKT){DUSK=0;if(_fogB){scene.fog.color.copy(_fogB);_fogB=null}STARS.visible=false;return}
  if(!_fogB)_fogB=scene.fog.color.clone();skyMat.uniforms.top.value.lerp(_lc2.set('#060a24'),DUSK);skyMat.uniforms.bot.value.lerp(_lc2.set('#2a2a5a'),DUSK*.85);scene.fog.color.copy(_fogB).lerp(_lc2.set('#1a1e40'),DUSK*.85);
  hemi.intensity*=1-.55*DUSK;sun.intensity*=1-.7*DUSK;STARS.visible=true;STARS.material.opacity=DUSK;STARS.position.copy(camera.position)}}

/* ---- hooks: camera, input lock, arms, act targets ---- */
{const _u=updateCam;updateCam=function(dt,snap){_u(dt,snap);if(!CUT)return;const k=1-Math.exp(-dt*CC.sp);CC.pos.lerp(CC.tp,k);CC.look.lerp(CC.tl,1-Math.exp(-dt*CC.sp*1.3));
  camera.position.copy(CC.pos);if(shake>0){camera.position.x+=(Math.random()-.5)*shake;camera.position.y+=(Math.random()-.5)*shake}camera.lookAt(CC.look);sun.position.set(CC.look.x+10,CC.look.y+18,CC.look.z+8);sun.target.position.copy(CC.look)}}
{const _t=tick;tick=function(dt){if(CUT){for(const k in KEYS)KEYS[k]=false;JOY.x=JOY.y=0;BM.v*=.9}_t(dt);tickProps(dt);cutTick(dt);
  if(ARMS){P.ch.armL.rotation.x=P.ch.armR.rotation.x=-2.8;P.ch.armL.rotation.z=.25;P.ch.armR.rotation.z=-.25}}}
{const _a=action;action=function(){if(CUT)return cutSkip();if(started&&!fading&&!CH&&!D&&!M&&!fishing()){const t=target();if(t&&t.k=='act'){SCF.act(t.q);return}}return _a()}}
function actPos(q){if(q.at=='lantern'&&Wd.lant)return{x:Wd.lant.x,z:Wd.lant.z,r:3.4};if(q.at=='drydock'&&Wd.ark)return{x:Wd.ark.x,z:Wd.ark.z,r:4.6};
  if(q.at=='temple'&&Wd.temple)return{x:Wd.temple.ped.x,z:Wd.temple.ped.z,r:3};if(q.at=='caldera'&&Wd.cald)return{x:Wd.cald.x,z:Wd.cald.z,r:3.2};
  if(q.at=='forge'){const n=Wd.npcs.find(n=>n.id=='ember');if(n)return{x:n.wx,z:n.wz,r:2.8}}return null}
function actQ(){const q=qCur();if(!q||!S||S.qs!='active'||q.type!='act'||qDone(q)||!Wd||Wd.i!=q.isl)return null;return q}
{const _tg=target;target=function(){if(!CUT&&!BM.on&&!P.ilt){const q=actQ();if(q){const p=actPos(q);if(p&&Math.hypot(P.x-p.x,P.z-p.z)<p.r)return{k:'act',q}}}return _tg()}}
HINT.act=t=>`<kbd>E</kbd>${t.q.hint}`;
let ACTB=null;function tickActBeam(dt){const q=actQ(),p=q&&actPos(q);if(!p){if(ACTB)ACTB.visible=false;return}
  if(!ACTB){ACTB=new T3.Mesh(new T3.CylinderGeometry(.3,.6,16,16,1,true),new T3.MeshBasicMaterial({color:'#ffd23f',transparent:true,opacity:.3,blending:T3.AdditiveBlending,depthWrite:false,side:T3.DoubleSide}));scene.add(ACTB)}
  ACTB.visible=!CUT;const y=q.at=='lantern'?Wd.lant.y:finalH(Wd,p.x,p.z);ACTB.position.set(p.x,y+8,p.z);ACTB.material.opacity=.18+Math.sin(clockT*3)*.08;ACTB.rotation.y+=dt}
{const _q=qEvent;qEvent=function(kind,d){const q=qCur(),was=q&&qDone(q),bx=G.bx,bz=G.bz;_q(kind,d);if(q&&q===qCur()&&!was&&qDone(q)&&q.fx&&SCF[q.fx])setTimeout(()=>SCF[q.fx]({bx,bz}),700)}}

{const _s=say;say=function(...a){if(CUT){(CUT.q||(CUT.q=[])).push(a);return}return _s(...a)}}
