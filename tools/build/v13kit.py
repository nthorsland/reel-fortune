# Phase 2: Blossom Cove placements go to the Blender kit (instanced), with the old shapes kept as a fallback
FB="(KB?KB.fb:B)"
# kit module goes in right after the GLB loader
R("/* ================= STORY ENGINE: quest types for the Starfall Ark story",open('/home/claude/mob/kit13.js').read()+"\n/* ================= STORY ENGINE: quest types for the Starfall Ark story")
# ROCK tiles: berry bush or a boulder with a small stone beside it
R("else if(t==ROCK){const y=finalH(W,cx,cz);if(rnd()<.5&&i<3){B.add(GEO.ico,m4(cx,y+.3,cz,rnd(),rnd()*3,0,.45,.36,.45),i==2?'#3a6a52':'#3f8a32');if(i<2)for(let k=0;k<5;k++){const a=rnd()*6.28;B.add(GEO.sph,m4(cx+Math.cos(a)*.32,y+.3+rnd()*.25,cz+Math.sin(a)*.32,0,0,0,.06),rnd()<.5?'#e8385a':'#5a6aff',0)}}\n      else{B.add(GEO.dode,m4(cx,y+.12,cz,rnd(),rnd()*3,rnd(),.42,.3,.38),i==3?'#3a3030':i==4?'#3a3458':'#8a8e98');B.add(GEO.dode,m4(cx+.3,y+.05,cz+.2,rnd(),rnd(),0,.16),'#7a7e88')}}",
  "else if(t==ROCK){const y=finalH(W,cx,cz);if(rnd()<.5&&i<3){KB&&KB.put('bush',cx,y-.04,cz,hash3(cx,cz,1)*6.28,1.25);"+FB+".add(GEO.ico,m4(cx,y+.3,cz,rnd(),rnd()*3,0,.45,.36,.45),i==2?'#3a6a52':'#3f8a32');if(i<2)for(let k=0;k<5;k++){const a=rnd()*6.28;"+FB+".add(GEO.sph,m4(cx+Math.cos(a)*.32,y+.3+rnd()*.25,cz+Math.sin(a)*.32,0,0,0,.06),rnd()<.5?'#e8385a':'#5a6aff',0)}}\n      else{if(KB){KB.put(kitRock(cx,cz),cx,y-.14,cz,hash3(cx,cz,3)*6.28,.84,.8,.95);KB.put(kitRock(cz,cx),cx+.3,y-.08,cz+.2,hash3(cz,cx,3)*6.28,.32,.43,.4)}"+FB+".add(GEO.dode,m4(cx,y+.12,cz,rnd(),rnd()*3,rnd(),.42,.3,.38),i==3?'#3a3030':i==4?'#3a3458':'#8a8e98');"+FB+".add(GEO.dode,m4(cx+.3,y+.05,cz+.2,rnd(),rnd(),0,.16),'#7a7e88')}}")
# grass: Blender tufts (two per tile), random draws kept in the same order
R("else Bs.add(GEO.cone3,m4(gx,gy+.1,gz,rnd()*.3-.15,rnd()*3,rnd()*.3-.15,.04,.22+rnd()*.12,.04),rnd()<.5?mix(C.g1,'#ffffff',.15):dk(C.g1,.12))}",
  "else{const a1=rnd()*.3-.15,a2=rnd()*3,a3=rnd()*.3-.15,hh=.22+rnd()*.12,lt=rnd()<.5,cc=lt?mix(C.g1,'#ffffff',.15):dk(C.g1,.12);if(KB){if(k<2)KB.put('tuft',gx,gy-.01,gz,a2,.75+hh*1.5,null,null,lt?'#ffffff':'#d2dcc6');KB.fbs.add(GEO.cone3,m4(gx,gy+.1,gz,a1,a2,a3,.04,hh,.04),cc)}else Bs.add(GEO.cone3,m4(gx,gy+.1,gz,a1,a2,a3,.04,hh,.04),cc)}}")
# flowers
R("Bs.add(GEO.cyl,m4(fx,fy+.09,fz,0,0,0,.015,.18,.015),'#3f8a2a');Bs.add(GEO.sph,m4(fx,fy+.2,fz,0,0,0,.06),['#ffffff','#ffd23f','#ff7aa8','#8ab8ff'][rnd()*4|0],0)}",
  "{const fc=['#ffffff','#ffd23f','#ff7aa8','#8ab8ff'][rnd()*4|0],BF=KB?KB.fbs:Bs;if(KB){const a=hash3(fx,fz,4)*6.28,sc=.7+hash3(fz,fx,5)*.3;KB.put('flower_stem',fx,fy-.01,fz,a,sc);KB.put('flower_head',fx,fy-.01,fz,a,sc,null,null,fc)}BF.add(GEO.cyl,m4(fx,fy+.09,fz,0,0,0,.015,.18,.015),'#3f8a2a');BF.add(GEO.sph,m4(fx,fy+.2,fz,0,0,0,.06),fc,0)}}")
# barrels beside the houses
R("const bx=hs.x-.45,bz=hs.y+2.55;B.add(GEO.cyl,m4(bx,.55+.3,bz,0,0,0,.24,.6,.24),'#8a5028');B.add(GEO.cyl,m4(bx,.55+.48,bz,0,0,0,.25,.05,.25),'#3a3a3a',0);B.add(GEO.cyl,m4(bx,.55+.14,bz,0,0,0,.25,.05,.25),'#3a3a3a',0);",
  "const bx=hs.x-.45,bz=hs.y+2.55;KB&&KB.put('barrel',bx,.55,bz,hash3(bx,bz,6)*6.28,1);"+FB+".add(GEO.cyl,m4(bx,.55+.3,bz,0,0,0,.24,.6,.24),'#8a5028');"+FB+".add(GEO.cyl,m4(bx,.55+.48,bz,0,0,0,.25,.05,.25),'#3a3a3a',0);"+FB+".add(GEO.cyl,m4(bx,.55+.14,bz,0,0,0,.25,.05,.25),'#3a3a3a',0);")
# dock: one Blender tile per square, planks turned across the walking direction
R("if(W.get(x,z)==DOCK){const d=mesh(new T3.BoxGeometry(1,.12,1.02),deckM,true,true);d.position.set(x+.5,.45,z+.5);grp.add(d);\n    for(const sx of[.06,.94])B.add(GEO.cyl,m4(x+sx,-.4,z+.5,0,0,0,.07,1.7,.07),'#5a3418')}",
  "if(W.get(x,z)==DOCK){const d=mesh(new T3.BoxGeometry(1,.12,1.02),deckM,true,true);d.position.set(x+.5,.45,z+.5);if(KB){KB.fbm.push(d);KB.put('dock',x+.5,.46,z+.5,(W.get(x-1,z)==DOCK||W.get(x+1,z)==DOCK)?Math.PI/2:0,1,1,1.02)}else grp.add(d);\n    for(const sx of[.06,.94])"+FB+".add(GEO.cyl,m4(x+sx,-.4,z+.5,0,0,0,.07,1.7,.07),'#5a3418')}")
# shore boulders ring
R("B.add(GEO.dode,m4(x+ox,-.12+sz*.32,z+oz,rk()*3,rk()*3,rk()*3,sz,sz*(.6+rk()*.3),sz*(.8+rk()*.3)),rk()<.5?RC:dk(RC,.1),.1)}}",
  "{const r1=rk()*3,r2=rk()*3,r3=rk()*3,sy=sz*(.6+rk()*.3),s3=sz*(.8+rk()*.3),cc=rk()<.5?RC:dk(RC,.1);if(KB)KB.put(kitRock(x+ox,z+oz),x+ox,-.12+sz*.32-sy+.12*sy,z+oz,r2,sz*2,sy*2.67,s3*2.5);"+FB+".add(GEO.dode,m4(x+ox,-.12+sz*.32,z+oz,r1,r2,r3,sz,sy,s3),cc,.1)}}}")
# scattered land boulders
R("for(const p of landSpots(W,5,i*7+3,6)){const sz=.4+p.R()*.4;B.add(GEO.dode,m4(p.x,p.y+sz*.2,p.z,p.R()*3,p.R()*3,0,sz,sz*.7,sz*.9),RC,.1);B.add(GEO.dode,m4(p.x+sz*.8,p.y+.05,p.z+sz*.3,p.R()*3,p.R()*3,0,sz*.45),dk(RC,.12),.1);",
  "for(const p of landSpots(W,5,i*7+3,6)){const sz=.4+p.R()*.4;if(KB){KB.put(kitRock(p.x,p.z),p.x,p.y+sz*.2-sz*.62,p.z,hash3(p.x,p.z,7)*6.28,sz*2,sz*1.87,sz*2.25);KB.put(kitRock(p.z,p.x),p.x+sz*.8,p.y+.05-sz*.4,p.z+sz*.3,hash3(p.z,p.x,7)*6.28,sz*.9,sz*1.2,sz*1.1)}"+FB+".add(GEO.dode,m4(p.x,p.y+sz*.2,p.z,p.R()*3,p.R()*3,0,sz,sz*.7,sz*.9),RC,.1);"+FB+".add(GEO.dode,m4(p.x+sz*.8,p.y+.05,p.z+sz*.3,p.R()*3,p.R()*3,0,sz*.45),dk(RC,.12),.1);")
# terrain: per-vertex grass/sand/path weights + detail material
R("const p=g.attributes.position,col=new Float32Array(p.count*3),c=new T3.Color(),c2=new T3.Color();","const p=g.attributes.position,col=new Float32Array(p.count*3),tw=new Float32Array(p.count*3),c=new T3.Color(),c2=new T3.Color();")
R("else c.set(C.sand).lerp(c2.set(ENV[W.i].wc),Math.min(1,-y/1.4)*.75);col.set([c.r,c.g,c.b],k*3)}","else c.set(C.sand).lerp(c2.set(ENV[W.i].wc),Math.min(1,-y/1.4)*.75);col.set([c.r,c.g,c.b],k*3);{const q=(y-.3)/.14;tw.set(y>.44?[1-pw,0,pw]:y>.3?[(1-pw*.6)*q,(1-pw*.6)*(1-q),pw*.6]:[0,1,0],k*3)}}")
R("g.setAttribute('color',new T3.BufferAttribute(col,3));const f=g.toNonIndexed()","g.setAttribute('color',new T3.BufferAttribute(col,3));g.setAttribute('tw',new T3.BufferAttribute(tw,3));const f=g.toNonIndexed()")
R("f.computeVertexNormals();return mesh(f,new T3.MeshPhongMaterial({vertexColors:true,shininess:4,specular:0x0a0a0a}),false,true)}","f.computeVertexNormals();return mesh(f,terrMat(),false,true)}")
# water ripple normals
R("hb:{value:new T3.Vector4(-64,-64,128,128)},night:{value:0}}","hb:{value:new T3.Vector4(-64,-64,128,128)},night:{value:0},wN:{value:null},wk:{value:0}}")
R("uniform float t,amp,op,night,lava;uniform vec3 col,sky,sunD,sunC;uniform sampler2D hm;","uniform float t,amp,op,night,lava,wk;uniform vec3 col,sky,sunD,sunC;uniform sampler2D hm,wN;")
R("*.045));\n  vec3 V=normalize(cameraPosition-vW);","*.045));\n  if(wk>0.){vec2 r1=texture2D(wN,vW.xz*.09+vec2(t*.011,t*.007)).xy*2.-1.,r2=texture2D(wN,vW.xz*.21-vec2(t*.009,-t*.013)).xy*2.-1.;vec2 pn=(r1+r2)*.5*wk;n=normalize(n+vec3(pn.x,0.,pn.y)*.4);}\n  vec3 V=normalize(cameraPosition-vW);")
# dock lamp post
R("const lx=W.boat.x+.92,lz=W.boat.y-.92;B.add(GEO.cyl,m4(lx,.95,lz,0,0,0,.05,1.0,.05),'#3a2a1a');","const lx=W.boat.x+.92,lz=W.boat.y-.92;KB&&KB.put('lamppost',lx,0,lz,.4,1);"+FB+".add(GEO.cyl,m4(lx,.95,lz,0,0,0,.05,1.0,.05),'#3a2a1a');")
# lighthouse body from Blender; gem sockets, lamp, glass, halo and beam stay interactive
R("grp.add(g);(W.occ||(W.occ=[])).push(g);W.props.push({x:sp.x,z:sp.z,r:1.55});W.lant=","landSwap('lighthouse',g,[m,rail,roof,fin],new T3.Vector3(0,y,0));grp.add(g);(W.occ||(W.occ=[])).push(g);W.props.push({x:sp.x,z:sp.z,r:1.55});W.lant=")
# ancient blossom tree
R("B.add(GEO.trunk,m4(sp.x,3.4,sp.z,0,.4,.05,.9,6,.9),'#5a3a2a');for(let k=0;k<4;k++){const a=k*1.57+.3;B.add(GEO.trunk,m4d(","const BT=new Batch();BT.add(GEO.trunk,m4(sp.x,3.4,sp.z,0,.4,.05,.9,6,.9),'#5a3a2a');for(let k=0;k<4;k++){const a=k*1.57+.3;BT.add(GEO.trunk,m4d(")
R("tg.add(tm);grp.add(tg);sp.g=tg}","tg.add(tm);grp.add(tg);sp.g=tg;landSwap('bigcanopy',tg,[tm],new T3.Vector3(0,-3,0));const bt=BT.build(VCM,true,true);grp.add(bt);const tk=new T3.Group();tk.position.set(sp.x,0,sp.z);grp.add(tk);landSwap('bigtrunk',tk,[bt],new T3.Vector3(0,.45,0))}")
# Batch learns texture coordinates (only used by townsfolk batches once the Blender body kit is loaded)
R("this.c.push(c.r*f,c.g*f,c.b*f)}}","this.c.push(c.r*f,c.g*f,c.b*f)}if(this.uv){const ua=g.userData.kit?g.attributes.uv.array:null,nv=a.length/3;for(let i=0;i<nv;i++){if(ua)this.t.push(ua[2*i],ua[2*i+1]);else this.t.push(this.uv[0],this.uv[1])}}}")
R("g.setAttribute('color',new T3.Float32BufferAttribute(this.c,3));return mesh(g,mt,cs,rs)}}","g.setAttribute('color',new T3.Float32BufferAttribute(this.c,3));if(this.uv)g.setAttribute('uv',new T3.Float32BufferAttribute(this.t,2));return mesh(g,mt,cs,rs)}}")
# makeChar (townsfolk only, not the hero): textured batches and Blender body shapes
_i=s.find('function makeChar(L){');_h=s[:_i];_t=s[_i:]
for _a,_b in [("g.userData.B=new Batch();parts.push(g);return g};","g.userData.B=new Batch();if(CK){g.userData.B.uv=CK.wuv;g.userData.B.t=[]}parts.push(g);return g};"),
  ("g.userData.B.add(geo,m4(","g.userData.B.add(CK?ckGeo(geo,c===L.skin):geo,m4("),
  ("const m=g.userData.B.build(CHM,true,false);","const m=g.userData.B.build(CK?CK.mat:CHM,true,false);")]:
    assert _t.count(_a)>=1,_a;_t=_t.replace(_a,_b,1)
s=_h+_t
# Marla's stripes sit a hair further out so the Blender torso's cloth folds can't poke through
R("r*1.14+.004,.034,r*.76+.004","r*1.14+.008,.034,r*.76+.008")
# ---- Neon Reef (Phase 5): shoreline coral lumps, beach starfish, giant shallows corals and giant clams go to the reef kit ----
R("W.obs.push({x:bx,z:bz,r:.85});B.add(rr()<.5?GEO.ico:GEO.cone,m4(bx,-.6,bz,0,rr()*3,0,.25+rr()*.3,.4+rr()*.5,.25+rr()*.3),['#ff7a9a','#ffb03a','#b87aff','#ff5a5a'][k%4])}",
  "W.obs.push({x:bx,z:bz,r:.85});{const q=rr()<.5,ry=rr()*3,a1=.25+rr()*.3,a2=.4+rr()*.5,a3=.25+rr()*.3,cc=['#ff7a9a','#ffb03a','#b87aff','#ff5a5a'][k%4];if(KB)KB.put('coral_rock',bx,-.6-a2*.7,bz,ry,a1*2.3,a2*2.2,a3*2.3,cc);"+FB+".add(q?GEO.ico:GEO.cone,m4(bx,-.6,bz,0,ry,0,a1,a2,a3),cc)}}")
R("B.add(GEO.cone4,m4(x,y+.15,z,Math.PI/2,a,0,.45,.6,.2),'#ffc8b0');B.add(GEO.sph,m4(x,y+.15,z-.0,0,0,0,.14),'#ff9a80')}}",
  "KB&&KB.put('starfish',x,y-.02,z,a,1.3);"+FB+".add(GEO.cone4,m4(x,y+.15,z,Math.PI/2,a,0,.45,.6,.2),'#ffc8b0');"+FB+".add(GEO.sph,m4(x,y+.15,z-.0,0,0,0,.14),'#ff9a80')}}")
R("const c=hue[sp.R()*4|0],H=1.8+sp.R()*2.4;B.add(GEO.trunk,m4(sp.x,H*.35-.6,sp.z,0,0,0,.35,H*.7+.6,.35),c[0]);",
  "const c=hue[sp.R()*4|0],H=1.8+sp.R()*2.4;if(KB){const sc=1.2+H*.6,ry=hash3(sp.x,sp.z,13)*6.28,n=hash3(sp.z,sp.x,13)<.5?'coral_a':'coral_b';KB.put(n,sp.x,-.6,sp.z,ry,sc,null,null,c[0]);KB.put(n+'_tips',sp.x,-.6,sp.z,ry,sc,null,null,c[1])}"+FB+".add(GEO.trunk,m4(sp.x,H*.35-.6,sp.z,0,0,0,.35,H*.7+.6,.35),c[0]);")
R("        B.add(GEO.cyl,m4d(sp.x+dx*L*.5,by+dy*L*.5,sp.z+dz*L*.5,dx,dy,dz,.15,L,.15),c[0]);E.add(GEO.sph,m4(sp.x+dx*L,by+dy*L,sp.z+dz*L,0,0,0,.24),c[1])}",
  "        "+FB+".add(GEO.cyl,m4d(sp.x+dx*L*.5,by+dy*L*.5,sp.z+dz*L*.5,dx,dy,dz,.15,L,.15),c[0]);(KB?KB.fbe:E).add(GEO.sph,m4(sp.x+dx*L,by+dy*L,sp.z+dz*L,0,0,0,.24),c[1])}")
R("B.add(GEO.hemi,m4(sp.x,-.15,sp.z,.25,sp.R()*3,0,1.1,.5,.9),'#f4d8e8');B.add(GEO.hemi,m4(sp.x,.05,sp.z-.1,-.9,0,0,1.05,.45,.85),'#ffc8dc');",
  "{const ry=sp.R()*3;KB&&KB.put('clam',sp.x,.02,sp.z,ry,1.05);"+FB+".add(GEO.hemi,m4(sp.x,-.15,sp.z,.25,ry,0,1.1,.5,.9),'#f4d8e8');"+FB+".add(GEO.hemi,m4(sp.x,.05,sp.z-.1,-.9,0,0,1.05,.45,.85),'#ffc8dc')}")
# ---- Crystal Peaks (Phase 5): the towering crystal spires out in the water use the frost kit's crystal clusters ----
R("if(i==2){const Cr=new Batch();for(const sp of ringSpots(W,7,22,38,2,71)){const n=3+(sp.R()*3|0);",
  "if(i==2){const Cr=new Batch();for(const sp of ringSpots(W,7,22,38,2,71)){const n=3+(sp.R()*3|0);if(KB){const sc=4.6+hash3(sp.x,sp.z,15)*2.4,ry=hash3(sp.z,sp.x,15)*6.28,nm=hash3(sp.x,sp.z,16)<.5?'crys_a':'crys_b',cc=hash3(sp.z,sp.x,16)<.5?['#9ad8ff','#e8f8ff']:['#c8b0ff','#f0e8ff'];KB.put(nm,sp.x,-1.4,sp.z,ry,sc,null,null,cc[0]);KB.put(nm+'_core',sp.x,-1.4,sp.z,ry,sc,null,null,cc[1]);KB.put(nm+'_base',sp.x,-1.4,sp.z,ry,sc)}")
R("      Cr.add(GEO.crys,m4d(sp.x+dx*L*.45,dy*L*.45-1,sp.z+dz*L*.45,dx,dy,dz,w,L,w),k%2?'#9ad8ff':'#c8b0ff',0);E.add(GEO.crys,",
  "      (KB?KB.fbc:Cr).add(GEO.crys,m4d(sp.x+dx*L*.45,dy*L*.45-1,sp.z+dz*L*.45,dx,dy,dz,w,L,w),k%2?'#9ad8ff':'#c8b0ff',0);(KB?KB.fbe:E).add(GEO.crys,")
R("      W.obs.push({x:sp.x,z:sp.z,r:2.2})}const cm=Cr.build(VCC,true,false);cm.renderOrder=2;grp.add(cm)}",
  "      W.obs.push({x:sp.x,z:sp.z,r:2.2})}if(Cr.p.length){const cm=Cr.build(VCC,true,false);cm.renderOrder=2;grp.add(cm)}}")
# ---- Inferno Atoll / Cinder Sea (Phase 5): obsidian shards, lava pool rims and the volcano go to the ash kit ----
R("B.add(GEO.cyl,m4(x+.5,y-.02,z+.5,0,0,0,.62,.08,.62),'#1a1416');E.add(GEO.cyl,m4(x+.5,y+.03,z+.5,0,0,0,.5,.02,.5),'#ff5a12');",
  "KB&&KB.put('lavarim',x+.5,y-.05,z+.5,hash3(x,z,19)*6.28,1);"+FB+".add(GEO.cyl,m4(x+.5,y-.02,z+.5,0,0,0,.62,.08,.62),'#1a1416');E.add(GEO.cyl,m4(x+.5,y+.03,z+.5,0,0,0,.5,.02,.5),'#ff5a12');",2)
R("B.add(GEO.crys,m4d(x,y+.35,z,Math.sin(a)*.3,1,Math.cos(a)*.3,.16,.8,.16),'#1a1420',0);",
  "if(KB)obsPut(x,y-.05,z,a,.75,.85);"+FB+".add(GEO.crys,m4d(x,y+.35,z,Math.sin(a)*.3,1,Math.cos(a)*.3,.16,.8,.16),'#1a1420',0);")
R("B.add(GEO.crys,m4d(sp.x,h*.45-.3,sp.z,Math.sin(a)*.25,1,Math.cos(a)*.25,.55,h,.55),'#120e16',0);E.add(GEO.crys,m4d(sp.x,h*.45-.25,sp.z,Math.sin(a)*.25,1,Math.cos(a)*.25,.18,h*.9,.18),'#ff6a1a',0);",
  "if(KB)obsPut(sp.x,-.5,sp.z,a,2.6,h*1.05);"+FB+".add(GEO.crys,m4d(sp.x,h*.45-.3,sp.z,Math.sin(a)*.25,1,Math.cos(a)*.25,.55,h,.55),'#120e16',0);(KB?KB.fbe:E).add(GEO.crys,m4d(sp.x,h*.45-.25,sp.z,Math.sin(a)*.25,1,Math.cos(a)*.25,.18,h*.9,.18),'#ff6a1a',0);")
R("B.add(GEO.crys,m4(sx2,h/2-1,sz2,(rr()-.5)*.2,rr()*3,(rr()-.5)*.2,w,h,w),'#14101a',.02);if(rr()<.6)E.add(GEO.box,m4(sx2,h*.25-1,sz2,0,rr()*3,0,w*.35,h*.45,w*1.02),'#ff6a1a',0);",
  "{const r1=(rr()-.5)*.2,r2=rr()*3,r3=(rr()-.5)*.2;if(KB)obsPut(sx2,-1.2,sz2,r2,w*4,h*1.1);"+FB+".add(GEO.crys,m4(sx2,h/2-1,sz2,r1,r2,r3,w,h,w),'#14101a',.02);if(rr()<.6){const r4=rr()*3;(KB?KB.fbe:E).add(GEO.box,m4(sx2,h*.25-1,sz2,0,r4,0,w*.35,h*.45,w*1.02),'#ff6a1a',0)}}")
R("const lip=mesh(UPG.jag(new T3.CylinderGeometry(3.9,3.4,1.2,40,1,true),.05,9),mat('#3a2626'));lip.position.set(vx,top+.4,vz);grp.add(lip);",
  "const lip=mesh(UPG.jag(new T3.CylinderGeometry(3.9,3.4,1.2,40,1,true),.05,9),mat('#3a2626'));lip.position.set(vx,top+.4,vz);grp.add(lip);glbSwap('ashland','volcano',grp,[cone,lip],new T3.Vector3(vx,0,vz));")
# ---- Shroomlight Hollow (Phase 5): giant mushroom stems ----
R("const st=mesh(new T3.CylinderGeometry(cr*.16,cr*.24,h,14),mat('#e6dcff'));st.position.y=h/2;g.add(st);addOutline(st,.05);",
  "const st=mesh(new T3.CylinderGeometry(cr*.16,cr*.24,h,14),mat('#e6dcff'));st.position.y=h/2;g.add(st);addOutline(st,.05);shroomStem(g,st,h,cr);")
# ---- Verdant Tangle (Phase 5): giant shoreline trees, ferns, glowing jungle blooms and moss mounds ----
R("      B.add(GEO.trunk,m4(bx,h/2-1.5,bz,0,rr()*3,0,w,h,w),'#4a3a28');for(let r=0;r<5;r++)",
  "      if(KB){const sxz=2.6+w*1.6;KB.put(hash3(bx,bz,23)<.5?'jungle_a':'jungle_b',bx,-1.5,bz,hash3(bz,bx,23)*6.28,sxz,h/3,sxz)}"+FB+".add(GEO.trunk,m4(bx,h/2-1.5,bz,0,rr()*3,0,w,h,w),'#4a3a28');for(let r=0;r<5;r++)")
R("B.add(GEO.trunk,m4(bx+Math.cos(ra)*w*.9,-.6,bz+Math.sin(ra)*w*.9,Math.sin(ra)*.6,0,-Math.cos(ra)*.6,w*.28,2.2,w*.28),'#3e3022')}",
  FB+".add(GEO.trunk,m4(bx+Math.cos(ra)*w*.9,-.6,bz+Math.sin(ra)*w*.9,Math.sin(ra)*.6,0,-Math.cos(ra)*.6,w*.28,2.2,w*.28),'#3e3022')}")
R("B.add(GEO.ico,m4(bx+Math.cos(ca)*cd,h-1.2+rr()*1.4,bz+Math.sin(ca)*cd,rr(),rr()*3,0,2.1-c*.2,1.1,2.1-c*.2),['#2a7a26','#358a2c','#226a22','#3f9a34'][c%4])}",
  FB+".add(GEO.ico,m4(bx+Math.cos(ca)*cd,h-1.2+rr()*1.4,bz+Math.sin(ca)*cd,rr(),rr()*3,0,2.1-c*.2,1.1,2.1-c*.2),['#2a7a26','#358a2c','#226a22','#3f9a34'][c%4])}")
R("B.add(GEO.cyl,m4(bx+Math.cos(va)*vd,h-1.6-l/2,bz+Math.sin(va)*vd,0,0,0,.05,l,.05),'#2f6a22',0)}",
  FB+".add(GEO.cyl,m4(bx+Math.cos(va)*vd,h-1.6-l/2,bz+Math.sin(va)*vd,0,0,0,.05,l,.05),'#2f6a22',0)}")
R("      if(k<.4){for(let f=0;f<5;f++){const fa=f*1.26+rl();B.add(GEO.cone,",
  "      if(k<.4){KB&&KB.put('fern',px,y-.02,pz,hash3(px,pz,24)*6.28,1.1);for(let f=0;f<5;f++){const fa=f*1.26+rl();"+FB+".add(GEO.cone,")
R("else if(k<.62){const fc=['#ff3a6a','#ffb020','#c84aff','#ff6a2a'][rl()*4|0];B.add(GEO.cyl,m4(px,y+.2,pz,0,0,0,.025,.4,.025),'#2f7a24',0);for(let f=0;f<5;f++){const fa=f*1.26;E.add(GEO.sph,m4(px+Math.cos(fa)*.12,y+.42,pz+Math.sin(fa)*.12,0,0,0,.08,.04,.08),fc,.03)}E.add(GEO.sph,m4(px,y+.44,pz,0,0,0,.05),'#ffe066',0)}",
  "else if(k<.62){const fc=['#ff3a6a','#ffb020','#c84aff','#ff6a2a'][rl()*4|0],EE=KB?KB.fbe:E;if(KB){const ry=hash3(px,pz,25)*6.28;KB.put('jflower',px,y-.01,pz,ry,1);KB.put('jflower_tips',px,y-.01,pz,ry,1,null,null,fc)}"+FB+".add(GEO.cyl,m4(px,y+.2,pz,0,0,0,.025,.4,.025),'#2f7a24',0);for(let f=0;f<5;f++){const fa=f*1.26;EE.add(GEO.sph,m4(px+Math.cos(fa)*.12,y+.42,pz+Math.sin(fa)*.12,0,0,0,.08,.04,.08),fc,.03)}EE.add(GEO.sph,m4(px,y+.44,pz,0,0,0,.05),'#ffe066',0)}")
R("else if(k<.75){B.add(GEO.sph,m4(px,y+.1,pz,0,0,0,.3,.14,.3),'#2a6a22');B.add(GEO.sph,m4(px+.1,y+.2,pz,0,0,0,.18,.12,.18),'#3f8a2c')}",
  "else if(k<.75){KB&&KB.put('mound',px,y-.02,pz,hash3(px,pz,26)*6.28,1.1);"+FB+".add(GEO.sph,m4(px,y+.1,pz,0,0,0,.3,.14,.3),'#2a6a22');"+FB+".add(GEO.sph,m4(px+.1,y+.2,pz,0,0,0,.18,.12,.18),'#3f8a2c')}")
# ---- Cinder Sea (Phase 5): its volcano is the Blender volcano, squashed so its slope meets that island's lava falls ----
R("if(i==6){const vx=I.cx-15,vz=I.cy-19;B.add(GEO.cone,m4(vx,2,vz,0,0,0,11,11,11),'#241c1e');B.add(GEO.cone,m4(vx,6.3,vz,0,1,0,4,2.6,4),'#2e2426');",
  "if(i==6){const vx=I.cx-15,vz=I.cy-19;"+FB+".add(GEO.cone,m4(vx,2,vz,0,0,0,11,11,11),'#241c1e');"+FB+".add(GEO.cone,m4(vx,6.3,vz,0,1,0,4,2.6,4),'#2e2426');if(KB)glbSwap('ashland','volcano_c',grp,[],new T3.Vector3(vx,0,vz));")
# ---- touch: camera drag follows only the finger that started it (the joystick finger no longer swings the view) ----
R("if(started)drag={x:e.clientX,y:e.clientY};","if(started)drag={x:e.clientX,y:e.clientY,id:e.pointerId};")
R("addEventListener('pointermove',e=>{if(!drag)return;CAM.yaw-=","addEventListener('pointermove',e=>{if(!drag||(drag.id!=null&&e.pointerId!==drag.id))return;CAM.yaw-=")
R("addEventListener('pointerup',()=>{drag=null;mouseHold=false});","addEventListener('pointerup',e=>{if(!drag||drag.id==null||e.pointerId===drag.id)drag=null;mouseHold=false});addEventListener('pointercancel',e=>{if(drag&&e.pointerId===drag.id)drag=null});")
# ---- dev mode (?dev): its own save slot, so testing never touches a real save ----
R("const KEY='reel-fortune-3d-v1-preview';","const DEV=/[?&]dev\\b/.test(location.search),KEY='reel-fortune-3d-v1-preview'+(DEV?'-dev':'');")
