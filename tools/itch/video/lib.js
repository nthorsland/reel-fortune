const CLEAN='body *{visibility:hidden!important} canvas.__gl{visibility:visible!important}';
const ease=`const E=x=>x<0?0:x>1?1:x*x*(3-2*x);`;
// aerial orbit around the current island
const orbit=(r,h,a0,a1,dur,ly=2)=>`(c,t)=>{${ease}const I=__I,k=t/${dur},a=${a0}+(${a1}-${a0})*k;c.children.forEach(x=>x.visible=false);c.position.set(I.cx+Math.sin(a)*${r},${h},I.cy+Math.cos(a)*${r});c.lookAt(I.cx,${ly},I.cy)}`;
const setI=`window.__I=__rf.ISL[__rf.S.isl];`;
const travel=i=>`(()=>{__rf.travel(${i});})()`;
const dockPre=(yaw)=>`(()=>{const r=__rf;r.CAM.yaw=${yaw};r.CAM.pitch=.66;window.__frameJs=t=>{r.CAM.yaw=${yaw}+t*.015}})()`;
const catchAt=fi=>`(()=>{const r=__rf,G=r.G,P=r.P,C=r.CAM;G.fi=${fi};G.tr=-1;G.bx=P.x-Math.sin(C.yaw)*5;G.bz=P.z-Math.cos(C.yaw)*5;r.land()})()`;
// rise from eye height at the dock up over the cove
const rise=(dur)=>`(c,t)=>{${ease}if(!window.__c0){const d=new c.position.constructor();c.getWorldDirection(d);d.y=0;d.normalize();window.__c0={p:c.position.clone(),d}}
 const o=__c0,I=__I,k=t/${dur},yw=-.35+.55*E(k/0.6),cs=Math.cos(yw),sn=Math.sin(yw),dx=o.d.x*cs-o.d.z*sn,dz=o.d.x*sn+o.d.z*cs;
 c.children.forEach(x=>x.visible=false);const up=E((k-.35)/.65)*22,back=E((k-.35)/.65)*14;
 c.position.set(o.p.x-dx*back,o.p.y+.1+up,o.p.z-dz*back);
 const f=E((k-.45)/.55);c.lookAt((o.p.x+dx*60)*(1-f)+I.cx*f,(o.p.y+2)*(1-f)+1*f,(o.p.z+dz*60)*(1-f)+I.cy*f)}`;
module.exports={CLEAN,orbit,setI,travel,dockPre,catchAt,rise};
