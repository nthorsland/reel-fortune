/* ================= FIRST PERSON + ATMOSPHERE + GRAPHICS SETTING (v13) ================= */
const GFXN={low:'Low',bal:'Balanced',high:'High'};
let GFX=(()=>{try{return localStorage.getItem('rf-gfx')||(TOUCH?'bal':'high')}catch(e){return TOUCH?'bal':'high'}})();
const SUND=new T3.Vector3(10,18,8).normalize(),_fd2=new T3.Vector3();
function applyGfx(){REALFX=GFX=='low'?0:1;const sm=GFX=='high'?2048:1024;if(sun.shadow.mapSize.x!=sm){sun.shadow.mapSize.set(sm,sm);if(sun.shadow.map){sun.shadow.map.dispose();sun.shadow.map=null}}
  sun.shadow.radius=GFX=='low'?1:3;const b=$('#bGfx');if(b)b.textContent='Graphics: '+GFXN[GFX];if(Wd&&ATM.i!=null)atmBuild(Wd.i,true);try{localStorage.setItem('rf-gfx',GFX)}catch(e){}}
FPON=(()=>{try{return localStorage.getItem('rf-view')!=='3'}catch(e){return true}})();
function setView(fp){FPON=fp;try{localStorage.setItem('rf-view',fp?'1':'3')}catch(e){}const b=$('#bView');if(b)b.textContent='View: '+(fp?'1st':'3rd')+(TOUCH?'':' (V)');$('#xhair').hidden=!fp;if(!fp&&document.pointerLockElement)document.exitPointerLock();if(fp)CAM.pitch=Math.min(Math.max(CAM.pitch,.35),.9)}
document.getElementById('bFull').insertAdjacentHTML('beforebegin','<button class="btn" id="bView">View</button><button class="btn" id="bGfx">Graphics</button>');
document.body.insertAdjacentHTML('beforeend','<div id="xhair" hidden></div>');
{const st=document.createElement('style');st.textContent='#xhair{position:fixed;left:50%;top:50%;width:6px;height:6px;margin:-3px 0 0 -3px;border-radius:50%;background:rgba(255,255,255,.85);box-shadow:0 0 0 1.5px rgba(0,0,0,.45);pointer-events:none;z-index:4}body.cut #xhair{display:none}';document.head.appendChild(st)}
$('#bView').addEventListener('click',()=>setView(!FPON));
$('#bGfx').addEventListener('click',()=>{GFX=GFX=='low'?'bal':GFX=='bal'?'high':'low';applyGfx();toast('Graphics: '+GFXN[GFX])});
addEventListener('keydown',e=>{if(!started||e.repeat||/INPUT|TEXTAREA/.test(document.activeElement.tagName))return;if(e.code=='KeyV')setView(!FPON)});

/* mouse look on computers: click the world to lock the mouse, Esc to free it */
const PLK=()=>document.pointerLockElement===cv;
cv.addEventListener('click',()=>{if(TOUCH||!FPON||!started||CUT||D||M||CH||PLK())return;try{cv.requestPointerLock()}catch(e){}});
cv.addEventListener('pointerdown',e=>{if(PLK()&&!(G.ph=='reel'||G.ph=='bite'))action()},true);
addEventListener('mousemove',e=>{if(!PLK())return;CAM.yaw-=e.movementX*.0024;CAM.pitch=Math.max(.05,Math.min(1.3,CAM.pitch+e.movementY*.0021))});

/* the first-person arms and rod, hung on the camera */
scene.add(camera);
const VM=(()=>{const g=new T3.Group(),jac=mat('#c23a2a',{roughness:.8}),cuff=mat('#8a2420'),skin=mat('#e3ad86',{roughness:.6}),wood=mat('#6a4428',{roughness:.5}),metal=mat('#c8c8d0',{roughness:.3,metalness:.6});
  const limb=(a,b,r,m)=>{const d=new T3.Vector3().subVectors(b,a),L=d.length(),o=mesh(new T3.CylinderGeometry(r*.9,r,L,10),m,false,false);o.position.copy(a).addScaledVector(d,.5);o.quaternion.setFromUnitVectors(new T3.Vector3(0,1,0),d.normalize());return o};
  const hR=new T3.Group();hR.position.set(.2,-.185,-.47);g.add(hR);
  const sleeve=limb(new T3.Vector3(.4,-.6,-.08),new T3.Vector3(.245,-.27,-.45),.07,jac);g.add(sleeve);g.add(limb(new T3.Vector3(.25,-.28,-.43),new T3.Vector3(.243,-.258,-.47),.074,cuff));
  const hand=mesh(new T3.SphereGeometry(.05,12,9),skin,false,false);hand.scale.set(1,.9,1.25);hR.add(hand);const thumb=mesh(new T3.CylinderGeometry(.014,.016,.06,8),skin,false,false);thumb.position.set(-.035,.018,-.02);thumb.rotation.set(-.9,0,.6);hR.add(thumb);
  const rod=new T3.Group();hR.add(rod);const rl=1.9,shaft=mesh(new T3.CylinderGeometry(.005,.012,rl,8),wood,false,false);shaft.rotation.x=-Math.PI/2;shaft.position.z=-rl/2+.12;rod.add(shaft);
  const grip=mesh(new T3.CylinderGeometry(.018,.02,.22,10),mat('#2a2a2a',{roughness:.9}),false,false);grip.rotation.x=-Math.PI/2;grip.position.z=.08;rod.add(grip);
  const reel=new T3.Group();reel.position.set(0,-.06,.02);rod.add(reel);const rb=mesh(new T3.CylinderGeometry(.045,.045,.035,16),metal,false,false);rb.rotation.z=Math.PI/2;reel.add(rb);
  const crank=new T3.Group();crank.position.x=.03;reel.add(crank);const arm=mesh(new T3.BoxGeometry(.01,.06,.012),metal,false,false);arm.position.y=.03;crank.add(arm);const knob=mesh(new T3.SphereGeometry(.012,8,6),wood,false,false);knob.position.set(.012,.058,0);crank.add(knob);
  for(const z of[-.5,-1.0,-1.45])rod.add((()=>{const r=mesh(new T3.TorusGeometry(.012,.003,5,10),metal,false,false);r.position.set(0,-.014,z);return r})());
  const tip=new T3.Object3D();tip.position.set(0,0,-rl+.12);rod.add(tip);
  const hL=new T3.Group();g.add(hL);const handL=mesh(new T3.SphereGeometry(.058,12,9),skin,false,false);handL.scale.set(1,.85,1.2);hL.add(handL);const sleeveL=limb(new T3.Vector3(-.3,-.7,0),new T3.Vector3(0,0,0),.07,jac);hL.add(sleeveL);
  g.traverse(o=>{if(o.isMesh){o.renderOrder=5;o.frustumCulled=false}});camera.add(g);g.visible=false;return{g,hR,rod,reel,crank,tip,hL,sw:0}})();
const _hl=new T3.Vector3();
function vmTick(dt){const on=FPON&&started&&!CUT;VM.g.visible=on;if(P.ch&&P.ch.root)P.ch.root.visible=!on;if(!on)return;
  const ph=G.ph,spd=Math.hypot(P.vx||0,P.vz||0),bob=Math.min(1,spd/3.4);VM.g.position.set(Math.cos(P.walk)*.012*bob,Math.abs(Math.sin(P.walk))*.016*bob-.004,0);
  let rx=.05+Math.sin(clockT*1.3)*.012,rz=0,lx=-.32,ly=-.5,lz=-.4;const t=G.t;
  if(ph=='cast'){const u=Math.min(1,t/.55);rx=u<.3?u/.3*1.15:1.15-(u-.3)/.7*1.45}
  else if(ph=='wait')rx=-.28+Math.sin(clockT*1.1)*.01;
  else if(ph=='bite'){rx=-.2+Math.sin(clockT*40)*.05;rz=Math.sin(clockT*33)*.04}
  else if(ph=='reel'){rx=.32+Math.sin(clockT*13)*.05;rz=Math.sin(clockT*9)*.06;VM.crank.rotation.x-=dt*14}
  else if(ph=='show')rx=.75;
  if(ph=='reel'||ph=='bite'||ph=='wait'){VM.reel.getWorldPosition(_hl);VM.g.worldToLocal(_hl);lx=_hl.x+.05;ly=_hl.y-.02;lz=_hl.z+.02;if(ph=='reel'){const a=VM.crank.rotation.x;ly+=Math.cos(a)*.03;lz+=Math.sin(a)*.03}}
  VM.rod.rotation.x+=(rx-VM.rod.rotation.x)*(1-Math.exp(-dt*(ph=='cast'?26:9)));VM.rod.rotation.z+=(rz-VM.rod.rotation.z)*(1-Math.exp(-dt*9));
  VM.hL.position.lerp(_hl.set(lx,ly,lz),1-Math.exp(-dt*10))}

/* camera: eye height, look from CAM.yaw/pitch, boats turn the view with them, talking turns you to face people */
let _brot=null;const _fd=new T3.Vector3();
{const _u=updateCam;updateCam=function(dt,snap){_u(dt,snap);if(!FPON||!started||CUT)return;
  if(BM.on){if(_brot!=null)CAM.yaw+=BM.rot-_brot;_brot=BM.rot}else _brot=null;
  const look=(.6-CAM.pitch)*1.5,cy=Math.cos(look),spd=Math.hypot(P.vx||0,P.vz||0);_fd.set(-Math.sin(CAM.yaw)*cy,Math.sin(look),-Math.cos(CAM.yaw)*cy);
  const eye=_v.set(P.x+_fd.x*.12,P.y+(BM.on?1.08:1.58)+Math.abs(Math.sin(P.walk))*.05*Math.min(1,spd/3.4),P.z+_fd.z*.12);
  // on a boat you stand at the helm near the stern, so the bow is out in front of you
  if(BM.on&&boatG){const u=boatG.userData;if(u.fpLen==null){const r0=boatG.rotation.y;boatG.rotation.y=0;boatG.updateMatrixWorld(true);const bx=new T3.Box3().setFromObject(boatG);boatG.rotation.y=r0;boatG.updateMatrixWorld(true);u.fpLen=bx.max.z-bx.min.z;u.fpW=bx.max.x-bx.min.x;u.fpTop=bx.max.y}
    const back=Math.min(3.2,u.fpLen*.36);const sd=-Math.min(.5,u.fpW*.3);eye.x+=-Math.sin(BM.rot)*back+Math.cos(BM.rot)*sd;eye.z+=-Math.cos(BM.rot)*back-Math.sin(BM.rot)*sd}
  camera.position.copy(eye);camPos.copy(eye);camLook.copy(eye).addScaledVector(_fd,8);if(shake>0){camera.position.x+=(Math.random()-.5)*shake;camera.position.y+=(Math.random()-.5)*shake}
  camera.lookAt(camLook);if(!BM.on||!fishing())P.rot=CAM.yaw+Math.PI;
  sun.position.set(P.x+_fd.x*10+10,18,P.z+_fd.z*10+8);sun.target.position.set(P.x+_fd.x*10,0,P.z+_fd.z*10);camera.fov=BASEFOV+(camera.aspect<1?0:16);camera.updateProjectionMatrix()}}
{const _t=talk;talk=function(id,...a){const r=_t(id,...a);if(FPON&&started)CAM.yaw=P.rot+Math.PI;return r}}
{const _t=tick;tick=function(dt){_t(dt);vmTick(dt);atmTick(dt);if(PLK()&&(D||M||CH||CUT))document.exitPointerLock()}}

/* ===== atmosphere: light shafts, mist over the water, floating motes ===== */
const ATM={i:null,g:null,mist:[],shafts:[],pts:null,t:0};
const SHAFTM=new T3.ShaderMaterial({transparent:true,depthWrite:false,blending:T3.AdditiveBlending,side:T3.DoubleSide,fog:false,uniforms:{t:{value:0},col:{value:new T3.Color('#fff2c8')},op:{value:.14}},
  vertexShader:'varying float vY,vA,vF;void main(){vY=position.y/10.;vA=atan(position.z,position.x);vec4 mv=modelViewMatrix*vec4(position,1.);vec3 n=normalize(normalMatrix*normal);vF=abs(dot(n,normalize(-mv.xyz)));gl_Position=projectionMatrix*mv;}',
  fragmentShader:'uniform float t,op;uniform vec3 col;varying float vY,vA,vF;void main(){float a=smoothstep(0.,.18,vY)*(1.-smoothstep(.45,1.,vY))*pow(vF,1.6);float s=.55+.45*sin(vA*5.+t*.35+vY*2.)*sin(vA*3.-t*.21);gl_FragColor=vec4(col*a*s*op,1.);}'});
function shaftGeo(){const g=new T3.CylinderGeometry(.7,1.7,12,18,1,true);g.translate(0,6,0);return g}
function atmBuild(i,force){if(ATM.i===i&&!force)return;if(ATM.g)scene.remove(ATM.g);ATM.i=i;const g=new T3.Group();ATM.g=g;scene.add(g);ATM.shafts=[];ATM.mist=[];const W=Wd,E=ENV[i],R=rng(i*71+9);
  const n={low:4,bal:10,high:16}[GFX]*(i==5?1.6:i==4?.6:1)|0,q=new T3.Quaternion().setFromUnitVectors(new T3.Vector3(0,1,0),SUND),geo=shaftGeo();
  SHAFTM.uniforms.col.value.set(i==3||i==6?'#ffb070':i==4?'#c8a8ff':i==2?'#e8f4ff':E.sun||'#fff2c8');SHAFTM.uniforms.op.value=(i==5?.42:i==4?.34:.3)*(GFX=='low'?.8:1);
  const cand=[...(W.trees||[])];for(let k=cand.length-1;k>0;k--){const j=R()*(k+1)|0;[cand[k],cand[j]]=[cand[j],cand[k]]}const used=[];
  for(const tr of cand){if(ATM.shafts.length>=n)break;const x=tr.x+(R()-.5)*1.6,z=tr.z+(R()-.5)*1.6;if(used.some(u=>Math.hypot(u.x-x,u.z-z)<3.2))continue;used.push({x,z});
    const m=new T3.Mesh(geo,SHAFTM);m.position.set(x,finalH(W,x,z)-.05,z);m.quaternion.copy(q);const s=.7+R()*.6;m.scale.set(s,1+R()*.4,s);m.renderOrder=3;m.userData.ph=R()*6;g.add(m);ATM.shafts.push(m)}
  const I=ISL[i];for(const[y,o]of[[.3,.5],[1.1,.32]].slice(0,GFX=='low'?1:2)){const mm=new T3.ShaderMaterial({transparent:true,depthWrite:false,fog:false,uniforms:{t:{value:0},op:{value:o},col:{value:new T3.Color()},hm:wmat.uniforms.hm,hb:wmat.uniforms.hb},
      vertexShader:'varying vec3 vW;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',
      fragmentShader:'uniform float t,op;uniform vec3 col;uniform sampler2D hm;uniform vec4 hb;varying vec3 vW;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}void main(){vec2 uv=(vW.xz-hb.xy)/hb.zw;float d=(uv.x<0.||uv.y<0.||uv.x>1.||uv.y>1.)?1.:texture2D(hm,uv).r;float f=n(vW.xz*.07+vec2(t*.012,t*.008))*.6+n(vW.xz*.19-vec2(t*.02,0.))*.4;float a=smoothstep(.1,.5,d)*smoothstep(.25,.75,f)*op;float dc=length(vW.xz-cameraPosition.xz);a*=smoothstep(2.,9.,dc)*(1.-smoothstep(70.,110.,dc));gl_FragColor=vec4(col,a);}'});
    const pl=new T3.Mesh(new T3.PlaneGeometry(I.mw+120,I.mh+120,1,1),mm);pl.rotation.x=-Math.PI/2;pl.position.set(I.cx,y,I.cy);pl.renderOrder=2;g.add(pl);ATM.mist.push(pl)}
  const N={low:50,bal:150,high:400}[GFX],pos=new Float32Array(N*3);for(let k=0;k<N;k++)pos.set([(R()-.5)*28,R()*7,(R()-.5)*28],k*3);const pg=new T3.BufferGeometry();pg.setAttribute('position',new T3.BufferAttribute(pos,3));
  const pc=['#ffd6ea','#d8fff4','#ffffff','#ffb060','#c8a8ff','#fff2a0','#ff9a4a'][i];ATM.pts=new T3.Points(pg,new T3.PointsMaterial({map:ROUND,color:pc,size:i==3||i==6?.09:.07,transparent:true,opacity:.75,depthWrite:false,blending:T3.AdditiveBlending,fog:true}));ATM.pts.frustumCulled=false;g.add(ATM.pts)}
function atmTick(dt){if(!started||!Wd)return;if(ATM.i!==Wd.i)atmBuild(Wd.i);ATM.t+=dt;SHAFTM.uniforms.t.value=ATM.t;for(const m of ATM.mist){m.material.uniforms.t.value=ATM.t;m.material.uniforms.col.value.copy(scene.fog.color).lerp(_c2.set('#ffffff'),.35)}
  const P_=ATM.pts;if(P_){const a=P_.geometry.attributes.position.array,cx=camera.position.x,cz=camera.position.z,up=Wd.i==3||Wd.i==6?.5:.08;for(let k=0;k<a.length;k+=3){a[k+1]+=dt*up;a[k]+=Math.sin(ATM.t*.5+k)*dt*.1;
      if(a[k]-cx>14)a[k]-=28;else if(a[k]-cx<-14)a[k]+=28;if(a[k+2]-cz>14)a[k+2]-=28;else if(a[k+2]-cz<-14)a[k+2]+=28;if(a[k+1]>8)a[k+1]=0}P_.geometry.attributes.position.needsUpdate=true}}
setTimeout(()=>{setView(FPON);applyGfx()},0);

/* first person: boarding a boat tips the view down a touch so the deck and bow are in sight */
{const _bo=boatOut;boatOut=function(){_bo.apply(this,arguments);if(FPON&&BM.on)CAM.pitch=.8};const _bb=boardBoat;boardBoat=function(){_bb.apply(this,arguments);if(FPON&&BM.on)CAM.pitch=.8}}

/* ---- phone touch: a floating joystick anywhere on the left side, and tap a villager (or your boat) to walk over and talk ---- */
const TAP={};let AUTO=null;
if(TOUCH){const joy=$('#joy'),kn=$('#knob'),home=()=>{joy.style.left=joy.style.top='';joy.style.bottom='';joy.classList.remove('float')};
  const free=()=>started&&!CUT&&!D&&!M&&!CH&&!fading;
  cv.addEventListener('pointerdown',e=>{if(e.pointerType=='mouse'||!free())return;
    if(G.ph=='reel'||G.ph=='bite')return;
    if(e.clientX<innerWidth*.42&&e.clientY>innerHeight*.28&&JOY.id==null&&!fishing()){
      // floating stick: the ring jumps under the thumb, then behaves like the normal joystick
      e.stopImmediatePropagation();e.preventDefault();const w=joy.offsetWidth;joy.style.left=(e.clientX-w/2)+'px';joy.style.top=(e.clientY-w/2)+'px';joy.style.bottom='auto';joy.classList.add('float');
      JOY.id=e.pointerId;JOY.x=JOY.y=0;kn.style.transform='';try{joy.setPointerCapture(e.pointerId)}catch(_){}AUTO=null;return}
    TAP[e.pointerId]={x:e.clientX,y:e.clientY,t:performance.now()}},true);
  const back=e=>{if(e.pointerId===JOY.id||JOY.id==null)setTimeout(()=>{if(JOY.id==null)home()},0)};['pointerup','pointercancel','lostpointercapture'].forEach(ev=>joy.addEventListener(ev,back));
  addEventListener('pointermove',e=>{const t=TAP[e.pointerId];if(t&&Math.hypot(e.clientX-t.x,e.clientY-t.y)>14)delete TAP[e.pointerId]});
  addEventListener('pointerup',e=>{const t=TAP[e.pointerId];delete TAP[e.pointerId];if(!t||performance.now()-t.t>350||!free())return;tapAt(e.clientX,e.clientY)})}
const _tv=new T3.Vector3();
function tapAt(x,y){if(fishing()||BM.on||P.ilt)return;const r=cv.getBoundingClientRect();let best=null,bs=1e9;
  const test=(wx,wy,wz,o)=>{const d=Math.hypot(wx-P.x,wz-P.z);if(d>16)return;_tv.set(wx,wy,wz).project(camera);if(_tv.z>1)return;
    const sx=r.left+(_tv.x+1)/2*r.width,sy=r.top+(1-_tv.y)/2*r.height,px=Math.hypot(sx-x,sy-y),lim=Math.max(46,120/Math.max(1,d*.35));if(px<lim&&px+d*4<bs){bs=px+d*4;best=o}};
  for(const n of Wd.npcs){const gy=finalH(Wd,n.wx,n.wz);test(n.wx,gy+.9,n.wz,{k:'npc',n,x:n.wx,z:n.wz,r:1.5});test(n.wx,gy+1.6,n.wz,{k:'npc',n,x:n.wx,z:n.wz,r:1.5})}
  if(Wd.boatPos)test(Wd.boatPos.x,.4,Wd.boatPos.z,{k:'boat',x:Wd.boatPos.x,z:Wd.boatPos.z,r:2})
  if(!best)return;AUTO={...best,t:0,lx:P.x,lz:P.z,st:0}}
function autoArrive(){const a=AUTO;AUTO=null;JOY.x=JOY.y=0;const dx=a.x-P.x,dz=a.z-P.z;P.rot=Math.atan2(dx,dz);CAM.yaw=Math.atan2(-dx,-dz);
  const t=target();if(t&&(t.k==a.k||(a.k=='boat'&&t.k=='boat')))action()}
{const _t=tick;tick=function(dt){if(AUTO){const a=AUTO;a.t+=dt;
    if(JOY.id!=null||CUT||D||M||CH||fading||fishing()||KEYS.KeyW||KEYS.KeyA||KEYS.KeyS||KEYS.KeyD||a.t>9){AUTO=null;if(JOY.id==null)JOY.x=JOY.y=0}
    else{if(a.n){a.x=a.n.wx;a.z=a.n.wz}const dx=a.x-P.x,dz=a.z-P.z,d=Math.hypot(dx,dz);
      if(d<a.r)autoArrive();
      else{const want=Math.atan2(-dx,-dz);let dy=want-CAM.yaw;dy=Math.atan2(Math.sin(dy),Math.cos(dy));CAM.yaw+=dy*Math.min(1,dt*7);JOY.x=0;JOY.y=Math.abs(dy)<.6?-.8:-.2;
        a.st+=dt;if(a.st>.8){if(Math.hypot(P.x-a.lx,P.z-a.lz)<.25){if(d<2.6)autoArrive();else{AUTO=null;JOY.x=JOY.y=0}}else{a.st=0;a.lx=P.x;a.lz=P.z}}}}}
  _t(dt)}}
