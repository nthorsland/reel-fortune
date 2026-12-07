const {chromium,devices}=require('playwright');const SP='/home/claude/mob/shots/';
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const ctx=await b.newContext({...devices['iPhone 13 landscape']});await ctx.route('https://fonts.googleapis.com/**',r=>r.fulfill({path:'/home/claude/mob/srv/f/fonts.css',contentType:'text/css'}));
const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message+' '+(e.stack||'').split('\n')[1]));p.on('console',m=>{if(/glb|warn|rror/i.test(m.text()))errs.push(m.text())});
const gfx=process.argv[2]||'bal';await p.addInitScript(g=>{localStorage.setItem('rf-gfx',g)},gfx);
await p.goto('http://localhost:8766/t13.html');await p.waitForTimeout(1500);await p.evaluate(()=>document.querySelector('#bNew').click());await p.waitForTimeout(1500);
const clr=async()=>{for(let k=0;k<30;k++){if(!(await p.isVisible('#dlg')))break;await p.evaluate(()=>__rf.action());await p.waitForTimeout(120)}};await clr();
await p.waitForFunction(()=>__rf.GLB.cottage&&__rf.GLB.cottage.scene,null,{timeout:30000}).catch(()=>errs.push('glb not loaded'));
const hs=await p.evaluate(()=>__rf.W.houses.map(h=>[h.cx,h.cz,h.ry||0,h.id]));console.log(JSON.stringify(hs));
for(const [i,d,yo,pt] of [[0,6.5,0,.6],[1,4.2,.5,.62],[2,9,-.3,.58]]){if(!hs[i])continue;const [cx,cz,ry]=hs[i];
  await p.evaluate(([cx,cz,ry,d,yo,pt])=>{const r=__rf,a=ry+yo;r.P.x=cx+Math.sin(a)*d;r.P.z=cz+Math.cos(a)*d;r.CAM.yaw=a;r.CAM.pitch=pt},[cx,cz,ry,d,yo,pt]);
  await p.waitForTimeout(1600);await p.screenshot({path:SP+'house'+i+'_'+gfx+'.png'})}
console.log(errs.slice(0,6).join('\n')||'no errors');await b.close()})();
