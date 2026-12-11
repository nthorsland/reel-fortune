const L=require('/tmp/cap/lib.js');
const ISL=[[1,'reef'],[2,'peaks'],[4,'shroom'],[3,'inferno'],[5,'jungle'],[6,'cinder']];
module.exports=[
 {name:'t_cove',dur:5,css:L.CLEAN,setup:`(()=>{${L.setI}})()`,cam:L.orbit(34,18,.2,.75,5)},
 {name:'t_dock',dur:5,css:L.CLEAN,setup:`(()=>{__rf.returnToDock()})()`,wait:3000,pre:L.dockPre(1.35)},
 {name:'t_catch',dur:6,css:L.CLEAN,pre:L.dockPre(1.5),at:[[.3,L.catchAt(5)],[3.2,L.catchAt(7)]]},
 {name:'t_rise',dur:8,css:L.CLEAN,setup:`(()=>{window.__c0=null;${L.setI}})()`,pre:L.dockPre(1.6),cam:L.rise(8)},
 ...ISL.map(([i,n],k)=>({name:'t_'+n,dur:2.5,css:L.CLEAN,setup:`(()=>{__rf.travel(${i})})()`,wait:28000,pre:`(()=>{${L.setI}})()`,cam:L.orbit(32,17,.3+k,.62+k,2.5)}))];
