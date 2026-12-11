const L=require('/tmp/cap/lib.js');
const ISL=[[1,'reef'],[2,'peaks'],[4,'shroom'],[3,'inferno']];
module.exports=[
 {name:'catch',dur:15,css:L.CLEAN,setup:`(()=>{__rf.returnToDock()})()`,wait:3000,pre:L.dockPre(1.5),at:[[1.2,L.catchAt(5)],[5.6,L.catchAt(6)],[10,L.catchAt(7)]]},
 {name:'sunset',dur:15,css:L.CLEAN,setup:`(()=>{__rf.returnToDock();window.__c0=null;${L.setI}})()`,wait:2000,pre:L.dockPre(1.6),cam:L.rise(15)},
 {name:'isl_cove',dur:3,css:L.CLEAN,setup:`(()=>{${L.setI}})()`,cam:L.orbit(30,16,.4,.75,3)},
 ...ISL.map(([i,n],k)=>({name:'isl_'+n,dur:3,css:L.CLEAN,setup:`(()=>{__rf.travel(${i})})()`,wait:28000,pre:`(()=>{${L.setI}})()`,cam:L.orbit(30,16,.3+k,.65+k,3)}))];
