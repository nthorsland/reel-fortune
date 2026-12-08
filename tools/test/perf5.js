// per-island cost: triangles and draw calls per frame, and how much of it is the instanced kit
const {chromium,devices}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const ctx=await b.newContext({...devices['iPhone 13 landscape']});await ctx.route('https://fonts.googleapis.com/**',r=>r.fulfill({path:'/home/claude/mob/srv/f/fonts.css',contentType:'text/css'}));
const p=await ctx.newPage();const gfx=process.argv[2]||'bal';await p.addInitScript(g=>{localStorage.setItem('rf-gfx',g);localStorage.setItem('rf-view','1')},gfx);
await p.goto('http://localhost:8766/t13.html');await p.waitForTimeout(1500);await p.evaluate(()=>document.querySelector('#bNew').click());await p.waitForTimeout(1500);
for(let k=0;k<30;k++){if(!(await p.isVisible('#dlg')))break;await p.evaluate(()=>__rf.action());await p.waitForTimeout(120)}
for(const isl of JSON.parse(process.argv[3]||'[0,1,2,3,4,5,6]')){
  if(isl)await p.evaluate(i=>{__rf.S.unlocked=[0,1,2,3,4,5,6];__rf.travel(i)},isl);
  await p.waitForFunction(i=>__rf.W.i==i&&__rf.W.kitMeshes&&__rf.W.kitMeshes.length,isl,{timeout:90000}).catch(()=>{});await p.waitForTimeout(2500);
  for(let k=0;k<10;k++){if(!(await p.isVisible('#dlg')))break;await p.evaluate(()=>__rf.action());await p.waitForTimeout(150)}
  const r=await p.evaluate(async()=>{const R=__rf.R3,W=__rf.W;let kit=0,kitS=0;for(const m of W.kitMeshes||[]){const t=(m.geometry.index?m.geometry.index.count:m.geometry.attributes.position.count)/3*m.count;kit+=t;if(m.castShadow)kitS+=t}
    const I=__rf.ISL[W.i];__rf.P.x=W.boat.x+.5;__rf.P.z=W.boat.y+.5;__rf.CAM.yaw=Math.atan2(-(I.cx-W.boat.x),-(I.cy-W.boat.y));__rf.CAM.pitch=.6;await new Promise(r=>setTimeout(r,800));
    R.info.autoReset=false;R.info.reset();await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));const i=R.info.render;const o={isl:W.i,tris:Math.round(i.triangles/2),calls:Math.round(i.calls/2),kit:Math.round(kit),kitShadow:Math.round(kitS),tex:R.info.memory.textures,geo:R.info.memory.geometries};R.info.autoReset=true;return o});
  console.log(JSON.stringify(r))}
await b.close()})();
