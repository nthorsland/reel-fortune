/* ================= CINEMATIC MODE: cutscenes switch to a filmic look (supersampled, depth of field, bloom, grading, grain, widescreen) ================= */
const CINE={k:0,t:0,on:false,rt:null,ok:true,w:0,h:0,fq:null,fs:null};
{const st=document.createElement('style');st.textContent=`
#cfade{position:fixed;inset:0;background:#000;opacity:0;z-index:70;pointer-events:none}
body.cut #lbT,body.cut #lbB{height:max(9vh,calc((100vh - 100vw / 2.39) / 2));transition:height .25s cubic-bezier(.2,.8,.2,1)}
#cap.cine{background:none;border:0;border-image:none;color:#fff;font-weight:700;font-size:clamp(17px,2.1vw,23px);text-shadow:0 2px 0 #000,0 0 14px rgba(0,0,0,.9);letter-spacing:.3px;bottom:calc(max(9vh,(100vh - 100vw / 2.39) / 2) + 10px);padding:0 10px}
#cap.cine b{color:#ffd23f}
#ctitle{position:fixed;left:calc(18px + env(safe-area-inset-left,0px));top:calc(max(9vh,(100vh - 100vw / 2.39) / 2) + 12px);z-index:71;color:#fff;font:700 clamp(13px,1.5vw,17px)/1.2 'Pixelify Sans',monospace;letter-spacing:3px;text-transform:uppercase;text-shadow:0 2px 0 #000,0 0 10px #000;opacity:0;transition:opacity .8s;pointer-events:none}
#ctitle small{display:block;font-size:.72em;letter-spacing:4px;color:#ffd23f;margin-bottom:2px}`;document.head.appendChild(st);
  document.body.insertAdjacentHTML('beforeend','<div id="cfade"></div><div id="ctitle"></div>');const c=$('#cap');c.classList.remove('fs');c.classList.add('cine')}
function cineInit(){if(CINE.fq||!CINE.ok)return;try{
  CINE.fs=new T3.ShaderMaterial({uniforms:{tCol:{value:null},tDep:{value:null},res:{value:new T3.Vector2(1,1)},k:{value:0},t:{value:0},foc:{value:10},nr:{value:.1},fr:{value:500}},depthTest:false,depthWrite:false,
    vertexShader:'varying vec2 vU;void main(){vU=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader:`uniform sampler2D tCol,tDep;uniform vec2 res;uniform float k,t,foc,nr,fr;varying vec2 vU;
float lin(vec2 u){float z=texture2D(tDep,u).r*2.-1.;return 2.*nr*fr/(fr+nr-z*(fr-nr));}
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
void main(){vec2 px=1./res;float d=lin(vU);float coc=clamp(abs(d-foc)/max(d,.001)*1.1-.15,0.,1.)*k;
  vec2 dc=vU-.5;float ca=.0022*k*dot(dc,dc)*4.;
  vec3 base=vec3(texture2D(tCol,vU+dc*ca).r,texture2D(tCol,vU).g,texture2D(tCol,vU-dc*ca).b);
  vec3 acc=base;float wsum=1.;vec3 bl=vec3(0.);float rD=coc*6.*res.y/900.,rB=16.*res.y/900.;
  for(int i=0;i<16;i++){float fi=float(i)+.5;float a=fi*2.39996;float r=sqrt(fi/16.);vec2 o=vec2(cos(a),sin(a))*r;
    vec2 u1=vU+o*rD*px;vec3 c1=texture2D(tCol,u1).rgb;float d1=lin(u1);float w1=d1<d-.5?clamp(abs(d1-foc)/max(d1,.001)*1.1,0.,1.):1.;acc+=c1*w1;wsum+=w1;
    vec3 c2=texture2D(tCol,vU+o*rB*px).rgb;bl+=max(c2-.85,0.);}
  vec3 c=acc/wsum;c+=bl/16.*.8*k;
  vec3 g=c;g=g*g*(3.-2.*g)*.3+g*.7;g*=.93;float l=dot(g,vec3(.299,.587,.114));g=mix(vec3(l),g,1.04);
  g*=mix(vec3(.92,.99,1.1),vec3(1.09,1.,.88),smoothstep(.2,.8,l));
  g*=1.-.42*smoothstep(.35,.95,length(dc*vec2(1.25,1.)));g+=(h(vU*res+fract(t*7.)*100.)-.5)*.045;
  gl_FragColor=vec4(mix(base,g,k),1.);}`});
  CINE.fq=new T3.Mesh(new T3.PlaneGeometry(2,2),CINE.fs);CINE.fq.frustumCulled=false;CINE.sc=new T3.Scene();CINE.sc.add(CINE.fq);CINE.cam=new T3.OrthographicCamera(-1,1,1,-1,0,1)}catch(e){CINE.ok=false}}
function cineRT(){const ss=TOUCH?Math.min(2,Math.max(1.5,devicePixelRatio||1)):2,w=Math.round(innerWidth*ss),h=Math.round(innerHeight*ss);if(CINE.rt&&CINE.w==w&&CINE.h==h)return CINE.rt;
  if(CINE.rt){CINE.rt.depthTexture&&CINE.rt.depthTexture.dispose();CINE.rt.dispose()}
  const rt=new T3.WebGLRenderTarget(w,h,{minFilter:T3.LinearFilter,magFilter:T3.LinearFilter});rt.depthTexture=new T3.DepthTexture(w,h);rt.depthTexture.type=T3.UnsignedIntType;CINE.rt=rt;CINE.w=w;CINE.h=h;return rt}
function renderMain(){if(CINE.k<.01||!CINE.ok){R3.render(scene,camera);return}
  try{cineInit();const rt=cineRT();R3.setRenderTarget(rt);R3.render(scene,camera);R3.setRenderTarget(null);const u=CINE.fs.uniforms;u.tCol.value=rt.texture;u.tDep.value=rt.depthTexture;u.res.value.set(CINE.w,CINE.h);u.k.value=CINE.k;u.t.value=clockT;
    u.foc.value=camera.position.distanceTo(CC.look);u.nr.value=camera.near;u.fr.value=camera.far;R3.render(CINE.sc,CINE.cam)}catch(e){CINE.ok=false;R3.setRenderTarget(null);R3.render(scene,camera)}}
function cineFade(a,b,ms){const f=$('#cfade');f.style.transition='none';f.style.opacity=a;void f.offsetWidth;f.style.transition=`opacity ${ms}ms ease-out`;f.style.opacity=b}
/* the switch into a cutscene: a hard cut to black, then the widescreen shot fades up */
{const _p=playScene;playScene=function(steps,done){const ok=_p(steps,done);if(!ok)return ok;CINE.on=true;CINE.k=1;CINE.t=0;
  CC.pos.copy(CC.tp);CC.look.copy(CC.tl);cineFade(1,0,900);bp(110,.5,'sine',.05);setTimeout(()=>bp(55,.9,'sine',.05),60);
  const q=qCur(),tt=$('#ctitle');tt.innerHTML=q?`<small>${ISL[Wd.i].n}</small>${q.t}`:ISL[Wd.i].n;tt.style.opacity=0;setTimeout(()=>{if(CUT)tt.style.opacity=1},500);setTimeout(()=>tt.style.opacity=0,3600);return ok}}
{const _e=endScene;endScene=function(){cineFade(1,0,700);CINE.on=false;CINE.k=0;$('#ctitle').style.opacity=0;_e()}}
/* a living camera: slow drift, a longer lens */
{const _u=updateCam;updateCam=function(dt,snap){_u(dt,snap);if(!CUT)return;CINE.t+=dt;const s=Math.min(1,CINE.t/1.2);
  camera.position.x+=Math.sin(clockT*.41)*.06*s;camera.position.y+=Math.sin(clockT*.53+1)*.045*s;camera.lookAt(CC.look);camera.fov=BASEFOV*.84;camera.updateProjectionMatrix()}}
