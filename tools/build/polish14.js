/* ================= POLISH 14 (Nate's polish list) ================= */
/* ---- 3D fish for anything that leaps out of the water: same Blender bodies and per-species shader as the catch reveal,
   each leaping fish with its own colour uniforms ---- */
function f3Mat(d){const U={c1:{value:new T3.Color(d[3])},c2:{value:new T3.Color(d[4])},c3:{value:new T3.Color(d[5])},pat:{value:FPAT[d[6]]||0},shiny:{value:0},ft:{value:0}};
  const m=F3M.clone();m.onBeforeCompile=s=>{F3M.onBeforeCompile(s);Object.assign(s.uniforms,U)};m.customProgramCacheKey=()=>'fish3';m.userData.U=U;return m}
function f3Geo(name){const e=GLB.fish3;if(!e||!e.scene)return null;let g=null;e.scene.traverse(o=>{if(o.isMesh&&o.name==name&&!g)g=o.geometry});return g}
const _lq=new T3.Quaternion(),_lv=new T3.Vector3(),_lx=new T3.Vector3(1,0,0);
/* one fish leaping along (x0,z0)->(x0+dx,z0+dz), arc height h, size sc; falls back to the old sprite when the fish file isn't loaded */
function leap3D(isl,fi,x0,z0,dx,dz,h,life,sc){const d=ISL[isl].f[fi],geo=f3Geo(d[2]);if(!geo)return false;const m=new T3.Mesh(geo,f3Mat(d));m.frustumCulled=false;m.scale.setScalar(sc);splashAt(x0,z0,.6);
  const ry=Math.atan2(-dz,dx);
  addPart(m,life,(p,u)=>{const y0=waveY(x0,z0,clockT),y=y0+Math.sin(Math.PI*u)*h;p.o.position.set(x0+dx*u,y,z0+dz*u);
    const vy=Math.cos(Math.PI*u)*Math.PI*h,vh=Math.hypot(dx,dz);p.o.rotation.set(0,ry,Math.atan2(vy,vh)*.85);p.o.material.userData.U.ft.value=clockT+fi;
    if(u>.96&&!p.sp){p.sp=1;splashAt(x0+dx,z0+dz,.6)}});return true}
/* ambient jumping fish: the island's own fish species, in 3D */
tickJump=function(dt){if(!started)return;jumpT-=dt;if(jumpT>0)return;jumpT=3+Math.random()*6;
  for(let tr=0;tr<12;tr++){const a=Math.random()*6.28,r=5+Math.random()*9,x=P.x+Math.cos(a)*r,z=P.z+Math.sin(a)*r;if(!isWater(Wd.get(Math.floor(x),Math.floor(z))))continue;
    const fl=ISL[Wd.i].f,cand=fl.map((f,k)=>f[1]<=2?k:-1).filter(k=>k>=0),fi=cand.length?cand[Math.random()*cand.length|0]:0,dx=Math.cos(a+1.5)*1.6,dz=Math.sin(a+1.5)*1.6;
    if(!leap3D(Wd.i,fi,x,z,dx,dz,1.3,.9,.55)){const s=new T3.Sprite(new T3.SpriteMaterial({map:ftex('f'+Wd.i+'-'+fi,spr(Wd.i,fi))}));s.scale.set(.6,.36,1);splashAt(x,z,.6);
      addPart(s,.9,(p,u)=>{p.o.position.set(x+dx*u,waveY(x,z,clockT)+Math.sin(Math.PI*u)*1.3,z+dz*u);if(u>.96&&!p.sp){p.sp=1;splashAt(x+dx,z+dz,.6)}})}break}};
/* the music's leaping fish (Neon Reef) are real fish now too, with a faint glowing trail */
leapFish=function(){const a=Math.random()*6.28,d=4+Math.random()*6,x0=P.x+Math.cos(a)*d,z0=P.z+Math.sin(a)*d,dx=Math.cos(a+1.6)*3.2,dz=Math.sin(a+1.6)*3.2,fl=ISL[Wd.i].f,fi=Math.random()*fl.length|0;
  if(!isWater(Wd.get(Math.floor(x0),Math.floor(z0))))return;leap3D(Wd.i,fi,x0,z0,dx,dz,2.2,1.1,.75)};

/* ---- the Ark drydock stays walkable until the Ark's frame (the cradle) goes down ---- */
{const _ba=buildArk;buildArk=function(W,grp){const n0=W.props.length;_ba(W,grp);if(W.ark)W.ark.blk=W.props.slice(n0)}}
{const _ta=tickArk;tickArk=function(dt){_ta(dt);const A=Wd&&Wd.ark;if(!A||!A.blk)return;const on=A.parts.cradle.visible;for(const p of A.blk){if(p.r0==null)p.r0=p.r;p.r=on?p.r0:-9}}}

/* ---- Brian the fish thief: a wild-haired nuisance who shows up now and then, waving his arms, and grabs a few cheap fish from your bag.
   Ways to see him off: shoo him (E / tap) before he reaches you, splash him with a cast, carry a Fog Horn (blasts automatically),
   or chase him down after he grabs your fish to get them back. ---- */
ITEMS.horn={n:'Fog Horn',p:180,d:'Scares off Brian the fish thief the moment he shows up. 3 blasts.'};
IC.horn=[['.........','......YY.','.....YyY.','XXXXyyyY.','XwwXyyyY.','XXXXyyyY.','.....YyY.','......YY.','.........'],{X:'#5a3a24',w:'#c8a060',y:'#e8b030',Y:'#fff0a0'}];IURL.horn=icon(IC.horn[0],IC.horn[1]);
{const _gi=giveItem;giveItem=function(k,n=1){_gi(k,k=='horn'?n*3:n)}}
{const _ui=useItem;useItem=function(k){if(k=='horn'){msg('FOG HORN<br>It blasts by itself when Brian shows up','#ffd23f',2400);return}return _ui(k)}}
const BRIAN={look:{skin:'#e8a87a',shirt:'#c8d84a',pants:'#6a4a8a',hair:'#d86a2a',top:'tee',vest:'#8a3a2a',legs:'shorts',shoe:'#3a8ad8',hairT:'curly',beard:2,ear:1},
  ch:null,st:'off',t:0,cd:150+Math.random()*120,x:0,z:0,rot:0,walk:0,loot:[],isl:-1,sayT:0};
function brianOK(){return started&&S&&Wd&&!CUT&&!D&&!M&&!CH&&!fading&&!BM.on&&!P.ilt&&!(MP&&MP.on)&&S.q>=3}
function brianSay(t,c){msg(t,c||'#ff9a3a',2200)}
function brianSpawn(){const B=BRIAN;let sp=null;for(let tr=0;tr<40&&!sp;tr++){const a=Math.random()*6.28,r=11+Math.random()*5,x=P.x+Math.cos(a)*r,z=P.z+Math.sin(a)*r;if(free(x,z)&&walkable(Wd.get(Math.floor(x),Math.floor(z))))sp={x,z}}
  if(!sp)return false;if(!B.ch){B.ch=makeChar(B.look);B.ch.root.scale.setScalar(.96)}scene.add(B.ch.root);B.x=sp.x;B.z=sp.z;B.st='come';B.t=0;B.loot=[];B.isl=Wd.i;
  if(S.inv&&S.inv.horn>0){S.inv.horn--;save();B.st='flee';B.t=0;tune([196,196,147]);shake=Math.max(shake,.12);brianSay('BRIAN THE FISH THIEF!<br>Your Fog Horn sends him running')}
  else{brianSay('BRIAN THE FISH THIEF!<br>Shoo him before he grabs your fish','#ff9a3a');bp(520,.08,'square');setTimeout(()=>bp(700,.08,'square'),110)}return true}
function brianHide(){const B=BRIAN;if(B.ch&&B.ch.root.parent)B.ch.root.parent.remove(B.ch.root);B.st='off';B.cd=180+Math.random()*180}
function brianScare(how){const B=BRIAN;if(B.st=='come'){B.st='flee';B.t=0;bp(330,.12,'triangle');brianSay(how||'SHOO!<br>Brian runs off empty-handed','#3ddc84')}
  else if(B.st=='run'){S.bag.unshift(...B.loot);const n=B.loot.length;B.loot=[];B.st='flee';B.t=0;tune([523,659,784]);brianSay(`GOT YOU, BRIAN!<br>${n} fish back in your bag`,'#3ddc84');hud();save()}}
function brianSteal(){const B=BRIAN,pool=S.bag.filter(c=>fd(c)[1]<=2&&!c.sh);if(!pool.length){B.st='flee';B.t=0;brianSay("BRIAN FOUND NOTHING<br>He's not interested in rare fish",'#ff9a3a');return}
  pool.sort(()=>Math.random()-.5);const take=pool.slice(0,Math.min(pool.length,1+(Math.random()*3|0))),ids=new Set(take.map(c=>c.id));S.bag=S.bag.filter(c=>!ids.has(c.id));B.loot=take;B.st='run';B.t=0;
  bp(180,.25,'sawtooth');brianSay(`BRIAN GRABBED ${take.length} FISH!<br>Catch him to get them back`,'#ff6b6b');hud();save()}
function tickBrian(dt){const B=BRIAN;if(B.st=='off'){if(!brianOK())return;B.cd-=dt;if(B.cd<=0){if(!S.bag.length||!brianSpawn())B.cd=40}return}
  if(!Wd||B.isl!=Wd.i||!S){brianHide();return}B.t+=dt;const dx=P.x-B.x,dz=P.z-B.z,d=Math.hypot(dx,dz);
  let sp=0,tx=0,tz=0;
  if(B.st=='come'){if(CUT||D||M||BM.on){B.st='flee';B.t=0}sp=3.1;tx=dx/d;tz=dz/d;if(d<1.05&&!CUT&&!D&&!M)brianSteal();if(B.t>25){B.st='flee';B.t=0}
    if(fishing()&&G.bx!=null&&Math.hypot(G.bx-B.x,G.bz-B.z)<2.6&&G.ph=='wait'&&G.t<.25)brianScare('SPLASH!<br>Brian hates getting wet')}
  else if(B.st=='run'||B.st=='flee'){sp=B.st=='run'?4.1:4.6;tx=-dx/(d||1);tz=-dz/(d||1);if(B.st=='run'&&B.t>9){B.st='flee';B.loot=[];brianSay('BRIAN GOT AWAY<br>Bring a Fog Horn next time','#ff9a3a')}
    if(B.t>(B.st=='run'?9:4)&&d>14)return brianHide();if(B.t>14)return brianHide()}
  // wobble and slide along obstacles
  const wob=Math.sin(B.t*3.1)*.5,c=Math.cos(wob),s=Math.sin(wob);let vx=(tx*c-tz*s)*sp,vz=(tx*s+tz*c)*sp;
  const nx=B.x+vx*dt,nz=B.z+vz*dt,ok=(x,z)=>{const t=Wd.get(Math.floor(x),Math.floor(z));return walkable(t)};
  if(ok(nx,B.z))B.x=nx;if(ok(B.x,nz))B.z=nz;
  B.rot=angLerp(B.rot,Math.atan2(vx,vz),1-Math.exp(-dt*10));B.walk+=dt*sp*2.9;const ch=B.ch;ch.root.position.set(B.x,groundAt(B.x,B.z),B.z);ch.root.rotation.y=B.rot;
  animChar(ch,B.walk,sp,clockT,'show',0,dt);
  // crazy arm waving
  const w=clockT*11;ch.armL.rotation.z=.5+Math.sin(w)*.55;ch.armR.rotation.z=-.5-Math.sin(w+1.3)*.55;ch.armL.rotation.x=-2.7+Math.sin(w*.7)*.4;ch.armR.rotation.x=-2.7+Math.cos(w*.8)*.4;
  if(ch.head)ch.head.rotation.z=Math.sin(clockT*7)*.18;
  B.sayT-=dt;if(B.sayT<=0&&d<12){B.sayT=1.1+Math.random();bp(B.st=='come'?460+Math.random()*240:300,.05,'square',.02)}}
{const _tg=target;target=function(){const B=BRIAN;if(B.ch&&(B.st=='come'||B.st=='run')&&!BM.on&&!P.ilt){const d=Math.hypot(B.x-P.x,B.z-P.z);if(d<(B.st=='come'?3.6:1.9))return{k:'brian'}}return _tg()}}
{const _ac=action;action=function(){if(started&&!fading&&!CH&&!D&&!M&&!fishing()){const t=target();if(t&&t.k=='brian'){P.rot=Math.atan2(BRIAN.x-P.x,BRIAN.z-P.z);return brianScare()}}return _ac()}}
{const _tj=tickJump;tickJump=function(dt){_tj(dt);try{tickBrian(dt)}catch(e){console.warn('brian',e);brianHide()}}}
