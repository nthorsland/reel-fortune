# Polish kit (build 14): the rebuilt jungle temple, soft clouds, and the music effect pieces.
# temple: modelled in the game group's local units (game scales it 1.4x); front faces game +Z (Blender -Y). The game keeps
#   its own door, rune, vines, pedestal and egg, so the portal opening is at x -.5..5, y .25..1.7, z ~1.0.
# temple_glow: carved glyph inlays that glow faintly (unlit, tinted in game).
# cloud_a/b/c: puffy cumulus clusters, unit-ish size (~10 wide), base at z=0.
# fx_note, fx_petal, fx_flake, fx_spark, fx_shard, fx_ring, fx_bomb: small music-effect pieces drawn unlit and tinted.
import sys, math, random
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh, mathutils
from kit import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/polish_kit.glb'
RES=int(args[1]) if len(args)>1 else 2048
reset(12)
V=mathutils.Vector
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def g2b(x,y,z):return (x,-z,y)

# ---------------- materials ----------------
def stone(name,c1,c2,scale=2.6,moss=.5,rowh=.25,bw=.6):
    m,N,L,bs=new_mat(name);oc=coord(N)
    bk=N.new('ShaderNodeTexBrick');bk.inputs['Scale'].default_value=scale;bk.offset=.5;bk.inputs['Mortar Size'].default_value=.025;bk.inputs['Brick Width'].default_value=bw;bk.inputs['Row Height'].default_value=rowh
    bk.inputs['Mortar Smooth'].default_value=.3
    bk.inputs['Color1'].default_value=lin(c1);bk.inputs['Color2'].default_value=lin(c2);bk.inputs['Mortar'].default_value=lin('#2a3024');L.new(oc,bk.inputs['Vector'])
    n=noise(N,L,oc,6,6);nr=ramp(N,[(.3,(.78,.78,.76,1)),(.7,(1.06,1.05,1,1))]);L.new(n.outputs['Fac'],nr.inputs['Fac'])
    cr=noise(N,L,oc,22,8,.7);crr=ramp(N,[(.46,(.55,.55,.5,1)),(.5,(1,1,1,1))]);L.new(cr.outputs['Fac'],crr.inputs['Fac'])
    col=mix(N,L,bk.outputs['Color'],nr.outputs['Color'],1.0,'MULTIPLY');col=mix(N,L,col,crr.outputs['Color'],1.0,'MULTIPLY')
    h=N.new('ShaderNodeMath');h.operation='MULTIPLY_ADD';L.new(n.outputs['Fac'],h.inputs[0]);h.inputs[1].default_value=.4;L.new(bk.outputs['Fac'],h.inputs[2])
    layers(N,L,col,bs,rough=.9,dirt=.65,wear=.4,moss=lin('#3f8a2c'),moss_amt=(.35+.3*(1-moss),.7),ao_dist=.35,ao_col=lin('#2a3a22'),hmin=-.2,hmax=2.6,hdark=lin('#5a6a4a'),bump=h.outputs[0],bump_str=.8);return m
def leaf(name,c1,c2):
    m,N,L,bs=new_mat(name);oc=coord(N);v=voronoi(N,L,oc,10);g=ramp(N,[(0,lin(c1)),(1,lin(c2))]);L.new(v.outputs['Color'],g.inputs['Fac'])
    col=mix(N,L,g.outputs['Color'],lin('#8ad05a'),up_mask(N,L,.55,1),'MIX')
    inv=N.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;L.new(v.outputs['Distance'],inv.inputs[1])
    layers(N,L,col,bs,rough=.6,dirt=.6,wear=0,ao_dist=.3,ao_col=lin('#0a2a14'),hdark=None,bump=inv.outputs[0],bump_str=.6);return m
def flat(name,hexc,rough=.6,dirt=.4):
    m,N,L,bs=new_mat(name);layers(N,L,lin(hexc),bs,rough=rough,dirt=dirt,wear=.2,ao_dist=.15,vary=.05,hdark=None);return m
def cloudm():
    m,N,L,bs=new_mat('Cloud');oc=coord(N);sz=N.new('ShaderNodeSeparateXYZ');L.new(oc,sz.inputs['Vector'])
    mp=N.new('ShaderNodeMapRange');mp.inputs['From Min'].default_value=0;mp.inputs['From Max'].default_value=2.6;L.new(sz.outputs['Z'],mp.inputs['Value'])
    r=ramp(N,[(0,lin('#9aa8c8')),(.45,lin('#e8ecf6')),(1,(1,1,1,1))]);L.new(mp.outputs['Result'],r.inputs['Fac'])
    ao=N.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=2.5;ao.samples=8;aor=ramp(N,[(0,lin('#b8c0d8')),(1,(1,1,1,1))]);L.new(ao.outputs['AO'],aor.inputs['Fac'])
    col=mix(N,L,r.outputs['Color'],aor.outputs['Color'],1.0,'MULTIPLY');L.new(col,bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=1;return m

TST=stone('TStone','#8a9478','#76806a');TST2=stone('TStone2','#9aa488','#86907a',scale=3.4,rowh=.5,bw=.9);TCAP=stone('TCap','#a8ae92','#969c80',scale=4,moss=.9,rowh=1,bw=.5)
TDARK=flat('TDark','#1e2418',.9,.6);LEAFM=leaf('TLeaf','#1e5e22','#3f9a34');FERN=leaf('TFern','#226a26','#4aa834');VINE=flat('TVine','#2f6a22',.7,.3);ROOT=flat('TRoot','#4a3a28',.85,.5)
GLOWM=flat('TGlow','#ffffff',.5,.05);CLOUD=cloudm();FXM=flat('FX','#ffffff',.5,.02)

assets=[]
def done(o,name,i):o.name=name;o.data.name=name;o.location=(i%5*16,-24-(i//5)*16,0);assets.append(o);print(name,'tris',tri_count(o))
def gbox(sx,sy,sz,x,y,z,mat,bev=.02,rx=0,ry=0,rz=0):return box((sx,sz,sy),g2b(x,y,z),rot=(rx,-rz,ry),bevel=bev,mat=mat)
def gcyl(r,h,x,y,z,mat,r2=None,verts=12,rx=0,ry=0,rz=0):
    o=cyl(r,h,g2b(x,y,z),rot=(rx,-rz,ry),verts=verts,mat=mat,bevel=.008,r2=r2)
    if verts>6:bpy.ops.object.shade_smooth()
    return o
def frustum(w0,d0,w1,d1,h,x,y,z,mat,bev=.03):
    """battered (sloped) block: bottom w0 x d0, top w1 x d1, height h, base centre at game (x,y,z)"""
    bm=bmesh.new();vs=[]
    for (w,d,yy) in((w0,d0,0),(w1,d1,h)):
        for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1)):vs.append(bm.verts.new(g2b(x+sx*w/2,y+yy,z+sz*d/2)))
    for f in((0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)):bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new('fr');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('fr',me);bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o;o.select_set(True)
    if bev:mm=o.modifiers.new('b','BEVEL');mm.width=bev;mm.segments=2
    o.data.materials.append(mat);return o
def tube(pts,r0,r1,mat,verts=6):
    bm=bmesh.new();rings=[]
    for i,p in enumerate(pts):
        t=i/(len(pts)-1);r=r0+(r1-r0)*t;q=V(g2b(*p))
        rings.append([bm.verts.new((q.x+math.cos(k/verts*6.283)*r,q.y+math.sin(k/verts*6.283)*r,q.z)) for k in range(verts)])
    for i in range(len(rings)-1):
        for k in range(verts):j=(k+1)%verts;bm.faces.new((rings[i][k],rings[i][j],rings[i+1][j],rings[i+1][k]))
    me=bpy.data.meshes.new('vine');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('vine',me);bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.shade_smooth();o.data.materials.append(mat);return o
def leafy(x,y,z,r,seed,sq=.55,mat=None):
    """a bush that sits ON the surface at game height y (its base, not its centre)"""
    o=blob(r,(0,0,0),(1,1,sq),2,.45,.9,seed,mat or LEAFM);zmin=min(v.co.z for v in o.data.vertices)
    for v in o.data.vertices:v.co.z-=zmin+r*.08
    o.location=g2b(x,y,z);return o
def fernp(x,y,z,s,seed,mat=None):
    random.seed(seed);parts=[]
    for k in range(6):
        a=k*1.05+random.uniform(-.2,.2);n=7;ca,sa=math.cos(a),math.sin(a);px,py=-sa,ca;Vv=[];F=[]
        for i in range(n+1):
            t=i/n;d=.5*s*t;zz=.03+.42*s*t-.5*s*t*t;xx,yy=ca*d,sa*d;w=.08*s*math.sin(math.pi*min(1,t*1.05))**.6
            Vv+=[(xx,yy,zz+.01),(xx+px*w,yy+py*w,zz-.02),(xx-px*w,yy-py*w,zz-.02)]
            if i:b=(i-1)*3;c=i*3;F+=[(b,c,c+1,b+1),(b,b+2,c+2,c)]
        me=bpy.data.meshes.new('f');me.from_pydata(Vv,[],F);o=bpy.data.objects.new('f',me);bpy.context.collection.objects.link(o);o.data.materials.append(mat or FERN);parts.append(o)
    o=join(parts,'fern');o.location=g2b(x,y,z);return o

# ================= TEMPLE =================
# Stepped pyramid: four battered tiers of carved block, a shrine on top with a corbelled roof comb, side stairways,
# a deep front portal with carved jambs and a glyph lintel, serpent heads flanking the steps, moss, roots and vines.
P=[];G=[];random.seed(5)
ZC=-.55  # pyramid centre (game z)
tiers=[(3.7,3.5,.62),(3.0,2.85,.58),(2.35,2.2,.55),(1.75,1.6,.5)]
y=0
for k,(w,d,h) in enumerate(tiers):
    P.append(frustum(w,d,w-.16,d-.16,h,0,y,ZC,TST if k%2==0 else TST2,.04))
    P.append(frustum(w-.1,d-.1,w-.12,d-.12,.06,0,y+h,ZC,TCAP,.015))  # capstone ledge
    # band of carved glyph blocks along each tier front and sides
    for i in range(int(w/.42)):
        gx=-w/2+.28+i*.42
        if abs(gx)<.75 and k<2:continue
        P.append(gbox(.22,.18,.05,gx,y+h*.5,ZC+(d-.08)/2+.01,TDARK,.01))
        G.append(gbox(.12,.08,.02,gx,y+h*.5,ZC+(d-.08)/2+.04,GLOWM,.004))
    y+=h+.06
YT=y
# shrine on top: walls, doorway shadow, flat roof, roof comb
P.append(gbox(1.25,.75,1.1,0,YT+.375,ZC,TST2,.03));P.append(gbox(.5,.55,.04,0,YT+.3,ZC+.56,TDARK,.005))
P.append(gbox(1.45,.12,1.3,0,YT+.81,ZC,TCAP,.02));P.append(frustum(1.2,1.0,.6,.4,.32,0,YT+.87,ZC,TST,.02))
P.append(gbox(.55,.42,.12,0,YT+1.4,ZC-.05,TST2,.015))
for sx in(-1,1):P.append(gbox(.14,.2,.12,sx*.33,YT+1.28,ZC-.05,TST,.01))
G.append(gbox(.18,.18,.02,0,YT+1.42,ZC+.02,GLOWM,.004))
# side stairways up the left and right faces
for sx in(-1,1):
    n=16
    for i in range(n):
        u=i/(n-1);yy=.06+u*(YT-.12);xx=sx*(3.7/2+.32-u*(3.7-1.75)/2)
        P.append(gbox(.42,.14,.78,xx,yy,ZC,TCAP if i%2 else TST2,.012))
    for zz in(-.44,.44):  # balustrades
        for i in range(n-1):
            u=(i+.5)/(n-1);yy=.14+u*(YT-.12);xx=sx*(3.7/2+.32-u*(3.7-1.75)/2)
            P.append(gbox(.16,.18,.08,xx,yy,ZC+zz,TST,.012))
# front portal (the game's door slides inside it): thick jambs, stepped lintel with glyph, threshold, two low steps
for sx in(-1,1):
    P.append(gbox(.34,1.85,.5,sx*.68,.925,1.0,TST2,.03))
    for yy in(.45,1.05,1.55):P.append(gbox(.38,.1,.54,sx*.68,yy,1.0,TCAP,.015))
    G.append(gbox(.08,.32,.02,sx*.68,.75,1.26,GLOWM,.004));G.append(gbox(.08,.32,.02,sx*.68,1.3,1.26,GLOWM,.004))
P.append(gbox(1.75,.32,.56,0,1.99,1.0,TST,.03));P.append(gbox(1.95,.12,.62,0,2.21,1.0,TCAP,.02));P.append(gbox(1.15,.2,.5,0,2.36,.98,TST2,.02))
G.append(gbox(.5,.1,.02,0,1.99,1.29,GLOWM,.004))
P.append(gbox(1.05,.05,.6,0,.03,1.0,TDARK,.005))  # dark recess floor
P.append(gbox(1.0,1.75,.06,0,.95,.73,TDARK,.005))  # recess back
P.append(gbox(1.6,.12,.5,0,.19,1.45,TCAP,.02));P.append(gbox(1.9,.1,.4,0,.06,1.82,TST2,.02))
# serpent heads at the foot of the portal
for sx in(-1,1):
    hx=sx*1.15;hd=blob(.22,(0,0,0),(1,1.35,.8),2,.12,1.4,60+sx,TST2,smooth=False);bpy.ops.object.shade_auto_smooth(angle=math.radians(40));hd.location=g2b(hx,.22,1.62);P.append(hd)
    P.append(gbox(.3,.08,.2,hx,.12,1.85,TST,.02))  # lower jaw
    for ex in(-.08,.08):G.append(gcyl(.03,.02,hx+ex,.33,1.83,GLOWM,verts=8,rx=math.pi/2))
# fallen and leaning blocks resting on the ground
for (x,z,r,s) in((-2.4,1.1,.4,(.4,.3,.34)),(2.5,.6,-.3,(.36,.28,.3)),(-2.2,-2.0,.9,(.42,.32,.3)),(1.7,1.9,.2,(.3,.24,.3)),(2.6,-1.6,1.3,(.34,.3,.4))):
    P.append(gbox(s[0],s[1],s[2],x,s[1]/2-.02,z,TST,.03,ry=r,rx=.06,rz=-.05))
# roots gripping the base and vines hanging off ledges
for k in range(9):
    a=k/9*6.283+.3;x0=math.cos(a)*2.05;z0=ZC+math.sin(a)*1.95
    if z0>.6 and abs(x0)<1.2:continue
    P.append(tube([(x0*.86,.6,z0*.86+ZC*.14),(x0*.97,.32,z0*.97+ZC*.03),(x0*1.07,.08,z0*1.07),(x0*1.2,-.04,z0*1.2)],.07,.03,ROOT,7))
y=0
for k,(w,d,h) in enumerate(tiers[:3]):
    y+=h+.06
    for i in range(5):
        side=random.choice([-1,1]);along=random.uniform(-.42,.42)
        if random.random()<.5:x=along*w;z=ZC+side*(d/2-.02);dz=side;dx=0
        else:x=side*(w/2-.02);z=ZC+along*d;dx=side;dz=0
        if z>.4 and abs(x)<1.0:continue
        L=random.uniform(.35,.8)*(1+k*.2);pts=[(x+dx*.01*j,y-L*j/5,z+dz*(.02+.01*j)+math.sin(j*1.7)*.02) for j in range(6)]
        P.append(tube(pts,.028,.018,VINE,5))
        for j in range(1,5,2):P.append(leafy(pts[j][0],pts[j][1]-.04,pts[j][2],.06,200+k*10+i*2+j,.7,LEAFM))
# plants that sit on things: bushes on ledges and at the base, ferns on the steps
for k,(w,d,h) in enumerate(tiers):
    pass
y=0
for k,(w,d,h) in enumerate(tiers[:3]):
    y+=h+.06;nw,nd=tiers[k+1][0],tiers[k+1][1]
    for (x,z) in((-w/2+.2,ZC+d/2-.2),(w/2-.2,ZC-d/2+.2),(w/2-.22,ZC+d/2-.25),(-w/2+.25,ZC-d/2+.25)):
        if abs(x)<nw/2-.05 and abs(z-ZC)<nd/2-.05:continue
        P.append(leafy(x,y,z,.2+.04*random.random(),300+k*7+int(x*10),.6))
for (x,z,r) in((-1.95,1.5,.34),(1.95,1.35,.3),(-2.25,-.4,.36),(2.3,-.2,.32),(-1.6,-2.5,.34),(1.4,-2.55,.3),(2.2,1.9,.26),(-2.6,.6,.28)):
    P.append(leafy(x,0,z,r,400+int(x*13+z*7),.62))
for (x,z) in((-1.0,1.7),(1.05,1.75),(-1.4,2.05),(1.5,2.1),(-2.0,.4),(2.05,.2)):P.append(fernp(x,0,z,.9+random.random()*.4,int(x*31+z*17)))
done(join(P,'temple'),'temple',0);done(join(G,'temple_glow'),'temple_glow',1)

# ================= CLOUDS =================
def cloud(name,i,seed,n,spread):
    random.seed(seed);parts=[]
    for k in range(n):
        x=random.uniform(-spread,spread);y=random.uniform(-spread*.35,spread*.35);r=random.uniform(1.2,2.3)*(1-abs(x)/spread*.45)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=20,ring_count=12,location=(x,y,r*.55+random.uniform(0,.5)));parts.append(active())
    o=join(parts,name);rm=o.modifiers.new('r','REMESH');rm.mode='VOXEL';rm.voxel_size=.32;bpy.ops.object.modifier_apply(modifier='r')
    sm=o.modifiers.new('s','SMOOTH');sm.iterations=12;sm.factor=.8;bpy.ops.object.modifier_apply(modifier='s')
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<.35],context='VERTS')
    for v in bm.verts:
        if v.co.z<.8:v.co.z=max(.35,v.co.z)
    bm.to_mesh(o.data);bm.free()
    dc=o.modifiers.new('d','DECIMATE');dc.ratio=.35;bpy.ops.object.modifier_apply(modifier='d')
    bpy.ops.object.shade_smooth();o.data.materials.append(CLOUD);done(o,name,i)
cloud('cloud_a',2,7,9,5);cloud('cloud_b',3,11,7,4);cloud('cloud_c',4,13,12,6.5)

# ================= MUSIC EFFECT PIECES (unlit and tinted in game, so their texture is plain) =================
def note():
    p=[];bpy.ops.mesh.primitive_uv_sphere_add(radius=.13,segments=12,ring_count=8,location=(0,0,.12));h=active();h.scale=(1.25,.55,.9);h.rotation_euler=(0,-.45,0);p.append(h)
    p.append(box((.035,.035,.62),(.14,0,.42),bevel=.01))
    bm=bmesh.new()  # the flag
    for k in range(6):
        u=k/5;pass
    p.append(box((.22,.035,.07),(.24,0,.66),rot=(0,.6,0),bevel=.01))
    for o in p:o.data.materials.append(FXM)
    return join(p,'fx_note')
done(note(),'fx_note',5)
def petal():
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.2,segments=12,ring_count=6);o=active();o.scale=(1,.55,.12)
    bpy.ops.object.transform_apply(scale=True)
    for v in o.data.vertices:v.co.z+=(v.co.x**2)*1.4;v.co.y*=1-max(0,-v.co.x)*1.8
    bpy.ops.object.shade_smooth();o.data.materials.append(FXM);return o
done(petal(),'fx_petal',6)
def flake():
    p=[]
    for k in range(3):
        b=box((.5,.045,.03),(0,0,0),rot=(0,0,k*math.pi/3),bevel=0);p.append(b)
        for sgn in(-1,1):
            for d in(.13,.2):
                for t in(-1,1):p.append(box((.1,.03,.03),(sgn*d*math.cos(k*math.pi/3)-sgn*.03*math.cos(k*math.pi/3+t*1.0),sgn*d*math.sin(k*math.pi/3)-sgn*.03*math.sin(k*math.pi/3+t*1.0),0),rot=(0,0,k*math.pi/3+t*.9),bevel=0))
    for o in p:o.data.materials.append(FXM)
    return join(p,'fx_flake')
done(flake(),'fx_flake',7)
def spark():
    bm=bmesh.new();c=bm.verts.new((0,0,0));top=bm.verts.new((0,0,.06));bot=bm.verts.new((0,0,-.06));pts=[]
    for k in range(8):
        a=k/8*6.283;r=.3 if k%2==0 else .08;pts.append(bm.verts.new((math.cos(a)*r,math.sin(a)*r,0)))
    for k in range(8):bm.faces.new((pts[k],pts[(k+1)%8],top));bm.faces.new((pts[(k+1)%8],pts[k],bot))
    me=bpy.data.meshes.new('sp');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('fx_spark',me);bpy.context.collection.objects.link(o);o.data.materials.append(FXM);return o
done(spark(),'fx_spark',8)
def shard():
    p=[]
    for k,(h,r,tx,tz) in enumerate(((1.6,.22,0,0),(1.0,.15,.18,.35),(.8,.12,-.2,-.25),(.6,.1,.05,-.4))):
        bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=0,depth=h,vertices=6,location=(0,0,h/2-.1),rotation=(tx,tz,k));o=active();o.data.materials.append(FXM);p.append(o)
    return join(p,'fx_shard')
done(shard(),'fx_shard',9)
def ring():
    bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=.025,major_segments=64,minor_segments=4);o=active();o.scale=(1,1,.3);bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(FXM);return o
done(ring(),'fx_ring',10)
def bomb():
    o=blob(.3,(0,0,0),(1,1,1),2,.5,1.2,91,FXM,smooth=False);return o
done(bomb(),'fx_bomb',11)

# ================= SKY CRITTERS (replace the code-shape butterflies, jungle birds, reef jellyfish) =================
WINGM=flat('Wing','#ffffff',.6,.15);BODYM=flat('BugBody','#3a2a22',.7,.3)
def wing():
    # one butterfly wing, hinge on the X axis at origin, spreading along +X; forewing + hindwing with a vein pattern baked in as darker rim
    bm=bmesh.new();pts=[(0,.02),(.12,.16),(.3,.2),(.42,.12),(.38,.0),(.3,-.05),(.34,-.16),(.24,-.26),(.1,-.22),(0,-.06)]
    vs=[bm.verts.new((x,y,0)) for x,y in pts];c=bm.verts.new((.15,-.02,.01));
    for k in range(len(vs)):bm.faces.new((c,vs[k],vs[(k+1)%len(vs)]))
    me=bpy.data.meshes.new('w');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('fx_wing',me);bpy.context.collection.objects.link(o);o.data.materials.append(WINGM);return o
done(wing(),'fx_wing',12)
def bugbody():
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.03,segments=8,ring_count=6);o=active();o.scale=(.7,3.2,.7);bpy.ops.object.transform_apply(scale=True);bpy.ops.object.shade_smooth();o.data.materials.append(BODYM)
    p=[o]
    for sx in(-1,1):p.append(cyl(.004,.08,(sx*.02,.12,.02),rot=(-1.1,0,sx*.4),verts=4,mat=BODYM,bevel=0))
    return join(p,'fx_bug')
done(bugbody(),'fx_bug',13)
# parrot: body (with head, beak, tail) and one wing (hinge on Y axis at origin, spreading along +X); game mirrors it
RED=flat('ParrotRed','#e8382a',.6,.3);BLU=flat('ParrotBlue','#2a7ad8',.6,.3);YEL=flat('ParrotYel','#ffd23f',.6,.3);BEAK=flat('Beak','#e8e0c8',.5,.3);EYE=flat('BirdEye','#141414',.3,.1)
def parrot():
    p=[];bpy.ops.mesh.primitive_uv_sphere_add(radius=.16,segments=14,ring_count=10,location=(0,0,0));b=active();b.scale=(.85,1.6,.9);bpy.ops.object.transform_apply(scale=True);bpy.ops.object.shade_smooth();b.data.materials.append(RED);p.append(b)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.12,segments=12,ring_count=8,location=(0,-.28,.1));h=active();bpy.ops.object.shade_smooth();h.data.materials.append(RED);p.append(h)
    bpy.ops.mesh.primitive_cone_add(radius1=.05,radius2=.005,depth=.13,vertices=8,location=(0,-.4,.06),rotation=(math.radians(110),0,0));k=active();k.data.materials.append(BEAK);p.append(k)
    for sx in(-1,1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.022,segments=8,ring_count=6,location=(sx*.09,-.33,.14));e=active();e.data.materials.append(EYE);p.append(e)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.035,segments=8,ring_count=6,location=(sx*.08,-.31,.13));e=active();e.data.materials.append(BEAK);p.append(e)
    for k,(m,w,l) in enumerate(((BLU,.05,.55),(RED,.04,.5),(YEL,.035,.42))):
        p.append(box((w*2,l,.015),(( k-1)*.05,.2+l/2,-.02),rot=(math.radians(-8),0,(k-1)*.12),bevel=.004,mat=m))
    return join(p,'fx_parrot')
done(parrot(),'fx_parrot',14)
def pwing():
    p=[]
    for k,(m,ln,w,y) in enumerate(((RED,.26,.16,0),(YEL,.34,.1,.08),(BLU,.44,.08,.14))):
        p.append(box((ln,w,.02),(ln/2,y-.04,0),bevel=.005,mat=m))
    return join(p,'fx_pwing')
done(pwing(),'fx_pwing',15)
JELM=flat('Jelly','#ffffff',.2,.05)
def jelly():
    p=[];bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=24,ring_count=12);b=active()
    bm=bmesh.new();bm.from_mesh(b.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.05],context='VERTS')
    for v in bm.verts:
        a=math.atan2(v.co.y,v.co.x);v.co.z*=.75;r=math.hypot(v.co.x,v.co.y)
        if v.co.z<.12:f=1+.08*math.sin(a*8);v.co.x*=f;v.co.y*=f
    bm.to_mesh(b.data);bm.free();sl=b.modifiers.new('s','SOLIDIFY');sl.thickness=.04;bpy.ops.object.modifier_apply(modifier='s');bpy.ops.object.shade_smooth();b.data.materials.append(JELM);p.append(b)
    for k in range(4):  # frilly oral arms
        a=k*1.57+.4;pts=[(math.cos(a)*.18+math.sin(j*1.3+k)*.06,math.sin(a)*.18+math.cos(j*1.1+k)*.06,-j*.32) for j in range(8)]
        p.append(tube_b(pts,.07,.02,JELM))
    for k in range(10):
        a=k/10*6.283;pts=[(math.cos(a)*.85,math.sin(a)*.85,-j*.4) for j in range(7)]
        p.append(tube_b(pts,.018,.008,JELM,4))
    return join(p,'fx_jelly')
def tube_b(pts,r0,r1,mat,verts=6):
    bm=bmesh.new();rings=[]
    for i,q in enumerate(pts):
        t=i/(len(pts)-1);r=r0+(r1-r0)*t;rings.append([bm.verts.new((q[0]+math.cos(k/verts*6.283)*r,q[1]+math.sin(k/verts*6.283)*r,q[2])) for k in range(verts)])
    for i in range(len(rings)-1):
        for k in range(verts):j=(k+1)%verts;bm.faces.new((rings[i][k],rings[i][j],rings[i+1][j],rings[i+1][k]))
    me=bpy.data.meshes.new('tb');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('tb',me);bpy.context.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.shade_smooth();o.data.materials.append(mat);return o
done(jelly(),'fx_jelly',16)

def pre_export():pass
bake_export(assets,OUT,RES,'polish')
print('POLISH OK tris',sum(tri_count(o) for o in assets))
