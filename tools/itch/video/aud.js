const {chromium}=require('playwright');const fs=require('fs');
const [isl,secs,out]=process.argv.slice(2);
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows']});
const p=await (await b.newContext({viewport:{width:640,height:360}})).newPage();p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8790/html/cap/index.html');await p.waitForTimeout(4000);
await p.click('#bNew');await p.waitForTimeout(8000);
for(let k=0;k<6;k++){await p.keyboard.press('Escape');await p.waitForTimeout(200)}
if(+isl){await p.evaluate(i=>__rf.travel(i),+isl);await p.waitForTimeout(20000)}
console.log(await p.evaluate(()=>JSON.stringify({on:__rf.MUS.on,ready:__rf.MUS.ready,master:!!__rf.MUS.master,ac:__rf.AC&&__rf.AC.state,song:__rf.MUS.song&&__rf.MUS.song.n})));
await p.evaluate(()=>{window.requestAnimationFrame=()=>0});await p.waitForTimeout(1500);const b64=await p.evaluate(async secs=>{const M=__rf.MUS,AC=__rf.AC;if(AC.state!='running')await AC.resume();
 const d=AC.createMediaStreamDestination();M.master.connect(d);const rec=new MediaRecorder(d.stream,{mimeType:'audio/webm;codecs=opus',audioBitsPerSecond:192000});const ch=[];rec.ondataavailable=e=>ch.push(e.data);
 rec.start(1000);await new Promise(r=>setTimeout(r,secs*1000));rec.stop();await new Promise(r=>rec.onstop=r);
 const buf=await new Blob(ch).arrayBuffer();let s='';const u=new Uint8Array(buf);for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode.apply(null,u.subarray(i,i+8192));return btoa(s)},+secs);
fs.writeFileSync(out,Buffer.from(b64,'base64'));console.log('wrote',out);await b.close()})();
