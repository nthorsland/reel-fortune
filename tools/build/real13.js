/* ===== REALISTIC LOOK: physically based materials, surface detail, environment light (keeps the game's colors) ===== */
{const Std=T3.MeshStandardMaterial,DROP=new Set(['shininess','specular','combine','reflectivity','refractionRatio','gradientMap']);
  const NOISE=`varying vec3 vWP;
float rh(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float rn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
  return mix(mix(mix(rh(i),rh(i+vec3(1,0,0)),f.x),mix(rh(i+vec3(0,1,0)),rh(i+vec3(1,1,0)),f.x),f.y),mix(mix(rh(i+vec3(0,0,1)),rh(i+vec3(1,0,1)),f.x),mix(rh(i+vec3(0,1,1)),rh(i+vec3(1,1,1)),f.x),f.y),f.z);}
float rf(vec3 p){return rn(p)*.55+rn(p*2.13)*.28+rn(p*4.7)*.17;}`;
  class RealPhong extends Std{constructor(p={}){const q={},rim=p.rim||0,sh=p.shininess!=null?p.shininess:20,det=p.det!=null?p.det:1;
      for(const k in p)if(!DROP.has(k)&&k!='rim'&&k!='det')q[k]=p[k];
      if(q.roughness==null)q.roughness=Math.min(.95,Math.max(.22,1-sh/140));if(q.metalness==null)q.metalness=sh>90?.15:0;super(q);
      this.isMeshPhongMaterial=false;this.envMapIntensity=.55;this.extensions={derivatives:true};
      const key='real'+rim+'_'+det+(this.vertexColors?'v':'');this.customProgramCacheKey=()=>key;
      this.onBeforeCompile=s=>{
        s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vWP;').replace('#include <worldpos_vertex>','#include <worldpos_vertex>\nvWP=(modelMatrix*vec4(transformed,1.)).xyz;');
        s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\n'+NOISE)
          .replace('#include <color_fragment>','#include <color_fragment>\n{float dn=rf(vWP*2.6);float fine=rn(vWP*11.);diffuseColor.rgb*=1.+((dn-.5)*.26+(fine-.5)*.1)*'+det.toFixed(2)+';}')
          .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n{float hh=(rf(vWP*2.6)*.6+rn(vWP*11.)*.4)*'+(det*.05).toFixed(3)+';vec2 dH=vec2(dFdx(hh),dFdy(hh));vec3 sX=dFdx(-vViewPosition),sY=dFdy(-vViewPosition),R1=cross(sY,normal),R2=cross(normal,sX);float fD=dot(sX,R1);vec3 vG=sign(fD)*(dH.x*R1+dH.y*R2);normal=normalize(abs(fD)*normal-vG);}')
          .replace('gl_FragColor = vec4( outgoingLight, diffuseColor.a );',(rim?'{float rimF=pow(1.0-clamp(dot(normalize(normal),normalize(vViewPosition)),0.,1.),2.6);outgoingLight+=rimF*vec3(1.,.93,.82)*'+(rim*.6).toFixed(3)+';}\n':'')+'gl_FragColor = vec4( outgoingLight, diffuseColor.a );')}}}
  T3.MeshPhongMaterial=RealPhong}
