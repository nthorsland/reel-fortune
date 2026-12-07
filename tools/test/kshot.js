const {chromium,devices}=require('playwright');const SP='/home/claude/mob/shots/';
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const ctx=await b.newContext({...devices['iPhone 13 landscape']});await ctx.route('https://fonts.googleapis.com/**',r=>r.fulfill({path:'/home/claude/mob/srv/f/fonts.css',contentType:'text/css'}));
const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message+' '+(e.stack||'').split('\n')[1]));p.on('console',m=>{if(/kit|glb|rror/i.test(m.text()))errs.push(m.text())});
const gfx=process.argv[2]||'bal',view=process.argv[3]||'1';await p.addInitScript(([g,v])=>{localStorage.setItem('rf-gfx',g);localStorage.setItem('rf-view',v)},[gfx,view]);
await p.goto('http://localhost:8766/t13.html');await p.waitForTimeout(1500);await p.evaluate(()=>document.querySelector('#bNew').click());await p.waitForTimeout(1500);
for(let k=0;k<30;k++){if(!(await p.isVisible('#dlg')))break;await p.evaluate(()=>__rf.action());await p.waitForTimeout(120)}
await p.waitForFunction(()=>__rf.W.kitMeshes&&__rf.W.kitMeshes.length,null,{timeout:40000}).catch(()=>errs.push('kit not swapped'));
console.log(await p.evaluate(()=>JSON.stringify((__rf.W.kitMeshes||[]).map(m=>m.name+':'+m.count))));
const spots=JSON.parse(process.argv[4]||'null')||[['dock',null,0,.62],['trees',null,0,.6]];
await p.waitForFunction(()=>__rf.scene.getObjectByName('land_lighthouse'),null,{timeout:30000}).catch(()=>errs.push('landmarks not swapped'));
const info=await p.evaluate(()=>{const W=__rf.W;return{dock:[W.boat.x,W.boat.y],trees:(W.trees||[]).slice(0,40).map(t=>[t.x,t.z]),cx:__rf.ISL[0].cx,cy:__rf.ISL[0].cy,lant:W.lant?[W.lant.x,W.lant.z]:null,big:W.bigTree?[W.bigTree.x,W.bigTree.z]:null}});
const look=(tx,tz,d,pitch,n,side=0)=>{const dx=info.cx-tx,dz=info.cy-tz,L=Math.hypot(dx,dz)||1,a=Math.atan2(dx,dz)+side,x=tx+Math.sin(a)*d,z=tz+Math.cos(a)*d;return{n,x,z,yaw:Math.atan2(-(tx-x),-(tz-z)),pitch}};
const sunLook=(tx,tz,d,pitch,n,rot=0)=>{const a=Math.atan2(10,8)+rot,x=tx+Math.sin(a)*d,z=tz+Math.cos(a)*d;return{n,x,z,yaw:Math.atan2(-(tx-x),-(tz-z)),pitch}};
const shots=process.argv[5]=='sun'?[sunLook(info.lant[0],info.lant[1],8.5,.4,'s_light'),sunLook(info.big[0],info.big[1],14,.42,'s_big',.25),sunLook(info.trees[8][0],info.trees[8][1],4,.55,'s_tree',-.5),{n:'s_sky',x:info.cx,z:info.cy,yaw:2.2,pitch:.25}]:[look(info.lant[0],info.lant[1],5,.5,'k_light',-.9),look(info.big[0],info.big[1],9,.62,'k_big',.3),{n:'k_sky',x:info.cx,z:info.cy,yaw:2.2,pitch:.15},
 {n:'k_dock',x:info.dock[0]+.5,z:info.dock[1]-4,yaw:Math.PI,pitch:.66},
 {n:'k_center',x:info.cx,z:info.cy+3,yaw:0,pitch:.6},
 {n:'k_trees',x:info.trees[5][0]+2.5,z:info.trees[5][1]+2.5,yaw:Math.PI/4,pitch:.55},
 {n:'k_shore',x:info.cx-12,z:info.cy+2,yaw:Math.PI/2+.8,pitch:.7}];
for(const s of shots){await p.evaluate(s=>{const r=__rf;r.P.x=s.x;r.P.z=s.z;r.CAM.yaw=s.yaw;r.CAM.pitch=s.pitch},s);await p.waitForTimeout(1800);await p.screenshot({path:SP+s.n+'_'+view+'.png'});console.log(s.n,await p.evaluate(()=>{const i=__rf.R3.info.render;return 'calls '+i.calls+' tris '+i.triangles}))}
console.log(errs.slice(0,8).join('\n')||'no errors');await b.close()})();
