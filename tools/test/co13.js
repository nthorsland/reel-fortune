const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const ctx=await b.newContext({viewport:{width:1000,height:620}});const errs=[];
const mk=async(n)=>{const p=await ctx.newPage();p.on('pageerror',e=>errs.push(n+' PE '+e.message));p.on('console',m=>{if(m.type()=='error'&&!/ERR_|net::|fonts|peerjs|Failed to load|matchmaking/.test(m.text()))errs.push(n+' '+m.text())});await p.goto('http://localhost:8766/t13.html');await p.waitForTimeout(1200);return p};
const A=await mk('Host'),B=await mk('Friend');
const clr=async(p)=>{for(let k=0;k<30;k++){if(!(await p.isVisible('#dlg')))break;const o=await p.$('#dopts button:last-child');if(o&&await o.isVisible())await o.click();else await p.keyboard.press('KeyE');await p.waitForTimeout(120)}};
await A.click('#bNew');await A.waitForTimeout(800);await clr(A);await A.evaluate(()=>{__rf.S.money=5000;__rf.S.boat=1;__rf.unlockFeat(1,1)});
await A.evaluate(()=>__rf.mpHost());await A.waitForTimeout(600);const code=await A.evaluate(()=>__rf.MP.code);console.log('room',code);
await B.evaluate(()=>{const b=document.querySelector('#bNew');b.click();b.click()});await B.waitForTimeout(800);await clr(B);console.log('B started',await B.evaluate(()=>__rf.flags.st));
await B.evaluate(c=>{__rf.MP.codeIn=c;__rf.mpJoin()},code);await B.waitForTimeout(2500);await clr(B);
console.log('co',await B.evaluate(()=>__rf.CO.on),'drive',await B.evaluate(()=>__rf.hasF('drive')));
// ---- friend: islet, chest, sync, board ----
const r1=await B.evaluate(()=>{const r=__rf;r.boatOut();const l=r.W.ilts[0];r.BM.x=l.x+l.r*1.3+1;r.BM.z=l.z;r.BM.rot=-Math.PI/2;r.P.x=r.BM.x;r.P.z=r.BM.z;r.landIslet(l);return{ilts:r.W.ilts.length,on:r.BM.on,ilt:!!r.P.ilt}});console.log('landed',JSON.stringify(r1));
await B.waitForTimeout(1500);
await B.evaluate(()=>{const r=__rf,l=r.P.ilt;r.openIslet(l)});await B.waitForTimeout(1500);await B.evaluate(()=>{if(__rf.CH)__rf.closeChest()});await clr(B);
const bpos=()=>B.evaluate(()=>{const r=__rf,g=r.boatG;return{inScene:!!(g&&g.parent),dist:g?+Math.hypot(g.position.x-r.P.x,g.position.z-r.P.z).toFixed(1):-1,dock:g?+Math.hypot(g.position.x-r.W.boatPos.x,g.position.z-r.W.boatPos.z).toFixed(1):-1,tgt:(r.target()||{}).k,ilt:!!r.P.ilt}});
console.log('flags',JSON.stringify(await B.evaluate(()=>__rf.flags)));console.log('after chest',JSON.stringify(await bpos()));
await A.evaluate(()=>{__rf.S.money+=123});await A.waitForTimeout(4500);
console.log('after host sync+resync',JSON.stringify(await bpos()),'money',await B.evaluate(()=>__rf.S.money));
await A.evaluate(()=>{__rf.S.boat=2});await A.waitForTimeout(4000);
console.log('after host boat upgrade',JSON.stringify(await bpos()),'lvl',await B.evaluate(()=>__rf.S.boat));
await B.evaluate(()=>__rf.action());await B.waitForTimeout(300);console.log('board ->',await B.evaluate(()=>({on:__rf.BM.on,ilt:!!__rf.P.ilt,park:__rf.BM.park})));
// call-boat path: land again, then move boat far away
await B.evaluate(()=>{const r=__rf,l=r.W.ilts[0];r.BM.x=l.x+l.r*1.3+1;r.BM.z=l.z;r.landIslet(l)});await B.waitForTimeout(1200);
await B.evaluate(()=>{__rf.boatG.position.set(-200,0,-200)});console.log('far boat tgt',await B.evaluate(()=>__rf.target().k));
await B.evaluate(()=>__rf.action());await B.waitForTimeout(300);console.log('after call',JSON.stringify(await bpos()));
await B.evaluate(()=>__rf.action());await B.waitForTimeout(300);console.log('board2',await B.evaluate(()=>__rf.BM.on));
// return to dock
await B.evaluate(()=>__rf.returnToDock());await B.waitForTimeout(300);console.log('home',JSON.stringify(await bpos()),await B.evaluate(()=>__rf.BM.on));
// ---- host: dock anywhere on main island ----
await clr(A);console.log('A flags',JSON.stringify(await A.evaluate(()=>__rf.flags)));const sh=await A.evaluate(()=>{const r=__rf,W=r.W,sea=W.get(-3,-3);r.boatOut();const cx=W.spawn3.x,cz=W.spawn3.z;let found=null;
  for(let a=0;a<6.28&&!found;a+=.13)for(let d=40;d>4;d-=.5){const x=cx+Math.cos(a)*d,z=cz+Math.sin(a)*d;if(W.get(Math.floor(x),Math.floor(z))!=sea)continue;
    r.BM.x=x;r.BM.z=z;r.BM.rot=Math.atan2(cx-x,cz-z);r.P.x=x;r.P.z=z;const t=r.target();if(t.k=='shore'&&Math.hypot(x-W.boatPos.x,z-W.boatPos.z)>12){found={x,z,a};break}}
  return found});console.log('shore spot',JSON.stringify(sh));
await A.evaluate(()=>__rf.action());await A.waitForTimeout(400);
console.log('docked',JSON.stringify(await A.evaluate(()=>{const r=__rf,g=r.boatG;return{on:r.BM.on,park:!!r.BM.park,bdist:+Math.hypot(g.position.x-r.P.x,g.position.z-r.P.z).toFixed(1),tgt:(r.target()||{}).k}})));
await A.evaluate(()=>{__rf.S.money+=1});await A.waitForTimeout(3500);
console.log('after sync',JSON.stringify(await A.evaluate(()=>{const r=__rf,g=r.boatG;return{bdist:+Math.hypot(g.position.x-r.P.x,g.position.z-r.P.z).toFixed(1),tgt:(r.target()||{}).k}})));
await A.evaluate(()=>__rf.action());await A.waitForTimeout(300);console.log('reboard',await A.evaluate(()=>({on:__rf.BM.on,park:__rf.BM.park})));
console.log(errs.join('\n')||'no errors');await A.screenshot({path:'/home/claude/mob/shots/co13a.png'});await B.screenshot({path:'/home/claude/mob/shots/co13b.png'});await b.close()})();
