# ================= v14 polish (Nate's 12-item list) =================
R("/* ================= STORY ENGINE: quest types for the Starfall Ark story",open('/home/claude/mob/polish14.js').read()+"\n/* ================= STORY ENGINE: quest types for the Starfall Ark story")
# fewer obstacles: about 40% of the loose rock/bush tiles stay (same random sequence, so everything else on the island is unchanged)
R("if(r<.1&&get(x,y-1)!=HOUSE)set(x,y,TREE);else if(r<.12)set(x,y,ROCK)}","if(r<.1&&get(x,y-1)!=HOUSE)set(x,y,TREE);else if(r<.12&&((x*7919+y*104729+i*31)%10)<4)set(x,y,ROCK)}")
# fewer big land boulders: 3 per island instead of 5
R("for(const p of landSpots(W,5,i*7+3,6)){","for(const p of landSpots(W,3,i*7+3,6)){")
# action button label for Brian
R("ichest:'Open',iwater:'Cast',shore:'Dock',call:'Call',","ichest:'Open',iwater:'Cast',shore:'Dock',call:'Call',brian:'Shoo!',")
# casino: the high-tech slot machine replaces the plain reel row (slotHTML in polish14.js)
_a="<h3>Reel Deal slots</h3><div class=slot>";_e="boots pay nothing</span></div></div>";assert s.count(_a)==1
_i=s.index(_a);_j=s.index(_e,_i)+len(_e);s=s[:_i]+"${slotHTML()}"+s[_j:]
# dock lantern: its glow sits inside the new hanging lantern on the tall post
R("E.add(GEO.box,m4(lx,1.5,lz,0,.4,0,.18,.22,.18),'#ffd98a');","E.add(GEO.box,m4(lx+Math.cos(.4)*.42,1.85,lz-Math.sin(.4)*.42,0,.4,0,.17,.25,.17),'#ffd98a');")
# ---- music: the world reacts more gently (less sky tint, light pulse, wave pump, flashes and camera kick) ----
R("_c1.set(E.top).lerp(_c2.set(E.hype),hot*.5+b*hot*.25);skyMat.uniforms.top.value.copy(_c1);_c1.set(E.bot).lerp(_c2.set(E.hype),hot*.2+fxDrop*.35);",
  "_c1.set(E.top).lerp(_c2.set(E.hype),hot*.16+b*hot*.05);skyMat.uniforms.top.value.copy(_c1);_c1.set(E.bot).lerp(_c2.set(E.hype),hot*.07+fxDrop*.1);")
R("hemi.intensity=E.hi*(1+b*.45*I+fxDrop*.5+G.boltF*1.2);sun.intensity=E.si*(1+b*.2*I);WAMP=1+I*1.6+b*.8*I;VCB.color.setScalar(1+I*.35+b*.9*I);",
  "hemi.intensity=E.hi*(1+b*.08*I+fxDrop*.1+G.boltF*.3);sun.intensity=E.si*(1+b*.03*I);WAMP=1+I*.5+b*.12*I;VCB.color.setScalar(1+I*.12+b*.22*I);")
R("camera.fov=BASEFOV-b*2.2*hot+fxDrop*4;","camera.fov=BASEFOV+fxDrop*.5;")
R("m.material.opacity=hot*(.1+.3*b)*(k%2?1:.7)+fxDrop*.35;m.scale.set(1+b*.6,1,1+b*.6);m.rotation.y+=dt*(.5+hot)",
  "m.material.opacity=hot*(.025+.06*b)*(k%2?1:.7)+fxDrop*.06;m.scale.set(1+b*.12,1,1+b*.12);m.rotation.y+=dt*(.15+hot*.25)")
R("auroraMat.uniforms.t.value=clockT*(1+hot*2);","auroraMat.uniforms.t.value=clockT*(1+hot*.5);")
R("(k+Math.floor(clockT*(4+I*10)))%3","(k+Math.floor(clockT*(1.5+I*2.5)))%3")
R("G.boltF>0?G.boltF*.35:Math.min(.34,(b*.2+fxDrop*.3)*hot);","G.boltF>0?G.boltF*.1:Math.min(.06,(b*.025+fxDrop*.05)*hot);")
