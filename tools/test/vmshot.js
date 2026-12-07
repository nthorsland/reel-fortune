// first-person viewmodel shots: idle, cast, waiting, reeling (Blender hands and rod)
const {chromium,devices}=require('playwright');const SP='/home/claude/mob/shots/';
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const ctx=await b.newContext({...devices[process.argv[3]||'iPhone 13 landscape']});await ctx.route('https://fonts.googleapis.com/**',r=>r.fulfill({path:'/home/claude/mob/srv/f/fonts.css',contentType:'text/css'}));
const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(/missing|rror/.test(m.text()))errs.push(m.text())});
await p.addInitScript(g=>{localStorage.setItem('rf-gfx',g);localStorage.setItem('rf-view','1')},process.argv[2]||'high');
await p.goto('http://localhost:8766/t13.html');await p.waitForTimeout(1500);await p.evaluate(()=>document.querySelector('#bNew').click());await p.waitForTimeout(1500);
const clr=async()=>{for(let k=0;k<30;k++){if(!(await p.isVisible('#dlg')))break;await p.evaluate(()=>__rf.action());await p.waitForTimeout(120)}};await clr();
await p.waitForFunction(()=>__rf.scene.getObjectByName('fp_rod'),null,{timeout:30000}).catch(()=>errs.push('fp kit not loaded'));
await p.evaluate(()=>{const r=__rf;r.P.x=r.W.boatPos.x-1.6;r.P.z=r.W.boatPos.z-3.2;r.CAM.yaw=Math.PI/2;r.CAM.pitch=.62});await p.waitForTimeout(1200);
await p.screenshot({path:SP+'vm_idle.png'});
await p.evaluate(()=>__rf.action());await p.waitForTimeout(200);await p.screenshot({path:SP+'vm_cast.png'});
await p.waitForTimeout(1500);await p.screenshot({path:SP+'vm_wait.png'});
for(let k=0;k<80;k++){const ph=await p.evaluate(()=>__rf.G.ph);if(ph=='bite'){await p.evaluate(()=>__rf.action());break}await p.waitForTimeout(150)}
await p.waitForTimeout(500);await p.screenshot({path:SP+'vm_reel.png'});
console.log(errs.slice(0,5).join('\n')||'no errors');await b.close()})();
