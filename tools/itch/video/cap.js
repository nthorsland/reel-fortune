// usage: node cap.js <shotfile.js> <outdir> [w h dsf]
const {chromium}=require('playwright');const fs=require('fs');
const [shotFile,out,W='720',H='1280',DSF='1.5']=process.argv.slice(2);
const SHOTS=require(shotFile);fs.mkdirSync(out,{recursive:true});
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required']});
const ctx=await b.newContext({viewport:{width:+W,height:+H},deviceScaleFactor:+DSF});
await ctx.addInitScript({path:'/tmp/cap/vt.js'});
const p=await ctx.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.text().startsWith('ARK'))console.log(m.text())});
await p.goto('http://localhost:8790/html/cap/index.html');await p.waitForTimeout(5000);
await p.click('#bNew');await p.waitForTimeout(12000);
for(let k=0;k<6;k++){await p.keyboard.press('Escape');await p.waitForTimeout(200)}
await p.addStyleTag({content:'#devB{display:none!important}'});
await p.evaluate(()=>{let b=null,a=0;document.querySelectorAll('canvas').forEach(c=>{const r=c.getBoundingClientRect();if(r.width*r.height>a){a=r.width*r.height;b=c}});b.classList.add('__gl')});
let fr=0;const t0=Date.now();
for(const s of SHOTS.slice(0,+process.env.MAX||999)){
  console.log('shot',s.name);
  if(s.setup){await p.evaluate(s.setup);const inf=await p.evaluate(()=>window.__info);if(inf)console.log(inf)}if(s.wait)await p.waitForTimeout(s.wait);
  if(s.css!==undefined){await p.evaluate(c=>{let e=document.getElementById('__css');if(!e){e=document.createElement('style');e.id='__css';document.head.appendChild(e)}e.textContent=c},s.css)}
  await p.evaluate(`window.__shot=${s.cam||'null'};window.__camHook=window.__shot?((c,dt)=>window.__shot(c,window.__T||0)):null;`);
  if(s.pre){await p.evaluate(s.pre);const inf=await p.evaluate(()=>window.__info);if(inf)console.log(inf)}
  const lab=await p.evaluate(()=>__rf.ISL[__rf.S.isl].n);fs.appendFileSync(out+'/shots.jsonl',JSON.stringify({name:s.name,isl:lab,start:fr,dur:s.dur,cap:s.caption||null})+'\n');
  await p.evaluate(()=>window.__vtOn());
  const N=Math.round(s.dur*30);
  for(let i=0;i<N;i++){await p.evaluate(t=>{window.__T=t;if(window.__frameJs)window.__frameJs(t)},i/30);
    if(s.at)for(const [tt,js] of s.at){if(Math.abs(tt*30-i)<.5)await p.evaluate(js)}
    await p.evaluate(()=>{__step(1000/30)});
    await p.screenshot({path:`${out}/f${String(fr++).padStart(5,'0')}.png`})}
  if(s.post)await p.evaluate(s.post);await p.evaluate(()=>{window.__vtOff();window.__camHook=null;window.__frameJs=null});
  console.log('  frames',fr,'elapsed',((Date.now()-t0)/1000|0)+'s');
}
await b.close()})();
