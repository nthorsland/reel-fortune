/* ================= STORY ENGINE: quest types for the Starfall Ark story ================= */
const storyItems=()=>{const out=[];for(const q of QUESTS.slice(0,S.q)){const r=q.rw||{};if(r.item)out.push(r.item);if(r.items)out.push(...r.items);for(const u of q.use||[]){const i=out.lastIndexOf(u);if(i>=0)out.splice(i,1)}}return[...new Set(out)]};
function qIslet(l){const q=qCur();if(!q||S.qs!='active'||q.type!='islet'||!Wd||Wd.i!=q.isl||S.qp.n>=1)return false;const L=Wd.ilts||[],k=L.some(x=>x.k==q.k)?q.k:(L[0]&&L[0].k);return l.k==k}
function storyTarget(q){if(q.at=='bigTree'&&Wd.bigTree)return Wd.bigTree;if(q.at=='yacht'&&Wd.yacht)return Wd.yacht;const L=Wd.ilts||[];return L[0]||null}
let stT=0,stMsg='';
function storyTick(dt){tickActBeam(dt);stT-=dt;if(stT>0||!S||!started||CUT)return;stT=.4;const q=qCur();if(!q||S.qs!='active'||!Wd)return;
  if(q.type=='dig'&&S.qp.n<1&&S.isl==q.isl&&Wd.i==q.isl&&!(S.dig&&S.dig.isl==q.isl)){
    const T=(Wd.trees||[]).slice().sort((a,b)=>Math.hypot(b.x-Wd.spawn3.x,b.z-Wd.spawn3.z)-Math.hypot(a.x-Wd.spawn3.x,a.z-Wd.spawn3.z));let spot=null;
    for(const t of T){for(const a of[0,1.6,3.1,4.7]){const x=t.x+Math.cos(a)*1.1,z=t.z+Math.sin(a)*1.1,tt=Wd.get(Math.floor(x),Math.floor(z));if(tt==GRASS||tt==PATH){spot={x,z};break}}if(spot)break}
    if(!spot)spot={x:Wd.spawn3.x+3,z:Wd.spawn3.z-6};S.dig={isl:q.isl,x:spot.x,z:spot.z,story:1};placeDig();if(stMsg!='dig'+S.q){stMsg='dig'+S.q;msg('A GOLDEN BEAM<br>rises somewhere on the island','#ffd23f',2600)}}
  if(q.type=='islet'&&S.qp.n<1&&Wd.i==q.isl){const l=(Wd.ilts||[]).find(qIslet);if(l){l.chest.visible=true;burst(l.cx,1.6,l.cz,'#ffd23f',3,2,1.2);if(Math.random()<.5)burst(l.cx,4+Math.random()*3,l.cz,'#fff6b0',2,1,1)}}
  if(q.type=='sailto'&&S.qp.n<1&&Wd.i==q.isl){const t=storyTarget(q);if(t&&(q.at!='yacht'||yachtHere())){if(q.at=='yacht')burst(t.x,2+Math.random()*2,t.z,'#ffd23f',2,1.4,1);else burst(t.x,6+Math.random()*3,t.z,'#ffd8ec',3,2,1.5);
    if(BM.on&&!fishing()&&Math.hypot(P.x-t.x,P.z-t.z)<(t.r||4)+(q.at=='yacht'?5:9))(q.at=='yacht'?SCF.snag:SCF.tree)()}}}
{const _t=tickWorld;tickWorld=function(dt){_t(dt);storyTick(dt)}}
