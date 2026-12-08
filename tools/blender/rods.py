# Six first-person rods, one per upgrade: Twig, Bamboo, Fiberglass, Carbon, Mythril, Poseidon (a golden trident).
# Same frame as fp_kit's rod: origin at the right hand's grip, +Y along the rod (game -Z), +Z up. Tip at y=1.78 (the line's
# attach point), reel hanging under the seat at the same spot so the crank and left hand still line up.
# Pieces: rod0..rod5 (lit, baked), rod4_glow / rod5_glow (unlit glow, tinted in game).
import sys, math, random
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh
from kit import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/rods.glb'
RES=int(args[1]) if len(args)>1 else 2048
reset(12)
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)

# ---------------- materials ----------------
def m_gloss(name,hexc,rough=.3,metal=0,flake=0):
    m,N,L,bs=new_mat(name);oc=coord(N);col=lin(hexc)
    if flake:
        f=voronoi(N,L,oc,900);fr=ramp(N,[(.85,(1,1,1,1)),(.95,(1.4,1.4,1.3,1))]);L.new(f.outputs['Color'],fr.inputs['Fac']);col=mix(N,L,col,fr.outputs['Color'],1.0,'MULTIPLY')
    layers(N,L,col,bs,rough=rough,dirt=.3,wear=.3,ao_dist=.01,vary=.03,hdark=None);bs.inputs['Metallic'].default_value=metal;return m
def m_thread(name,hexc,sc=900):
    m,N,L,bs=new_mat(name);oc=coord(N)
    w=N.new('ShaderNodeTexWave');w.bands_direction='Y';w.inputs['Scale'].default_value=sc;L.new(oc,w.inputs['Vector'])
    r=ramp(N,[(0,lin(hexc)),(1,(1,1,1,1))]);L.new(w.outputs['Fac'],r.inputs['Fac']);col=mix(N,L,lin(hexc),r.outputs['Color'],.15,'MULTIPLY')
    layers(N,L,col,bs,rough=.6,dirt=.25,wear=0,ao_dist=.005,vary=0,hdark=None,bump=w.outputs['Fac'],bump_str=.3,bump_dist=.0008);return m
def m_cork():
    m,N,L,bs=new_mat('Cork');oc=coord(N)
    v=voronoi(N,L,oc,220);c=ramp(N,[(0,lin('#9a7448')),(.5,lin('#c9a06a')),(1,lin('#d8b47e'))]);L.new(v.outputs['Color'],c.inputs['Fac'])
    pit=voronoi(N,L,oc,90);pr=ramp(N,[(0,lin('#5a3a20')),(.12,(1,1,1,1))]);L.new(pit.outputs['Distance'],pr.inputs['Fac'])
    col=mix(N,L,c.outputs['Color'],pr.outputs['Color'],1.0,'MULTIPLY')
    layers(N,L,col,bs,rough=.9,dirt=.3,wear=.2,ao_dist=.01,vary=.06,hdark=None,bump=pit.outputs['Distance'],bump_str=.5,bump_dist=.002);return m
def m_bark():
    m,N,L,bs=new_mat('Twig');oc=coord(N)
    w=N.new('ShaderNodeTexWave');w.bands_direction='Y';w.inputs['Scale'].default_value=40;w.inputs['Distortion'].default_value=12;w.inputs['Detail'].default_value=6;L.new(oc,w.inputs['Vector'])
    r=ramp(N,[(0,lin('#5a3e26')),(.5,lin('#8a6a44')),(1,lin('#b08a5c'))]);L.new(w.outputs['Fac'],r.inputs['Fac'])
    layers(N,L,r.outputs['Color'],bs,rough=.85,dirt=.5,wear=.4,ao_dist=.01,vary=.08,hdark=None,bump=w.outputs['Fac'],bump_str=.6,bump_dist=.002);return m
def m_bamboo():
    m,N,L,bs=new_mat('Bamboo');oc=coord(N)
    s=N.new('ShaderNodeTexWave');s.bands_direction='X';s.inputs['Scale'].default_value=300;s.inputs['Distortion'].default_value=2;L.new(oc,s.inputs['Vector'])
    n=noise(N,L,oc,8,3);r=ramp(N,[(.3,lin('#b8a058')),(.7,lin('#d8c47a'))]);L.new(n.outputs['Fac'],r.inputs['Fac'])
    col=mix(N,L,r.outputs['Color'],s.outputs['Color'],.08,'OVERLAY')
    layers(N,L,col,bs,rough=.35,dirt=.4,wear=.25,ao_dist=.01,vary=.05,hdark=None,bump=s.outputs['Fac'],bump_str=.1,bump_dist=.0005);return m
def m_carbon():
    m,N,L,bs=new_mat('Carbon');oc=coord(N)
    bk=N.new('ShaderNodeTexChecker');bk.inputs['Scale'].default_value=700;bk.inputs['Color1'].default_value=lin('#1a1c20');bk.inputs['Color2'].default_value=lin('#33363c');L.new(oc,bk.inputs['Vector'])
    layers(N,L,bk.outputs['Color'],bs,rough=.25,dirt=.2,wear=.1,ao_dist=.01,vary=.02,hdark=None);return m
def m_foam(name,hexc):
    m,N,L,bs=new_mat(name);oc=coord(N);n=noise(N,L,oc,400,2)
    layers(N,L,lin(hexc),bs,rough=.95,dirt=.3,wear=.1,ao_dist=.01,vary=.05,hdark=None,bump=n.outputs['Fac'],bump_str=.4,bump_dist=.001);return m
def m_glow(name,hexc):
    m,N,L,bs=new_mat(name);bs.inputs['Base Color'].default_value=lin(hexc);bs.inputs['Roughness'].default_value=.3;return m

CORK=m_cork();TWIG=m_bark();TWINE=m_thread('Twine','#c8a870',300);BAMB=m_bamboo();BAMBN=m_gloss('BambooNode','#8a7034',.5)
FIBER=m_gloss('Fiber','#e8c23a',.25,0,1);EVA=m_foam('Eva','#1c1c1e');CARB=m_carbon();BLUEW=m_thread('BlueWrap','#2a6ae8')
MYTH=m_gloss('Mythril','#b8e0ea',.18,.95,1);PEARL=m_gloss('Pearl','#f4eee0',.2,.1);GOLD=m_gloss('Gold','#e8b440',.22,.95,1);SEAG=m_gloss('SeaGreen','#1f8a7a',.35,.4,1)
SILV=m_gloss('Silver','#c8c8d0',.22,.9);GUN=m_gloss('Gunmetal','#3a3e46',.3,.8,1);REELB=m_gloss('ReelBody','#2a2c32',.35,.35,1);WOODR=m_gloss('WoodReel','#7a5232',.6,0)
LINE=m_thread('Line','#efe6c4');RED=m_thread('RedWrap','#b8302a');GLW=m_glow('Glow','#ffffff')

assets=[]
def done(o,name):o.name=name;o.data.name=name;assets.append(o);print(name,'tris',tri_count(o))
def place(o,i):o.location=(i*1.0,-4,0)

def ycyl(p,r1,r2,y0,y1,mat,verts=16,bev=0,x=0,z=0):
    bpy.ops.mesh.primitive_cone_add(radius1=r1,radius2=r2,depth=y1-y0,vertices=verts,location=(x,(y0+y1)/2,z),rotation=(-math.pi/2,0,0));o=active()
    if bev:mm=o.modifiers.new('b','BEVEL');mm.width=bev;mm.segments=2
    if verts>8:bpy.ops.object.shade_smooth()
    o.data.materials.append(mat);p.append(o);return o
def guide(p,y,r,s,ring=SILV,wrap=RED):
    bpy.ops.mesh.primitive_torus_add(major_radius=.016*s,minor_radius=.0022*s,major_segments=16,minor_segments=6,location=(0,y,-r-.016*s-.008*s),rotation=(math.pi/2,0,0));g=active();g.data.materials.append(ring);p.append(g)
    bpy.ops.mesh.primitive_cone_add(radius1=.002*s,radius2=.0015*s,depth=.016*s,vertices=6,location=(0,y,-r-.005*s));f=active();f.data.materials.append(ring);p.append(f)
    if wrap:ycyl(p,r+.0012,r+.0012,y-.012*s,y+.012*s,wrap,12)
def tip_ring(p,mat=SILV,y=1.781):
    bpy.ops.mesh.primitive_torus_add(major_radius=.004,minor_radius=.0012,major_segments=10,minor_segments=4,location=(0,y,0),rotation=(math.pi/2,0,0));t=active();t.data.materials.append(mat);p.append(t)
def reel(p,body=REELB,trim=SILV,spool=LINE,wood=False):
    p.append(box((.012,.05,.004),(0,-.02,-.018),bevel=.002,mat=body));p.append(box((.008,.012,.03),(0,-.02,-.034),bevel=.003,mat=body))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.028,segments=20,ring_count=12,location=(0,-.035,-.062));bd=active();bd.scale=(.75,1.1,1);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);bpy.ops.object.shade_smooth();bd.data.materials.append(body);p.append(bd)
    q=[ycyl(p,.03,.026,-.005,.02,body,24),ycyl(p,.022,.022,.02,.045,spool,24),ycyl(p,.025,.023,.045,.052,trim,24),ycyl(p,.012,.008,.052,.06,trim,16)]
    for o in q:o.location.z-=.062
    if not wood:
        bpy.ops.mesh.primitive_torus_add(major_radius=.034,minor_radius=.0018,major_segments=24,minor_segments=4,location=(0,.026,-.062),rotation=(math.pi/2,0,0));bl=active()
        bm=bmesh.new();bm.from_mesh(bl.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.004],context='VERTS');bm.to_mesh(bl.data);bm.free();bl.data.materials.append(trim);p.append(bl)
def taper(p,r0,r1,y0,y1,mat,verts=12,segs=12,wob=0,seed=0):
    """tapered blank with optional gentle wobble (twig)"""
    random.seed(seed);bm=bmesh.new();rings=[]
    for i in range(segs+1):
        u=i/segs;y=y0+(y1-y0)*u;r=r0+(r1-r0)*u;ox=math.sin(u*7.1+seed)*wob*(.3+u);oz=math.sin(u*5.3+seed*2)*wob*.6*(.3+u)
        rings.append([bm.verts.new((ox+math.cos(a/verts*6.283)*r*(1+random.uniform(-.08,.08)*(wob>0)),y,oz+math.sin(a/verts*6.283)*r)) for a in range(verts)])
    for i in range(segs):
        for j in range(verts):bm.faces.new((rings[i][j],rings[i][(j+1)%verts],rings[i+1][(j+1)%verts],rings[i+1][j]))
    bm.faces.new(rings[-1][::-1]);bm.faces.new(rings[0])
    me=bpy.data.meshes.new('t');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('t',me);bpy.context.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.shade_smooth()
    o.data.materials.append(mat);p.append(o);return o

# ---------------- 0 Twig Rod: a knobbly bent branch, twine grip, carved wooden spool ----------------
p=[]
taper(p,.019,.005,-.2,1.78,TWIG,10,18,.012,3)
for y,a in((.35,.6),(.8,2.2),(1.2,4.1)):  # stubs where twigs were snapped off
    bpy.ops.mesh.primitive_cone_add(radius1=.007,radius2=.003,depth=.05,vertices=6,location=(math.cos(a)*.012,y,math.sin(a)*.012),rotation=(math.sin(a)*.9,0,-math.cos(a)*.9));s=active();s.data.materials.append(TWIG);p.append(s)
for k in range(10):ycyl(p,.0215,.0215,-.17+k*.022,-.162+k*.022,TWINE,12)
for y,s in((.55,1.0),(1.0,.75),(1.4,.6)):guide(p,y,.012-(y-.15)/1.63*.006,s,TWINE,TWINE)
tip_ring(p,TWINE);reel(p,WOODR,WOODR,TWINE,True)
o=join(p,'rod0');place(o,0);done(o,'rod0')

# ---------------- 1 Bamboo Rod: segmented cane with nodes, cork grip, red silk wraps ----------------
p=[]
ycyl(p,.017,.019,-.20,-.19,BAMBN,20);ycyl(p,.021,.021,-.19,-.07,CORK,24,.004);ycyl(p,.016,.016,-.07,.035,BAMBN,20);ycyl(p,.018,.014,.035,.13,CORK,24,.004)
taper(p,.0125,.005,.13,1.78,BAMB,14,14)
for k in range(7):
    y=.2+k*.23;r=.0125-(y-.13)/1.65*.0075;ycyl(p,r*1.18,r*1.18,y-.006,y+.006,BAMBN,14)
for y,s in((.55,1.0),(1.0,.72),(1.35,.56),(1.6,.44)):guide(p,y,.0115-(y-.15)/1.63*.007,s,SILV,RED)
tip_ring(p);reel(p,REELB,SILV,LINE)
o=join(p,'rod1');place(o,1);done(o,'rod1')

# ---------------- 2 Fiberglass Rod: glossy yellow blank, black foam grips, chrome guides ----------------
p=[]
ycyl(p,.017,.019,-.20,-.19,GUN,20);ycyl(p,.022,.022,-.19,-.07,EVA,24,.004);ycyl(p,.016,.016,-.07,.035,GUN,20);ycyl(p,.02,.014,.035,.14,EVA,24,.004)
ycyl(p,.0125,.0115,.14,.16,BLUEW,16);taper(p,.0118,.0042,.16,1.78,FIBER,14,10)
for y,s in((.5,1.05),(.9,.82),(1.25,.64),(1.55,.5)):guide(p,y,.0115-(y-.15)/1.63*.007,s,SILV,None)
tip_ring(p);reel(p,GUN,SILV,LINE)
o=join(p,'rod2');place(o,2);done(o,'rod2')

# ---------------- 3 Carbon Rod: woven carbon blank, split grip, gunmetal reel, blue wraps ----------------
p=[]
ycyl(p,.017,.02,-.21,-.19,GUN,20);ycyl(p,.021,.021,-.19,-.13,CORK,24,.004);ycyl(p,.02,.02,-.13,-.07,EVA,24,.004);ycyl(p,.016,.016,-.07,.035,GUN,20)
ycyl(p,.018,.012,.035,.11,EVA,24,.004);ycyl(p,.012,.011,.11,.14,BLUEW,16);taper(p,.0108,.0036,.14,1.78,CARB,14,10)
for y,s in((.45,1.0),(.8,.82),(1.1,.66),(1.38,.54),(1.6,.44)):guide(p,y,.0105-(y-.15)/1.63*.0068,s,GUN,BLUEW)
tip_ring(p,GUN);reel(p,GUN,SILV,LINE)
o=join(p,'rod3');place(o,3);done(o,'rod3')

# ---------------- 4 Mythril Rod: pale enchanted metal, pearl grip, crystal pommel, glowing rune bands ----------------
p=[];g=[]
bpy.ops.mesh.primitive_ico_sphere_add(radius=.024,subdivisions=1,location=(0,-.225,0));c=active();c.scale=(1,1.5,1);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);c.data.materials.append(GLW);g.append(c)
ycyl(p,.018,.02,-.205,-.19,MYTH,20);ycyl(p,.02,.02,-.19,-.07,PEARL,24,.004);ycyl(p,.016,.016,-.07,.035,MYTH,20);ycyl(p,.019,.013,.035,.13,PEARL,24,.004)
for y in(-.188,-.072,.037,.128):ycyl(p,.022,.022,y-.004,y+.004,GOLD,20)
taper(p,.0118,.0042,.13,1.78,MYTH,14,10)
for y,s in((.5,1.05),(.9,.82),(1.25,.64),(1.55,.5)):guide(p,y,.0115-(y-.15)/1.63*.007,s,GOLD,None)
for y in(.32,.7,1.08,1.42):r=.0118-(y-.13)/1.65*.0076;ycyl(g,r+.0014,r+.0014,y-.01,y+.01,GLW,12)
tip_ring(p,GOLD);reel(p,MYTH,GOLD,LINE)
o=join(p,'rod4');place(o,4);done(o,'rod4');o=join(g,'rod4_glow');place(o,4);done(o,'rod4_glow')

# ---------------- 5 Poseidon Rod: a golden trident. Coral-wrapped grip, sea-green bands, three barbed prongs; the line runs from the centre prong ----------------
p=[];g=[]
bpy.ops.mesh.primitive_uv_sphere_add(radius=.026,segments=16,ring_count=10,location=(0,-.23,0));pm=active();bpy.ops.object.shade_smooth();pm.data.materials.append(PEARL);p.append(pm)
ycyl(p,.02,.022,-.215,-.19,GOLD,20);ycyl(p,.022,.022,-.19,-.07,SEAG,24,.004)
for k in range(5):ycyl(p,.0235,.0235,-.18+k*.024,-.172+k*.024,GOLD,20)
ycyl(p,.017,.017,-.07,.035,GOLD,20);ycyl(p,.021,.016,.035,.13,SEAG,24,.004)
taper(p,.0135,.0085,.13,1.16,GOLD,14,10)
for y in(.4,.75,1.05):r=.0135-(y-.13)/1.03*.005;ycyl(p,r+.002,r+.002,y-.008,y+.008,SEAG,14)
# trident head: collar, crossbar, three prongs with barbs; centre prong ends at the tip
ycyl(p,.016,.024,1.14,1.22,GOLD,16,.003)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.022,segments=16,ring_count=10,location=(0,1.235,0));gm=active();bpy.ops.object.shade_smooth();gm.data.materials.append(GLW);g.append(gm)
bm=bmesh.new()
def tube(pts,r0,r1,verts=8):
    pts=[(x*1.45,1.21+(y-1.42)*1.45) for x,y in pts];r0*=1.3;r1*=1.3
    rings=[];n=len(pts)
    for i,(x,y) in enumerate(pts):
        u=i/(n-1);r=r0+(r1-r0)*u
        if i<n-1:dx,dy=pts[i+1][0]-x,pts[i+1][1]-y
        else:dx,dy=x-pts[i-1][0],y-pts[i-1][1]
        l=math.hypot(dx,dy);nx,ny=-dy/l,dx/l
        rings.append([bm.verts.new((x+nx*r*math.cos(a/verts*6.283),y+ny*r*math.cos(a/verts*6.283),r*math.sin(a/verts*6.283))) for a in range(verts)])
    for i in range(n-1):
        for j in range(verts):bm.faces.new((rings[i][j],rings[i][(j+1)%verts],rings[i+1][(j+1)%verts],rings[i+1][j]))
    tipv=bm.verts.new((pts[-1][0]+(pts[-1][0]-pts[-2][0])*.6,pts[-1][1]+(pts[-1][1]-pts[-2][1])*.6,0))
    for j in range(verts):bm.faces.new((rings[-1][j],rings[-1][(j+1)%verts],tipv))
    bm.faces.new(rings[0][::-1])
# crossbar: a shallow curve from prong to prong
tube([(-.075,1.475),(-.04,1.44),(0,1.432),(.04,1.44),(.075,1.475)],.009,.009,10)
tube([(0,1.42),(0,1.62),(0,1.745)],.0085,.0045)  # centre prong, point at y~1.77
for sx in(-1,1):tube([(sx*.075,1.47),(sx*.08,1.56),(sx*.07,1.65),(sx*.058,1.70)],.008,.0042)  # side prongs curving in
for sx in(-1,0,1):  # barbs
    bx=sx*.064 if sx else 0;by=1.655 if sx else 1.70
    for d in((-1,1) if not sx else (-sx,)):tube([(bx,by),(bx+d*.012,by-.02),(bx+d*.022,by-.045)],.0045,.002,6)
me=bpy.data.meshes.new('tri');bm.normal_update();bm.to_mesh(me);bm.free();tri=bpy.data.objects.new('tri',me);bpy.context.collection.objects.link(tri)
bpy.context.view_layer.objects.active=tri;tri.select_set(True);bpy.ops.object.shade_smooth();tri.data.materials.append(GOLD);p.append(tri)
for y,s in((.55,.9),(.95,.7)):guide(p,y,.012,s,GOLD,SEAG)
tip_ring(p,GOLD,1.781);reel(p,SEAG,GOLD,LINE)
o=join(p,'rod5');place(o,5);done(o,'rod5');o=join(g,'rod5_glow');place(o,5);done(o,'rod5_glow')

bake_export(assets,OUT,RES,'rods')
print('RODS OK tris',sum(tri_count(o) for o in assets))
