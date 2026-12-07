# ---- feedback fixes: camera never moves on its own, angler keeps facing the water, catch text out of the way ----
R("if(started&&Wd.occ){RC.far=dist;RC.camera=camera;for(let pt=pitch;pt<=1.45;pt+=.1){dir=mk(pt);RC.set(camTgt,dir);const hit=RC.intersectObjects(Wd.occ,true)[0];if(!hit)break;if(pt+.1>1.45)dist=Math.max(4.5,hit.distance-.4)}}",
  "if(started&&Wd.occ)occFade(dir,dist);")
R("function updateCam(dt,snap){","""/* things that block the view fade out instead of the camera moving */
let OCCF=new Set();
function fadeObj(o,on){o.traverse(m=>{if(m.userData.isOl){m.visible=!on;return}if(!m.isMesh)return;if(on){if(!m.userData.fm){m.userData.om=m.material;const f=m.material.clone();f.transparent=true;f.opacity=Math.min(f.opacity,.22);f.depthWrite=false;m.userData.fm=f}m.material=m.userData.fm}else if(m.userData.om)m.material=m.userData.om})}
function occFade(dir,dist){RC.far=dist-.4;RC.camera=camera;RC.set(camTgt,dir);const now=new Set();for(const h of RC.intersectObjects(Wd.occ,true)){let o=h.object;while(o&&!Wd.occ.includes(o))o=o.parent;if(o)now.add(o)}
  for(const o of OCCF)if(!now.has(o))fadeObj(o,false);for(const o of now)if(!OCCF.has(o))fadeObj(o,true);OCCF=now}
function updateCam(dt,snap){""")
R("if(G.ph=='show')P.rot=angLerp(P.rot,Math.atan2(camera.position.x-P.x,camera.position.z-P.z),1-Math.exp(-dt*8));","",2)
R("#np{position:fixed;left:50%;bottom:calc(14px","""html #msg,html.touch #msg{left:calc(8px + env(safe-area-inset-left,0px));top:calc(84px + env(safe-area-inset-top,0px));transform:none;text-align:left;font-size:16px;max-width:min(340px,42vw);padding:4px 8px}
html #toast,html.touch #toast{left:calc(10px + env(safe-area-inset-left,0px));top:calc(160px + env(safe-area-inset-top,0px));transform:none;text-align:left;font-size:15px;max-width:42vw}
#np{position:fixed;left:50%;bottom:calc(14px""")

# phones keep an old copy of the page for a while: check for a newer build on load and reload once
R("function updateCam(dt,snap){","""const BUILD='12.5';
(async()=>{try{if(location.protocol=='file:')return;const t=await fetch(location.pathname+'?cb='+Date.now(),{cache:'no-store'}).then(r=>r.text()),m=t.match(/const BUILD='([^']+)'/);
  if(m&&m[1]!==BUILD){let n=0;try{n=+(sessionStorage.getItem('rf-reload-'+m[1])||0);sessionStorage.setItem('rf-reload-'+m[1],n+1)}catch(e){}if(n<1)location.replace(location.pathname+'?v='+m[1])}}catch(e){}})();
function updateCam(dt,snap){""")
# rarity decides the price, size only nudges it, so a rarer fish is always clearly worth more
R("{n:'Common',c:'#c9ccd1',w:60,b:8,","{n:'Common',c:'#c9ccd1',w:60,b:6,")
R("{n:'Uncommon',c:'#5fd35f',w:25,b:18,","{n:'Uncommon',c:'#5fd35f',w:25,b:16,")
R("{n:'Rare',c:'#4aa3ff',w:10,b:45,","{n:'Rare',c:'#4aa3ff',w:10,b:55,")
R("{n:'Epic',c:'#b35cff',w:4,b:120,","{n:'Epic',c:'#b35cff',w:4,b:170,")
R("{n:'Legendary',c:'#ffc531',w:.9,b:400,","{n:'Legendary',c:'#ffc531',w:.9,b:480,")
R("RAR[d[1]].b*ISL[S.isl].m*s*(sh?5:1)","RAR[d[1]].b*ISL[S.isl].m*(.85+(s-.6)*.3)*(sh?5:1)")
R("RAR[r].b*ISL[ci].m*s*(sh?5:1)","RAR[r].b*ISL[ci].m*(.85+(s-.6)*.3)*(sh?5:1)")
# no skipping ahead: boats and islands open up only when the story sends you there
R("boats(){return`<p class=sub>Bigger boats reach richer islands. Board at the end of any dock.</p>`+BOATS.map((b,i)=>`<div class=row><div><b style=\"font-weight:400\">${b[0]}</b><small>${b[2]}</small></div>${i<=S.boat?`<span class=tagx>${i==S.boat?'Docked':'Owned'}</span>`:`<button",
  "boats(){const si=storyIsl();return`<p class=sub>Bigger boats reach richer islands. Board at the end of any dock.</p>`+BOATS.map((b,i)=>`<div class=row><div><b style=\"font-weight:400\">${b[0]}</b><small>${b[2]}</small></div>${i<=S.boat?`<span class=tagx>${i==S.boat?'Docked':'Owned'}</span>`:i>si?`<span class=sub>Locked. Unlocks later in the story</span>`:`<button")
R("${S.isl==i?'<span class=tagx>You are here</span>':i<=S.boat?`<button class=btn data-a=sail data-i=${i}>Sail</button>`","${S.isl==i?'<span class=tagx>You are here</span>':i>storyIsl()?'<span class=sub>Locked. Follow the story</span>':i<=S.boat?`<button class=btn data-a=sail data-i=${i}>Sail</button>`")
R("function updateCam(dt,snap){","const storyIsl=()=>{if(!S)return 0;let m=0;for(let i=1;i<ISL.length;i++){const k=QUESTS.findIndex(q=>q.type=='visit'&&q.isl==i);if(k<0||S.q>=k)m=i;else break}return m};\nfunction updateCam(dt,snap){")
R("if(a=='boat'&&S.money>=BOATS[i][1]){","if(a=='boat'&&i<=storyIsl()&&S.money>=BOATS[i][1]){")
R("if(a=='sail')return travel(i);","if(a=='sail')return i<=storyIsl()?travel(i):undefined;")
R("can reach ${S.boat?ISL.slice(0,S.boat+1)","can reach ${Math.min(S.boat,storyIsl())?ISL.slice(0,Math.min(S.boat,storyIsl())+1)")
