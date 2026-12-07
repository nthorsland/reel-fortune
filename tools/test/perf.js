const {chromium,devices}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
for(const block of [true,false]){const ctx=await b.newContext({...devices['iPhone 13 landscape']});if(block)await ctx.route('**/assets/*.glb',r=>r.abort());
const p=await ctx.newPage();await p.addInitScript(()=>{localStorage.setItem('rf-gfx','bal')});
await p.goto('http://localhost:8766/t13.html');await p.waitForTimeout(1500);await p.evaluate(()=>document.querySelector('#bNew').click());await p.waitForTimeout(1500);
for(let k=0;k<30;k++){if(!(await p.isVisible('#dlg')))break;await p.evaluate(()=>__rf.action());await p.waitForTimeout(120)}
if(!block)await p.waitForFunction(()=>__rf.W.kitMeshes,null,{timeout:30000});
const res=[];for(const [yaw,pitch] of [[0,.6],[Math.PI,.6],[Math.PI/2,.55]]){await p.evaluate(([y,pt])=>{const r=__rf;r.P.x=r.ISL[0].cx;r.P.z=r.ISL[0].cy+3;r.CAM.yaw=y;r.CAM.pitch=pt},[yaw,pitch]);await p.waitForTimeout(900);
 res.push(await p.evaluate(()=>new Promise(ok=>{const R=__rf.R3;R.info.autoReset=false;R.info.reset();requestAnimationFrame(()=>requestAnimationFrame(()=>{const i=R.info.render;const o={calls:i.calls,tris:i.triangles,geos:R.info.memory.geometries,tex:R.info.memory.textures};R.info.autoReset=true;ok(o)}))})))}
console.log(block?'OLD shapes ':'BLENDER kit',JSON.stringify(res));await ctx.close()}
await b.close()})();
