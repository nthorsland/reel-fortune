// generic probe: node probe.js '<json>'  json={isl:0,gfx:'high',view:'1',setup:'js',steps:[['js','shotname',waitMs]]}
const {chromium,devices}=require('playwright');const SP='/home/claude/mob/shots/';
(async()=>{const C=JSON.parse(process.argv[2]);const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const ctx=await b.newContext({...devices[C.dev||'iPhone 13 landscape']});await ctx.route('https://fonts.googleapis.com/**',r=>r.fulfill({path:'/home/claude/mob/srv/f/fonts.css',contentType:'text/css'}));
const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message+' '+(e.stack||'').split('\n').slice(1,4).join(' < ')));p.on('console',m=>{if(/kit|missing|rror|LOG/i.test(m.text()))errs.push(m.text())});
await p.addInitScript(([g,v])=>{localStorage.setItem('rf-gfx',g);localStorage.setItem('rf-view',v)},[C.gfx||'high',C.view||'1']);
await p.goto('http://localhost:8766/t13.html'+(C.q||''));await p.waitForTimeout(1500);await p.evaluate(()=>document.querySelector('#bNew').click());await p.waitForTimeout(1500);
for(let k=0;k<30;k++){if(!(await p.isVisible('#dlg')))break;await p.evaluate(()=>__rf.action());await p.waitForTimeout(120)}
if(C.setup)await p.evaluate(C.setup);
const isl=C.isl||0;if(isl){await p.evaluate(i=>{__rf.S.unlocked=[0,1,2,3,4,5,6];__rf.travel(i)},isl)}
await p.waitForFunction(i=>__rf.W.i==i&&__rf.W.kitMeshes&&__rf.W.kitMeshes.length,isl,{timeout:120000}).catch(()=>errs.push('kit not swapped'));
await p.waitForTimeout(C.wait||3000);for(let k=0;k<10;k++){if(!(await p.isVisible('#dlg')))break;await p.evaluate(()=>__rf.action());await p.waitForTimeout(150)}
for(const [js,shot,w] of C.steps||[]){let r;try{r=js?await p.evaluate(js):undefined}catch(e){r='ERR '+e.message}if(r!==undefined)console.log('>',typeof r=='string'?r:JSON.stringify(r));await p.waitForTimeout(w==null?1600:w);if(shot)await p.screenshot({path:SP+shot+'.png'})}
console.log('errors:',errs.length?errs.slice(0,12).join('\n'):'none');await b.close()})();
