const {chromium}=require('playwright');const SP='/home/claude/mob/shots/';
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const ctx=await b.newContext({viewport:{width:1000,height:600}});await ctx.route(/assets\/(cove_kit|cove_land|cottage|hero|fp_kit|reef_kit|frost_kit|ash_kit|ash_land|shroom_kit|jungle_kit|bungalow|aframe)\.glb/,r=>r.abort());await ctx.route('https://fonts.googleapis.com/**',r=>r.fulfill({path:'/home/claude/mob/srv/f/fonts.css',contentType:'text/css'}));
const p=await ctx.newPage();await p.addInitScript(()=>{try{localStorage.setItem('rf-view','3');localStorage.setItem('rf-gfx','low')}catch(e){}});const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message+' '+(e.stack||'').split('\n')[1]));
await p.goto('http://localhost:8766/t13.html');await p.waitForTimeout(1500);await p.click('#bNew');await p.waitForTimeout(1200);
const clr=async()=>{for(let k=0;k<40;k++){const v=await p.evaluate(()=>!document.querySelector('#dlg').hidden||!document.querySelector('#chestui').hidden);if(!v)break;
  const o=await p.$('#dopts button:last-child');if(o&&await o.isVisible()){await o.click().catch(()=>{})}else{const c=await p.$('#cok');if(c&&await c.isVisible())await c.click().catch(()=>{});else await p.keyboard.press('KeyE')}await p.waitForTimeout(110)}};
const ev=(f,a)=>p.evaluate(f,a);let SHOTS=[];
const waitScene=async tag=>{let on=false;for(let k=0;k<40&&!on;k++){on=await ev(()=>__rf.CUT);if(!on)await p.waitForTimeout(150)}if(!on)return 'NO SCENE';
  await p.waitForTimeout(1300);await p.screenshot({path:SP+'sc_'+tag+'_a.png'});await p.waitForTimeout(2600);await p.screenshot({path:SP+'sc_'+tag+'_b.png'});SHOTS.push(tag);
  for(let k=0;k<80;k++){if(!await ev(()=>__rf.CUT))break;if(k%6==5)await p.screenshot({path:SP+'sc_'+tag+'_c.png'});await ev(()=>__rf.action());await p.waitForTimeout(260)}return (await ev(()=>__rf.CUT))?'STUCK IN SCENE':'scene ok'};
await clr();await ev(()=>{const r=__rf;r.S.money=5e6;r.S.boat=6;r.MUS.on=false});const START=+(process.env.START||0);if(START)await ev(n=>{__rf.S.q=n;__rf.S.qs='offer';__rf.S.qp={n:0}},START);
const go=async i=>{if(await ev(()=>__rf.S.isl)!=i){await ev(i=>__rf.travel(i),i);await p.waitForTimeout(1500);await clr()}};
const titleOf=()=>ev(()=>{const q=__rf.qCur();return q?q.t:'(none)'});
for(let step=START;step<50;step++){
  const q=await ev(()=>{const q=__rf.qCur();return q&&{t:q.t,g:q.g,to:q.to||q.g,type:q.type,n:q.n,isl:q.isl,minR:q.minR,fish:q.fish,ice:q.ice,lava:q.lava,k:q.k,at:q.at,gi:__rf.NPC[q.g].isl,ti:__rf.NPC[q.to||q.g].isl}});if(!q)break;
  let qs=await ev(()=>__rf.S.qs);
  if(qs=='offer'){await go(q.gi);await ev(g=>__rf.talk(g),q.g);await clr()}
  qs=await ev(()=>__rf.S.qs);if(qs!='active'){console.log('!! could not start',q.t,qs);break}
  let how='';
  if(q.type=='catch'){if(q.isl!=null)await go(q.isl);for(let k=0;k<q.n;k++)await ev(q=>__rf.qEvent('catch',{i:q.isl??__rf.S.isl,r:Math.max(q.minR||0,q.fish?5:0),name:q.fish||'x',ice:!!q.ice,lava:!!q.lava}),q);how='simulated catches';if(q.fish)how+=' '+await waitScene('old'+step)}
  else if(q.type=='sell'){await ev(n=>__rf.qEvent('sell',n),q.n);how='simulated sale'}
  else if(q.type=='rod'){await ev(n=>{__rf.S.rod=n},q.n);how='rod bought'}
  else if(q.type=='treasure'){await go(q.isl??await ev(()=>__rf.S.isl));await ev(()=>__rf.qEvent('treasure',{i:__rf.S.isl}));how='simulated treasure'}
  else if(q.type=='visit'){await go(q.isl);how='sailed'}
  else if(q.type=='dig'){await go(q.isl);await p.waitForTimeout(1200);const d=await ev(()=>__rf.S.dig);if(!d||!d.story){console.log('!! no story dig spawned',JSON.stringify(d));break}
    await ev(()=>{const r=__rf,d=r.S.dig;r.P.x=d.x+.5;r.P.z=d.z;r.P.rot=Math.atan2(-.5,0)});await p.waitForTimeout(400);const t=await ev(()=>__rf.target()&&__rf.target().k);await p.keyboard.press('KeyE');how='dug the golden X (target '+t+') '+await waitScene('dig'+step)}
  else if(q.type=='casino'){await go(0);let tries=0;while(await ev(()=>__rf.S.qp.n)<1&&tries++<40){await ev(()=>__rf.spin(10));await p.waitForTimeout(1700)}how='won after '+tries+' spins'}
  else if(q.type=='islet'){await go(q.isl);await p.waitForTimeout(800);const ok=await ev(()=>{const r=__rf,l=(r.W.ilts||[]).find(x=>x.chest.visible&&x.k==0)||(r.W.ilts||[])[0];if(!l)return 'no islet';r.S.feat.includes('drive')||r.S.feat.push('drive');r.boatOut();r.BM.x=l.x+l.r*1.12+1.6;r.BM.z=l.z;r.landIslet(l);r.P.x=l.cx+.9;r.P.z=l.cz;return l.name+' landed:'+!!r.P.ilt});
    await p.waitForTimeout(500);const tk=await ev(()=>__rf.target()&&__rf.target().k);await ev(()=>{const r=__rf;r.openIslet(r.P.ilt)});const sres=await waitScene('islet'+step);await clr();await p.waitForTimeout(600);await ev(()=>{const r=__rf;if(r.P.ilt)r.boardIslet();r.BM.on=false});how=ok+' target '+tk+' '+sres}
  else if(q.type=='sailto'){await go(q.isl);await p.waitForTimeout(600);await ev(at=>{const r=__rf,t=at=='yacht'?r.W.yacht:r.W.bigTree;r.S.feat.includes('drive')||r.S.feat.push('drive');r.boatOut();r.BM.x=t.x+(at=='yacht'?6:8);r.BM.z=t.z+(at=='yacht'?2:0);r.P.x=r.BM.x;r.P.z=r.BM.z},q.at);how='sailed to '+q.at+' '+await waitScene('sail'+step);await ev(()=>{__rf.BM.on=false})}
  else if(q.type=='shake'){await go(q.isl);for(let k=0;k<q.n;k++)await ev(k=>{const r=__rf,t=r.W.trees[k];t.cd=0;r.shakeTree(t)},k);how='shook trees'}
  else if(q.type=='bless'){await go(q.isl);for(let k=0;k<q.n;k++)await ev(k=>{const r=__rf,pl=r.W.pools[k%r.W.pools.length];pl.cd=0;r.blessPool(pl)},k);how='touched pools '+await waitScene('wake'+step)}
  else if(q.type=='act'){await go(q.isl);await p.waitForTimeout(500);const tk=await ev(()=>{const r=__rf,q=r.qCur(),a=r.actPos(q);if(!a)return 'no act pos';if(q.at=='drydock'){r.P.x=a.x+r.W.ark.p.x*2.6;r.P.z=a.z+r.W.ark.p.z*2.6}else{r.P.x=a.x+(r.W.lant&&q.at=='lantern'?(r.W.lant.x>22?-2.4:2.4):1.6);r.P.z=a.z+(q.at=='lantern'?.8:.6)}return JSON.stringify(r.target()&&r.target().k)});
    await p.waitForTimeout(600);await clr();await p.keyboard.press('KeyE');how='act target '+tk+' '+await waitScene('act'+step)}
  else if(q.type=='talk'){how='talk'}
  else if(q.type=='dex'){console.log('reached final quest:',q.t);break}
  await p.waitForTimeout(400);
  await go(q.ti);await ev(t=>__rf.talk(t),q.to);await clr();
  const after=await ev(()=>({q:__rf.S.q,qs:__rf.S.qs}));console.log(`${step.toString().padStart(2)} ${q.t.padEnd(26)} [${q.type}] ${how} -> next quest #${after.q} (${after.qs})`);
  if(after.q!=step+1){console.log('!! quest did not complete');break}}
console.log('ark:',JSON.stringify([...await ev(()=>[...__rf.arkState()])]));console.log('story items:',JSON.stringify(await ev(()=>__rf.storyItems())),'pages:',await ev(()=>__rf.S.pages.length));
await ev(()=>__rf.menu('quests'));await p.waitForTimeout(400);await p.screenshot({path:SP+'st_journal.png'});
console.log(errs.slice(0,8).join('\n')||'no errors');await b.close()})();
