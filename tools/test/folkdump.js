// dump every villager's procedural body, per joint group, in group-local space: positions + vertex colors
const {chromium,devices}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const ctx=await b.newContext({...devices['iPhone 13 landscape']});await ctx.route('https://fonts.googleapis.com/**',r=>r.fulfill({path:'/home/claude/mob/srv/f/fonts.css',contentType:'text/css'}));
const p=await ctx.newPage();p.on('pageerror',e=>console.log('PE',e.message));
await p.goto('http://localhost:8766/t13.html');await p.waitForTimeout(1500);await p.evaluate(()=>document.querySelector('#bNew').click());
await p.waitForFunction(()=>window.__rf&&__rf.CK,null,{timeout:120000});
const out=await p.evaluate(()=>{const r=__rf,O={};const looks={};for(const id in r.NPC)looks[id]=Object.assign({},r.NPC[id].look,r.MODERN[id]);looks.vex=r.VEX_L;looks.brian=r.BRIAN.look;
  const H=s=>{let h=2166136261;for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)}return (h>>>0).toString(36)};
  for(const id in looks){const L=looks[id];const c=r.makeChar(Object.assign({},L));const names=['body','legL','knL','legR','knR','armL','elL','armR','elR','head'];const G={};
    const core=c.body.children.find(g=>g.isGroup&&g.children.some(m=>m.isMesh)&&g!==c.head&&!names.slice(1).some(n=>c[n]===g));
    const grp={core,legL:c.legL,knL:c.knL,legR:c.legR,knR:c.knR,armL:c.armL,elL:c.elL,armR:c.armR,elR:c.elR,head:c.head};
    for(const n in grp){const g=grp[n];const ms=g.children.filter(m=>m.isMesh&&!m.userData.ol&&!(m.material&&m.material.side==1));const m=ms[0];if(!m){G[n]=null;continue}
      const ge=m.geometry.index?m.geometry.toNonIndexed():m.geometry;const pa=ge.attributes.position.array,ca=ge.attributes.color?ge.attributes.color.array:null;
      G[n]={p:Array.from(pa,v=>Math.round(v*1e4)/1e4),c:ca?Array.from(ca,v=>Math.round(v*1e3)/1e3):null,nm:ms.length,pos:g.position.toArray(),sc:g.scale.x}}
    O[id]={key:H(JSON.stringify(L)),G}}
  return O});
fs.writeFileSync('/home/claude/blend/folk_dump.json',JSON.stringify(out));
for(const id in out)console.log(id,out[id].key,Object.entries(out[id].G).map(([k,v])=>k+':'+(v?v.p.length/9+'t/'+v.nm:'-')).join(' '));
await b.close()})();
