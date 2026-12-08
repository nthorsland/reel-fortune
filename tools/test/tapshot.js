// phone controls: tap a villager to walk over and talk; floating joystick on the left; camera drag ignores the joystick finger
const {chromium,devices}=require('playwright');const SP='/home/claude/mob/shots/';
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const ctx=await b.newContext({...devices['iPhone 13 landscape']});await ctx.route('https://fonts.googleapis.com/**',r=>r.fulfill({path:'/home/claude/mob/srv/f/fonts.css',contentType:'text/css'}));
const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));
await p.addInitScript(()=>{localStorage.setItem('rf-gfx','bal');localStorage.setItem('rf-view','1')});
await p.goto('http://localhost:8766/t13.html');await p.waitForTimeout(1500);await p.evaluate(()=>document.querySelector('#bNew').click());await p.waitForTimeout(1500);
for(let k=0;k<30;k++){if(!(await p.isVisible('#dlg')))break;await p.evaluate(()=>__rf.action());await p.waitForTimeout(120)}
await p.waitForTimeout(1500);
// face Gil from ~7m away and tap him
const s=await p.evaluate(()=>{const r=__rf,n=r.W.npcs.find(n=>n.id=='gil'),a=(n.rot||0),d=7;r.P.x=n.wx+Math.sin(a)*d;r.P.z=n.wz+Math.cos(a)*d;r.CAM.yaw=Math.atan2(-(n.wx-r.P.x),-(n.wz-r.P.z));r.CAM.pitch=.62;return{x:n.wx,z:n.wz}});
await p.waitForTimeout(1200);
const sc=await p.evaluate(s=>{const v=new THREE.Vector3(s.x,1.5,s.z).project(__rf.camera);const r=document.querySelector('canvas').getBoundingClientRect();return{x:r.left+(v.x+1)/2*r.width,y:r.top+(1-v.y)/2*r.height}},s);
console.log('gil on screen at',Math.round(sc.x),Math.round(sc.y));
await p.evaluate(()=>{window.__pe=[];['pointerdown','pointerup'].forEach(t=>addEventListener(t,e=>__pe.push(t+':'+e.pointerType+':'+(e.target.id||e.target.tagName)),true))});await p.touchscreen.tap(sc.x,sc.y);await p.waitForTimeout(100);console.log('dbg',await p.evaluate(()=>JSON.stringify({pe:__pe,f:__rf.flags,auto:__rf.AUTO&&__rf.AUTO.k,touch:__rf.TOUCH,joy:__rf.JOY})));
let talked=false;for(let k=0;k<40;k++){await p.waitForTimeout(250);if(k%4==0)console.log('t',k,await p.evaluate(s=>{const r=__rf;return [r.P.x-s.x,r.P.z-s.z,r.JOY.y,r.CAM.yaw].map(v=>+v.toFixed(2)).join(' ')},s));if(await p.isVisible('#dlg')){talked=true;break}}
await p.screenshot({path:SP+'tap_talk.png'});console.log('dialog opened by tap:',talked);
for(let k=0;k<30;k++){if(!(await p.isVisible('#dlg')))break;await p.evaluate(()=>__rf.action());await p.waitForTimeout(150)}
// floating joystick: press on the left side away from the ring and drag up; the player should walk forward
for(let k=0;k<6;k++){if(!(await p.isVisible('#dlg')))break;const bs=await p.$$('#dopts button');if(bs.length)await bs[bs.length-1].click();else await p.evaluate(()=>__rf.action());await p.waitForTimeout(300)}
console.log('flags before stick',JSON.stringify(await p.evaluate(()=>__rf.flags)));const before=await p.evaluate(()=>({x:__rf.P.x,z:__rf.P.z,yaw:__rf.CAM.yaw}));
const cdp=await ctx.newCDPSession(p);
const tp=(type,pts)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:pts});
await tp('touchStart',[{x:260,y:250,id:1}]);for(let k=1;k<=6;k++){await tp('touchMove',[{x:260,y:250-k*10,id:1}]);await p.waitForTimeout(60)}
// second finger drags the camera on the right while the stick is held
await tp('touchStart',[{x:260,y:190,id:1},{x:650,y:200,id:2}]);for(let k=1;k<=5;k++){await tp('touchMove',[{x:260,y:190,id:1},{x:650+k*12,y:200,id:2}]);await p.waitForTimeout(80)}
await p.waitForTimeout(2500);const mid=await p.evaluate(()=>({x:__rf.P.x,z:__rf.P.z,yaw:__rf.CAM.yaw,joy:__rf.JOY?[__rf.JOY.x,__rf.JOY.y]:null}));
await tp('touchEnd',[]);await p.waitForTimeout(300);
console.log('moved',Math.hypot(mid.x-before.x,mid.z-before.z).toFixed(2),'m, yaw change',(mid.yaw-before.yaw).toFixed(2),'(expect about -0.36 from the right finger only)');
console.log('errors',errs.length?errs:'none');await b.close()})();
