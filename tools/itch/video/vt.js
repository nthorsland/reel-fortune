(()=>{let vt=false,now=0,q=[];const rp=performance.now.bind(performance),dn=Date.now.bind(Date);let d0=0;
const raf=window.requestAnimationFrame.bind(window);
performance.now=()=>vt?now:rp();Date.now=()=>vt?d0+now:dn();
window.requestAnimationFrame=cb=>{if(vt){q.push(cb);return q.length}return raf(t=>{if(vt)q.push(cb);else cb(t)})};
window.__vtOn=()=>{now=rp();d0=dn()-now;vt=true};
window.__vtOff=()=>{vt=false;const c=q;q=[];c.forEach(f=>raf(f))};
window.__step=ms=>{now+=ms;const c=q;q=[];c.forEach(f=>{try{f(now)}catch(e){console.error(e)}});return c.length};
})();
