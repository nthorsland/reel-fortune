/* ===== BLENDER KIT PROPS: the island builder records where trees, rocks, bushes, barrels, docks, grass and flowers go.
   Each kit piece is then drawn once as an instanced mesh with its baked Blender textures. Until the kit file arrives,
   the old shapes stand in, and they are swapped out in place the moment it loads. ===== */
const KITS={0:{glb:'cove',url:'assets/cove_kit.glb'},1:{glb:'reef',url:'assets/reef_kit.glb',base:'cove'},2:{glb:'frost',url:'assets/frost_kit.glb',base:'cove'},3:{glb:'ash',url:'assets/ash_kit.glb',base:'cove'},4:{glb:'shroom',url:'assets/shroom_kit.glb',base:'cove'},5:{glb:'jungle',url:'assets/jungle_kit.glb',base:'cove'},6:{glb:'ash',url:'assets/ash_kit.glb',base:'cove'}};
// pieces drawn double-sided (thin blades and fronds) and the glowing coral tips (unlit, tinted per instance)
const KDS=/^(tuft|palm_)/,KGLOW=/_(tips|core|dots)$/,KCAP=/_cap$/,KGLASS=/^crys_[ab]$/,KOBS=/^obs_[ab]$/;let CRYSM=null,OBSM=null;const KTALL=/^(tree_|palm_|coral_[ab]$|crys_[ab]$|dead_|shroom_[ab]$|jungle_|basalt_[ab]$|obs_[ab]$|lamppost)/;
let KB=null;
const _kq=new T3.Quaternion(),_ke=new T3.Euler(),_kv=new T3.Vector3(),_ks=new T3.Vector3(),_kc=new T3.Color();
glbLoad('cove',KITS[0].url); // other islands' kits load when you first sail there
function kitStart(W){const k=KITS[W.i];if(k){glbLoad(k.glb,k.url);if(k.base)glbLoad(k.base,KITS[0].url)}KB=k?{k,fb:new Batch(),fbs:new Batch(),fbe:new Batch(),fbc:new Batch(),fbm:[],list:{},
  put(n,x,y,z,ry,sx,sy,sz,col){const m=new T3.Matrix4().compose(_kv.set(x,y,z),_kq.setFromEuler(_ke.set(0,ry||0,0)),_ks.set(sx,sy==null?sx:sy,sz==null?sx:sz));(this.list[n]||(this.list[n]=[])).push([m,col]);return true}}:null}
function kitInst(src,list,grp,base){const nodes={};src.traverse(o=>{if(o.isMesh&&!nodes[o.name])nodes[o.name]=o});if(base)base.traverse(o=>{if(o.isMesh&&!nodes[o.name])nodes[o.name]=o});const out=[];
  for(const n in list){const o=nodes[n];if(!o){console.warn('kit piece missing',n);continue}const L=list[n];let mt=o.material;
    if(KGLASS.test(n))mt=CRYSM||(CRYSM=new T3.MeshPhongMaterial({color:'#ffffff',transparent:true,opacity:.74,shininess:160,specular:0xffffff,emissive:'#1a3a5a',flatShading:true}));
    else if(KOBS.test(n))mt=OBSM||(OBSM=new T3.MeshPhongMaterial({color:'#1a1420',shininess:120,specular:0x6a5a7a,flatShading:true}));
    else if(KGLOW.test(n))mt=new T3.MeshBasicMaterial({color:'#ffffff'});
    else if(KCAP.test(n))mt=new T3.MeshBasicMaterial({color:'#ffffff',map:o.material.map});else if(KDS.test(n)){mt=mt.clone();mt.side=T3.DoubleSide}
    const hasC=L.some(a=>a[1]);if(hasC&&mt===o.material)mt=mt.clone(); // a tinted piece needs its own shader variant
    const im=new T3.InstancedMesh(o.geometry,mt,L.length);
    L.forEach(([m,c],i)=>{im.setMatrixAt(i,m);if(hasC)im.setColorAt(i,_kc.set(c||'#ffffff'))});
    im.instanceMatrix.needsUpdate=true;if(im.instanceColor)im.instanceColor.needsUpdate=true;
    im.castShadow=!/tuft|flower|_tips|_core|_dots/.test(n)&&(GFX=='high'||KTALL.test(n));if(KGLASS.test(n))im.renderOrder=2;im.receiveShadow=true;im.frustumCulled=false;im.userData.noOl=1;im.name='kit_'+n;grp.add(im);out.push(im)}
  return out}
function kitFinish(W,grp){const K=KB;KB=null;if(!K)return;const e=GLB[K.k.glb],eb=K.k.base?GLB[K.k.base]:null,ready=e&&e.scene&&(!eb||eb.scene);W.kitList=K.list;
  const fb=[];if(!ready){if(K.fb.p.length)fb.push(K.fb.build(VCM,true,true));if(K.fbs.p.length)fb.push(K.fbs.build(VCM,false,true));if(K.fbe.p.length)fb.push(K.fbe.build(VCB,false,false));if(K.fbc.p.length){const cm=K.fbc.build(VCC,true,false);cm.renderOrder=2;fb.push(cm)}for(const m of fb)grp.add(m);for(const m of K.fbm)grp.add(m);fb.push(...K.fbm)}
  const go=(src,base)=>{for(const m of fb){grp.remove(m);m.geometry&&m.geometry.dispose()}W.kitMeshes=kitInst(src,K.list,grp,base)};
  if(K.k.base)glbUse(K.k.base,base=>glbUse(K.k.glb,src=>go(src,base)));else glbUse(K.k.glb,src=>go(src,null))}
{const _bi=buildIsland3D;buildIsland3D=function(W){kitStart(W);let g;try{g=_bi(W)}catch(err){KB=null;throw err}kitFinish(W,g);return g}}
/* cherry trees: three Blender variants, picked by position so co-op players see the same tree */
{const _bl=TREEF.blossom;TREEF.blossom=function(B,E,x,y,z,s,r,rnd,Cr,Bs){if(!KB)return _bl.apply(this,arguments);
  KB.put(['tree_a','tree_b','tree_c'][Math.abs(Math.floor(x*7.3+z*3.1))%3],x,y-.03,z,r,s);return _bl(KB.fb,E,x,y,z,s,r,rnd,Cr,Bs)}}
/* Neon Reef: Blender palms; branching corals tinted with the same colors the island picked (body + glowing tips) */
const REEFHUE=[['#ff6f91','#ffb0c4'],['#ff9a3a','#ffd08a'],['#b06aff','#e0b8ff'],['#2fd0b0','#a8fff0']];
{const _pl=TREEF.palm;TREEF.palm=function(B,E,x,y,z,s,r,rnd){if(!KB||KB.k.glb!='reef')return _pl.apply(this,arguments);
  KB.put(hash3(x,z,11)<.5?'palm_a':'palm_b',x,y-.03,z,r,s);return _pl(KB.fb,E,x,y,z,s,r,rnd)}}
{const _co=TREEF.coral;TREEF.coral=function(B,E,x,y,z,s,r,rnd,Cr,Bs){if(!KB||KB.k.glb!='reef')return _co.apply(this,arguments);
  const rec=[],rr=()=>{const v=rnd();rec.push(v);return v};_co(KB.fb,KB.fbe,x,y,z,s,r,rr,Cr,Bs);const isPalm=rec[0]<.4;
  if(!isPalm){const h=REEFHUE[rec[1]*4|0],n=hash3(x,z,12)<.5?'coral_a':'coral_b';KB.put(n,x,y-.03,z,r,s,null,null,h[0]);KB.put(n+'_tips',x,y-.03,z,r,s,null,null,h[1])}}}
/* Crystal Peaks: Blender crystal clusters (glassy shell tinted like the island picked, glowing core, snowy rock base) */
{const _cr=TREEF.crystal;TREEF.crystal=function(B,E,x,y,z,s,r,rnd,Cr,Bs){if(!KB||KB.k.glb!='frost')return _cr.apply(this,arguments);
  const rec=[],rr=()=>{const v=rnd();rec.push(v);return v};_cr(KB.fb,KB.fbe,x,y,z,s,r,rr,KB.fbc,Bs);const c=rec[0]<.5?['#8ae8ff','#d8f8ff']:['#c8a8ff','#efe0ff'],n=hash3(x,z,14)<.5?'crys_a':'crys_b';
  KB.put(n,x,y-.02,z,r,s,null,null,c[0]);KB.put(n+'_core',x,y-.02,z,r,s,null,null,c[1]);KB.put(n+'_base',x,y-.02,z,r,s)}}
/* Inferno Atoll and Cinder Sea: charred Blender trees (the game keeps the ember at the top) */
{const _dd=TREEF.dead;TREEF.dead=function(B,E,x,y,z,s,r,rnd){if(!KB||KB.k.glb!='ash')return _dd.apply(this,arguments);
  KB.put(hash3(x,z,17)<.5?'dead_a':'dead_b',x,y-.03,z,r,s);return _dd(KB.fb,E,x,y,z,s,r,rnd)}}
const obsPut=(x,y,z,ry,sc,sy)=>{const n=hash3(x,z,18)<.5?'obs_a':'obs_b';KB.put(n,x,y,z,ry,sc,sy,sc);KB.put(n+'_core',x,y,z,ry,sc,sy,sc,'#ff6a1a')};
/* landmark swap from any Blender GLB by mesh name */
const GLBURL={ashland:'assets/ash_land.glb'};
function glbSwap(glb,name,parent,hide,pos,scl){if(GLBURL[glb])glbLoad(glb,GLBURL[glb]);glbUse(glb,src=>{let o=null;src.traverse(x=>{if(x.isMesh&&x.name==name)o=x});if(!o)return;
  const m=new T3.Mesh(o.geometry,o.material);m.castShadow=m.receiveShadow=true;m.position.copy(pos);if(scl)m.scale.copy(scl);m.userData.noOl=1;m.name='land_'+name;parent.add(m);for(const h of hide)if(h){h.visible=false;if(h.userData.ol)h.userData.ol.visible=false}})}
/* Shroomlight Hollow: Blender mushroom trees (fibrous stem, glowing tinted cap, white spots) */
{const _sh=TREEF.shroom;TREEF.shroom=function(B,E,x,y,z,s,r,rnd){if(!KB||KB.k.glb!='shroom')return _sh.apply(this,arguments);
  const rec=[],rr=()=>{const v=rnd();rec.push(v);return v};_sh(KB.fb,KB.fbe,x,y,z,s,r,rr);const c=rec[0]<.5?'#ff4fa3':'#3affd0',n=hash3(x,z,20)<.5?'shroom_a':'shroom_b';
  KB.put(n,x,y-.03,z,r,s);KB.put(n+'_cap',x,y-.03,z,r,s,null,null,c);KB.put(n+'_dots',x,y-.03,z,r,s)}}
/* the giant breathing mushrooms keep their animated caps; their plain stems become the Blender stem */
let STEMM=null;function shroomStem(g,st,h,cr){glbLoad('shroom',KITS[4].url);glbUse('shroom',src=>{let o=null;src.traverse(x=>{if(x.isMesh&&x.name=='shroom_a')o=x});if(!o)return;
  const m=new T3.Mesh(o.geometry,STEMM||(STEMM=Object.assign(o.material.clone(),{emissive:new T3.Color('#2a2448')})));m.scale.set(cr*1.35,h/1.02,cr*1.35);m.castShadow=m.receiveShadow=true;g.add(m);st.visible=false;if(st.userData.ol)st.userData.ol.visible=false})}
/* Verdant Tangle: Blender jungle trees, scaled to the height the island rolled */
{const _jg=TREEF.jungle;TREEF.jungle=function(B,E,x,y,z,s,r,rnd,Cr,Bs){if(!KB||KB.k.glb!='jungle')return _jg.apply(this,arguments);
  const rec=[],rr=()=>{const v=rnd();rec.push(v);return v};_jg(KB.fb,KB.fbe,x,y,z,s,r,rr,Cr,Bs);const h=2.4+rec[0]*1.2;KB.put(hash3(x,z,21)<.6?'jungle_a':'jungle_b',x,y-.03,z,r,s,s*h/3,s)}}
/* Cinder Sea: basalt column clusters with glowing seams */
{const _bz=TREEF.basalt;TREEF.basalt=function(B,E,x,y,z,s,r,rnd,Cr,Bs){if(!KB||KB.k.glb!='ash')return _bz.apply(this,arguments);
  _bz(KB.fb,KB.fbe,x,y,z,s,r,rnd,Cr,Bs);const n=hash3(x,z,22)<.5?'basalt_a':'basalt_b';KB.put(n,x,y-.02,z,r,s);KB.put(n+'_tips',x,y-.02,z,r,s,null,null,'#ff6a1a')}}
const kitRock=(x,z)=>['rock_a','rock_b','rock_c'][Math.floor(hash3(x,z,2)*3)%3];
/* ground: Blender-made tileable detail (R grass, G sand, B path, A broad variation), blended by terrain type with surface bump */
const GTEX=new T3.TextureLoader().load('assets/ground_det.png');GTEX.wrapS=GTEX.wrapT=T3.RepeatWrapping;GTEX.anisotropy=4;
function terrMat(){const m=new T3.MeshPhongMaterial({vertexColors:true,shininess:4,specular:0x0a0a0a}),ob=m.onBeforeCompile,ck=m.customProgramCacheKey;
  m.onBeforeCompile=s=>{ob(s);s.uniforms.tDet={value:GTEX};
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec3 tw;varying vec3 vTw;').replace('#include <begin_vertex>','#include <begin_vertex>\nvTw=tw;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform sampler2D tDet;varying vec3 vTw;float tH;')
      .replace('#include <color_fragment>','#include <color_fragment>\n{vec4 d=texture2D(tDet,vWP.xz*.5);float mac=texture2D(tDet,vWP.xz*.071+.31).a;vec3 w=vTw/max(.001,vTw.x+vTw.y+vTw.z);tH=dot(w,d.rgb);'+
        'vec3 gC=mix(vec3(.8,.85,.72),vec3(1.12,1.1,.95),d.r),sC=mix(vec3(.9,.87,.82),vec3(1.06,1.04,1.),d.g),pC=mix(vec3(.82,.78,.74),vec3(1.18,1.13,1.06),d.b);'+
        'diffuseColor.rgb*=(w.x*gC+w.y*sC+w.z*pC)*mix(.9,1.08,mac);}')
      .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n{float hh=tH*.03;vec2 dH=vec2(dFdx(hh),dFdy(hh));vec3 sX=dFdx(-vViewPosition),sY=dFdy(-vViewPosition),R1=cross(sY,normal),R2=cross(normal,sX);float fD=dot(sX,R1);normal=normalize(abs(fD)*normal-sign(fD)*(dH.x*R1+dH.y*R2));}')};
  m.customProgramCacheKey=()=>'terr'+ck();return m}
/* sea: two drifting layers of a Blender-made ripple normal map for sparkle and small chop */
new T3.TextureLoader().load('assets/water_n.png',t=>{t.wrapS=t.wrapT=T3.RepeatWrapping;wmat.uniforms.wN.value=t;wmat.uniforms.wk.value=1});
/* landmarks: single Blender models that replace a built-in shape once loaded (the original stays as the stand-in) */
glbLoad('land0','assets/cove_land.glb');
function landSwap(name,parent,hide,pos,ry){glbUse('land0',src=>{let o=null;src.traverse(x=>{if(x.isMesh&&x.name==name)o=x});if(!o){console.warn('landmark missing',name);return}
  const m=new T3.Mesh(o.geometry,o.material.clone());m.castShadow=m.receiveShadow=true;m.position.copy(pos);if(ry)m.rotation.y=ry;m.userData.noOl=1;m.name='land_'+name;parent.add(m);for(const h of hide)if(h)h.visible=false})}
/* Blossom Cove sky islets: Blender boulder flipped as the underside, a Blender cherry tree and grass on top */
{const _bs=buildSky;buildSky=function(W,grp){_bs(W,grp);if(W.i!=0)return;
  for(const f of W.fl){const g=f.o;if(!g.isGroup||g.children.length!=5)continue;const [rock,top,tr,cn]=g.children;
    glbUse('cove',src=>{const get=n=>{let o=null;src.traverse(x=>{if(x.isMesh&&x.name==n)o=x});return o};const rb=get('rock_b'),ta=get('tree_a'),tf=get('tuft');if(!rb||!ta)return;
      if(!rb.geometry.boundingBox)rb.geometry.computeBoundingBox();const bb=rb.geometry.boundingBox,W0=bb.max.x-bb.min.x,H0=bb.max.y-bb.min.y;
      for(const [w,h,y0,ry] of[[4.7,1.9,.06,0],[3.3,2.3,-.55,1.3],[1.9,2.1,-1.45,2.6]]){const sx=w/W0,sy=h/H0,r=new T3.Mesh(rb.geometry,rb.material);r.scale.set(sx,-sy,sx);r.rotation.y=ry;r.position.y=y0+bb.min.y*sy;g.add(r)}
      const t=new T3.Mesh(ta.geometry,ta.material);t.scale.setScalar(1.25);t.position.y=.16;t.castShadow=true;g.add(t);
      if(tf){const im=new T3.InstancedMesh(tf.geometry,tf.material.clone(),14);im.material.side=T3.DoubleSide;const m=new T3.Matrix4();
        for(let k=0;k<14;k++){const a=k*2.4,d=.6+(k%5)*.3;m.compose(_kv.set(Math.cos(a)*d,.17,Math.sin(a)*d),_kq.setFromEuler(_ke.set(0,a,0)),_ks.set(1.3,1.3,1.3));im.setMatrixAt(k,m)}im.frustumCulled=false;g.add(im)}
      rock.visible=tr.visible=cn.visible=false;top.material=top.material.clone();top.scale.set(.98,1,.98)})}}}
/* first-person hands, sleeves, rod and reel from Blender; the existing viewmodel animation drives them */
glbLoad('fp','assets/fp_kit.glb');
glbUse('fp',src=>{const get=n=>{let o=null;src.traverse(x=>{if(x.isMesh&&x.name==n)o=x});return o};
  VM.g.traverse(o=>{if(o.isMesh)o.visible=false});
  const add=(n,parent)=>{const s=get(n);if(!s){console.warn('fp piece missing',n);return}const m=new T3.Mesh(s.geometry,s.material);m.renderOrder=5;m.frustumCulled=false;m.name='fp_'+n;parent.add(m)};
  add('arm_r',VM.hR);add('rod',VM.rod);add('crank',VM.crank);add('arm_l',VM.hL)});
/* the angler from Blender: one piece per joint, so walking, casting and reeling animations drive it unchanged; jacket tinted per player */
glbLoad('hero','assets/hero.glb');
{const _mh=makeHero;makeHero=function(L){const h=_mh(L);const J=L.shirt||'#e8382f';
  glbUse('hero',src=>{const M={};src.traverse(o=>{if(o.isMesh)M[o.name]=o});let jm=null;
    const swap=(g,names)=>{if(!g)return;for(const c of g.children)if(c.isMesh)c.visible=false;
      for(const n of names){const s=M[n];if(!s)continue;let mt=s.material;if(/_j$/.test(n)){if(!jm){jm=s.material.clone();jm.color.set(J)}mt=jm}
        const m=new T3.Mesh(s.geometry,mt);m.castShadow=true;m.receiveShadow=true;m.userData.noOl=1;m.name='hero_'+n;g.add(m)}};
    swap(h.body.children[0],['core','core_j','buttons']);swap(h.legL,['thigh_l']);swap(h.knL,['shin_l']);swap(h.legR,['thigh_r']);swap(h.knR,['shin_r']);
    swap(h.armL,['uarm_l_j']);swap(h.elL,['farm_l','farm_l_j']);swap(h.armR,['uarm_r_j']);swap(h.elR,['farm_r','farm_r_j']);swap(h.head,['head'])});
  return h}}
/* the local player was built at startup, before this loaded: rebuild their look once so it picks up the Blender angler */
glbUse('hero',()=>{try{if(P.ch&&P.ch.head&&!P.ch.head.getObjectByName('hero_head'))setLocalLook((typeof MPP!='undefined'&&MPP.col)||COLS[0])}catch(e){console.warn('hero swap',e)}});
/* townsfolk: the base body shapes (torso, hips, limbs, head, hair cap) come from Blender, tinted with each villager's own colors.
   Their accessories (hats, vests, scarves, beards, glasses...) stay as before, so every villager keeps their look. */
var CK=null;
function ckGeo(geo,isSkin){if(!ckGeo.m)ckGeo.m=new Map(Object.entries(CGN).map(([k,v])=>[v,k]));const n=ckGeo.m.get(geo);if(!n)return geo;const K=CK.geo;return K[n+(isSkin?'_s':'_c')]||K[n]||geo}
glbLoad('folk','assets/folk_kit.glb');
glbUse('folk',src=>{const geo={};let mt=null,wuv=[.5,.5];
  src.traverse(o=>{if(!o.isMesh)return;const g=o.geometry.index?o.geometry.toNonIndexed():o.geometry;g.userData.kit=1;geo[o.name]=g;if(!mt)mt=o.material;
    if(o.name=='white'){const u=g.attributes.uv.array;let su=0,sv=0;for(let i=0;i<u.length;i+=2){su+=u[i];sv+=u[i+1]}wuv=[su/(u.length/2),sv/(u.length/2)]}});
  if(!mt)return;const mat=new T3.MeshStandardMaterial({vertexColors:true,map:mt.map,normalMap:mt.normalMap,roughnessMap:mt.roughnessMap,roughness:1,metalness:0});mat.envMapIntensity=.55;
  CK={geo,mat,wuv};
  // villagers already standing on the island were built before this arrived: rebuild them in place
  try{if(Wd&&Wd.npcs)for(const n of Wd.npcs){const o=n.ch;if(!o||!o.root.parent)continue;const ch=makeChar(Object.assign({},NPC[n.id].look,MODERN[n.id]));
    ch.root.position.copy(o.root.position);ch.root.rotation.copy(o.root.rotation);ch.root.scale.copy(o.root.scale);o.root.parent.add(ch.root);o.root.parent.remove(o.root);n.ch=ch}}catch(e){console.warn('folk rebuild',e)}});
/* first person: the rod only comes out near water, on a boat or while fishing; it lowers out of the way for villagers and conversations */
const RODV={out:0,t:0,near:false};
function rodWanted(){if(!started||CUT)return false;if(fishing()||G.ph=='show'||BM.on)return true;if(D||M)return false;
  const t=target();if(t&&t.k=='npc')return false;if(t&&(t.k=='water'||t.k=='ice'||t.k=='sea'||t.k=='shore'))return true;
  RODV.t-=1/60;if(RODV.t<=0){RODV.t=.2;RODV.near=false;if(Wd)for(let a=0;a<8&&!RODV.near;a++){const dx=Math.cos(a*.785),dz=Math.sin(a*.785);for(let r=1;r<=3.5;r+=.8)if(fishable(Wd.get(Math.floor(P.x+dx*r),Math.floor(P.z+dz*r)))){RODV.near=true;break}}}
  return RODV.near}
{const _vt=vmTick;vmTick=function(dt){_vt(dt);if(!VM.g.visible)return;const want=rodWanted()?1:0;RODV.out+=(want-RODV.out)*(1-Math.exp(-dt*(want?7:5)));
  const k=1-RODV.out,e=k*k*(3-2*k);VM.g.position.y-=e*.6;VM.g.position.x+=e*.12;VM.g.rotation.x=-e*.9;if(RODV.out<.02)VM.g.visible=false}}
/* boats from Blender: every tier swapped in place, glowing trim drawn unlit */
glbLoad('boats','assets/boats.glb');
{const _mb=makeBoat,GLOWC={5:'#ffe08a',6:'#ff7a1a'};makeBoat=function(t){const g=_mb(t);
  glbUse('boats',src=>{const M={};src.traverse(o=>{if(o.isMesh)M[o.name]=o});const b=M['boat'+t];if(!b)return;
    for(const c of g.children)if(c.isMesh)c.visible=false;
    const m=new T3.Mesh(b.geometry,b.material);m.castShadow=m.receiveShadow=true;m.userData.noOl=1;m.name='boatkit_'+t;g.add(m);
    const gl=M['boat'+t+'_glow'];if(gl){const gm=new T3.Mesh(gl.geometry,new T3.MeshBasicMaterial({color:GLOWC[t]||'#ffd080'}));gm.userData.noOl=1;g.add(gm)}});
  return g}}
/* story set pieces from Blender: the Ark's structural stages, Vex's yacht, the jungle temple, the lava caldera.
   Everything that animates or glows with the story (compass, star engine, sails, egg, rune door, vines, lava pool) stays as it was. */
glbLoad('story','assets/story_kit.glb');
function storyMesh(src,n,clone){let o=null;src.traverse(x=>{if(x.isMesh&&x.name==n)o=x});if(!o)return null;const m=new T3.Mesh(o.geometry,clone?o.material.clone():o.material);m.castShadow=m.receiveShadow=true;m.userData.noOl=1;m.name='story_'+n;return m}
{const _ba=buildArk;buildArk=function(W,grp){_ba(W,grp);const A=W.ark;if(!A)return;
  glbUse('story',src=>{for(const k of['cradle','keel','ribs','planks','mast']){const p=A.parts[k];if(!p)continue;const m=storyMesh(src,'ark_'+k);if(!m)continue;
    p.traverse(o=>{if(o.isMesh)o.visible=false});p.add(m)}})}}
{const _my=makeYacht;makeYacht=function(){const g=_my();glbUse('story',src=>{const m=storyMesh(src,'yacht');if(!m)return;g.children[0].visible=false;g.add(m)});return g}}
{const _bt=buildTemple;buildTemple=function(W,grp){_bt(W,grp);const T=W.temple;if(!T)return;glbLoad('polish','assets/polish_kit.glb');glbUse('polish',src=>{const m=storyMesh(src,'temple',true);if(!m)return;T.g.children[0].visible=false;T.g.add(m);
  const gl=storyMesh(src,'temple_glow');if(gl){gl.material=new T3.MeshBasicMaterial({color:'#7affc8'});gl.castShadow=false;T.g.add(gl);T.glyph=gl}});
  /* the side stairways reach past the old footprint: block them too */
  for(const sx of[-1,1]){const p=T.wp(sx*2.15,0,-.55);W.props.push({x:p.x,z:p.z,r:.75})}}}
{const _bc=buildCaldera;buildCaldera=function(W,grp){_bc(W,grp);const C=W.cald;if(!C)return;glbUse('story',src=>{const m=storyMesh(src,'caldera');if(!m)return;C.g.children[0].visible=false;C.g.add(m);
  const gl=storyMesh(src,'caldera_glow');if(gl){gl.material=new T3.MeshBasicMaterial({color:'#ff6a1a'});gl.castShadow=false;C.g.add(gl)}})}}
/* ---- the Star Whale: Blender body and tail; keeps the game's eyes, sparkles and halo ---- */
glbLoad('whale','assets/whale.glb');let WHALEM=null;
function whaleMat(src){if(WHALEM)return WHALEM;let mp=null;src.traverse(o=>{if(o.isMesh&&!mp)mp=o.material.map});
  return WHALEM=new T3.MeshLambertMaterial({map:mp,emissiveMap:mp,emissive:'#ffffff',emissiveIntensity:.6,fog:false})}
{const _mw=makeWhale;makeWhale=function(sc,glow){const g=_mw(sc,glow),tail=g.userData.tail;
  glbUse('whale',src=>{const mat=whaleMat(src),get=n=>{let o=null;src.traverse(x=>{if(x.isMesh&&x.name==n)o=x});return o};
    const b=get('whale'),t=get('whale_tail');if(!b||!t)return;
    const hideL=p=>{for(const c of p.children)if(c.isMesh&&c.material&&c.material.isMeshLambertMaterial)c.visible=false};hideL(g);hideL(tail);
    const bm=new T3.Mesh(b.geometry,mat),tm=new T3.Mesh(t.geometry,mat);bm.userData.noOl=tm.userData.noOl=1;g.add(bm);tail.add(tm);
    // sit the eyes on the new hull: cast in from the side at eye height
    const rc=new T3.Raycaster(),hit=[];for(const c of g.children)if(c.isMesh&&c.material&&c.material.isMeshBasicMaterial&&c.geometry.parameters&&c.geometry.parameters.radius<.2){
      const sx=Math.sign(c.position.x)||1;hit.length=0;rc.set(V3(sx*3,.1,2.55),V3(-sx,0,0));rc.intersectObject(bm,false,hit);if(hit[0]){c.position.copy(hit[0].point);c.position.x+=sx*.02}}})
  return g}}
/* ---- 3D catch fish: nine Blender body shapes, coloured per species in a shader (back, belly, accent + pattern), tail swishing ---- */
glbLoad('fish3','assets/fish3d.glb');
const FPAT={none:0,spot:1,stripe:2,flame:3,rainbow:4,glow:5,scale:6};
const F3U={c1:{value:new T3.Color()},c2:{value:new T3.Color()},c3:{value:new T3.Color()},pat:{value:0},shiny:{value:0},ft:{value:0}};
const F3M=new T3.MeshStandardMaterial({roughness:.32,metalness:.08});
F3M.onBeforeCompile=s=>{Object.assign(s.uniforms,F3U);
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 color;varying vec3 vMask;varying vec3 vOP;uniform float ft;')
    .replace('#include <begin_vertex>','#include <begin_vertex>\nvMask=color.rgb;vOP=position;{float tw=clamp(.25-position.x,0.,1.4);transformed.z+=sin(ft*13.-position.x*8.)*.075*tw;}');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vMask;varying vec3 vOP;uniform vec3 c1,c2,c3;uniform float pat,shiny,ft;vec3 fhue(float h){return clamp(abs(mod(h*6.+vec3(0,4,2),6.)-3.)-1.,0.,1.);}vec3 fGlow;')
    .replace('#include <color_fragment>',`#include <color_fragment>
{vec3 p=vOP;float up=smoothstep(-.05,.07,p.y);vec3 col=mix(c2,c1,up);fGlow=vec3(0.);
 vec2 g=vec2(p.x*34.,p.y*34.+mod(floor(p.x*34.),2.)*.5);float sc=length(fract(g)-.5);col*=.92+.1*smoothstep(.15,.45,sc);
 if(pat>.5&&pat<1.5){vec2 q=vec2(p.x*13.,p.y*13.+p.z*6.);float d=length(fract(q)-.5);col=mix(col,c3,(1.-smoothstep(.17,.23,d))*up);}
 else if(pat<2.5&&pat>1.5){col=mix(col,c3,smoothstep(.1,.35,sin(p.x*26.))*.85*smoothstep(-.12,.02,p.y));}
 else if(pat<3.5&&pat>2.5){float f=sin(p.x*16.+sin(p.y*28.+ft*3.)*1.6+ft*5.);col=mix(col,c3,smoothstep(.25,.85,f));fGlow+=c3*smoothstep(.55,1.,f)*.6;}
 else if(pat<4.5&&pat>3.5){col=mix(col,fhue(fract(p.x*.9+p.y*.6+ft*.12)),.72);}
 else if(pat<5.5&&pat>4.5){float l=exp(-abs(p.y)*38.)+exp(-abs(p.y-.06)*50.)*.5;fGlow+=c3*l*(.8+.4*sin(ft*6.+p.x*20.));}
 else if(pat>5.5){col*=.8+.35*smoothstep(.3,.48,sc);col=mix(col,c3,.25*up);}
 col=mix(col,mix(c3,c1,.35),vMask.r*.85);
 float e=vMask.g;col=mix(col,vec3(.02),e);
 col=mix(col,c3,vMask.b);fGlow+=c3*vMask.b*1.4;
 if(shiny>.5){col=mix(col,fhue(fract(p.x*1.5+ft*.4)),.35);fGlow+=fhue(fract(p.x*1.5+ft*.4))*.25;}
 diffuseColor.rgb=col;}`)
    .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=fGlow;')};
F3M.customProgramCacheKey=()=>'fish3';
let F3=null;
{const _uf=updateFishVis;updateFishVis=function(){_uf();if(F3)F3.visible=false;
  if(!leap.visible||!G.show||G.show.f==null)return;const e=GLB.fish3;if(!e||!e.scene)return;
  const d=ISL[G.show.i].f[G.show.f];let geo=null;e.scene.traverse(o=>{if(o.isMesh&&o.name==d[2])geo=o.geometry});if(!geo)return;
  if(!F3){F3=new T3.Mesh(geo,F3M);F3.renderOrder=9;F3.frustumCulled=false;scene.add(F3)}
  if(F3.geometry!==geo)F3.geometry=geo;F3U.c1.value.set(d[3]);F3U.c2.value.set(d[4]);F3U.c3.value.set(d[5]);F3U.pat.value=FPAT[d[6]]||0;F3U.shiny.value=G.show.sh?1:0;F3U.ft.value=clockT;
  leap.visible=false;F3.visible=true;F3.position.copy(leap.position);F3.quaternion.copy(camera.quaternion);F3.rotateY(-.45);F3.rotateZ(Math.sin(clockT*3)*.12);if(d[2]=='ray')F3.rotateX(1.15);
  F3.scale.setScalar(leap.scale.x*.95)}}
/* ---- dev mode: open preview.html?dev for a DEV button that unlocks everything, jumps between islands and quests, and tests catches.
   It saves to its own slot, so a real save is never touched. ---- */
if(DEV){const css=document.createElement('style');css.textContent=`
#devB{position:fixed;left:calc(10px + env(safe-area-inset-left,0px));top:50%;z-index:60;font:700 13px system-ui;padding:8px 10px;border-radius:10px;border:2px solid #2b1a12;background:#ff4fa3;color:#fff;box-shadow:0 3px 0 #2b1a12}
#devP{position:fixed;inset:8px;z-index:61;background:#2b1a12f2;color:#fff6d8;border:3px solid #ffd98a;border-radius:14px;font:14px system-ui;overflow:auto;padding:10px 12px 20px;-webkit-overflow-scrolling:touch}
#devP h3{margin:12px 0 6px;font-size:14px;color:#ffd98a;letter-spacing:.04em}#devP .row{display:flex;flex-wrap:wrap;gap:6px;justify-content:flex-start;border:0}
#devP button{font:600 13px system-ui;padding:9px 10px;border-radius:9px;border:2px solid #ffd98a;background:#4a2e1e;color:#fff6d8}
#devP button.on{background:#3ddc84;color:#12301e}#devP .q{display:block;width:100%;text-align:left;margin:3px 0}#devP .x{position:sticky;top:0;float:right;background:#c0392b}
#devP .note{opacity:.75;font-size:12px;margin:2px 0 6px}`;document.head.appendChild(css);
  const b=document.createElement('button');b.id='devB';b.textContent='DEV';document.body.appendChild(b);
  const p=document.createElement('div');p.id='devP';p.hidden=true;document.body.appendChild(p);
  const done=t=>{hud();renderQuest();save();if(t)msg(t,'#ff4fa3',1400)};
  const A={
    all(){S.money+=250000;S.boat=BOATS.length-1;S.rod=RODS.length-1;S.tk=TACKLE.length-1;S.boots=true;S.bait=S.bait.map((v,k)=>k?99:v);S.baitSel=2;done('EVERYTHING UNLOCKED')},
    money(){S.money+=100000;done('+100,000')},
    dex(){ISL.forEach((I,i)=>I.f.forEach((f,k)=>{const id=i+'-'+k;if(!S.dex[id])S.dex[id]={n:1,b:f[7]}}));done('FISHDEX FILLED')},
    travel(i){if(!S)return;p.hidden=true;travel(+i)},
    quest(k){S.q=+k;S.qs='offer';S.qp={n:0};p.hidden=true;done('QUEST '+(+k+1)+': '+QUESTS[k].t);travel(S.isl)},
    obj(){const q=qCur();if(!q)return;if(S.qs=='offer')startQ(q);S.qp.n=Math.max(S.qp.n||0,q.n||1);if(q.type=='rod')S.rod=Math.max(S.rod,q.n);if(q.type=='visit'&&S.isl!=q.isl){p.hidden=true;travel(q.isl)}done('OBJECTIVE DONE: talk to '+(NPC[q.g]?NPC[q.g].n:'the quest giver'))},
    skip(){if(S.q<QUESTS.length)A.quest(S.q+1)},
    fish(k){p.hidden=true;G.fi=+k;G.tr=-1;G.bx=P.x-Math.sin(CAM.yaw)*4;G.bz=P.z-Math.cos(CAM.yaw)*4;land()}};
  const draw=()=>{if(!S){p.innerHTML='<button class=x data-a=close>Close</button><p>Start or continue a game first.</p>';return}
    const fl=ISL[S.isl].f;
    p.innerHTML=`<button class=x data-a=close>Close</button><b style="font-size:16px">Dev mode</b><div class=note>Separate save slot. Quest jumps reload the island.</div>
    <h3>UNLOCK</h3><div class=row><button data-a=all>Unlock everything</button><button data-a=money>+100k coins</button><button data-a=dex>Fill Fishdex</button></div>
    <h3>SAIL TO</h3><div class=row>${ISL.map((I,i)=>`<button data-a=travel data-v=${i} class="${i==S.isl?'on':''}">${I.n}</button>`).join('')}</div>
    <h3>CATCH ON ${ISL[S.isl].n.toUpperCase()} (3D fish)</h3><div class=row>${fl.map((f,k)=>`<button data-a=fish data-v=${k}>${f[0]}</button>`).join('')}</div>
    <h3>CURRENT QUEST</h3><div class=note>${qCur()?(S.q+1)+'. '+qCur().t+' ('+S.qs+')':'All quests done'}</div><div class=row><button data-a=obj>Complete objective</button><button data-a=skip>Skip to next quest</button></div>
    <h3>JUMP TO QUEST</h3>${QUESTS.map((q,k)=>`<button class="q ${k==S.q?'on':''}" data-a=quest data-v=${k}>${k+1}. ${q.t}</button>`).join('')}`};
  b.addEventListener('click',()=>{p.hidden=!p.hidden;if(!p.hidden)draw()});
  p.addEventListener('click',e=>{const t=e.target.closest('[data-a]');if(!t)return;const a=t.dataset.a;if(a=='close'){p.hidden=true;return}A[a](t.dataset.v);if(!p.hidden)draw()});
  for(const ev of['pointerdown','touchstart','keydown'])p.addEventListener(ev,e=>e.stopPropagation())}
