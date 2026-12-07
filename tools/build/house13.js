/* ===== BLENDER ASSETS: GLB models baked in Blender (layered materials), swapped in when loaded ===== */
const GLB={};
/* phones (Low and Balanced graphics) get the Blender atlases at half size: a quarter of the memory, still sharp on a small screen */
function glbShrink(t){try{if(typeof GFX!='undefined'&&GFX=='high')return;const im=t.image,w=im&&im.width;if(!w||w<=1024)return;const c=document.createElement('canvas');c.width=c.height=1024;c.getContext('2d').drawImage(im,0,0,1024,1024);t.image=c;t.needsUpdate=true}catch(e){}}
function glbLoad(name,url){if(GLB[name])return GLB[name].p;const e=GLB[name]={scene:null,q:[]};
  e.p=new Promise(res=>{if(!T3.GLTFLoader){res(null);return}new T3.GLTFLoader().load(url,gl=>{
    const TC=new Map();gl.scene.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true;const m=o.material;
      // one GPU copy per atlas: every Blender kit bakes one atlas per channel, but glTF hands each material its own copy
      for(const k of['map','normalMap','roughnessMap','metalnessMap','emissiveMap','aoMap'])if(m[k]&&m[k].image){const key=k+(m[k].image.width||0);if(TC.has(key)){const t=TC.get(key);if(t!==m[k]){m[k].dispose();m[k]=t}}else{TC.set(key,m[k]);glbShrink(m[k])}}
      // the game renders in gamma space: read baked colors as-is so they match everything else
      for(const k of['map','emissiveMap'])if(m[k]){m[k].encoding=T3.LinearEncoding;m[k].anisotropy=4;m[k].needsUpdate=true}
      m.envMapIntensity=.55;if(m.name=='Glass'){o.castShadow=false;m.roughness=.08;m.metalness=.1}}});
    e.scene=gl.scene;for(const f of e.q)try{f(gl.scene)}catch(err){console.warn(err)}e.q.length=0;res(gl.scene)},undefined,err=>{console.warn('glb',name,err);res(null)})});return e.p}
function glbUse(name,f){const e=GLB[name];if(!e)return;if(e.scene)f(e.scene);else e.q.push(f)}
/* Blossom Cove cottage: keep the sign, awning and string lights, replace the rest */
function cotSwap(g,N){glbUse('cottage',src=>{
  for(const c of[...g.children])if(!c.userData.keep)g.remove(c);
  const m=src.clone(true),tint={Walls:N.wall,Roof:N.roof};
  m.traverse(o=>{if(o.isMesh){const mt=o.material.clone();const t=tint[mt.name];if(t)mt.color.set(lt(t,mt.name=='Walls'?.25:.1));o.material=mt}});
  g.add(m);for(const c of g.children)if(c.userData.sign)c.position.z=1.37})}
const lt=(c,k)=>{const x=new T3.Color(c);return x.lerp(new T3.Color(1,1,1),k)};
glbLoad('cottage','assets/cottage.glb');
