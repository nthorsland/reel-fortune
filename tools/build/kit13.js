/* ===== BLENDER KIT PROPS: the island builder records where trees, rocks, bushes, barrels, docks, grass and flowers go.
   Each kit piece is then drawn once as an instanced mesh with its baked Blender textures. Until the kit file arrives,
   the old shapes stand in, and they are swapped out in place the moment it loads. ===== */
const KITS={0:{glb:'cove',url:'assets/cove_kit.glb'}};
let KB=null;
const _kq=new T3.Quaternion(),_ke=new T3.Euler(),_kv=new T3.Vector3(),_ks=new T3.Vector3(),_kc=new T3.Color();
for(const k in KITS)glbLoad(KITS[k].glb,KITS[k].url);
function kitStart(W){const k=KITS[W.i];KB=k?{k,fb:new Batch(),fbs:new Batch(),fbm:[],list:{},
  put(n,x,y,z,ry,sx,sy,sz,col){const m=new T3.Matrix4().compose(_kv.set(x,y,z),_kq.setFromEuler(_ke.set(0,ry||0,0)),_ks.set(sx,sy==null?sx:sy,sz==null?sx:sz));(this.list[n]||(this.list[n]=[])).push([m,col]);return true}}:null}
function kitInst(src,list,grp){const nodes={};src.traverse(o=>{if(o.isMesh&&!nodes[o.name])nodes[o.name]=o});const out=[];
  for(const n in list){const o=nodes[n];if(!o){console.warn('kit piece missing',n);continue}const L=list[n];let mt=o.material;
    if(n=='tuft'){mt=mt.clone();mt.side=T3.DoubleSide}
    const im=new T3.InstancedMesh(o.geometry,mt,L.length),hasC=L.some(a=>a[1]);
    L.forEach(([m,c],i)=>{im.setMatrixAt(i,m);if(hasC)im.setColorAt(i,_kc.set(c||'#ffffff'))});
    im.instanceMatrix.needsUpdate=true;if(im.instanceColor)im.instanceColor.needsUpdate=true;
    im.castShadow=!/tuft|flower/.test(n);im.receiveShadow=true;im.frustumCulled=false;im.userData.noOl=1;im.name='kit_'+n;grp.add(im);out.push(im)}
  return out}
function kitFinish(W,grp){const K=KB;KB=null;if(!K)return;const e=GLB[K.k.glb],ready=e&&e.scene;W.kitList=K.list;
  const fb=[];if(!ready){if(K.fb.p.length)fb.push(K.fb.build(VCM,true,true));if(K.fbs.p.length)fb.push(K.fbs.build(VCM,false,true));for(const m of fb)grp.add(m);for(const m of K.fbm)grp.add(m);fb.push(...K.fbm)}
  glbUse(K.k.glb,src=>{for(const m of fb){grp.remove(m);m.geometry&&m.geometry.dispose()}W.kitMeshes=kitInst(src,K.list,grp)})}
{const _bi=buildIsland3D;buildIsland3D=function(W){kitStart(W);let g;try{g=_bi(W)}catch(err){KB=null;throw err}kitFinish(W,g);return g}}
/* cherry trees: three Blender variants, picked by position so co-op players see the same tree */
{const _bl=TREEF.blossom;TREEF.blossom=function(B,E,x,y,z,s,r,rnd,Cr,Bs){if(!KB)return _bl.apply(this,arguments);
  KB.put(['tree_a','tree_b','tree_c'][Math.abs(Math.floor(x*7.3+z*3.1))%3],x,y-.03,z,r,s);return _bl(KB.fb,E,x,y,z,s,r,rnd,Cr,Bs)}}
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
