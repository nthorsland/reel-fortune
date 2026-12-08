const {chromium,devices}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const ctx=await b.newContext({...devices['iPhone 13 landscape']});await ctx.route('https://fonts.googleapis.com/**',r=>r.fulfill({path:'/home/claude/mob/srv/f/fonts.css',contentType:'text/css'}));
const p=await ctx.newPage();await p.addInitScript(()=>{localStorage.setItem('rf-gfx','bal');localStorage.setItem('rf-view','1')});
await p.goto('http://localhost:8766/t13.html');await p.waitForTimeout(1500);await p.evaluate(()=>document.querySelector('#bNew').click());await p.waitForTimeout(1500);
for(let k=0;k<30;k++){if(!(await p.isVisible('#dlg')))break;await p.evaluate(()=>__rf.action());await p.waitForTimeout(120)}
await p.waitForFunction(()=>__rf.W.kitMeshes&&__rf.W.kitMeshes.length,null,{timeout:60000});await p.waitForTimeout(4000);
console.log(await p.evaluate(()=>{const agg={};__rf.scene.traverse(o=>{if(!o.isMesh||!o.visible)return;let v=true,q=o;while(q){if(!q.visible){v=false;break}q=q.parent}if(!v)return;const g=o.geometry;const t=(g.index?g.index.count:g.attributes.position.count)/3*(o.isInstancedMesh?o.count:1);
  let k=o.name||'';if(!k){let q=o.parent;while(q&&!q.name)q=q.parent;k=(q&&q.name?q.name+'>':'')+o.material.type}agg[k]=agg[k]||[0,0,0];agg[k][0]+=t;agg[k][1]++;if(o.castShadow)agg[k][2]+=t});
  return Object.entries(agg).sort((a,b)=>b[1][0]-a[1][0]).slice(0,25).map(([k,v])=>k+': '+Math.round(v[0])+' tris x'+v[1]+' sh'+Math.round(v[2])).join('\n')}));await b.close()})();
