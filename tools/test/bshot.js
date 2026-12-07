const {chromium,devices}=require('playwright');const SP='/home/claude/mob/shots/';
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const ctx=await b.newContext({...devices['iPhone 13 landscape']});await ctx.route('https://fonts.googleapis.com/**',r=>r.fulfill({path:'/home/claude/mob/srv/f/fonts.css',contentType:'text/css'}));
const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message+' '+(e.stack||'').split('\n')[1]));
await p.addInitScript(()=>{localStorage.setItem('rf-gfx','bal')});
await p.goto('http://localhost:8766/t13.html');await p.waitForTimeout(1500);await p.evaluate(()=>document.querySelector('#bNew').click());await p.waitForTimeout(1500);
const clr=async()=>{for(let k=0;k<30;k++){if(!(await p.isVisible('#dlg')))break;await p.evaluate(()=>__rf.action());await p.waitForTimeout(120)}};await clr();
await p.evaluate(()=>{const r=__rf;r.S.boat=1;r.S.q=20;r.placeBoat&&r.placeBoat();});await p.waitForTimeout(500);
const st=await p.evaluate(()=>{const r=__rf;r.S.feat=['shake','drive'];r.boatOut();return JSON.stringify({on:r.BM.on})});console.log(st);
await p.waitForTimeout(800);await p.screenshot({path:SP+'boat0.png'});
// drive forward with the joystick
await p.evaluate(()=>{const r=__rf;r.JOY.on=true;r.JOY.x=0;r.JOY.y=-1;r.JOY.dx=0;r.JOY.dy=-1});await p.waitForTimeout(2500);
await p.evaluate(()=>{const r=__rf;r.JOY.x=.6;r.JOY.dx=.6});await p.waitForTimeout(1500);await p.screenshot({path:SP+'boat1.png'});
console.log(await p.evaluate(()=>{const r=__rf;return JSON.stringify({bm:[r.BM.x.toFixed(1),r.BM.z.toFixed(1),r.BM.rot.toFixed(2),r.BM.v.toFixed(2)],yaw:r.CAM.yaw.toFixed(2),JOY:Object.keys(r.JOY)})}));
console.log(errs.slice(0,6).join('\n')||'no errors');await b.close()})();
