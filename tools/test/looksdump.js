const {chromium,devices}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await (await b.newContext()).newPage();await p.goto('http://localhost:8766/t13.html');await p.waitForTimeout(2500);
const o=await p.evaluate(()=>{const r=__rf,O={};const looks={};for(const id in r.NPC)looks[id]=Object.assign({},r.NPC[id].look,r.MODERN[id]);looks.vex=r.VEX_L;looks.brian=r.BRIAN.look;
 const H=s=>{let h=2166136261;for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)}return (h>>>0).toString(36)};
 for(const id in looks){O[id]={key:H(JSON.stringify(looks[id])),L:Object.assign({top:'tee',legs:'jeans',shoe:'#f4f4f4',hatT:'cap',hairT:'short'},looks[id])}}return O});
fs.writeFileSync('/home/claude/blend/folk_looks.json',JSON.stringify(o,null,0));for(const k in o)console.log(k,JSON.stringify(o[k].L));await b.close()})();
