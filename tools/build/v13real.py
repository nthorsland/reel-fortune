# ================= v13 preview: realistic materials and lighting, same colors =================
R("T3.MeshPhongMaterial=ToonPhong}","T3.MeshPhongMaterial=ToonPhong}\n"+open('/home/claude/mob/real13.js').read())
R("function addOutline(o,w=.03,col){","function addOutline(o,w=.03,col){return;")
# soft realistic shadows and a touch more light for the PBR materials
R("sun.shadow.bias=-.0004;sun.shadow.normalBias=.03;","sun.shadow.bias=-.0004;sun.shadow.normalBias=.03;sun.shadow.radius=3;")
# environment light per island, built from the island's sky colors
R("function updateCam(dt,snap){","""const ENVC={};let PMG=null;
function realEnv(i){try{if(!ENVC[i]){PMG=PMG||new T3.PMREMGenerator(R3);const E=ENV[i],es=new T3.Scene();
    const m=new T3.ShaderMaterial({side:T3.BackSide,uniforms:{top:{value:new T3.Color(E.top)},bot:{value:new T3.Color(E.bot)},sun:{value:new T3.Color(E.sun)},hg:{value:new T3.Color(E.hg||'#4a5a3a')}},
      vertexShader:'varying vec3 vP;void main(){vP=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader:'uniform vec3 top,bot,sun,hg;varying vec3 vP;void main(){float h=vP.y;vec3 c=h>0.?mix(bot,top,pow(h,.6)):mix(bot,hg,min(1.,-h*2.));c+=sun*pow(max(dot(vP,normalize(vec3(.4,.75,.35))),0.),40.)*2.;gl_FragColor=vec4(c,1.);}'});
    es.add(new T3.Mesh(new T3.SphereGeometry(10,32,16),m));ENVC[i]=PMG.fromScene(es,.02).texture}scene.environment=ENVC[i]}catch(e){}}
function updateCam(dt,snap){""")

R("uniforms:{tCol:{value:null},tDep:{value:null},res:{value:new T3.Vector2(1,1)},k:{value:0},","uniforms:{tCol:{value:null},tDep:{value:null},res:{value:new T3.Vector2(1,1)},k:{value:0},gk:{value:0},")
R("uniform vec2 res;uniform float k,t,foc,nr,fr;","uniform vec2 res;uniform float k,gk,t,foc,nr,fr;")
R("vec3 c=acc/wsum;c+=bl/16.*.8*k;","float gm=max(k,gk*.55);vec3 c=acc/wsum;c+=bl/16.*.8*gm;")
R("g*=1.-.42*smoothstep(.35,.95,length(dc*vec2(1.25,1.)));g+=(h(vU*res+fract(t*7.)*100.)-.5)*.045;","g*=1.-.42*gm*smoothstep(.35,.95,length(dc*vec2(1.25,1.)));g+=(h(vU*res+fract(t*7.)*100.)-.5)*.045*k;")
R("gl_FragColor=vec4(mix(base,g,k),1.);}","gl_FragColor=vec4(mix(base,g,gm),1.);}")
R("function cineRT(){const ss=TOUCH?Math.min(2,Math.max(1.5,devicePixelRatio||1)):2,","function cineRT(){const ss=CINE.k>.01?(TOUCH?Math.min(2,Math.max(1.5,devicePixelRatio||1)):2):(TOUCH?Math.min(1.5,devicePixelRatio||1):Math.min(2,Math.max(1.5,devicePixelRatio||1))),")
R("function renderMain(){if(CINE.k<.01||!CINE.ok){R3.render(scene,camera);return}","function renderMain(){if(!CINE.ok||(CINE.k<.01&&REALFX===0)){R3.render(scene,camera);return}")
R("u.k.value=CINE.k;","u.k.value=CINE.k;u.gk.value=REALFX;")
R("const CINE={k:0,","let REALFX=1;const CINE={k:0,")
# ---- first person, atmosphere, graphics setting ----
R("const ENVC={};let PMG=null;","let FPON=false;const ENVC={};let PMG=null;")
R("if(started&&Wd.occ)occFade(dir,dist);","if(started&&Wd.occ&&!FPON)occFade(dir,dist);")
R("const tip=P.rodTip.getWorldPosition(_tip)","const tip=(FPON&&started&&!CUT?(camera.updateMatrixWorld(true),VM.tip):P.rodTip).getWorldPosition(_tip)")
R("const u=Math.min(1,G.t/.7),wy=fishY(),ex=P.x,ey=P.y+2.35,ez=P.z;","const u=Math.min(1,G.t/.7),wy=fishY(),fpL=FPON&&started&&!CUT,ex=fpL?camera.position.x+_fd.x*1.7:P.x,ey=fpL?camera.position.y-.2:P.y+2.35,ez=fpL?camera.position.z+_fd.z*1.7:P.z;")
R("leap.scale.set(1.25*sc,.75*sc,1);","{const fs=FPON&&started&&!CUT?.45:1;leap.scale.set(1.25*sc*fs,.75*sc*fs,1)}")
R("/* ================= STORY ENGINE: quest types for the Starfall Ark story",open('/home/claude/mob/fp13.js').read()+"\n/* ================= STORY ENGINE: quest types for the Starfall Ark story")
# god rays in the post pass (High)
R("gk:{value:0},","gk:{value:0},sunUV:{value:new T3.Vector2(.5,.5)},gr:{value:0},sunCol:{value:new T3.Color('#fff0c8')},")
R("uniform vec2 res;uniform float k,gk,t,foc,nr,fr;","uniform vec2 res;uniform float k,gk,t,foc,nr,fr;uniform vec2 sunUV;uniform float gr;uniform vec3 sunCol;")
R("float gm=max(k,gk*.55);vec3 c=acc/wsum;c+=bl/16.*.8*gm;","float gm=max(k,gk*.55);vec3 c=acc/wsum;c+=bl/16.*.8*gm;\\n  if(gr>0.){vec2 dl=(vU-sunUV)/28.;vec2 uv=vU;float il=0.,dc=1.;for(int i=0;i<28;i++){uv-=dl;if(uv.x<0.||uv.y<0.||uv.x>1.||uv.y>1.)break;float sky=step(200.,lin(uv));il+=sky*dot(texture2D(tCol,uv).rgb,vec3(.33))*dc;dc*=.95;}c+=sunCol*il/28.*gr*.7;}")
R("u.k.value=CINE.k;u.gk.value=REALFX;","u.k.value=CINE.k;u.gk.value=REALFX;{const sp=_v.copy(camera.position).addScaledVector(SUND,400).project(camera),fw=camera.getWorldDirection(_fd2).dot(SUND);u.sunUV.value.set(sp.x*.5+.5,sp.y*.5+.5);u.gr.value=(GFX=='high'&&sp.z<1&&fw>0)?Math.min(1,fw*1.6)*(Wd&&Wd.i==4?.3:1):0;u.sunCol.value.copy(sun.color)}")
# ---- Blender GLB assets (Phase 1 look test: Blossom Cove cottage) ----
R('<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"','<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script><script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/GLTFLoader.js"')
R("const sg=add(new T3.PlaneGeometry(.82,.49),tmat(texSign(N.sign)),signP[0],signP[1],signP[2]);sg.castShadow=false;","const sg=add(new T3.PlaneGeometry(.82,.49),tmat(texSign(N.sign)),signP[0],signP[1],signP[2]);sg.castShadow=false;sg.userData.keep=sg.userData.sign=1;")
R("const aw=add(rboxG(3.7,.06,.8,.025),tmat(texStripe(N.roof)),0,1.9,1.62,.32);aw.castShadow=true}","const aw=add(rboxG(3.7,.06,.8,.025),tmat(texStripe(N.roof)),0,1.9,1.62,.32);aw.castShadow=true;aw.userData.keep=1}")
R("const b=new T3.Mesh(new T3.SphereGeometry(.07,8,6),new T3.MeshBasicMaterial({color:'#ffd23f'}));b.position.set(-1.9+k*.38,2.17,1.6);","const b=new T3.Mesh(new T3.SphereGeometry(.07,8,6),new T3.MeshBasicMaterial({color:'#ffd23f'}));b.userData.keep=1;b.position.set(-1.9+k*.38,2.17,1.6);")
R("  g.add(B.build(VCM,true,true));\n  g.position.set(hs.cx,.55,hs.cz);","  g.add(B.build(VCM,true,true));if(HI==0){cotSwap(g,N);smokeL=[1.15,4.05,-.55]}else if(HI==1)bungSwap(g);else if(HI==2)aSwap(g,N);else if(HI==3)fSwap(g);else if(HI==4)mSwap(g);\n  g.position.set(hs.cx,.55,hs.cz);")
R("/* ================= STORY ENGINE: quest types for the Starfall Ark story",open('/home/claude/mob/house13.js').read()+"\n/* ================= STORY ENGINE: quest types for the Starfall Ark story")
R("const BUILD='12.5'","const BUILD='14.0'")
# preview keeps its own save: copies the live save once, never writes to it
R("const KEY='reel-fortune-3d-v1';","const KEY='reel-fortune-3d-v1-preview';try{const L='reel-fortune-3d-v1';if(!localStorage.getItem(KEY)&&localStorage.getItem(L))localStorage.setItem(KEY,localStorage.getItem(L))}catch(e){}")
R("<title>Reel Fortune 3D</title>","<title>Reel Fortune 3D (Preview)</title>")
R('id="bNew">New game','id="bNew">New game</button><div style="position:fixed;right:10px;bottom:8px;font:600 11px system-ui;color:#fff;opacity:.75;pointer-events:none;text-shadow:0 1px 2px #0008">Remaster preview 14.0 &middot; separate save</div><button hidden>')
exec(open('/home/claude/mob/v13kit.py').read())
exec(open('/home/claude/mob/v14polish.py').read())
