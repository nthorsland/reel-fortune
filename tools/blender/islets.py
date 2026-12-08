# Islets (polish 14): the little loot islands around each main island, rebuilt in Blender.
# ilt_base_<i>: radius-1 islet for island i (rock skirt, sand rim, top), the game stretches it to each islet's radius and lobes.
#   Heights match the game's walk height: top .54 inside 0.73 of the radius, sloping to the .43 sand rim by 0.8, rim to 1.0, rock below.
# ilt_prop_<i> (+ _glow): the islet's centrepiece. ilt_chest: the loot chest (body + lid + gold bands in one piece).
import sys, math, random
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh, mathutils
from kit import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/islets.glb'
RES=int(args[1]) if len(args)>1 else 2048
reset(12)
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def hx(h):h=h.lstrip('#');return [int(h[i:i+2],16)/255 for i in(0,2,4)]
def mixh(a,b,t):A,B=hx(a),hx(b);return '#'+''.join('%02x'%round((A[i]+(B[i]-A[i])*t)*255) for i in range(3))
ILC=[('#6cc04a','#ecd39a','#8a7a6a'),('#ecd29a','#e2b880','#b87a62'),('#f4f8ff','#cfe6ff','#7a8aa0'),('#3a2c2c','#5a4242','#1a1416'),('#2e2458','#4a3a80','#16102a'),('#3f8f2c','#c8b878','#4a4a3a'),('#2e2729','#5a4a44','#140e10')]
def m_rock(name,c):
    m,N,L,bs=new_mat(name);oc0=coord(N)
    e=voronoi(N,L,oc0,2.4,'DISTANCE_TO_EDGE');v=voronoi(N,L,oc0,2.4)
    cr=ramp(N,[(0,lin(mixh(c,'#000000',.18))),(.5,lin(c)),(1,lin(mixh(c,'#ffffff',.12)))]);L.new(v.outputs['Color'],cr.inputs['Fac'])
    ed=ramp(N,[(0,(.55,.55,.6,1)),(.04,(1,1,1,1))]);L.new(e.outputs['Distance'],ed.inputs['Fac'])
    col=mix(N,L,cr.outputs['Color'],ed.outputs['Color'],.8,'MULTIPLY')
    st=N.new('ShaderNodeTexWave');st.bands_direction='Z';st.inputs['Scale'].default_value=3;st.inputs['Distortion'].default_value=4;L.new(oc0,st.inputs['Vector'])
    sr=ramp(N,[(.3,(.88,.88,.88,1)),(.7,(1.05,1.05,1.05,1))]);L.new(st.outputs['Fac'],sr.inputs['Fac']);col=mix(N,L,col,sr.outputs['Color'],1.0,'MULTIPLY')
    cl=N.new('ShaderNodeMath');cl.operation='MINIMUM';cl.inputs[1].default_value=.06;L.new(e.outputs['Distance'],cl.inputs[0])
    layers(N,L,col,bs,rough=.85,dirt=.5,wear=.35,ao_dist=.3,hdark=None,bump=cl.outputs[0],bump_str=.7,bump_dist=.03);return m
def m_ground(name,c,blades=True):
    m,N,L,bs=new_mat(name);oc=coord(N)
    n=noise(N,L,oc,6,4);r=ramp(N,[(.3,lin(mixh(c,'#000000',.15))),(.7,lin(mixh(c,'#ffffff',.08)))]);L.new(n.outputs['Fac'],r.inputs['Fac'])
    col=r.outputs['Color'];bump=n.outputs['Fac']
    if blades:
        mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(60,60,6);L.new(oc,mp.inputs['Vector'])
        g=noise(N,L,mp.outputs['Vector'],3,6);gr=ramp(N,[(.35,(.8,.8,.8,1)),(.65,(1.1,1.1,1.1,1))]);L.new(g.outputs['Fac'],gr.inputs['Fac']);col=mix(N,L,col,gr.outputs['Color'],1.0,'MULTIPLY');bump=g.outputs['Fac']
    layers(N,L,col,bs,rough=.9,dirt=.4,wear=0,ao_dist=.2,hdark=None,bump=bump,bump_str=.35);return m
def m_flat(name,hexc,rough=.5,metal=0):
    m,N,L,bs=new_mat(name);layers(N,L,lin(hexc),bs,rough=rough,dirt=.35,wear=.2,vary=.05,hdark=None);bs.inputs['Metallic'].default_value=metal;return m
def m_wood(name,c1,c2,scale=4):
    m,N,L,bs=new_mat(name);oc=coord(N)
    w=N.new('ShaderNodeTexWave');w.bands_direction='Z';w.inputs['Scale'].default_value=scale;w.inputs['Distortion'].default_value=7;w.inputs['Detail'].default_value=4;L.new(oc,w.inputs['Vector'])
    r=ramp(N,[(0,lin(c1)),(1,lin(c2))]);L.new(w.outputs['Fac'],r.inputs['Fac'])
    layers(N,L,r.outputs['Color'],bs,rough=.8,dirt=.5,wear=.3,ao_dist=.1,hdark=None,bump=w.outputs['Fac'],bump_str=.35);return m
GLOWM=m_flat('Glow','#ffffff')
assets=[];slot=[0]
def done(o,name):o.name=name;o.data.name=name;i=slot[0];slot[0]+=1;o.location=(i%6*4,-6-(i//6)*4,0);assets.append(o);print(name,'tris',tri_count(o),flush=True)

PROF=[(0,.56),(.25,.555),(.5,.55),(.7,.545),(.76,.5),(.8,.445),(.9,.43),(.97,.39),(1.0,.3),(1.06,.12),(1.14,-.25),(1.24,-.9),(1.3,-1.9)]
def base(i):
    top,rim,rk=ILC[i];random.seed(i*7+1)
    MT=m_ground('IltTop%d'%i,top,i not in(2,3,6));MR=m_ground('IltRim%d'%i,rim,False);MK=m_rock('IltRock%d'%i,rk)
    bm=bmesh.new();NS=56;rings=[]
    for j,(d,h) in enumerate(PROF):
        ring=[]
        for k in range(NS):
            a=k/NS*2*math.pi;n=(math.sin(a*7+i)*.5+math.sin(a*13+i*2)*.3)*(.03 if d>=1 else .006)
            dd=d*(1+n) if d>0 else 0
            hh=h+(random.uniform(-.06,.06) if d>1.05 else random.uniform(-.004,.004) if d<.75 else 0)
            ring.append(bm.verts.new((math.cos(a)*dd,math.sin(a)*dd,hh)))
            if d==0:break
        rings.append(ring)
    for j in range(len(rings)-1):
        A,B=rings[j],rings[j+1]
        for k in range(NS):
            k2=(k+1)%NS
            if len(A)==1:f=bm.faces.new((A[0],B[k],B[k2]))
            else:f=bm.faces.new((A[k],B[k],B[k2],A[k2]))
            d=PROF[j][0];f.material_index=0 if d<.75 else (1 if d<.99 else 2)
    me=bpy.data.meshes.new('b');bm.normal_update();bm.to_mesh(me);bm.free();o=bpy.data.objects.new('b',me);bpy.context.collection.objects.link(o)
    for m in(MT,MR,MK):o.data.materials.append(m)
    bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.shade_auto_smooth(angle=math.radians(65))
    P=[o]
    for q in range(10):
        a=random.uniform(0,2*math.pi);e=random.uniform(1.18,1.36);sz=random.uniform(.06,.13)
        P.append(blob(sz,(math.cos(a)*e,math.sin(a)*e,.05+sz*.3),(1,.8,.7),2,.35,1.2,i*10+q,MK))
    # small dressing on the rim: pebbles and shells/driftwood
    for q in range(6):
        a=random.uniform(0,2*math.pi);e=random.uniform(.83,.95)
        P.append(blob(.04,(math.cos(a)*e,math.sin(a)*e,.44),(1.3,1,.5),1,.3,1,i*20+q,MK))
    if i in(0,1,5):
        for q in range(14):
            a=random.uniform(0,2*math.pi);e=random.uniform(.1,.68)
            o2=cyl(.012,.07,(math.cos(a)*e,math.sin(a)*e,.585),verts=4,mat=MT,bevel=0,r2=.0);P.append(o2)
    done(join(P,'ilt_base_%d'%i),'ilt_base_%d'%i)

def prop0():
    bark=m_wood('IltBark','#4a2e24','#6a4434',3);bl=m_ground('IltBlossom','#ffb3d1',False)
    t=skin_tree([(0,0,0),(0,0,.7),(.1,0,1.25),(-.25,.05,1.45),(.35,-.05,1.5)],[(0,1),(1,2),(2,3),(2,4)],[.18,.13,.1,.06,.06],bark,1)
    c=[blob(.95,(0,0,1.75),(1,1,.75),3,.3,1,3,bl),blob(.6,(.55,-.2,1.5),(1,1,.8),2,.3,1,5,bl),blob(.5,(-.5,.3,1.55),(1,1,.8),2,.3,1,7,bl)]
    done(join([t]+c,'ilt_prop_0'),'ilt_prop_0')
def prop1():
    bark=m_wood('IltPalm','#8a5a2a','#b8884a',14);fr=m_ground('IltFrond','#4cae60',False)
    P=[];pts=[(0,0,0)];[pts.append((.06*k*k*.12+.02*k,0,k*.24)) for k in range(1,11)]
    P.append(skin_tree(pts,[(k,k+1) for k in range(len(pts)-1)],[.14-k*.006 for k in range(len(pts))],bark,1))
    tx,ty,tz=pts[-1]
    for j in range(7):
        a=j/7*2*math.pi;bmf=[]
        f=[(tx,ty,tz)]+[(tx+math.cos(a)*s*1.2,ty+math.sin(a)*s*1.2,tz+.25*math.sin(s*math.pi*.9)-s*s*.5) for s in(.25,.5,.75,1)]
        P.append(skin_tree(f,[(k,k+1) for k in range(4)],[.08,.16,.18,.12,.03],fr,1))
        for s_ in P[-1:]:s_.scale=(1,1,.35) if False else (1,1,1)
    for k in range(3):P.append(blob(.09,(tx+math.cos(k*2)*.12,ty+math.sin(k*2)*.12,tz-.12),(1,1,1),2,.1,1,k,m_flat('IltCoco','#5a3a1a',.6)))
    done(join(P,'ilt_prop_1'),'ilt_prop_1')
def prism(x,y,h,w,tilt,mat,seed):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=w,depth=h,location=(x,y,h/2));o=active()
    bm=bmesh.new();bm.from_mesh(o.data);top=[v for v in bm.verts if v.co.z>0]
    c=sum((v.co for v in top),mathutils.Vector());c/=len(top);tip=bm.verts.new((c.x,c.y,c.z+w*1.6))
    for f in [f for f in bm.faces if all(v.co.z>0 for v in f.verts) and len(f.verts)==6]:bm.faces.remove(f)
    for k in range(6):
        a=top[k];b=top[(k+1)%6]
    bm.to_mesh(o.data);bm.free()
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='DESELECT');bpy.ops.object.mode_set(mode='OBJECT')
    o.rotation_euler=(tilt[0],tilt[1],seed);o.data.materials.append(mat);return o
def prop2():
    ice=m_flat('IltIce','#bfefff',.15);core=m_flat('IltIceCore','#6ac8ee',.2)
    P=[];random.seed(22)
    for j in range(5):
        h=random.uniform(.9,2.2);w=random.uniform(.13,.24);a=j/5*6.28;d=.0 if j==0 else .3
        bpy.ops.mesh.primitive_cone_add(vertices=6,radius1=w,radius2=w*.75,depth=h,location=(math.cos(a)*d,math.sin(a)*d,h/2));c=active()
        bpy.ops.mesh.primitive_cone_add(vertices=6,radius1=w*.75,radius2=0,depth=w*2.2,location=(math.cos(a)*d,math.sin(a)*d,h+w*1.1));tp=active()
        o=join([c,tp],'cr');o.data.materials.append(ice if j%2==0 else core)
        o.rotation_euler=(math.sin(a)*.35*(d>0),-math.cos(a)*.35*(d>0),random.uniform(0,1));P.append(o)
    P.append(blob(.3,(0,0,.05),(1.3,1.3,.4),2,.3,1,9,m_rock('IltIceRock','#8a9ab0')))
    done(join(P,'ilt_prop_2'),'ilt_prop_2')
def prop3():
    ob=m_rock('IltObs','#2a2030')
    bpy.ops.mesh.primitive_cone_add(vertices=7,radius1=.5,radius2=.04,depth=2.3,location=(0,0,1.15));s=active();s.rotation_euler=(0,.15,0)
    d=s.modifiers.new('d','DISPLACE');t=bpy.data.textures.new('ob','CLOUDS');t.noise_scale=.4;d.texture=t;d.strength=.12;bpy.context.view_layer.objects.active=s;bpy.ops.object.modifier_apply(modifier='d')
    s.data.materials.append(ob);P=[s,blob(.35,(.5,-.3,.1),(1,1,.6),2,.4,1,3,ob),blob(.28,(-.45,.35,.08),(1,1,.6),2,.4,1,4,ob)]
    done(join(P,'ilt_prop_3'),'ilt_prop_3')
    G=[blob(.2,(.3,-.3,.22),(1,1,1),2,.2,1,5,GLOWM)]
    bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=.5,depth=.03,location=(-.7,-.4,.02));G.append(active());G[-1].data.materials.append(GLOWM)
    for k in range(5):G.append(blob(.02,(random.uniform(-.2,.2),random.uniform(-.2,.2),random.uniform(.3,1.8)),(1,1,4),1,0,1,0,GLOWM))
    done(join(G,'ilt_prop_3_glow'),'ilt_prop_3_glow')
def prop4():
    stem=m_ground('IltStem','#e8e0ff',False);P=[];G=[]
    for (x,y,h,r) in((0,0,1.2,.75),(.7,-.3,.5,.4),(-.5,.45,.35,.28)):
        P.append(skin_tree([(x,y,0),(x+.05,y,h*.6),(x,y,h)],[(0,1),(1,2)],[r*.2,r*.15,r*.13],stem,1))
        cap=blob(r,(x,y,h),(1,1,.55),3,.05,1,int(r*100),GLOWM)
        bm=bmesh.new();bm.from_mesh(cap.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.02],context='VERTS');bm.to_mesh(cap.data);bm.free();G.append(cap)
        for k in range(5):a=k/5*6.28;G.append(blob(r*.08,(x+math.cos(a)*r*.5,y+math.sin(a)*r*.5,h+r*.42),(1,1,.5),1,0,1,0,GLOWM))
    done(join(P,'ilt_prop_4'),'ilt_prop_4');done(join(G,'ilt_prop_4_glow'),'ilt_prop_4_glow')
def prop5():
    fern=m_ground('IltFern','#3f9a34',False);bark=m_wood('IltJBark','#3a2a1a','#5a4430',4);P=[]
    P.append(skin_tree([(0,0,0),(.05,0,.8),(-.05,0,1.5)],[(0,1),(1,2)],[.12,.09,.07],bark,1))
    P.append(blob(.6,(0,0,1.7),(1,1,.7),3,.35,1,2,fern))
    for j in range(8):
        a=j/8*2*math.pi;f=[(0,0,.05)]+[(math.cos(a)*s*.9,math.sin(a)*s*.9,.05+.5*math.sin(s*math.pi*.8)-s*s*.2) for s in(.3,.6,1)]
        P.append(skin_tree(f,[(k,k+1) for k in range(3)],[.03,.09,.08,.02],fern,1))
    done(join(P,'ilt_prop_5'),'ilt_prop_5')
def prop6():
    sl=m_rock('IltSlag','#2a2224');P=[blob(.45,(0,0,.3),(1,1,.9),2,.45,1,1,sl),blob(.3,(.45,.2,.15),(1,1,.8),2,.4,1,2,sl),blob(.22,(-.35,-.3,.12),(1,1,.8),2,.4,1,3,sl)]
    done(join(P,'ilt_prop_6'),'ilt_prop_6')
    G=[blob(.05,(.1,-.42,.35),(1,.4,2),1,0,1,0,GLOWM),blob(.04,(-.2,-.38,.5),(1,.4,1.6),1,0,1,0,GLOWM),blob(.04,(.4,-.05,.3),(1,.4,1.5),1,0,1,0,GLOWM)]
    done(join(G,'ilt_prop_6_glow'),'ilt_prop_6_glow')
def chest():
    w=m_wood('IltChestWood','#6a3a1a','#a8682e',6);ir=m_flat('IltIron','#3a3a40',.4,.6);gd=m_flat('IltGold','#ffd23f',.3,.8)
    P=[box((.72,.5,.42),(0,0,.21),bevel=.025,mat=w)]
    bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=.27,depth=.76,location=(0,0,.42),rotation=(0,math.pi/2,0));l=active()
    bm=bmesh.new();bm.from_mesh(l.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>.01],context='VERTS');bm.to_mesh(l.data);bm.free()
    l.scale=(1,.95,.55);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);l.data.materials.append(w);bpy.ops.object.shade_smooth();P.append(l)
    for x in(-.25,.25):
        P.append(box((.05,.52,.44),(x,0,.21),bevel=.01,mat=ir))
        bpy.ops.mesh.primitive_torus_add(major_radius=.26,minor_radius=.022,major_segments=20,minor_segments=6,location=(x,0,.42),rotation=(0,math.pi/2,0));t=active()
        bm=bmesh.new();bm.from_mesh(t.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.01],context='VERTS');bm.to_mesh(t.data);bm.free();t.scale=(1,.97,.56);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);t.data.materials.append(ir);P.append(t)
    P.append(box((.1,.04,.14),(0,-.26,.4),bevel=.01,mat=gd));P.append(box((.74,.03,.03),(0,-.255,.42),bevel=.006,mat=gd))
    for x in(-.34,.34):
        for y in(-.24,.24):P.append(box((.05,.05,.05),(x,y,.03),bevel=.01,mat=gd))
    done(join(P,'ilt_chest'),'ilt_chest')

def crystal_spike(x,y,zb,h,w,tilt,rz,mat,up=1):
    bpy.ops.mesh.primitive_cone_add(vertices=6,radius1=w,radius2=w*.82,depth=h,location=(0,0,h/2));c=active()
    bpy.ops.mesh.primitive_cone_add(vertices=6,radius1=w*.82,radius2=0,depth=w*2,location=(0,0,h+w));t=active()
    o=join([c,t],'sp');bev=o.modifiers.new('b','BEVEL');bev.width=w*.06;bev.segments=1;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='b')
    o.rotation_euler=(tilt[0] if up>0 else math.pi+tilt[0],tilt[1],rz);o.location=(x,y,zb);bpy.ops.object.transform_apply(location=True,rotation=True,scale=False)
    o.data.materials.append(mat);return o
def sky_crystal():
    random.seed(77);SH=m_flat('SkyCrys','#9fe8ff',.1);RK=m_rock('SkyRock','#7a8aa0');SN=m_ground('SkySnow','#f4f8ff',False)
    shell=[crystal_spike(0,0,-.5,12,1.9,(0,0),0,SH)]
    for k in range(5):
        a=k/5*6.283+.4;d=1.6+random.uniform(0,.8)
        shell.append(crystal_spike(math.cos(a)*d,math.sin(a)*d,-.4,random.uniform(5,9),random.uniform(.9,1.4),(math.sin(a)*.32,-math.cos(a)*.32),random.uniform(0,1),SH))
    shell.append(crystal_spike(0,0,-.6,6.5,2.2,(0,0),.3,SH,-1))
    for k in range(3):
        a=k/3*6.283+1;shell.append(crystal_spike(math.cos(a)*1.4,math.sin(a)*1.4,-.8,random.uniform(2.5,4),.8,(math.sin(a)*.4,-math.cos(a)*.4),0,SH,-1))
    done(join(shell,'sky_crys'),'sky_crys')
    core=[crystal_spike(0,0,-.3,10,.8,(0,0),0,GLOWM),crystal_spike(0,0,-.4,5,.9,(0,0),0,GLOWM,-1)]
    done(join(core,'sky_crys_core'),'sky_crys_core')
    R=[blob(2.6,(0,0,-.6),(1.25,1.25,.55),3,.45,1.1,31,RK)]
    for k in range(7):a=k/7*6.283;R.append(blob(random.uniform(.5,.9),(math.cos(a)*2.9,math.sin(a)*2.9,-.7+random.uniform(-.3,.3)),(1,1,.8),2,.4,1,40+k,RK))
    sn=blob(2.5,(0,0,-.1),(1.2,1.2,.22),3,.3,1,50,SN);R.append(sn)
    done(join(R,'sky_crys_rock'),'sky_crys_rock')
for i in range(7):base(i)
prop0();prop1();prop2();prop3();prop4();prop5();prop6();chest();sky_crystal()
bake_export(assets,OUT,RES,'islets',samples=8)
print('ISLETS OK',len(assets),sum(tri_count(o) for o in assets))
