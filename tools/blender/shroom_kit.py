# Shroomlight Hollow environment kit: glowing mushroom trees (fibrous stem, tinted glowing cap, white spots),
# mossy stones with glowing lichen, fern clump with glow bulbs, blue-tipped grass, glow bell flower, and the
# mushroom house body (walls, base, door, window rings; the game keeps its glowing cap) -> one atlas, one GLB.
import sys, math, random, time
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh
from kit import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/shroom_kit.glb'
RES=int(args[1]) if len(args)>1 else 2048
reset(12)
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def g2b(x,y,z):return (x,-z,y)
def m_stem():
    m,N,L,bs=new_mat('Stem');oc=coord(N)
    w=N.new('ShaderNodeTexWave');w.bands_direction='Z';w.wave_profile='SAW';w.inputs['Scale'].default_value=1;w.inputs['Distortion'].default_value=2;L.new(oc,w.inputs['Vector'])
    mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(14,14,.6);L.new(oc,mp.inputs['Vector']);f=noise(N,L,mp.outputs['Vector'],3,4)
    r=ramp(N,[(.3,lin('#b8a8e0')),(.6,lin('#e6dcff')),(.8,lin('#f6f0ff'))]);L.new(f.outputs['Fac'],r.inputs['Fac'])
    layers(N,L,r.outputs['Color'],bs,rough=.6,dirt=.45,wear=.1,ao_col=lin('#4a3a8a'),hdark=lin('#9a8ac8'),hmin=0,hmax=1.2,bump=f.outputs['Fac'],bump_str=.4);return m
def m_cap():
    """near-white cap: darker rim band and radial gill streaks underneath; the game tints it and renders it glowing"""
    m,N,L,bs=new_mat('Cap');oc=coord(N);sz=N.new('ShaderNodeSeparateXYZ');L.new(oc,sz.inputs['Vector'])
    g=N.new('ShaderNodeTexGradient');g.gradient_type='SPHERICAL';mp=N.new('ShaderNodeMapping');mp.inputs['Location'].default_value=(0,0,-1.05);mp.inputs['Scale'].default_value=(1.6,1.6,2.6);L.new(oc,mp.inputs['Vector']);L.new(mp.outputs['Vector'],g.inputs['Vector'])
    r=ramp(N,[(0,(.62,.6,.66,1)),(.35,(.9,.9,.92,1)),(.7,(1,1,1,1))]);L.new(g.outputs['Fac'],r.inputs['Fac'])
    n=noise(N,L,oc,8,3);nr=ramp(N,[(.3,(.92,.92,.92,1)),(.7,(1,1,1,1))]);L.new(n.outputs['Fac'],nr.inputs['Fac'])
    col=mix(N,L,r.outputs['Color'],nr.outputs['Color'],1,'MULTIPLY')
    L.new(col,bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.4;return m
def m_moss():
    m,N,L,bs=new_mat('GlowMoss');oc0=coord(N)
    e=voronoi(N,L,oc0,2.4,'DISTANCE_TO_EDGE');c=voronoi(N,L,oc0,2.4)
    cr=ramp(N,[(0,lin('#2a2a3e')),(.5,lin('#3a3a52')),(1,lin('#4a4a62'))]);L.new(c.outputs['Color'],cr.inputs['Fac'])
    ed=ramp(N,[(0,lin('#14141e')),(.03,(1,1,1,1))]);L.new(e.outputs['Distance'],ed.inputs['Fac'])
    col=mix(N,L,cr.outputs['Color'],ed.outputs['Color'],.8,'MULTIPLY')
    um=up_mask(N,L,.3,.6);mn=noise(N,L,None,5,5);mm=ramp(N,[(.4,(0,0,0,1)),(.55,(1,1,1,1))]);L.new(mn.outputs['Fac'],mm.inputs['Fac'])
    col=mix(N,L,col,lin('#1e5a4e'),bw(N,L,mix(N,L,um,mm.outputs['Color'],1,'MULTIPLY')),'MIX')
    dots=voronoi(N,L,oc0,24);dr=ramp(N,[(0,lin('#6affe8')),(.06,lin('#2aa898')),(.1,(0,0,0,1))]);L.new(dots.outputs['Distance'],dr.inputs['Fac'])
    gate=noise(N,L,oc0,3,2);gr=ramp(N,[(.5,(0,0,0,1)),(.6,(1,1,1,1))]);L.new(gate.outputs['Fac'],gr.inputs['Fac'])
    col=mix(N,L,col,dr.outputs['Color'],bw(N,L,mix(N,L,dr.outputs['Color'],gr.outputs['Color'],1,'MULTIPLY')),'ADD')
    layers(N,L,col,bs,rough=.75,dirt=.45,wear=.15,ao_col=lin('#0a0a1a'),hdark=None,bump=e.outputs['Distance'],bump_str=.5);return m
def m_fern():
    m,N,L,bs=new_mat('Fern');oc=coord(N);n=noise(N,L,oc,6,3);g=ramp(N,[(.3,lin('#123a3a')),(.6,lin('#1e5a54')),(.85,lin('#2a7a6a'))]);L.new(n.outputs['Fac'],g.inputs['Fac'])
    layers(N,L,g.outputs['Color'],bs,rough=.6,dirt=.45,wear=0,ao_col=lin('#06141a'),hdark=None);return m
def m_flat(name,hexc,rough=.5,dirt=.35):
    m,N,L,bs=new_mat(name);layers(N,L,lin(hexc),bs,rough=rough,dirt=dirt,wear=.2,vary=.05,hdark=None);return m
def m_grass():
    m,N,L,bs=new_mat('DarkGrass');oc=coord(N);sz=N.new('ShaderNodeSeparateXYZ');L.new(oc,sz.inputs['Vector'])
    mp=N.new('ShaderNodeMapRange');mp.inputs['From Min'].default_value=0;mp.inputs['From Max'].default_value=.32;L.new(sz.outputs['Z'],mp.inputs['Value'])
    r=ramp(N,[(0,lin('#0e2a2e')),(.7,lin('#1e5a5a')),(1,lin('#7affe8'))]);L.new(mp.outputs['Result'],r.inputs['Fac'])
    L.new(r.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.6;return m
def m_walls():
    m,N,L,bs=new_mat('ShroomWalls');oc=coord(N)
    n=noise(N,L,oc,3,5);r=ramp(N,[(.3,lin('#d8ccb0')),(.6,lin('#efe6d2')),(.8,lin('#f8f2e4'))]);L.new(n.outputs['Fac'],r.inputs['Fac'])
    vn=N.new('ShaderNodeTexWave');vn.bands_direction='Z';vn.inputs['Scale'].default_value=2;vn.inputs['Distortion'].default_value=14;vn.inputs['Detail'].default_value=4;L.new(oc,vn.inputs['Vector'])
    vr=ramp(N,[(0,lin('#2a6a5a')),(.04,(1,1,1,1))]);L.new(vn.outputs['Fac'],vr.inputs['Fac'])
    um=N.new('ShaderNodeSeparateXYZ');L.new(oc,um.inputs['Vector']);hr=N.new('ShaderNodeMapRange');hr.inputs['From Min'].default_value=.2;hr.inputs['From Max'].default_value=1.6;L.new(um.outputs['Z'],hr.inputs['Value'])
    vm=ramp(N,[(0,(1,1,1,1)),(1,(0,0,0,1))]);L.new(hr.outputs['Result'],vm.inputs['Fac'])
    col=mix(N,L,r.outputs['Color'],vr.outputs['Color'],bw(N,L,vm.outputs['Color']),'MULTIPLY')
    layers(N,L,col,bs,rough=.8,dirt=.5,wear=.2,ao_col=lin('#5a4a6a'),hdark=None,bump=n.outputs['Fac'],bump_str=.4);return m
def m_wood():
    m,N,L,bs=new_mat('ShroomDoor');oc=coord(N);w=N.new('ShaderNodeTexWave');w.bands_direction='X';w.inputs['Scale'].default_value=8;w.inputs['Distortion'].default_value=5;L.new(oc,w.inputs['Vector'])
    r=ramp(N,[(0,lin('#5a3a24')),(1,lin('#8a5a3a'))]);L.new(w.outputs['Fac'],r.inputs['Fac'])
    layers(N,L,r.outputs['Color'],bs,rough=.7,dirt=.4,wear=.3,hdark=None,bump=w.outputs['Fac'],bump_str=.3);return m
STEM=m_stem();CAP=m_cap();DOT=m_flat('Dot','#ffffff',.3,.05);MOSS=m_moss();FERN=m_fern();BULB=m_flat('Bulb','#8affe8',.3,.05);GRS=m_grass()
FSTEM=m_flat('FStem','#2a5a5a',.7,.2);BELLW=m_flat('Bell','#ffffff',.4,.1);WALL=m_walls();DOOR=m_wood();BRASS=m_flat('Brass','#ffd23f',.35,.2);RING=m_flat('RingWood','#5a3a24',.6,.3);STONE=m_flat('BaseStone','#b8ac94',.8,.5)
SH1,SH2,SH3=m_flat('Mini1','#ff4fa3',.4,.2),m_flat('Mini2','#3affd8',.4,.2),m_flat('Mini3','#b06aff',.4,.2)

assets=[]
def done(o,name,grid):o.name=name;o.data.name=name;o.location=(grid[0]*6,grid[1]*6,0);assets.append(o);print(name,'tris',tri_count(o))
def dome(r,h,z,mat,segs=24,rings=8,flare=.12):
    """mushroom cap: a dome with a slightly curled rim and a shallow gill underside"""
    bm=bmesh.new();top=[];bot=[]
    for j in range(rings+1):
        t=j/rings;a=t*math.pi/2;rr=r*math.sin(a)*(1+flare*t**4);zz=z+h*math.cos(a)-flare*.6*h*t**6
        top.append([bm.verts.new((math.cos(i/segs*2*math.pi)*rr,math.sin(i/segs*2*math.pi)*rr,zz)) for i in range(segs)])
    under=[bm.verts.new((math.cos(i/segs*2*math.pi)*r*.25,math.sin(i/segs*2*math.pi)*r*.25,z+.08*h)) for i in range(segs)];c=bm.verts.new((0,0,z+.1*h))
    for j in range(rings):
        for i in range(segs):
            k=(i+1)%segs;bm.faces.new((top[j][i],top[j+1][i],top[j+1][k],top[j][k]))
    for i in range(segs):
        k=(i+1)%segs;bm.faces.new((top[-1][i],under[i],under[k],top[-1][k]));bm.faces.new((under[i],c,under[k]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005)
    me=bpy.data.meshes.new('cap');bm.to_mesh(me);o=bpy.data.objects.new('cap',me);bpy.context.collection.objects.link(o);o.data.materials.append(mat)
    bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.shade_smooth();return o

# ---------------- mushroom trees: stem (textured), cap (tinted glow), spots (white glow) ----------------
def shroom(name,grid,seed,lean=.06):
    random.seed(seed)
    P=[(0,0,0),(lean*.3,0,.35),(lean*.7,0,.75),(lean,0,1.06)];R=[.17,.13,.12,.11];E=[(0,1),(1,2),(2,3)]
    st=skin_tree(P,E,R,STEM);parts=[st]
    bpy.ops.mesh.primitive_torus_add(major_radius=.15,minor_radius=.035,major_segments=14,minor_segments=5,location=(lean*.75,0,.82));sk=active();sk.scale=(1,1,.6);bpy.ops.object.transform_apply(scale=True,location=False,rotation=False);sk.data.materials.append(STEM);parts.append(sk)
    for k in range(3):
        a=k*2.2+seed;x,y=math.cos(a)*.3,math.sin(a)*.3;parts.append(cyl(.03,.16,(x,y,.08),verts=6,mat=STEM,bevel=0));parts.append(dome(.08,.05,.15,STEM,10,3,.05))
        parts[-1].location=(x,y,0);bpy.ops.object.transform_apply(location=True)
    s=join(parts,name);done(s,name,grid)
    cap=dome(.64,.42,1.02,CAP,28,9);cap.location=(lean,0,0);bpy.ops.object.transform_apply(location=True);c=join([cap],name+'_cap');done(c,name+'_cap',(grid[0],grid[1]+.002))
    ds=[]
    for k in range(9):
        a=random.uniform(0,2*math.pi);e=random.uniform(.25,1.1);rr=.64*math.cos(e)*1.0;zz=1.02+.42*math.sin(e)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=random.uniform(.045,.08),segments=8,ring_count=4,location=(lean+math.cos(a)*rr,math.sin(a)*rr,zz));d=active();d.scale=(1,1,.45);d.rotation_euler=(0,e-math.pi/2,a);bpy.ops.object.transform_apply(scale=True,rotation=True,location=False);d.data.materials.append(DOT);ds.append(d)
    dd=join(ds,name+'_dots');done(dd,name+'_dots',(grid[0],grid[1]+.004))
shroom('shroom_a',(0,0),1);shroom('shroom_b',(1,0),2,-.08)

def rock(name,grid,seed,s=(1,.8,.75)):
    o=blob(.5,(0,0,0),s,3,.5,1.4,seed,MOSS,smooth=False)
    me=o.data;zmin=min(v.co.z for v in me.vertices)
    for v in me.vertices:v.co.z-=zmin+.08
    bpy.ops.object.shade_auto_smooth(angle=math.radians(38));done(o,name,grid)
rock('rock_a',(0,1),71);rock('rock_b',(1,1),72,(1.2,.9,.6));rock('rock_c',(2,1),73,(.8,.8,.9))

def frond(a,L,tilt,seed):
    n=10;ca,sa=math.cos(a),math.sin(a);px,py=-sa,ca;V=[];F=[];mid=[];l=[];r=[]
    for i in range(n+1):
        t=i/n;d=L*t*math.cos(tilt);z=.03+L*t*math.sin(tilt)-L*.5*t*t;w=.07*math.sin(math.pi*t)**.7*(1.3 if i%2 else .7)
        x,y=ca*d,sa*d;mid.append(len(V));V.append((x,y,z+.01));l.append(len(V));V.append((x+px*w,y+py*w,z-.02));r.append(len(V));V.append((x-px*w,y-py*w,z-.02))
    for i in range(n):F.append((mid[i],mid[i+1],l[i+1],l[i]));F.append((mid[i],r[i],r[i+1],mid[i+1]))
    me=bpy.data.meshes.new('fr');me.from_pydata(V,[],F);o=bpy.data.objects.new('fr',me);bpy.context.collection.objects.link(o);o.data.materials.append(FERN);return o
def bush(name,grid):
    random.seed(31);parts=[frond(k*.57+random.uniform(-.15,.15),random.uniform(.45,.65),random.uniform(.7,1.1),k) for k in range(11)]
    for k in range(4):
        a=k*1.6+.3;parts.append(cyl(.008,.35,(math.cos(a)*.08,math.sin(a)*.08,.18),verts=4,mat=FERN,bevel=0));parts.append(blob(.04,(math.cos(a)*.08,math.sin(a)*.08,.37),(1,1,1.2),1,0,1,0,BULB))
    o=join(parts,name);done(o,name,grid)
bush('bush',(3,1))

def tuft(name,grid):
    bm=bmesh.new();random.seed(49)
    for k in range(5):
        a=k*1.26+random.uniform(-.3,.3);h=random.uniform(.2,.32);w=.024;lean=random.uniform(.06,.14);ca,sa=math.cos(a),math.sin(a)
        bx,by=ca*.04,sa*.04;px,py=-sa,ca;rows=[]
        for j in range(4):
            t=j/3;ww=w*(1-t*.9);off=lean*t*t;x=bx+ca*off;y=by+sa*off;z=h*t
            rows.append((bm.verts.new((x-px*ww,y-py*ww,z)),bm.verts.new((x+px*ww,y+py*ww,z))))
        for j in range(3):bm.faces.new((rows[j][0],rows[j][1],rows[j+1][1],rows[j+1][0]))
    me=bpy.data.meshes.new(name);bm.to_mesh(me);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(GRS)
    done(o,name,grid)
tuft('tuft',(4,1))

def bell(grid):
    pts=[(0,0,0),(0,0,.18),(.02,0,.29),(.07,0,.31)];E=[(0,1),(1,2),(2,3)]
    s=skin_tree(pts,E,[.012,.011,.01,.008],FSTEM,0);stem=join([s],'flower_stem');done(stem,'flower_stem',grid)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.05,segments=10,ring_count=6,location=(.075,0,.27));c=active();c.scale=(1,1,1.2);bpy.ops.object.transform_apply(scale=True);bpy.ops.object.shade_smooth();c.data.materials.append(BELLW)
    head=join([c],'flower_head');done(head,'flower_head',(grid[0],grid[1]+.12))
bell((3,2))

# ---------------- mushroom house body (house-local units; the game keeps its glowing cap, gills, spots and windows) ----------------
def shroomhouse():
    parts=[cyl(1.32,2.0,g2b(0,1.0,0),verts=32,mat=WALL,bevel=0,r2=None)]
    parts[0].data.vertices.foreach_set  # keep simple
    # flare the base: scale bottom ring outward
    me=parts[0].data
    for v in me.vertices:
        if v.co.z<0:v.co.x*=1.12;v.co.y*=1.12
    parts.append(cyl(1.5,.2,g2b(0,.1,0),verts=32,mat=STONE,bevel=.03))
    for k in range(14):
        a=k/14*2*math.pi;parts.append(blob(.16,g2b(math.cos(a)*1.52,.12,math.sin(a)*1.52),(1.2,1,.7),2,.4,1.2,k,STONE,smooth=False))
    # round door with frame and knob
    parts.append(cyl(.46,.08,g2b(0,.75,1.42),(math.pi/2,0,0),verts=24,mat=DOOR,bevel=.01))
    bpy.ops.mesh.primitive_torus_add(major_radius=.47,minor_radius=.05,major_segments=24,minor_segments=6,location=g2b(0,.75,1.45),rotation=(math.pi/2,0,0));t=active();t.data.materials.append(RING);parts.append(t)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.045,segments=8,ring_count=6,location=g2b(.25,.75,1.49));k_=active();k_.data.materials.append(BRASS);parts.append(k_)
    for dx in(-.18,0,.18):parts.append(box((.03,.02,.8),g2b(dx,.75,1.465),bevel=0,mat=RING))
    # window rings
    for a in(.8,-.8,2.2,-2.2):
        bpy.ops.mesh.primitive_torus_add(major_radius=.22,minor_radius=.045,major_segments=18,minor_segments=5,location=g2b(math.sin(a)*1.44,1.25,math.cos(a)*1.44),rotation=(math.pi/2,0,a));t=active();t.data.materials.append(RING);parts.append(t)
    # little mushrooms around the base
    for k in range(5):
        a=k*1.25+.4;x,z=math.sin(a)*1.9,math.cos(a)*1.7
        parts.append(cyl(.05,.3,g2b(x,.15,z),verts=8,mat=WALL,bevel=0))
        d=dome(.18,.12,.22,[SH1,SH2,SH3][k%3],12,4,.05);d.location=g2b(x,0,z);bpy.ops.object.transform_apply(location=True);parts.append(d)
    o=join(parts,'shroomhouse');done(o,'shroomhouse',(4,3));o.location=(0,0,0)
shroomhouse()

SHR=[o for o in assets if o.name.endswith('_dots')]
def scale_data(o,f):
    for v in o.data.vertices:v.co=(v.co[0]*f,v.co[1]*f,v.co[2]*f)
for o in SHR:scale_data(o,.04)
def restore():
    for o in SHR:scale_data(o,25)
T=time.time()
bake_export(assets,OUT,RES,'shroom',pre_export=restore)
print('KIT OK',round(time.time()-T,1),'s total tris',sum(tri_count(o) for o in assets))
