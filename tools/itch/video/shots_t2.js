const L=require('/tmp/cap/lib.js');
const ISL=[[1,'reef',40,22],[2,'peaks',42,24],[4,'shroom',50,34],[3,'inferno',44,26],[5,'jungle',50,36],[6,'cinder',46,28]];
module.exports=[
 {name:'t_dock',dur:5,css:L.CLEAN,setup:`(()=>{__rf.returnToDock()})()`,wait:3000,pre:L.dockPre(1.58)},
 ...ISL.map(([i,n,r,h],k)=>({name:'t_'+n,dur:2.5,css:L.CLEAN,setup:`(()=>{__rf.travel(${i})})()`,wait:28000,pre:`(()=>{${L.setI}})()`,cam:L.orbit(r,h,.3+k,.62+k,2.5,0)}))];
