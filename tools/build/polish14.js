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

/* ---- casino: a flashy high-tech slot machine. Neon cabinet, chasing marquee lights, spinning symbol strips with motion blur,
   an LED readout, bet chips and a big SPIN button. Same odds and payouts as before. ---- */
{const css=document.createElement('style');css.textContent=`
.sm{position:relative;margin:4px auto 6px;max-width:720px;padding:10px 12px 12px;border-radius:22px;background:linear-gradient(160deg,#1b1238 0%,#0b0a1e 55%,#160c2c 100%);
 border:3px solid #2b1a12;box-shadow:0 0 0 3px #ff4fa3,0 0 18px #ff4fa3aa,0 0 0 6px #2b1a12,inset 0 0 24px #5a2aff55,inset 0 2px 0 #ffffff22;overflow:hidden;color:#eafcff}
.sm:before{content:'';position:absolute;inset:0;background:repeating-linear-gradient(0deg,#ffffff06 0 2px,transparent 2px 4px);pointer-events:none}
.sm-mq{position:relative;text-align:center;font-family:'Pixelify Sans',ui-monospace,monospace;font-size:22px;line-height:1.05;letter-spacing:.12em;color:#fff;margin:2px 0 6px;
 text-shadow:0 0 6px #3affd8,0 0 14px #3affd8,0 0 24px #ff4fa3;animation:smFlick 4s infinite}
.sm-mq small{display:block;font-size:11px;letter-spacing:.3em;color:#ffd23f;text-shadow:0 0 6px #ffb020;font-weight:700}
@keyframes smFlick{0%,92%,100%{opacity:1}93%{opacity:.55}95%{opacity:1}96%{opacity:.7}}
.sm-bulbs{position:absolute;left:0;right:0;height:8px;display:flex;justify-content:space-around;pointer-events:none}.sm-bulbs.t{top:4px}.sm-bulbs.b{bottom:4px}
.sm-bulbs i{width:6px;height:6px;border-radius:50%;background:#ffd23f;box-shadow:0 0 6px #ffd23f,0 0 12px #ff9a3a;animation:smChase 1.2s infinite steps(1)}
.sm-bulbs i:nth-child(3n+1){animation-delay:-.4s}.sm-bulbs i:nth-child(3n+2){animation-delay:-.8s}
@keyframes smChase{0%{opacity:1}33%{opacity:.15}66%{opacity:.15}}
.sm.win .sm-bulbs i{animation-duration:.25s;background:#3affd8;box-shadow:0 0 8px #3affd8,0 0 16px #ff4fa3}
.sm-win{position:relative;display:grid;grid-template-columns:repeat(3,1fr);gap:8px;padding:8px;border-radius:14px;background:#05040e;
 box-shadow:inset 0 0 0 2px #3affd855,inset 0 0 18px #3affd833,0 0 0 2px #000}
.sm-r{position:relative;height:100px;overflow:hidden;border-radius:10px;background:linear-gradient(180deg,#0c1a2a,#1a2c44 50%,#0c1a2a);box-shadow:inset 0 0 0 1px #ffffff18}
.sm-r:after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,#05040ee6 0%,#05040e00 30%,#05040e00 70%,#05040ee6 100%);pointer-events:none}
.sm-s{position:absolute;left:0;right:0;top:0;will-change:transform}.sm-s.blur{filter:blur(1.6px) brightness(1.25)}
.sm-c{height:56px;display:grid;place-items:center}.sm-c img{width:74%;max-width:96px;image-rendering:pixelated;filter:drop-shadow(0 2px 0 #000a)}
.sm-line{position:absolute;left:4px;right:4px;top:50%;height:2px;margin-top:-1px;background:#ff4fa3;box-shadow:0 0 8px #ff4fa3,0 0 16px #ff4fa3;opacity:.75;pointer-events:none}
.sm.win .sm-line{background:#3affd8;box-shadow:0 0 10px #3affd8,0 0 22px #3affd8;animation:smPulse .3s infinite alternate}
@keyframes smPulse{to{opacity:.25}}
.sm-led{display:flex;gap:6px;margin:8px 0}.sm-led div{flex:1;background:#020307;border-radius:8px;padding:4px 6px;box-shadow:inset 0 0 0 1px #ffd23f44;text-align:center}
.sm-led small{display:block;font:700 9px ui-monospace,Menlo,monospace;letter-spacing:.2em;color:#8a9aba}
.sm-led b{display:block;font:700 17px ui-monospace,Menlo,monospace;color:#ffd23f;text-shadow:0 0 6px #ffb020;letter-spacing:.06em;font-weight:700}
.sm-led b.w{color:#3affd8;text-shadow:0 0 8px #3affd8}
.sm-ctl{display:flex;gap:8px;align-items:center}.sm-chips{flex:1;display:flex;flex-wrap:nowrap;gap:4px}
.sm-chips button{flex:1 1 0;min-width:0;font:700 13px ui-monospace,Menlo,monospace;padding:7px 4px;border-radius:999px;border:2px dashed #ffffff55;background:radial-gradient(circle,#3a2a6a,#1a1238);color:#d8ccff}
.sm-chips button.on{background:radial-gradient(circle,#ff7ac0,#c8287a);border-color:#fff;color:#fff;box-shadow:0 0 10px #ff4fa3}
.sm-chips button:disabled{opacity:.35}
.sm-go{font:700 22px 'Pixelify Sans',ui-monospace,monospace;letter-spacing:.08em;padding:14px 18px;border-radius:16px;border:3px solid #2b1a12;color:#12301e;
 background:linear-gradient(180deg,#8affc8,#3ddc84 55%,#1fa860);box-shadow:0 4px 0 #2b1a12,0 0 14px #3ddc84aa;animation:smGlow 1.4s infinite alternate}
.sm-go:disabled{filter:grayscale(.8);opacity:.6;animation:none}.sm-go:active{transform:translateY(3px);box-shadow:0 1px 0 #2b1a12}
.sm-body{display:grid;gap:8px}.sm-side{display:flex;flex-direction:column;gap:6px}.sm-side .sm-led{margin:0}.sm-side .sm-ctl{flex-direction:column;align-items:stretch}.sm-side .sm-go{width:100%}
@media (min-width:600px){.sm-body{grid-template-columns:1.35fr 1fr;align-items:center}}
@keyframes smGlow{to{box-shadow:0 4px 0 #2b1a12,0 0 26px #3ddc84}}
.sm-note{margin:8px 0 2px;text-align:center;font-weight:800;min-height:22px;color:#fff6d8}
.sm-note b.coin{color:#ffd23f}
.sm-pay{display:flex;flex-wrap:wrap;justify-content:center;gap:2px 12px;font-size:13px;color:#a8b4d0}.sm-pay img{width:24px;vertical-align:middle;image-rendering:pixelated;margin-right:3px}
.sm-coin{position:absolute;top:-20px;width:14px;height:14px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#fff6b0,#ffd23f 45%,#c88a10);box-shadow:0 0 6px #ffd23f;animation:smFall 1.6s ease-in forwards;pointer-events:none}
@keyframes smFall{to{transform:translateY(420px) rotate(540deg);opacity:.2}}
.sm.jack{animation:smShake .5s 3}@keyframes smShake{25%{transform:translate(-3px,1px)}50%{transform:translate(3px,-1px)}75%{transform:translate(-2px,-1px)}}`;document.head.appendChild(css)}
let SBET=10,SWIN=0,SFX=0;const SCELL=56,SRH=100;
function slotHTML(){const bets=[10,50,250,1000,5000];if(S.money<SBET){const ok=bets.filter(b=>b<=S.money);SBET=ok.length?ok[ok.length-1]:10}
  const bulbs=n=>`<div class="sm-bulbs">${'<i></i>'.repeat(n)}</div>`;
  return`<h3>Reel Deal slots</h3><div class="sm${SFX?' win':''}${SFX>1?' jack':''}" id=smach>${bulbs(22).replace('sm-bulbs','sm-bulbs t')}${bulbs(22).replace('sm-bulbs','sm-bulbs b')}
  <div class=sm-mq>REEL DEAL<small>★ STAR-CATCH 3000 ★</small></div>
  <div class=sm-body><div class=sm-win>${lastSlot.map((s,i)=>`<div class=sm-r><div class=sm-s data-r=${i} style="transform:translateY(${(SRH-SCELL)/2}px)"><div class=sm-c><img src="${SYM[s]}" alt=""></div></div></div>`).join('')}<div class=sm-line></div></div>
  <div class=sm-side><div class=sm-led><div><small>CREDIT</small><b>${money(S.money)}</b></div><div><small>BET</small><b>${money(SBET)}</b></div><div><small>WIN</small><b class=w>${SWIN?money(SWIN):'--'}</b></div></div>
  <div class=sm-ctl><div class=sm-chips>${bets.map(b=>`<button data-a=sbet data-b=${b} class="${b==SBET?'on':''}" ${S.money<b?'disabled':''}>${b>=1000?b/1000+'K':b}</button>`).join('')}</div>
  <button class=sm-go data-a=spin data-b=${SBET} ${S.money<SBET?'disabled':''}>SPIN</button></div></div></div>
  <p id=snote class=sm-note>${slotNote}</p>
  <div class=sm-pay>${PAY.map((p,i)=>`<span><img src="${SYM[i]}" alt="">×3 = ${p}×</span>`).reverse().join('')}<span>any pair 2×</span><span><img src="${SYM[5]}" alt="">boots 0</span></div></div>`}
$('#mbody').addEventListener('click',e=>{const b=e.target.closest('[data-a=sbet]');if(!b||b.disabled||busy)return;SBET=+b.dataset.b;bp(880,.03,'square');SFX=0;renderMenu()},true);
spin=function(bet){if(busy||S.money<bet)return;busy=true;S.money-=bet;SWIN=0;SFX=0;hud();
  const res=[0,1,2].map(()=>pickW(SW)),strips=[...document.querySelectorAll('.sm-s')],off=(SRH-SCELL)/2;
  const mach=$('#smach');if(mach){mach.classList.remove('win','jack');const led=mach.querySelectorAll('.sm-led b');if(led[0])led[0].textContent=money(S.money);if(led[2])led[2].textContent='--'}
  const go=$('.sm-go');if(go)go.disabled=true;$('#snote')&&($('#snote').textContent='Spinning...');
  strips.forEach((el,i)=>{const n=18+i*7,syms=[];for(let k=0;k<n;k++)syms.push(Math.random()*6|0);syms.push(res[i]);syms.push(Math.random()*6|0);
    el.innerHTML=syms.map(s=>`<div class=sm-c><img src="${SYM[s]}" alt=""></div>`).join('');el.style.transition='none';el.style.transform=`translateY(${off}px)`;el.classList.add('blur');
    void el.offsetHeight;const dur=.9+i*.35;el.style.transition=`transform ${dur}s cubic-bezier(.2,.0,.25,1.08)`;el.style.transform=`translateY(${off-n*SCELL}px)`;
    setTimeout(()=>{el.classList.remove('blur');bp(330+i*110,.08);bp(160,.05,'square')},dur*1000-120)});
  const iv=setInterval(()=>bp(220+Math.random()*80,.02,'square',.012),70);
  setTimeout(()=>{clearInterval(iv);lastSlot=res;let m=0;
    if(res[0]==res[1]&&res[1]==res[2]&&res[0]<5)m=PAY[res[0]];
    else if((res[0]==res[1]&&res[0]<5)||(res[1]==res[2]&&res[1]<5)||(res[0]==res[2]&&res[0]<5))m=2;
    if(m){qEvent('casino');S.money+=bet*m;SWIN=bet*m;SFX=m>=10?2:1;slotNote=`WIN! ${m}× pays <b class=coin>${money(bet*m)}</b>`;tune(m>=10?FAN[4]:[659,880]);if(m>=10){msg(`JACKPOT ${m}×<br>+${money(bet*m)}`,'#ffd23f',2600);if(m>=25)G.flash=1}}
    else{slotNote=res.every(s=>s==5)?'Three boots. Brutal.':`No match. Down ${money(bet)}.`;bp(140,.2,'triangle')}
    busy=false;save();hud();if(M=='casino'){renderMenu();const mc=$('#smach');if(mc&&m){const n=m>=10?40:14;for(let k=0;k<n;k++){const c=document.createElement('i');c.className='sm-coin';c.style.left=(Math.random()*96)+'%';c.style.animationDelay=(Math.random()*.6)+'s';mc.appendChild(c)}}}},(.9+2*.35)*1000+120)};
