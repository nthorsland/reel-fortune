const L=require('/tmp/cap/lib.js');
const HUD='#devB,#devP{display:none!important}';
const key=(t,k,c)=>`window.dispatchEvent(new KeyboardEvent('${t}',{key:'${k}',code:'${c}',bubbles:true}));document.dispatchEvent(new KeyboardEvent('${t}',{key:'${k}',code:'${c}',bubbles:true}))`;
const clean=`__clean()`;
const ISL=[1,2,3,4,5,6];
module.exports=[
 {name:'aerial',caption:'Reel Fortune',dur:4.5,css:L.CLEAN,
  setup:`(()=>{window.__clean=()=>{const r=__rf;try{r.closeMenu()}catch(e){}r.closeDlg()};window.__face=id=>{const r=__rf,n=r.W.npcs.find(n=>n.id==id),f={E:[1,0],W:[-1,0],N:[0,-1],S:[0,1]}[{lou:'S'}[id]||r.NPC[id].face]||[1,0];r.P.x=n.wx+f[0]*2.4;r.P.z=n.wz+f[1]*2.4;r.CAM.yaw=Math.atan2(f[0],f[1]);r.CAM.pitch=.66;r.P.rot=r.CAM.yaw+Math.PI;r.P.vx=r.P.vz=0};window.__opt=()=>{const r=__rf;for(let k=0;k<8&&r.D&&!(r.D.shown>=r.D.full.length&&r.D.i>=r.D.lines.length-1);k++)r.advance();r.pickOpt(0)};const r=__rf;r.S.q=33;r.S.qs='active';r.S.qp={n:0};for(let i=0;i<7;i++)r.unlockFeat(i,true);r.S.money=480;r.S.bag=[];r.travel(0)})()`,wait:26000,
  pre:`(()=>{${L.setI}for(let k=0;k<12&&__rf.D;k++)__rf.advance()})()`,cam:L.orbit(34,18,.2,.7,4.5,0)},
 {name:'gil',caption:'Meet the islanders',dur:4.5,css:HUD,setup:clean,
  pre:`__face('gil')`,at:[[.3,`__rf.talk('gil')`],[2.2,`__opt()`]],post:`__clean()`},
 {name:'fish',caption:'Cast, hook and reel',dur:10,css:HUD,setup:`(()=>{__clean();__rf.returnToDock()})()`,wait:2500,
  pre:`(()=>{const r=__rf,G=r.G;r.CAM.yaw=1.57;r.CAM.pitch=.6;r.P.rot=r.CAM.yaw+Math.PI;let lp=-9;window.__frameJs=t=>{if(G.ph=='wait'&&G.t>.2)G.wait=Math.min(G.wait,1.1);if(G.ph=='bite'&&G.t>.3)r.hook();if(G.ph=='reel'&&t-lp>.3&&Math.abs(G.p-G.zc)<G.zw*.12){r.reelPress();lp=t}}})()`,
  at:[[.6,`(()=>{const r=__rf,G=r.G;r.cast();G.fi=6;G.r=4;G.tr=-1})()`]]},
 {name:'sell',caption:'Sell your catch',dur:4.5,css:HUD,setup:clean,
  dur:5.5,pre:`(()=>{const r=__rf,S=r.S;const c=S.bag[0]||null;if(c){[[2,1],[3,1],[5,3],[1,0],[4,2]].forEach(([f,rr],k)=>S.bag.push(Object.assign({},c,{id:900+k,f,v:40+k*35})))}__face('marla')})()`,
  at:[[.3,`__rf.talk('marla')`],[1.4,`__opt()`],[3.4,`document.querySelector('[data-a=sella]')?.click()`]]},
 {name:'shop',caption:'Upgrade your rod',dur:4.5,css:HUD,setup:clean,dur:5.5,pre:`(()=>{const r=__rf;r.S.money=Math.max(r.S.money,900);__face('rusty')})()`,
  at:[[.3,`__rf.talk('rusty')`],[1.4,`__opt()`],[3.2,`document.querySelector('[data-a=rod][data-i="1"]')?.click()`]]},
 {name:'boats',caption:'Buy bigger boats',dur:4.5,css:HUD,setup:clean,dur:5.5,pre:`(()=>{const r=__rf;r.S.money+=6000;__face('brine')})()`,
  at:[[.3,`__rf.talk('brine')`],[1.4,`__opt()`],[3.2,`document.querySelector('[data-a=boat][data-i="2"]')?.click()`]]},
 {name:'drive',caption:'Take the helm',dur:8,css:HUD,setup:clean,cam:`(c,t)=>{const B=__rf.BM;if(!B.on)return;const fx=Math.sin(B.rot),fz=Math.cos(B.rot);c.children.forEach(x=>x.visible=false);if(window.__bc==null)window.__bc={x:B.x-fx*8,z:B.z-fz*8};const tx=B.x-fx*8,tz=B.z-fz*8;__bc.x+=(tx-__bc.x)*.08;__bc.z+=(tz-__bc.z)*.08;c.position.set(__bc.x,3.4,__bc.z);c.lookAt(B.x+fx*3,1,B.z+fz*3)}`,pre:`(()=>{window.__bc=null;__rf.boatOut();${key('keydown','w','KeyW')}})()`,
  at:[[3,`${key('keydown','a','KeyA')}`],[4.6,`${key('keyup','a','KeyA')}`],[6,`${key('keydown','d','KeyD')}`],[7,`${key('keyup','d','KeyD')}`]],post:`${key('keyup','w','KeyW')}`},
 {name:'slots',caption:'Try your luck',dur:5,css:HUD,setup:clean,dur:6,pre:`__face('lou')`,
  at:[[.3,`__rf.talk('lou')`],[1.4,`__opt()`],[2.4,`(()=>{const R=Math.random;Math.random=()=>.02;try{document.querySelector('.sm-go')?.click()}finally{Math.random=R}})()`]]},
 {name:'ark',caption:'Build the Starfall Ark',dur:6,css:L.CLEAN,setup:`(()=>{__clean();window.__ap=null})()`,
  cam:`(c,t)=>{const A=__rf.W.ark;if(!window.__ap){window.__ap=new c.position.constructor();A.g.getWorldPosition(__ap);console.log('ARK',JSON.stringify(__ap))}const p=__ap,a=.05+t*.14;c.children.forEach(x=>x.visible=false);c.position.set(p.x+Math.sin(a)*15,p.y+7,p.z+Math.cos(a)*15);c.lookAt(p.x,p.y+3,p.z)}`},
 ...ISL.map(i=>({name:'isl'+i,caption:'@isl',dur:2.6,css:L.CLEAN,setup:`__rf.travel(${i})`,wait:28000,
   pre:`(()=>{const r=__rf;r.CAM.pitch=.62;const y=r.CAM.yaw;window.__frameJs=t=>{r.CAM.yaw=y+.2-t*.09}})()`}))];
