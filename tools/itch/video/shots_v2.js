const L=require('/tmp/cap/lib.js');
const ISL=[[1,'reef',40,22],[2,'peaks',42,24],[4,'shroom',50,34],[3,'inferno',44,26]];
module.exports=[
 {name:'isl_cove',dur:3,css:L.CLEAN,setup:`(()=>{${L.setI}})()`,cam:L.orbit(36,20,.4,.75,3,0)},
 ...ISL.map(([i,n,r,h],k)=>({name:'isl_'+n,dur:3,css:L.CLEAN,setup:`(()=>{__rf.travel(${i})})()`,wait:28000,pre:`(()=>{${L.setI}})()`,cam:L.orbit(r,h,.3+k,.65+k,3,0)}))];
