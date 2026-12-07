// the Star Whale in game, floated in front of the player at dusk
const {chromium,devices}=require('playwright');const SP='/home/claude/mob/shots/';
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const ctx=await b.newContext({...devices['iPhone 13 landscape']});await ctx.route('https://fonts.googleapis.com/**',r=>r.fulfill({path:'/home/claude/mob/srv/f/fonts.css',contentType:'text/css'}));
const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message+' '+(e.stack||'').split('\n')[1]));p.on('console',m=>{if(/missing|rror/.test(m.text()))errs.push(m.text())});
await p.addInitScript(()=>{localStorage.setItem('rf-gfx','high');localStorage.setItem('rf-view','1')});
await p.goto('http://localhost:8766/t13.html');await p.waitForTimeout(1500);await p.evaluate(()=>document.querySelector('#bNew').click());await p.waitForTimeout(1500);
for(let k=0;k<30;k++){if(!(await p.isVisible('#dlg')))break;await p.evaluate(()=>__rf.action());await p.waitForTimeout(120)}
await p.evaluate(()=>__rf.GLB.whale.p);await p.waitForTimeout(500);
await p.evaluate(()=>{__rf.CAM.pitch=-.2});await p.waitForTimeout(800);
const info=await p.evaluate(()=>{const r=__rf,c=r.camera,d=new r.scene.position.constructor();c.getWorldDirection(d);
  const w=r.makeWhale(1.6,true);w.position.set(c.position.x+d.x*18,c.position.y+d.y*18-1,c.position.z+d.z*18);w.rotation.y=Math.atan2(d.x,d.z)+Math.PI/2+.5;r.scene.add(w);
  const k=r.makeWhale(.32,false);k.position.set(w.position.x,w.position.y+3.2,w.position.z);k.rotation.y=w.rotation.y;r.scene.add(k);
  let n=0;w.traverse(o=>{if(o.isMesh&&o.visible)n++});return n});
await p.waitForTimeout(1500);await p.screenshot({path:SP+'whale.png'});console.log('visible meshes',info,'errors',errs.length?errs:'none');await b.close()})();
