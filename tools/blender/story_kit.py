# Story set pieces: the Ark's structural stages, Baron Vex's yacht, the jungle temple, the lava caldera.
# Each object is modelled in the local space of its game group (game coords converted with g2b), so it drops straight in.
import sys, math, random
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh, mathutils
from kit import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/story_kit.glb'
RES=int(args[1]) if len(args)>1 else 2048
reset(12)
V=mathutils.Vector
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def g2b(x,y,z):return (x,-z,y)

# ---------------- materials ----------------
def timber(name,c1,c2,direction='Y',scale=4,moss=None):
    m,N,L,bs=new_mat(name);oc=coord(N)
    w=N.new('ShaderNodeTexWave');w.bands_direction=direction;w.inputs['Scale'].default_value=scale;w.inputs['Distortion'].default_value=8;w.inputs['Detail'].default_value=5;L.new(oc,w.inputs['Vector'])
    r=ramp(N,[(0,lin(c1)),(1,lin(c2))]);L.new(w.outputs['Fac'],r.inputs['Fac'])
    kn=voronoi(N,L,oc,1.4);kr=ramp(N,[(0,lin('#3a2414')),(.05,(1,1,1,1))]);L.new(kn.outputs['Distance'],kr.inputs['Fac'])
    col=mix(N,L,r.outputs['Color'],kr.outputs['Color'],1.0,'MULTIPLY')
    layers(N,L,col,bs,rough=.8,dirt=.5,wear=.3,moss=moss,moss_amt=(.75,.95),ao_dist=.25,hdark=None,bump=w.outputs['Fac'],bump_str=.35);return m
def planks(name,c1,c2,band=7):
    m,N,L,bs=new_mat(name);oc=coord(N)
    b=N.new('ShaderNodeTexWave');b.bands_direction='Z';b.inputs['Scale'].default_value=band;L.new(oc,b.inputs['Vector'])
    br=ramp(N,[(0,(.5,.5,.55,1)),(.06,(1,1,1,1))]);L.new(b.outputs['Fac'],br.inputs['Fac'])
    g=N.new('ShaderNodeTexWave');g.bands_direction='Y';g.inputs['Scale'].default_value=3;g.inputs['Distortion'].default_value=9;g.inputs['Detail'].default_value=4;L.new(oc,g.inputs['Vector'])
    r=ramp(N,[(0,lin(c1)),(1,lin(c2))]);L.new(g.outputs['Fac'],r.inputs['Fac'])
    col=mix(N,L,r.outputs['Color'],br.outputs['Color'],1.0,'MULTIPLY')
    layers(N,L,col,bs,rough=.7,dirt=.45,wear=.35,ao_dist=.3,hdark=None,bump=b.outputs['Fac'],bump_str=.4);return m
def bone(name,c1,c2):
    m,N,L,bs=new_mat(name);oc=coord(N)
    n=noise(N,L,oc,14,6,.6);r=ramp(N,[(.3,lin(c1)),(.7,lin(c2))]);L.new(n.outputs['Fac'],r.inputs['Fac'])
    po=voronoi(N,L,oc,60);pr=ramp(N,[(0,(.75,.65,.7,1)),(.12,(1,1,1,1))]);L.new(po.outputs['Distance'],pr.inputs['Fac'])
    col=mix(N,L,r.outputs['Color'],pr.outputs['Color'],1.0,'MULTIPLY')
    layers(N,L,col,bs,rough=.55,dirt=.5,wear=.4,ao_dist=.2,hdark=None,bump=po.outputs['Distance'],bump_str=.4);return m
def stone(name,c1,c2,moss=True,scale=2.4):
    m,N,L,bs=new_mat(name);oc=coord(N)
    bk=N.new('ShaderNodeTexBrick');bk.inputs['Scale'].default_value=scale;bk.offset=.5;bk.inputs['Mortar Size'].default_value=.02;bk.inputs['Brick Width'].default_value=.6;bk.inputs['Row Height'].default_value=.25
    bk.inputs['Color1'].default_value=lin(c1);bk.inputs['Color2'].default_value=lin(c2);bk.inputs['Mortar'].default_value=lin('#2a3024');L.new(oc,bk.inputs['Vector'])
    n=noise(N,L,oc,6,6);nr=ramp(N,[(.3,(.8,.8,.8,1)),(.7,(1.05,1.05,1,1))]);L.new(n.outputs['Fac'],nr.inputs['Fac'])
    col=mix(N,L,bk.outputs['Color'],nr.outputs['Color'],1.0,'MULTIPLY')
    h=N.new('ShaderNodeMath');h.operation='MULTIPLY_ADD';L.new(n.outputs['Fac'],h.inputs[0]);h.inputs[1].default_value=.4;L.new(bk.outputs['Fac'],h.inputs[2])
    layers(N,L,col,bs,rough=.9,dirt=.6,wear=.35,moss=lin('#3f8a2c') if moss else None,moss_amt=(.4,.75),ao_dist=.3,hdark=None,bump=h.outputs[0],bump_str=.7);return m
def paint(name,hexc,rough=.4,metal=0):
    m,N,L,bs=new_mat(name);oc=coord(N);n=noise(N,L,oc,10,5)
    layers(N,L,lin(hexc),bs,rough=rough,dirt=.35,wear=.3,ao_dist=.2,vary=.05,hdark=None,bump=n.outputs['Fac'],bump_str=.05);bs.inputs['Metallic'].default_value=metal;return m
def obsidian():
    m,N,L,bs=new_mat('Obsidian');oc=coord(N)
    v=voronoi(N,L,oc,5,'DISTANCE_TO_EDGE');vr=ramp(N,[(0,lin('#5a2a14')),(.05,lin('#1a1418')),(1,lin('#2a2024'))]);L.new(v.outputs['Distance'],vr.inputs['Fac'])
    layers(N,L,vr.outputs['Color'],bs,rough=.25,dirt=.25,wear=0,vary=.03,ao_dist=.2,hdark=None,bump=v.outputs['Distance'],bump_str=.6);return m
def leaf():
    m,N,L,bs=new_mat('JungleLeaf');oc=coord(N);v=voronoi(N,L,oc,10);g=ramp(N,[(0,lin('#226a22')),(.5,lin('#2f7a24')),(1,lin('#3f9a34'))]);L.new(v.outputs['Color'],g.inputs['Fac'])
    inv=N.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;L.new(v.outputs['Distance'],inv.inputs[1])
    layers(N,L,g.outputs['Color'],bs,rough=.7,dirt=.6,wear=0,ao_dist=.3,ao_col=lin('#0a2a14'),hdark=None,bump=inv.outputs[0],bump_str=.6);return m
def flat(name,hexc,rough=.6,metal=0):
    m,N,L,bs=new_mat(name);layers(N,L,lin(hexc),bs,rough=rough,dirt=.4,wear=.2,ao_dist=.1,vary=.04,hdark=None);bs.inputs['Metallic'].default_value=metal;return m

TIMB=timber('Timber','#5a3a22','#8a6040');TIMB2=timber('TimberLight','#7a5232','#a07a50',moss=lin('#5a7a3a'));ROPE=flat('Rope','#c8a870',.9)
PLANK=planks('ArkPlank','#b8c4c8','#e4ecee');DECK=planks('ArkDeck','#9a7a52','#c8a072',12);GOLD=paint('Gold','#ffd23f',.3,.8);IRON=flat('Iron','#3a3a44',.45,.5)
BONE1=bone('Rib1','#ff8a9a','#ffc8d0');BONE2=bone('Rib2','#ffa8b4','#ffe0e6')
YWHITE=paint('YachtWhite','#f4efe4',.3);YPURP=paint('YachtPurple','#5a2a7a',.45);TEAK=planks('Teak','#8a5a30','#b07a48',16);YGLASS=paint('YachtGlass','#2a3a5a',.1,.3)
TSTONE=stone('TempleStone','#7a8a6a','#6a7a5a');TSTONE2=stone('TempleStone2','#8a9a7a','#7a8a6a',scale=3.2);LEAF=leaf();OBS=obsidian();GLOWM=flat('Glow','#ffffff',.5)

assets=[]
def done(o,name,i):o.name=name;o.data.name=name;o.location=(i%5*14,-20-(i//5)*14,0);assets.append(o);print(name,'tris',tri_count(o))
def gbox(sx,sy,sz,x,y,z,mat,bev=.02,rx=0,ry=0,rz=0):return box((sx,sz,sy),g2b(x,y,z),rot=(rx,-rz,ry),bevel=bev,mat=mat)
def gcyl(r,h,x,y,z,mat,r2=None,verts=12,rx=0,ry=0,rz=0):
    o=cyl(r,h,g2b(x,y,z),rot=(rx,-rz,ry),verts=verts,mat=mat,bevel=.008,r2=r2)
    if verts>6:bpy.ops.object.shade_smooth()
    return o
def rope_between(a,b,r=.012):
    va,vb=V(g2b(*a)),V(g2b(*b));d=vb-va;c=cyl(r,d.length,(0,0,0),verts=5,mat=ROPE,bevel=0);c.rotation_mode='QUATERNION';c.rotation_quaternion=V((0,0,1)).rotation_difference(d.normalized());c.location=va+d/2;return c
arkT=lambda u:max(.06,math.pow(max(0,1-math.pow(abs(u-.5)*2,2.4)),.55)*(1-(u-.5)*.35 if u>.5 else 1))

# ---------------- ARK: cradle ----------------
P=[]
for z in(-2.2,-.75,.75,2.2):
    for x in(-1.3,1.3):P.append(gbox(.16,1.5,.16,x,.75,z,TIMB,.015))
    P.append(gbox(2.8,.16,.22,0,.34,z,TIMB,.02))
    for x in(-1,1):P.append(gbox(.12,.12,.9,x*1.2,1.2,z,TIMB2,.015,rx=.4*x))
    for x in(-1.3,1.3):
        bpy.ops.mesh.primitive_torus_add(major_radius=.12,minor_radius=.02,major_segments=10,minor_segments=4,location=g2b(x,.34,z));t=active();t.data.materials.append(ROPE);P.append(t)
for x in(-.55,.55):P.append(gbox(.18,.12,8.4,x,.06,.8,TIMB,.02))
P.append(gcyl(.16,1.1,2.2,.55,-2.4,TIMB2,r2=.1,verts=8));P.append(gcyl(.3,.08,2.2,1.12,-2.4,TIMB2,verts=14))
done(join(P,'ark_cradle'),'ark_cradle',0)

# ---------------- ARK: keel, stem, sternpost ----------------
P=[gbox(.24,.3,6.4,0,.5,0,TIMB,.03),gbox(.22,1.9,.24,0,1.25,3.35,TIMB,.03,rx=-.3),gbox(.22,1.5,.24,0,1.05,-3.2,TIMB,.03,rx=.15)]
for k in range(9):P.append(gcyl(.025,.32,.13,.5,-2.8+k*.7,IRON,verts=6,rz=math.pi/2))
done(join(P,'ark_keel'),'ark_keel',1)

# ---------------- ARK: coral-bone ribs ----------------
P=[]
for k in range(9):
    u=.1+k/8*.8;z=(u-.5)*6.4;t=arkT(u);pts=[];E=[];R=[]
    for j in range(8):
        th=math.pi+j/7*math.pi;x=math.cos(th)*t;y=1.6+math.sin(th)*max(t,.3)*1.1
        pts.append(g2b(x,y,z));R.append(.075 if j in(0,7) else .055+.01*math.sin(j*1.7))
        if j:E.append((j-1,j))
    o=skin_tree(pts,E,R,BONE1 if k%2 else BONE2,1);P.append(o)
done(join(P,'ark_ribs'),'ark_ribs',2)

# ---------------- ARK: plank hull + deck ----------------
bm=bmesh.new();nU,nA=26,12;rows=[]
for i in range(nU+1):
    u=i/nU;t=arkT(u);z=(u-.5)*6.6;row=[]
    for j in range(nA+1):
        a=j/nA*math.pi;row.append(bm.verts.new(g2b(math.cos(a)*1.02*t,1.62-math.sin(a)*1.12*max(t,.3),z)))
    rows.append(row)
for i in range(nU):
    for j in range(nA):bm.faces.new((rows[i][j],rows[i+1][j],rows[i+1][j+1],rows[i][j+1]))
me=bpy.data.meshes.new('shell');bm.to_mesh(me);bm.free();sh=bpy.data.objects.new('shell',me);bpy.context.collection.objects.link(sh)
bpy.context.view_layer.objects.active=sh;bpy.ops.object.select_all(action='DESELECT');sh.select_set(True)
so=sh.modifiers.new('s','SOLIDIFY');so.thickness=.06;bpy.ops.object.modifier_apply(modifier='s');bpy.ops.object.shade_auto_smooth(angle=math.radians(40));sh.data.materials.append(PLANK)
P=[sh,gbox(1.75,.08,5.3,0,1.5,-.15,DECK,.01),gbox(2.08,.1,.1,0,1.62,-3.1,GOLD,.01)]
for z in(-2.4,-1.2,0,1.2,2.4):
    t=arkT(z/6.6+.5);P.append(gcyl(.04,.035,math.cos(.15)*1.02*t+.01,1.5,z,GOLD,verts=10,rz=math.pi/2));P.append(gcyl(.04,.035,-(math.cos(.15)*1.02*t+.01),1.5,z,GOLD,verts=10,rz=math.pi/2))
done(join(P,'ark_planks'),'ark_planks',3)

# ---------------- ARK: masts, yards, bowsprit, rigging ----------------
P=[gcyl(.11,5.4,0,4.15,.7,TIMB2,r2=.08,verts=12),gcyl(.09,3.8,0,3.3,-1.5,TIMB2,r2=.06,verts=12),gcyl(.06,2.4,0,2.2,4,TIMB2,r2=.05,verts=8,rx=-1.15)]
for y,z,w in((6.2,.7,2.8),(2.2,.7,2.6),(4.9,-1.5,2),(1.8,-1.5,1.8)):
    P.append(gcyl(.05,w,0,y,z,TIMB,r2=.04,verts=8,rz=math.pi/2))
P.append(gcyl(.18,.12,0,6.7,.7,TIMB,verts=12))
for sx in(-1,1):
    P.append(rope_between((0,6.7,.7),(sx*1.0,1.62,1.6)));P.append(rope_between((0,6.7,.7),(sx*.95,1.62,-.2)));P.append(rope_between((0,5.1,-1.5),(sx*.9,1.62,-2.2)))
P.append(rope_between((0,6.6,.7),(0,2.7,5.05)));P.append(rope_between((0,5.1,-1.5),(0,6.4,.7)))
done(join(P,'ark_mast'),'ark_mast',4)

# ---------------- YACHT (hull, deck, cabin, trim, mast) ----------------
bm=bmesh.new();nU,nA=24,10;rows=[]
for i in range(nU+1):
    u=i/nU;z=-2.5+u*6.1;bow=max(0,(z-2.0)/1.6);hw=.95*(1-bow**1.6)*(.94+.06*min(1,u*4));row=[]
    for j in range(nA+1):
        a=j/nA;x=hw*math.sin(a*math.pi/2)**.35;y=-.22+(.72+.06*bow*bow+.22)*(1-math.cos(a*math.pi/2))-.0
        row.append(V(g2b(x,y,z)))
    rows.append(row)
vs=[[bm.verts.new(p) for p in r]+[bm.verts.new((-p.x,p.y,p.z)) for p in r[1:]] for r in rows]
for i in range(nU):
    n=len(vs[i])
    for j in range(nA):
        bm.faces.new((vs[i][j],vs[i+1][j],vs[i+1][j+1],vs[i][j+1]))
        bm.faces.new((vs[i][nA+1+j-1] if j else vs[i][0],vs[i][nA+1+j],vs[i+1][nA+1+j],vs[i+1][nA+1+j-1] if j else vs[i+1][0]))
bm.faces.new([vs[0][k] for k in range(nA,-1,-1)]+[vs[0][nA+1+k] for k in range(nA)])
me=bpy.data.meshes.new('yh');bm.normal_update();bm.to_mesh(me);bm.free();yh=bpy.data.objects.new('yh',me);bpy.context.collection.objects.link(yh)
bpy.context.view_layer.objects.active=yh;bpy.ops.object.select_all(action='DESELECT');yh.select_set(True)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.shade_auto_smooth(angle=math.radians(45));yh.data.materials.append(YWHITE)
P=[yh,gbox(1.7,.1,4.9,0,.75,0,TEAK,.01),gbox(1.96,.12,5.06,0,.05,0,GOLD,.02),gbox(1.95,.14,5.05,0,.72,0,GOLD,.02)]
P+=[gbox(1.4,.85,1.6,0,1.2,-1.6,YPURP,.05),gbox(1.5,.08,1.7,0,1.66,-1.6,GOLD,.02)]
for sx in(-1,1):
    for k in range(3):P.append(gbox(.03,.3,.36,sx*.71,1.25,-2.1+k*.5,YGLASS,.01))
P.append(gbox(1.0,.32,.03,0,1.28,-.79,YGLASS,.01))
P+=[gcyl(.09,5.8,0,3.6,.5,GOLD,r2=.07,verts=12),gcyl(.06,2.4,0,1.1,3.3,GOLD,verts=8,rx=-1.2)]
for sx in(-1,1):
    for k in range(9):P.append(gcyl(.015,.3,sx*.88,.95,-2.2+k*.55,GOLD,verts=6))
    P.append(gcyl(.014,4.5,sx*.88,1.1,0,GOLD,verts=6,rx=math.pi/2))
done(join(P,'yacht'),'yacht',5)

# ---------------- TEMPLE (local units, game scales it 1.4x) ----------------
P=[]
for h,w in((.55,3.4),(1.05,2.7),(1.55,2.0)):P.append(gbox(w,.5,w,0,h-.25,-.4,TSTONE,.04))
P+=[gbox(1.3,.7,1.3,0,2.15,-.4,TSTONE2,.04),gbox(1.5,.18,1.5,0,2.6,-.4,TSTONE,.03)]
for k in range(4):P.append(gbox(.9,.2,.4,0,.1+k*.25,1.3-k*.22,TSTONE2,.03))
for sx in(-1,1):
    P.append(gbox(.24,1.5,.24,sx*.62,1.2,1,TSTONE2,.03));P.append(gbox(.32,.12,.32,sx*.62,.48,1,TSTONE,.02));P.append(gbox(.32,.12,.32,sx*.62,1.92,1,TSTONE,.02))
P.append(gbox(1.5,.22,.3,0,1.98,1,TSTONE2,.03))
for k in range(5):P.append(gbox(.16,.16,.06,-.5+k*.25,1.98,1.16,TSTONE,.01))
for sx in(-1,1):
    for x,y,z in((1.2,.55,-.4),(.0,.55,1.29)) if False else ():pass
P2=[]
random.seed(11)
for sx in(-1,1):P2.append(blob(.32,g2b(sx*1.5,.65,.95),(1,1,.9),3,.45,.8,90+sx,LEAF));P2.append(blob(.28,g2b(sx*.95,1.25,.5),(1,1,.9),3,.45,.8,95+sx,LEAF))
for k in range(16):
    a=k*.9;r2=1.2+(k%3)*.4;P2.append(blob(.28,g2b(math.cos(a)*r2,.3+(k%4)*.5,-.4+math.sin(a)*r2),(1,1,.7),2,.5,.8,100+k,LEAF))
done(join(P+P2,'temple'),'temple',6)

# ---------------- CALDERA rim (obsidian) + glowing cracks ----------------
P=[]
for k in range(11):
    a=k/11*6.28;o=blob(.42,g2b(math.cos(a)*1.15,.15,math.sin(a)*1.15),(1,1,1.1),3,.6,1.6,120+k,OBS,smooth=False);bpy.ops.object.shade_auto_smooth(angle=math.radians(35));P.append(o)
P.append(gcyl(1.15,.1,0,-.02,0,OBS,verts=24))
G=[]
for k in range(11):
    a=k/11*6.28+.29;G.append(gbox(.05,.03,.5,math.cos(a)*1.25,.06,math.sin(a)*1.25,GLOWM,.005,ry=-a))
done(join(P,'caldera'),'caldera',7);done(join(G,'caldera_glow'),'caldera_glow',8)

bake_export(assets,OUT,RES,'story',samples=10)
print('STORY OK tris',sum(tri_count(o) for o in assets))
