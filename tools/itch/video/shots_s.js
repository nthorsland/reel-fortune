const L=require('/tmp/cap/lib.js');
module.exports=[{name:'shroom_fp',dur:+process.env.DUR,css:L.CLEAN,setup:`(()=>{__rf.travel(4)})()`,wait:28000,pre:`(()=>{const r=__rf;r.CAM.pitch=.62;const y0=r.CAM.yaw;window.__frameJs=t=>{r.CAM.yaw=y0+.25-t*.08}})()`}];
