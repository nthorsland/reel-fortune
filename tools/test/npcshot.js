// close-up shots of villagers (Blender body kit) in first person
const {chromium,devices}=require('playwright');const SP='/home/claude/mob/shots/';
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const ctx=await b.newContext({...devices['iPhone 13 landscape']});await ctx.route('https://fonts.googleapis.com/**',r=>r.fulfill({path:'/home/claude/mob/srv/f/fonts.css',contentType:'text/css'}));
const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message+' '+(e.stack||'').split('\n')[1]));p.on('console',m=>{if(/rebuild|missing|rror/.test(m.text()))errs.push(m.text())});
await p.addInitScript(()=>{localStorage.setItem('rf-gfx','high');localStorage.setItem('rf-view','1')});
await p.goto('http://localhost:8766/t13.html');await p.waitForTimeout(1500);await p.evaluate(()=>document.querySelector('#bNew').click());await p.waitForTimeout(1500);
for(let k=0;k<30;k++){if(!(await p.isVisible('#dlg')))break;await p.evaluate(()=>__rf.action());await p.waitForTimeout(120)}
await p.waitForTimeout(3000);
const ids=JSON.parse(process.argv[2]||'["gil","rusty","marla","lou"]');
for(const id of ids){const ok=await p.evaluate(id=>{const r=__rf,n=r.W.npcs.find(n=>n.id==id);if(!n)return false;const a=(n.rot||0),d=1.9;r.P.x=n.wx+Math.sin(a)*d;r.P.z=n.wz+Math.cos(a)*d;r.CAM.yaw=a;r.CAM.pitch=.66;return true},id);
  if(!ok){errs.push('no npc '+id);continue}await p.waitForTimeout(1300);await p.screenshot({path:SP+'npc_'+id+'.png'})}
console.log(errs.slice(0,6).join('\n')||'no errors');await b.close()})();
