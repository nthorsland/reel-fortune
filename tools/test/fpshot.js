const {chromium,devices}=require('playwright');const SP='/home/claude/mob/shots/';
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const ctx=await b.newContext({...devices['iPhone 13 landscape']});await ctx.route('https://fonts.googleapis.com/**',r=>r.fulfill({path:'/home/claude/mob/srv/f/fonts.css',contentType:'text/css'}));
const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message+' '+(e.stack||'').split('\n')[1]));
await p.goto('http://localhost:8766/t13.html');await p.waitForTimeout(1500);await p.evaluate(()=>document.querySelector('#bNew').click());await p.waitForTimeout(1500);
const clr=async()=>{for(let k=0;k<30;k++){if(!(await p.isVisible('#dlg')))break;await p.evaluate(()=>__rf.action());await p.waitForTimeout(120)}};await clr();
const gfx=process.argv[2]||'bal';await p.evaluate(g=>{localStorage.setItem('rf-gfx',g)},gfx);
const shots=[['fp0',0,"r.CAM.yaw=0;r.CAM.pitch=.62"],['fp0b',0,"r.CAM.yaw=2.6;r.CAM.pitch=.55"],['fp5',5,"r.CAM.yaw=0.3;r.CAM.pitch=.6"],['fp6',6,"r.CAM.yaw=0.8;r.CAM.pitch=.6"]];
for(const [tag,isl,ex] of shots){await p.evaluate(([isl,ex])=>{const r=__rf;r.S.boat=6;if(r.S.isl!=isl)r.travel(isl);},[isl,ex]);await p.waitForTimeout(isl?2200:300);await clr();
  await p.evaluate(ex=>{const r=__rf;r.P.x=r.W.spawn3.x;r.P.z=r.W.spawn3.z;eval(ex)},ex);await p.waitForTimeout(1500);await p.screenshot({path:SP+tag+'_'+gfx+'.png'})}
// fishing on island 0 from the dock
await p.evaluate(()=>{const r=__rf;r.travel(0)});await p.waitForTimeout(2200);await clr();
await p.evaluate(()=>{const r=__rf;r.P.x=r.W.boatPos.x-1.6;r.P.z=r.W.boatPos.z-3.2;r.CAM.yaw=Math.PI/2;r.CAM.pitch=.7});await p.waitForTimeout(600);
console.log('target',await p.evaluate(()=>JSON.stringify(__rf.target()&&__rf.target().k)));await p.evaluate(()=>__rf.action());await p.waitForTimeout(250);await p.screenshot({path:SP+'fpcast_'+gfx+'.png'});
for(let k=0;k<60;k++){const ph=await p.evaluate(()=>__rf.G.ph);if(ph=='bite'){await p.evaluate(()=>__rf.action());break}await p.waitForTimeout(150)}
await p.waitForTimeout(400);await p.screenshot({path:SP+'fpreel_'+gfx+'.png'});
await p.evaluate(()=>{const r=__rf;r.G.ph='show';r.G.t=0;r.G.show={i:0,f:0}});await p.waitForTimeout(700);await p.screenshot({path:SP+'fpshow_'+gfx+'.png'});
console.log(errs.slice(0,5).join('\n')||'no errors');await b.close()})();
