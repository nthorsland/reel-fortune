# The angler, built as one piece per joint so the game's existing animation drives it.
# Blender axes: +Z up, -Y = the way he faces (game +Z), +X = game +X. Each piece's origin sits on its joint:
#   core (hips at ground origin), thigh_l/r (hip), shin_l/r (knee), uarm_l/r (shoulder), farm_l/r (elbow), head (neck, game scales it 1.2x).
# Jacket pieces (*_j) are baked light so the game can tint them with each player's color.
import sys, math, random
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh, mathutils
from kit import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/hero.glb'
RES=int(args[1]) if len(args)>1 else 2048
reset(12)
V=mathutils.Vector
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)

# ---------------- materials ----------------
def fabric(name,c1,c2,weave=120,fold=7,rough=.85,bump=.3,moss=None):
    m,N,L,bs=new_mat(name);oc=coord(N)
    w1=N.new('ShaderNodeTexWave');w1.bands_direction='X';w1.inputs['Scale'].default_value=weave;L.new(oc,w1.inputs['Vector'])
    w2=N.new('ShaderNodeTexWave');w2.bands_direction='Z';w2.inputs['Scale'].default_value=weave;L.new(oc,w2.inputs['Vector'])
    wv=mix(N,L,w1.outputs['Color'],w2.outputs['Color'],.5,'MIX')
    fl=noise(N,L,oc,fold,3,.5,1.2);fr=ramp(N,[(.3,lin(c1)),(.7,lin(c2))]);L.new(fl.outputs['Fac'],fr.inputs['Fac'])
    col=mix(N,L,fr.outputs['Color'],wv,.1,'OVERLAY')
    h=N.new('ShaderNodeMath');h.operation='MULTIPLY_ADD';L.new(fl.outputs['Fac'],h.inputs[0]);h.inputs[1].default_value=5;L.new(bw(N,L,wv),h.inputs[2])
    layers(N,L,col,bs,rough=rough,dirt=.5,wear=.12,moss=moss,ao_dist=.06,vary=.05,hmin=0,hmax=1.7,hdark=(.86,.86,.9,1),bump=h.outputs[0],bump_str=bump,bump_dist=.004);return m
def knit():
    m,N,L,bs=new_mat('Knit');oc=coord(N)
    mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(70,70,28);L.new(oc,mp.inputs['Vector'])
    v=voronoi(N,L,mp.outputs['Vector'],1);r=ramp(N,[(0,lin('#fbf3e0')),(1,lin('#d8c8a6'))]);L.new(v.outputs['Distance'],r.inputs['Fac'])
    cab=N.new('ShaderNodeTexWave');cab.bands_direction='X';cab.inputs['Scale'].default_value=22;cab.inputs['Distortion'].default_value=2;L.new(oc,cab.inputs['Vector'])
    cr=ramp(N,[(0,(.86,.84,.8,1)),(.5,(1,1,1,1))]);L.new(cab.outputs['Fac'],cr.inputs['Fac'])
    col=mix(N,L,r.outputs['Color'],cr.outputs['Color'],1.0,'MULTIPLY')
    h=N.new('ShaderNodeMath');h.operation='ADD';L.new(v.outputs['Distance'],h.inputs[0]);L.new(cab.outputs['Fac'],h.inputs[1])
    layers(N,L,col,bs,rough=.9,dirt=.45,wear=0,ao_dist=.05,vary=.04,hdark=None,bump=h.outputs[0],bump_str=.4,bump_dist=.003);return m
def m_skin():
    m,N,L,bs=new_mat('Skin');oc=coord(N)
    n=noise(N,L,oc,40,4);r=ramp(N,[(.3,lin('#e2a882')),(.7,lin('#f0bc98'))]);L.new(n.outputs['Fac'],r.inputs['Fac'])
    geo=N.new('ShaderNodeNewGeometry');pr=ramp(N,[(.5,(0,0,0,1)),(.62,(1,1,1,1))]);L.new(geo.outputs['Pointiness'],pr.inputs['Fac'])
    col=mix(N,L,r.outputs['Color'],lin('#c86a5a'),scaled(N,L,pr.outputs['Color'],.6),'MIX')
    wr=noise(N,L,oc,120,3)
    layers(N,L,col,bs,rough=.6,dirt=.4,wear=0,ao_dist=.03,ao_col=lin('#7a3a30'),vary=.05,hdark=None,bump=wr.outputs['Fac'],bump_str=.12,bump_dist=.002);return m
def m_hair():
    m,N,L,bs=new_mat('Beard');oc=coord(N)
    mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(90,90,8);L.new(oc,mp.inputs['Vector'])
    s=noise(N,L,mp.outputs['Vector'],2,6,.7);r=ramp(N,[(.3,lin('#a8a29a')),(.55,lin('#e4dfd5')),(.8,lin('#fbf8f2'))]);L.new(s.outputs['Fac'],r.inputs['Fac'])
    layers(N,L,r.outputs['Color'],bs,rough=.8,dirt=.55,wear=0,ao_dist=.03,ao_col=lin('#6a6058'),vary=.04,hdark=None,bump=s.outputs['Fac'],bump_str=.6,bump_dist=.003);return m
def m_rubber(name,hexc):
    m,N,L,bs=new_mat(name);oc=coord(N);n=noise(N,L,oc,20,3)
    layers(N,L,lin(hexc),bs,rough=.35,dirt=.45,wear=.35,moss=lin('#5a5040'),moss_amt=(.1,.3),ao_dist=.04,vary=.08,hmin=-.5,hmax=-.1,hdark=lin('#3a3028'),bump=n.outputs['Fac'],bump_str=.1);return m
def m_flat(name,hexc,rough=.6,metal=0):
    m,N,L,bs=new_mat(name);layers(N,L,lin(hexc),bs,rough=rough,dirt=.4,wear=.2,ao_dist=.03,vary=.05,hdark=None);bs.inputs['Metallic'].default_value=metal;return m
def m_wicker():
    m,N,L,bs=new_mat('Wicker');oc=coord(N)
    w1=N.new('ShaderNodeTexWave');w1.bands_direction='Z';w1.inputs['Scale'].default_value=60;w1.inputs['Distortion'].default_value=1;L.new(oc,w1.inputs['Vector'])
    w2=N.new('ShaderNodeTexWave');w2.bands_direction='X';w2.inputs['Scale'].default_value=30;L.new(oc,w2.inputs['Vector'])
    wv=mix(N,L,w1.outputs['Color'],w2.outputs['Color'],.5,'MULTIPLY');r=ramp(N,[(0,lin('#7a5230')),(1,lin('#d8a868'))]);L.new(bw(N,L,wv),r.inputs['Fac'])
    layers(N,L,r.outputs['Color'],bs,rough=.8,dirt=.5,wear=.3,ao_dist=.03,hdark=None,bump=bw(N,L,wv),bump_str=.5);return m

JACK=fabric('Jacket','#d8d4cc','#f4f2ee',weave=160,fold=6,rough=.55,bump=.35)   # tinted in game
PANT=fabric('Trousers','#4e4834','#6a6248',weave=140,fold=5)
PATCH=fabric('Patch','#3e3828','#504830',weave=200,fold=9)
KNIT=knit();SKIN=m_skin();HAIR=m_hair();BOOT=m_rubber('Boot','#2e2420');SOLE=m_flat('Sole','#1a1410',.8)
HAT=fabric('Hat','#5e6c3a','#78864a',weave=150,fold=6,rough=.85);BAND=m_flat('HatBand','#3a4128',.7)
LEATH=m_flat('Leather','#5a3a22',.55);WICK=m_wicker();WOOD=m_flat('NetWood','#7a5230',.5);NET=m_flat('Net','#3d4a3e',.8)
EYE=m_flat('Eye','#241812',.2);BRASS=m_flat('Brass','#c8a040',.3,.7);BTN=m_flat('Button','#e8e0c8',.4)
FLYR=m_flat('FlyRed','#ff5a3a',.5);FLYY=m_flat('FlyYel','#ffd23f',.5);FLYB=m_flat('FlyBlue','#3aa8ff',.5)

assets=[]
def done(o,name,i):o.name=name;o.data.name=name;o.location=(i%6*1.2,-6-(i//6)*1.4,0);assets.append(o);print(name,'tris',tri_count(o))
def sk(P,E,R,mat,sub=1,sy=1.0):
    o=skin_tree(P,E,R,mat,sub)
    if sy!=1.0:o.scale=(1,sy,1);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return o
def ball(r,loc,scale=(1,1,1),mat=None,sub=3,disp=0,seed=0,dscale=1):
    return blob(r,loc,scale,sub,disp,dscale,seed,mat)

# ---------------- core: trousers seat, cable-knit sweater, belt, creel, strap, landing net ----------------
P=[(0,0,.84),(0,0,.98),(0,0,1.14),(0,0,1.3),(0,0,1.4),(-.2,0,1.27),(.2,0,1.27)];R=[.17,.165,.18,.17,.07,.09,.09];E=[(0,1),(1,2),(2,3),(3,4),(3,5),(3,6)]
sweater=sk(P,E,R,KNIT,1,.72)
pel=ball(.17,(0,0,.86),(1.08,.78,.6),PANT);belt=cyl(.178,.04,(0,0,.9),verts=24,mat=LEATH,bevel=.006);bpy.ops.object.shade_smooth()
buck=box((.05,.012,.04),(0,-.135,.9),bevel=.004,mat=BRASS)
neck=cyl(.07,.12,(0,0,1.42),verts=14,mat=SKIN,bevel=0);bpy.ops.object.shade_smooth()
coll=bpy.ops.mesh.primitive_torus_add(major_radius=.085,minor_radius=.03,major_segments=20,minor_segments=8,location=(0,0,1.365));tc=active();tc.scale=(1,.85,1);tc.data.materials.append(KNIT);bpy.ops.object.shade_smooth()
strap=box((.032,.014,.66),(-.005,-.145,1.06),rot=(0,.66,0),bevel=.004,mat=LEATH);strap2=box((.032,.014,.62),(.02,.14,1.08),rot=(0,-.66,0),bevel=.004,mat=LEATH)
creel=box((.1,.19,.14),(-.25,0,.76),rot=(0,-.06,0),bevel=.015,mat=WICK);lid=box((.11,.2,.03),(-.252,0,.84),rot=(0,-.06,0),bevel=.01,mat=LEATH)
nh=cyl(.015,.7,(.07,.215,.98),rot=(0,-.26,0),verts=8,mat=WOOD,bevel=0)
bpy.ops.mesh.primitive_torus_add(major_radius=.115,minor_radius=.012,major_segments=20,minor_segments=6,location=(-.04,.225,1.37),rotation=(math.pi/2,0,0));ring=active();ring.data.materials.append(WOOD)
bpy.ops.mesh.primitive_cone_add(radius1=.105,radius2=.02,depth=.2,vertices=16,location=(-.04,.245,1.27),rotation=(0,0,0));nt=active();nt.scale=(1,.4,1);nt.data.materials.append(NET)
core=join([sweater,pel,belt,buck,neck,tc,strap,strap2,creel,lid,nh,ring,nt],'core');done(core,'core',0)
# jacket shell (tinted): open front, collar, pockets, buttons
P=[(0,0,.74),(0,0,.98),(0,0,1.15),(0,0,1.3),(-.22,0,1.27),(.22,0,1.27)];R=[.2,.19,.205,.195,.11,.11];E=[(0,1),(1,2),(2,3),(3,4),(3,5)]
jk=sk(P,E,R,JACK,1,.74)
bm=bmesh.new();bm.from_mesh(jk.data)
kill=[f for f in bm.faces if f.calc_center_median().y<-.05 and abs(f.calc_center_median().x)<.06 and f.calc_center_median().z<1.33]
kill+=[f for f in bm.faces if f.calc_center_median().z>1.36 and abs(f.calc_center_median().x)<.12]
bmesh.ops.delete(bm,geom=list(set(kill)),context='FACES');bm.to_mesh(jk.data);bm.free()
so=jk.modifiers.new('s','SOLIDIFY');so.thickness=.012;so.offset=1;bpy.context.view_layer.objects.active=jk;bpy.ops.object.modifier_apply(modifier='s')
bpy.ops.mesh.primitive_torus_add(major_radius=.1,minor_radius=.025,major_segments=20,minor_segments=6,location=(0,.012,1.37));jc=active();jc.scale=(1.05,.8,1.3);jc.data.materials.append(JACK)
pk=[box((.095,.02,.085),(sx*.15,-.13,.8),rot=(0,0,sx*.4),bevel=.008,mat=JACK) for sx in(-1,1)]
fl=[box((.1,.024,.025),(sx*.152,-.135,.845),rot=(0,0,sx*.4),bevel=.006,mat=JACK) for sx in(-1,1)]
jacket=join([jk,jc]+pk+fl,'core_j');done(jacket,'core_j',1)
btns=[];[btns.append(cyl(.012,.008,(.075,-.145,1.12-k*.15),rot=(math.pi/2,0,0),verts=10,mat=BTN,bevel=0)) for k in range(3)]
bt=join(btns,'buttons');done(bt,'buttons',2)

# ---------------- legs: canvas trousers with knee patches, tall rubber boots ----------------
for side,sx in(('l',-1),('r',1)):
    th=sk([(0,0,.07),(0,0,-.2),(0,0,-.43)],[(0,1),(1,2)],[.095,.084,.072],PANT,2)
    pa=box((.1,.03,.09),(0,-.06,-.36),bevel=.012,mat=PATCH)
    t=join([th,pa],'thigh_'+side);done(t,'thigh_'+side,3+(sx>0))
    sh=sk([(0,0,.05),(0,0,-.12)],[(0,1)],[.074,.068],PANT,2)
    b1=sk([(0,0,-.06),(0,0,-.3),(0,-.02,-.4),(0,-.1,-.43)],[(0,1),(1,2),(2,3)],[.088,.085,.08,.065],BOOT,1)
    bt2=cyl(.096,.04,(0,0,-.06),verts=16,mat=BOOT,bevel=.01);bpy.ops.object.shade_smooth()
    so=ball(.08,(0,-.05,-.445),(1,1.75,.32),SOLE,2)
    s=join([sh,b1,bt2,so],'shin_'+side);done(s,'shin_'+side,5+(sx>0))

# ---------------- arms: jacket sleeves (tinted), knit cuffs, working hands ----------------
for side,sx in(('l',-1),('r',1)):
    ua=sk([(0,0,.07),(0,0,-.13),(0,0,-.31)],[(0,1),(1,2)],[.092,.08,.072],JACK,2)
    u=join([ua],'uarm_'+side+'_j');done(u,'uarm_'+side+'_j',7+(sx>0))
    fa=sk([(0,0,.06),(0,0,-.17)],[(0,1)],[.072,.063],JACK,2);fj=join([fa],'farm_'+side+'_j');done(fj,'farm_'+side+'_j',9+(sx>0))
    bpy.ops.mesh.primitive_torus_add(major_radius=.052,minor_radius=.018,major_segments=18,minor_segments=8,location=(0,0,-.17));cf=active();cf.data.materials.append(KNIT);bpy.ops.object.shade_smooth()
    P=[(0,0,-.19),(0,-.005,-.24)];E=[(0,1)];R=[.036,.045]
    for k in range(4):
        x=-.03+k*.02;kn=len(P);P.append((x,-.03,-.27));R.append(.012);E.append((1,kn))
        a=len(P);P.append((x,-.045,-.295));R.append(.011);E.append((kn,a));b=len(P);P.append((x,-.025,-.31));R.append(.01);E.append((a,b))
    t1=len(P);P.append((sx*-.036,-.03,-.225));R.append(.014);E.append((1,t1));t2=len(P);P.append((sx*-.04,-.055,-.255));R.append(.012);E.append((t1,t2))
    hd=sk(P,E,R,SKIN,1)
    f=join([cf,hd],'farm_'+side);done(f,'farm_'+side,11+(sx>0))

# ---------------- head: weathered face, bushy brows, big nose, full beard, bucket hat with flies ----------------
hp=[ball(1,(0,0,0),(.13,.138,.148),SKIN,3)]
for sx in(-1,1):
    hp.append(ball(.024,(sx*.128,0,-.008),(1,.8,1.6),SKIN,2))
    hp.append(ball(.016,(sx*.046,-.124,.014),(1.2,.6,.7),EYE,2))
    hp.append(ball(.024,(sx*.05,-.125,.048),(2,.9,.75),HAIR,2,.5,30+sx))
hp.append(ball(.03,(0,-.142,-.016),(1.05,1.1,1.25),SKIN,3));hp.append(ball(.022,(0,-.154,-.038),(1.1,.9,.9),SKIN,2))
random.seed(4)
br=[ball(.12,(0,-.04,-.085),(1.02,1.05,.85),HAIR,3,.35,50)]
for k in range(9):
    a=-1.3+k*.33;br.append(ball(.045,(math.sin(a)*.115,-math.cos(a)*.11+.02,-.1-random.uniform(0,.06)),(1,1,1.3),HAIR,2,.5,60+k))
for sx in(-1,1):br.append(ball(.045,(sx*.045,-.14,-.055),(1.4,.7,.55),HAIR,2,.4,70+sx))
br.append(ball(.11,(0,.04,-.025),(1.05,.9,.75),HAIR,3,.3,80))
hat=[]
bpy.ops.mesh.primitive_cone_add(radius1=.16,radius2=.135,depth=.13,vertices=28,location=(0,0,.12));cr=active();cr.data.materials.append(HAT);bpy.ops.object.shade_smooth();hat.append(cr)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.135,segments=28,ring_count=10,location=(0,0,.18));tp=active();tp.scale=(1,1,.28);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);tp.data.materials.append(HAT);bpy.ops.object.shade_smooth();hat.append(tp)
bpy.ops.mesh.primitive_cone_add(radius1=.25,radius2=.158,depth=.06,vertices=32,location=(0,0,.045),end_fill_type='NOTHING');bm_=active()
so=bm_.modifiers.new('s','SOLIDIFY');so.thickness=.01;bpy.context.view_layer.objects.active=bm_;bpy.ops.object.modifier_apply(modifier='s');bm_.data.materials.append(HAT);bpy.ops.object.shade_smooth();hat.append(bm_)
hat.append(cyl(.161,.03,(0,0,.08),verts=28,mat=BAND,bevel=0))
for (x,y,z,m1,m2,rz) in((.152,.03,.09,FLYR,FLYY,.4),(.14,-.06,.092,FLYB,BTN,-.3)):
    hat.append(ball(.012,(x,-y,z),(1,1,2.3),m1,2));hat.append(box((.01,.004,.04),(x+.004,-y,z+.025),rot=(0,0,rz),bevel=0,mat=m2))
hj=join(hat,'hat');hj.rotation_euler=(.13,0,0);bpy.ops.object.transform_apply(location=False,rotation=True,scale=False);hj.location=(0,0,.06)
head=join(hp+br+[hj],'head');done(head,'head',13)

bake_export(assets,OUT,RES,'hero',samples=10)
print('HERO OK tris',sum(tri_count(o) for o in assets))
