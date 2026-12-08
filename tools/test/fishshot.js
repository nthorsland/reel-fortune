// 3D catch fish: force catches of chosen species on Blossom Cove and shoot the reveal in first person
const {chromium,devices}=require('playwright');const SP='/home/claude/mob/shots/';
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const ctx=await b.newContext({...devices['iPhone 13 landscape']});await ctx.route('https://fonts.googleapis.com/**',r=>r.fulfill({path:'/home/claude/mob/srv/f/fonts.css',contentType:'text/css'}));
const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message+' '+(e.stack||'').split('\n').slice(1,4).join(' < ')));p.on('console',m=>{if(/rror|shader/i.test(m.text()))errs.push(m.text().slice(0,300))});
await p.addInitScript(()=>{localStorage.setItem('rf-gfx','high');localStorage.setItem('rf-view','1')});
await p.goto('http://localhost:8766/t13.html');await p.waitForTimeout(1500);await p.evaluate(()=>document.querySelector('#bNew').click());await p.waitForTimeout(1500);
for(let k=0;k<30;k++){if(!(await p.isVisible('#dlg')))break;await p.evaluate(()=>__rf.action());await p.waitForTimeout(120)}
await p.evaluate(()=>__rf.GLB.fish3.p);await p.waitForTimeout(800);
const list=JSON.parse(process.argv[2]||'[[0,3],[1,5],[2,7],[4,4],[5,6],[3,6]]');
for(const [isl,fi] of list){const ok=await p.evaluate(([isl,fi])=>{const r=__rf,G=r.G;r.S.isl=isl;G.fi=fi;G.tr=-1;G.bx=r.P.x+Math.sin(r.CAM.yaw)*-4;G.bz=r.P.z+Math.cos(r.CAM.yaw)*-4;r.CAM.pitch=.62;r.land();return r.ISL[isl].f[fi][0]+' '+r.ISL[isl].f[fi][2]},[isl,fi]);
  await p.waitForFunction(()=>__rf.G.t>.9,null,{timeout:8000}).catch(()=>{});await p.screenshot({path:SP+'fish_'+isl+'_'+fi+'.png'});console.log(ok,await p.evaluate(()=>!!(__rf.F3&&__rf.F3.visible)));await p.evaluate(()=>{__rf.G.ph='idle'});await p.waitForTimeout(300)}
console.log('errors',errs.length?errs:'none');await b.close()})();
