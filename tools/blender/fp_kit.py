# First-person viewmodel kit: right arm gripping the rod, left hand for the crank, detailed rod and spinning reel.
# Blender axes: +Y = where the rod points (game -Z), +Z = up, +X = right. Origins match the game's viewmodel groups:
#   arm_r and rod: the right hand's grip point; crank: the reel handle pivot; arm_l: the left palm.
import sys, math, random
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh
from kit import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/fp_kit.glb'
RES=int(args[1]) if len(args)>1 else 2048
reset(12)
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)

# ---------------- materials ----------------
def m_skin():
    m,N,L,bs=new_mat('Skin');oc=coord(N)
    n=noise(N,L,oc,60,4);r=ramp(N,[(.3,lin('#d89a74')),(.7,lin('#ebb890'))]);L.new(n.outputs['Fac'],r.inputs['Fac'])
    geo=N.new('ShaderNodeNewGeometry');pr=ramp(N,[(.5,(0,0,0,1)),(.6,(1,1,1,1))]);L.new(geo.outputs['Pointiness'],pr.inputs['Fac'])
    col=mix(N,L,r.outputs['Color'],lin('#d87a6a'),scaled(N,L,pr.outputs['Color'],.5),'MIX')
    pores=noise(N,L,oc,260,2)
    layers(N,L,col,bs,rough=.55,dirt=.35,wear=0,ao_dist=.02,ao_col=lin('#8a4a40'),vary=.04,hdark=None,bump=pores.outputs['Fac'],bump_str=.15,bump_dist=.002);return m
def m_fabric(name,c1,c2):
    m,N,L,bs=new_mat(name);oc=coord(N)
    w1=N.new('ShaderNodeTexWave');w1.bands_direction='X';w1.inputs['Scale'].default_value=140;L.new(oc,w1.inputs['Vector'])
    w2=N.new('ShaderNodeTexWave');w2.bands_direction='Z';w2.inputs['Scale'].default_value=140;L.new(oc,w2.inputs['Vector'])
    weave=mix(N,L,w1.outputs['Color'],w2.outputs['Color'],.5,'MIX')
    fold=noise(N,L,oc,9,3,.5,1.5);fr=ramp(N,[(.3,lin(c1)),(.7,lin(c2))]);L.new(fold.outputs['Fac'],fr.inputs['Fac'])
    col=mix(N,L,fr.outputs['Color'],weave,.12,'OVERLAY')
    h=N.new('ShaderNodeMath');h.operation='MULTIPLY_ADD';L.new(fold.outputs['Fac'],h.inputs[0]);h.inputs[1].default_value=6;L.new(bw(N,L,weave),h.inputs[2])
    layers(N,L,col,bs,rough=.85,dirt=.5,wear=.15,ao_dist=.03,vary=.05,hdark=None,bump=h.outputs[0],bump_str=.25,bump_dist=.004);return m
def m_cork():
    m,N,L,bs=new_mat('Cork');oc=coord(N)
    v=voronoi(N,L,oc,220);c=ramp(N,[(0,lin('#9a7448')),(.5,lin('#c9a06a')),(1,lin('#d8b47e'))]);L.new(v.outputs['Color'],c.inputs['Fac'])
    pit=voronoi(N,L,oc,90);pr=ramp(N,[(0,lin('#5a3a20')),(.12,(1,1,1,1))]);L.new(pit.outputs['Distance'],pr.inputs['Fac'])
    col=mix(N,L,c.outputs['Color'],pr.outputs['Color'],1.0,'MULTIPLY')
    layers(N,L,col,bs,rough=.9,dirt=.3,wear=.2,ao_dist=.01,vary=.06,hdark=None,bump=pit.outputs['Distance'],bump_str=.5,bump_dist=.002);return m
def m_gloss(name,hexc,rough=.3,metal=0,flake=0):
    m,N,L,bs=new_mat(name);oc=coord(N);col=lin(hexc)
    if flake:
        f=voronoi(N,L,oc,900);fr=ramp(N,[(.85,(1,1,1,1)),(.95,(1.4,1.4,1.3,1))]);L.new(f.outputs['Color'],fr.inputs['Fac']);col=mix(N,L,col,fr.outputs['Color'],1.0,'MULTIPLY')
    layers(N,L,col,bs,rough=rough,dirt=.3,wear=.3,ao_dist=.01,vary=.03,hdark=None);bs.inputs['Metallic'].default_value=metal;return m
def m_thread(name,hexc):
    m,N,L,bs=new_mat(name);oc=coord(N)
    w=N.new('ShaderNodeTexWave');w.bands_direction='Y';w.inputs['Scale'].default_value=900;L.new(oc,w.inputs['Vector'])
    r=ramp(N,[(0,lin(hexc)),(1,(1,1,1,1))]);L.new(w.outputs['Fac'],r.inputs['Fac']);col=mix(N,L,lin(hexc),r.outputs['Color'],.15,'MULTIPLY')
    layers(N,L,col,bs,rough=.35,dirt=.25,wear=0,ao_dist=.005,vary=0,hdark=None,bump=w.outputs['Fac'],bump_str=.2,bump_dist=.0005);return m

SKIN=m_skin();JACK=m_fabric('Jacket','#a82a20','#d0402e');CUFF=m_fabric('Cuff','#6a1a16','#8a2a22')
CORK=m_cork();BLANK=m_gloss('Blank','#2f3a2a',.28,0,1);SEAT=m_gloss('Seat','#1e1f22',.4,.2);REEL=m_gloss('Reel','#2a2c32',.35,.35,1)
SILV=m_gloss('Silver','#c8c8d0',.22,.9);GOLDM=m_gloss('GoldTrim','#d8a840',.3,.8);LINE=m_thread('Line','#efe6c4');WRAP=m_thread('Wrap','#b8302a')
KNOB=m_gloss('Knob','#5a3a24',.45,0)

assets=[]
def done(o,name):o.name=name;o.data.name=name;assets.append(o);print(name,'tris',tri_count(o))
def place(o,i):o.location=(i*1.0,-4,0)  # spread for baking so ambient occlusion stays local

def skin_obj(P,E,R,mat,sub=2):
    o=skin_tree(P,E,R,mat,sub);return o

# ---------------- right arm: hand wrapped around the grip, sleeve back to the shoulder ----------------
def right_arm():
    P=[];E=[];R=[]
    def v(p,r):P.append(p);R.append(r);return len(P)-1
    wrist=v((.055,-.085,.012),.024);palm=v((.046,-.03,.008),.026);E.append((wrist,palm))
    fr=.0255
    for k in range(4):
        y=.034-k*.0205;rr=.0088-k*.0006
        kn=v((.045,y,.021),rr*1.05);E.append((palm,kn))
        prev=kn
        for a in(-35,-95,-150):
            t=math.radians(a);p=v((fr*1.25*math.cos(t)+.006,y+.002,fr*1.25*math.sin(t)),rr*.92);E.append((prev,p));prev=p
    t1=v((.044,-.038,.027),.013);t2=v((.03,-.008,.036),.011);t3=v((.012,.024,.033),.009);E+=[(palm,t1),(t1,t2),(t2,t3)]
    hand=skin_obj(P,E,R,SKIN,2)
    # sleeve: game sleeve runs from the hand back to (.16,-.36,.42) in hand space -> blender (.16,-.42,-.36)
    a=(.07,-.12,.005);b=(.2,-.5,-.43)
    bpy.ops.mesh.primitive_cone_add(radius1=.07,radius2=.085,depth=1,vertices=24,end_fill_type='NOTHING');sl=active()
    bm=bmesh.new();bm.from_mesh(sl.data);bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)>.5],cuts=10,use_grid_fill=True);bm.to_mesh(sl.data);bm.free()
    t=bpy.data.textures.new('fold','WOOD');t.wood_type='BANDNOISE';t.noise_scale=.25;t.turbulence=6
    d=sl.modifiers.new('d','DISPLACE');d.texture=t;d.strength=.012;d.texture_coords='LOCAL';bpy.context.view_layer.objects.active=sl;bpy.ops.object.modifier_apply(modifier='d')
    va=__import__('mathutils').Vector(a);vb=__import__('mathutils').Vector(b);dvec=(vb-va);L_=dvec.length
    sl.scale=(1,1,L_);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    sl.rotation_mode='QUATERNION';sl.rotation_quaternion=__import__('mathutils').Vector((0,0,-1)).rotation_difference(dvec.normalized());sl.location=va+dvec*.5
    bpy.ops.object.shade_smooth();sl.data.materials.append(JACK)
    bpy.ops.mesh.primitive_torus_add(major_radius=.064,minor_radius=.013,major_segments=24,minor_segments=8);cf=active()
    cf.rotation_mode='QUATERNION';cf.rotation_quaternion=__import__('mathutils').Vector((0,0,1)).rotation_difference(dvec.normalized());cf.location=va+dvec*.035;bpy.ops.object.shade_smooth();cf.data.materials.append(CUFF)
    o=join([hand,sl,cf],'arm_r');place(o,0);done(o,'arm_r')
right_arm()

# ---------------- left hand: relaxed cupped hand for the reel handle, sleeve down to the left ----------------
def left_arm():
    P=[];E=[];R=[]
    def v(p,r):P.append(p);R.append(r);return len(P)-1
    wrist=v((-.03,-.005,-.06),.026);palm=v((-.005,.0,-.012),.028);E.append((wrist,palm))
    for k in range(4):
        x=-.024+k*.017;rr=.009-k*.0006
        kn=v((x,.012,.022),rr*1.05);E.append((palm,kn))
        p1=v((x+.004,.03,.042),rr*.92);p2=v((x+.006,.05,.044),rr*.85);p3=v((x+.007,.064,.03),rr*.8);E+=[(kn,p1),(p1,p2),(p2,p3)]
    t1=v((.025,.0,-.01),.013);t2=v((.04,.02,.008),.011);t3=v((.045,.04,.018),.009);E+=[(palm,t1),(t1,t2),(t2,t3)]
    hand=skin_obj(P,E,R,SKIN,2)
    import mathutils
    a=mathutils.Vector((-.045,-.01,-.085));b=mathutils.Vector((-.3,0,-.7));dvec=b-a
    bpy.ops.mesh.primitive_cone_add(radius1=.068,radius2=.082,depth=1,vertices=24,end_fill_type='NOTHING');sl=active()
    bm=bmesh.new();bm.from_mesh(sl.data);bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)>.5],cuts=10,use_grid_fill=True);bm.to_mesh(sl.data);bm.free()
    t=bpy.data.textures.new('fold2','WOOD');t.wood_type='BANDNOISE';t.noise_scale=.25;t.turbulence=6
    d=sl.modifiers.new('d','DISPLACE');d.texture=t;d.strength=.012;d.texture_coords='LOCAL';bpy.context.view_layer.objects.active=sl;bpy.ops.object.modifier_apply(modifier='d')
    sl.scale=(1,1,dvec.length);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    sl.rotation_mode='QUATERNION';sl.rotation_quaternion=mathutils.Vector((0,0,-1)).rotation_difference(dvec.normalized());sl.location=a+dvec*.5
    bpy.ops.object.shade_smooth();sl.data.materials.append(JACK)
    bpy.ops.mesh.primitive_torus_add(major_radius=.062,minor_radius=.013,major_segments=24,minor_segments=8);cf=active()
    cf.rotation_mode='QUATERNION';cf.rotation_quaternion=mathutils.Vector((0,0,1)).rotation_difference(dvec.normalized());cf.location=a+dvec*.03;bpy.ops.object.shade_smooth();cf.data.materials.append(CUFF)
    o=join([hand,sl,cf],'arm_l');place(o,1);done(o,'arm_l')
left_arm()

# ---------------- rod: split cork grip, reel seat, tapered blank with wrapped guides, spinning reel ----------------
def rod():
    p=[]
    def ycyl(r1,r2,y0,y1,mat,verts=16,bev=0):
        bpy.ops.mesh.primitive_cone_add(radius1=r1,radius2=r2,depth=y1-y0,vertices=verts,location=(0,(y0+y1)/2,0),rotation=(-math.pi/2,0,0));o=active()
        if bev:mm=o.modifiers.new('b','BEVEL');mm.width=bev;mm.segments=2
        bpy.ops.object.shade_smooth() if verts>8 else None;o.data.materials.append(mat);p.append(o);return o
    ycyl(.017,.019,-.20,-.19,SEAT,20);ycyl(.021,.021,-.19,-.07,CORK,24,.004)
    ycyl(.016,.016,-.07,.035,SEAT,20,.002);ycyl(.018,.018,-.075,-.06,GOLDM,20);ycyl(.018,.018,.03,.042,GOLDM,20)
    ycyl(.018,.014,.042,.13,CORK,24,.004);ycyl(.0125,.0115,.13,.15,WRAP,16)
    ycyl(.0115,.0045,.15,1.78,BLANK,12)
    for y,s in((.55,1.0),(1.0,.72),(1.35,.56),(1.6,.44)):
        r=.0115-(y-.15)/1.63*.007
        bpy.ops.mesh.primitive_torus_add(major_radius=.016*s,minor_radius=.0022*s,major_segments=16,minor_segments=6,location=(0,y,-r-.016*s-.008*s),rotation=(math.pi/2,0,0));g=active();g.data.materials.append(SILV);p.append(g)
        bpy.ops.mesh.primitive_cone_add(radius1=.002*s,radius2=.0015*s,depth=.016*s,vertices=6,location=(0,y,-r-.005*s),rotation=(0,0,0));f=active();f.data.materials.append(SILV);p.append(f)
        ycyl(r+.0012,r+.0012,y-.012*s,y+.012*s,WRAP,12)
    bpy.ops.mesh.primitive_torus_add(major_radius=.004,minor_radius=.0012,major_segments=10,minor_segments=4,location=(0,1.781,0),rotation=(math.pi/2,0,0));tt=active();tt.data.materials.append(SILV);p.append(tt)
    # spinning reel hanging under the seat: stem, body, spool with line, rotor, bail
    p.append(box((.012,.05,.004),(0,-.02,-.018),bevel=.002,mat=REEL))
    p.append(box((.008,.012,.03),(0,-.02,-.034),bevel=.003,mat=REEL))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.028,segments=20,ring_count=12,location=(0,-.035,-.062));bd=active();bd.scale=(.75,1.1,1);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);bpy.ops.object.shade_smooth();bd.data.materials.append(REEL);p.append(bd)
    ycyl(.03,.026,-.005,.02,REEL,24);ycyl(.022,.022,.02,.045,LINE,24);ycyl(.025,.023,.045,.052,SILV,24);ycyl(.012,.008,.052,.06,GOLDM,16)
    for q in p[-4:]:q.location.z-=.062
    bpy.ops.mesh.primitive_torus_add(major_radius=.034,minor_radius=.0018,major_segments=24,minor_segments=4,location=(0,.026,-.062),rotation=(math.pi/2,0,0));bl=active()
    bm=bmesh.new();bm.from_mesh(bl.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.004],context='VERTS');bm.to_mesh(bl.data);bm.free();bl.data.materials.append(SILV);p.append(bl)
    o=join(p,'rod');place(o,2);done(o,'rod')
rod()

# ---------------- crank (pivot at the reel's side, rotates about X) ----------------
def crank():
    p=[cyl(.009,.012,(0,0,0),rot=(0,math.pi/2,0),verts=12,mat=SILV,bevel=0)]
    p.append(box((.006,.006,.05),(.008,0,.025),bevel=.002,mat=SILV))
    p.append(cyl(.004,.014,(.014,0,.05),rot=(0,math.pi/2,0),verts=8,mat=SILV,bevel=0))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.009,segments=12,ring_count=8,location=(.026,0,.05));k=active();k.scale=(1.4,1,1);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);bpy.ops.object.shade_smooth();k.data.materials.append(KNOB);p.append(k)
    o=join(p,'crank');place(o,3);done(o,'crank')
crank()

bake_export(assets,OUT,RES,'fp')
print('FP OK tris',sum(tri_count(o) for o in assets))
