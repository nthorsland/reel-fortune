# 3D catch fish: nine body shapes (fish, round, long, whale, ray, squid, eel, angler, shark). Each is about one unit
# long, nose toward +X, back up (+Z in Blender = +Y in the game), centred on the origin. No textures: the game colours
# them per species in a shader from three colours and a pattern. Vertex colour R = fin, G = eye, B = glow (lure, photophores).
import sys, math, random
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh
from kit import reset, join, tri_count
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/fish3d.glb'
reset(1)
MAT=bpy.data.materials.new('Fish');MAT.use_nodes=True

def finish(o,mask):
    """smooth, give every vertex the mask colour, assign the shared material"""
    me=o.data
    if not me.color_attributes:me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    ca=me.color_attributes['Col']
    for i in range(len(ca.data)):ca.data[i].color=(*mask,1)
    if not me.materials:me.materials.append(MAT)
    return o
def loft(name,prof,n=28,seg=18,x0=-.5,x1=.5,mask=(0,0,0),cap=True):
    """prof(t)->(half-width, half-height, z-offset, bottom-flatten); rings of an ellipse along x"""
    bm=bmesh.new();rows=[]
    for i in range(n+1):
        t=i/n;x=x0+(x1-x0)*t;w,h,zo,fl=prof(t);row=[]
        for j in range(seg):
            a=j/seg*2*math.pi;s=math.sin(a);hh=h*(fl if s<0 else 1)
            row.append(bm.verts.new((x,math.cos(a)*w,zo+s*hh)))
        rows.append(row)
    for i in range(n):
        for j in range(seg):
            k=(j+1)%seg;bm.faces.new((rows[i][j],rows[i][k],rows[i+1][k],rows[i+1][j]))
    if cap:
        c0=bm.verts.new((x0-.001,0,prof(0)[2]));c1=bm.verts.new((x1+.001,0,prof(1)[2]))
        for j in range(seg):
            k=(j+1)%seg;bm.faces.new((rows[0][k],rows[0][j],c0));bm.faces.new((rows[-1][j],rows[-1][k],c1))
    me=bpy.data.meshes.new(name);bm.normal_update();bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.shade_smooth();return finish(o,mask)
def fin(name,pts,thick=.012,mask=(1,0,0),plane='XZ',y=0):
    """flat fin from an outline (2D points in the given plane), given a little thickness"""
    bm=bmesh.new()
    if plane=='XZ':vs=[bm.verts.new((p[0],y,p[1])) for p in pts]
    else:vs=[bm.verts.new((p[0],p[1],y)) for p in pts]
    bm.faces.new(vs);me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
    s=o.modifiers.new('s','SOLIDIFY');s.thickness=thick;s.offset=0;bpy.ops.object.modifier_apply(modifier='s')
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.quads_convert_to_tris();bpy.ops.object.mode_set(mode='OBJECT')
    return finish(o,mask)
def ray_fin(name,base,tip,width,mask=(1,0,0),thick=.01,curve=0):
    """fan-shaped fin with ribbing implied by a zig-zag edge"""
    bx,bz=base;pts=[(bx,bz)];n=7
    for k in range(n+1):
        u=k/n;a=-width/2+width*u;r=1-.18*(k%2)
        pts.append((bx+(tip[0]-bx)*r+a*(tip[1]-bz)*-0+(-a*.0),bz+(tip[1]-bz)*r+a))
    return fin(name,pts,thick,mask)
def eye(x,y,z,r):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=12,ring_count=8,location=(x,y,z));o=bpy.context.object;bpy.ops.object.shade_smooth();return finish(o,(0,1,0))
def sphere(x,y,z,r,mask,sc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=10,ring_count=6,location=(x,y,z));o=bpy.context.object;o.scale=sc;bpy.ops.object.transform_apply(scale=True);bpy.ops.object.shade_smooth();return finish(o,mask)
def tube(pts,r0,r1,mask,verts=6):
    bm=bmesh.new();rings=[]
    for i,p in enumerate(pts):
        t=i/(len(pts)-1);r=r0+(r1-r0)*t;rings.append([bm.verts.new((p[0],p[1]+math.cos(k/verts*2*math.pi)*r,p[2]+math.sin(k/verts*2*math.pi)*r)) for k in range(verts)])
    for i in range(len(rings)-1):
        for k in range(verts):
            j=(k+1)%verts;bm.faces.new((rings[i][k],rings[i][j],rings[i+1][j],rings[i+1][k]))
    me=bpy.data.meshes.new('t');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('t',me);bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.shade_smooth();return finish(o,mask)
def body_prof(H,W,taper=.55,nose=.35):
    def f(t):
        # t=0 tail end, t=1 nose
        s=math.sin(math.pi*min(1,max(0,(t-.0)/1.0)))
        k=(t/ (1-nose))**taper if t<1-nose else max(0,math.cos((t-(1-nose))/nose*math.pi/2))**.6
        k=max(.04,min(1,k));return W*k,H*k,0,.85
    return f
def pair(fn):
    return [fn(1),fn(-1)]
objs=[]
def done(parts,name,i):
    o=join(parts,name);o.location=(0,0,0);bpy.ops.object.transform_apply(location=True);o.location=(i*2.5,0,0);objs.append(o);print(name,'tris',tri_count(o))

# ---- classic fish ----
def make_fish(name,i,H=.19,W=.075,L=1.0,tailw=.36,dors=True,long=False):
    x0,x1=-L*.38,L*.5
    p=[loft('b',body_prof(H,W,.5,.32),x0=x0,x1=x1)]
    p.append(fin('tail',[(x0+.02,0),(x0-.2*L,tailw*.55),(x0-.13*L,0),(x0-.2*L,-tailw*.55)],.014))
    if dors:p.append(fin('dors',[(-.05*L,H*.85),(.18*L,H*.9),(.0,H*1.55),(-.16*L,H*1.25)],.012))
    p.append(fin('anal',[(-.16*L,-H*.7),(-.02*L,-H*.75),(-.12*L,-H*1.15)],.01))
    for s in(1,-1):p.append(fin('pec',[(.2*L,-.02),(.05*L,-.09),(.06*L,-.01)],.008,plane='XZ',y=s*W*.95))
    for s in(1,-1):p.append(eye(.36*L,s*W*.62,H*.28,.035))
    done(p,name,i)
make_fish('fish',0)
# ---- round, deep-bodied ----
def make_round(name,i):
    H,W=.3,.1;x0,x1=-.3,.36
    p=[loft('b',lambda t:(W*max(.05,math.sin(math.pi*min(1,t*1.02+.0))**.55),H*max(.05,math.sin(math.pi*min(1,t))**.65),0,.9),x0=x0,x1=x1)]
    p.append(fin('tail',[(x0+.02,0),(x0-.17,.18),(x0-.12,0),(x0-.17,-.18)],.014))
    p.append(fin('dors',[(-.22,H*.7),(.18,H*.85),(.0,H*1.3),(-.22,H*1.05)],.012))
    p.append(fin('anal',[(-.22,-H*.6),(.0,-H*.8),(-.2,-H*1.05)],.012))
    for s in(1,-1):p.append(fin('pec',[(.12,-.03),(-.02,-.12),(.0,-.0)],.008,y=s*W*.95))
    for s in(1,-1):p.append(eye(.22,s*W*.7,H*.25,.04))
    done(p,name,i)
make_round('round',1)
# ---- long (pike, gar, arowana, wyrm): slender with a pointed snout ----
def make_long(name,i):
    H,W=.1,.06;x0,x1=-.55,.62
    p=[loft('b',lambda t:(W*max(.04,math.sin(math.pi*min(1,t*1.0))**.35*(1-max(0,t-.8)*3.2)),H*max(.04,math.sin(math.pi*t)**.35*(1-max(0,t-.8)*3.4)),0,.85),n=36,x0=x0,x1=x1)]
    p.append(fin('tail',[(x0+.02,0),(x0-.16,.17),(x0-.1,0),(x0-.16,-.17)],.012))
    p.append(fin('dors',[(-.42,H*.8),(-.22,H*.85),(-.36,H*1.9),(-.48,H*1.5)],.01))
    p.append(fin('anal',[(-.42,-H*.8),(-.24,-H*.8),(-.38,-H*1.6)],.01))
    for s in(1,-1):p.append(fin('pec',[(.3,-.02),(.18,-.08),(.2,-.0)],.008,y=s*W*.9))
    for s in(1,-1):p.append(eye(.46,s*W*.55,H*.3,.026))
    done(p,name,i)
make_long('long',2)
# ---- whale: blunt head, flukes held flat ----
def make_whale(name,i):
    H,W=.17,.17;x0,x1=-.45,.5
    p=[loft('b',lambda t:(W*max(.06,(min(1,t*1.4))**.6*(1-max(0,t-.85)*2.5)),H*max(.06,(min(1,t*1.3))**.6*(1-max(0,t-.85)*2.2)),0,.85),n=30,x0=x0,x1=x1)]
    p.append(fin('fluke',[(x0+.03,0),(x0-.14,.22),(x0-.1,0),(x0-.14,-.22)],.016,plane='XY'))
    for s in(1,-1):p.append(fin('flip',[(.2,s*W*.8),(.06,s*W*2.0),(.12,s*W*.8)],.012,plane='XY',y=-H*.45))
    p.append(fin('dors',[(-.2,H*.85),(-.1,H*.85),(-.17,H*1.25)],.012))
    for s in(1,-1):p.append(eye(.36,s*W*.72,-H*.05,.025))
    done(p,name,i)
make_whale('whale',3)
# ---- ray: flat diamond with a whip tail ----
def make_ray(name,i):
    bm=bmesh.new();n=24;rows=[]
    for k in range(n):
        a=k/n*2*math.pi;c,s=math.cos(a),math.sin(a);r=.38*(1+.55*abs(s)**3)*(1-.25*max(0,-c))
        rows.append(bm.verts.new((c*r*.75,s*r,0)))
    top=bm.verts.new((.03,0,.07));bot=bm.verts.new((.03,0,-.03))
    for k in range(n):
        j=(k+1)%n;bm.faces.new((rows[k],rows[j],top));bm.faces.new((rows[j],rows[k],bot))
    me=bpy.data.meshes.new('ray');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('ray',me);bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
    sb=o.modifiers.new('s','SUBSURF');sb.levels=2;bpy.ops.object.modifier_apply(modifier='s');bpy.ops.object.shade_smooth();finish(o,(0,0,0))
    p=[o,tube([(-.25,0,0),(-.5,0,.01),(-.75,0,.0)],.02,.004,(1,0,0))]
    for s in(1,-1):p.append(eye(.2,s*.07,.05,.022))
    done(p,name,i)
make_ray('ray',4)
# ---- squid: mantle forward, fins at the tip, arms trailing ----
def make_squid(name,i):
    p=[loft('b',lambda t:(.09*max(.05,(min(1,(1-t)*2.2))**.5*(1-max(0,t-.3)*.3)),.09*max(.05,(min(1,(1-t)*2.2))**.5*(1-max(0,t-.3)*.3)),0,1),x0=-.05,x1=.6)]
    for s in(1,-1):p.append(fin('fin',[(.6,0),(.42,s*.15),(.3,s*.02)],.008,plane='XY'))
    p.append(sphere(-.08,0,0,.075,(0,0,0),(1.1,1,1)))
    for s in(1,-1):p.append(eye(-.06,s*.065,.02,.03))
    random.seed(3)
    for k in range(8):
        a=k/8*2*math.pi;y,z=math.cos(a)*.045,math.sin(a)*.045;L=random.uniform(.32,.42)
        pts=[(-.12-L*j/5,y*(1+j*.25),z*(1+j*.25)+math.sin(j*.9+k)*.02) for j in range(6)];p.append(tube(pts,.016,.003,(1,0,0),5))
    for s in(1,-1):
        pts=[(-.12-.7*j/7,s*.03,math.sin(j*.7)*.03) for j in range(8)];p.append(tube(pts,.008,.003,(1,0,0),5));p.append(sphere(-.8,s*.03,0,.025,(1,0,0),(1.8,1,.6)))
    p.append(sphere(.2,0,-.05,.02,(0,0,1)));p.append(sphere(.35,0,-.04,.018,(0,0,1)))
    done(p,name,i)
make_squid('squid',5)
# ---- eel: long and even, ribbon fin along the back and belly ----
def make_eel(name,i):
    H,W=.06,.05;x0,x1=-.72,.72
    p=[loft('b',lambda t:(W*max(.08,min(1,t*4)**.5*(1-max(0,t-.9)*6)),H*max(.08,min(1,t*4)**.5*(1-max(0,t-.9)*5)),0,.9),n=44,x0=x0,x1=x1)]
    p.append(fin('rib',[(x0,0),(.2,H*.9),(.3,H*.9),(x0+.0,H*1.9)],.008));p.append(fin('rib2',[(x0,0),(-.1,-H*.85),(0,-H*.85),(x0,-H*1.7)],.008))
    for s in(1,-1):p.append(eye(.62,s*W*.6,H*.3,.018))
    for k in range(8):p.append(sphere(-.5+k*.13,.0,H*.05,.012,(0,0,1),(1.5,1.2,1)))
    done(p,name,i)
make_eel('eel',6)
# ---- angler: huge head, gaping toothy mouth, glowing lure ----
def make_angler(name,i):
    H,W=.24,.2;x0,x1=-.32,.34
    p=[loft('b',lambda t:(W*max(.06,math.sin(math.pi*min(1,t*.95+.05))**.6),H*max(.06,math.sin(math.pi*min(1,t*.95+.05))**.7),0,.75),x0=x0,x1=x1)]
    p.append(fin('tail',[(x0+.02,0),(x0-.15,.13),(x0-.14,-.13)],.014))
    for k in range(9):
        a=-.9+k*.22;p.append(fin('tooth',[(.33,math.sin(a)*.09-.06),(.33,math.sin(a)*.09-.04),(.36,math.sin(a)*.09-.09)],.012,(1,1,1)))
    p.append(tube([(.05,0,H*.9),(.2,0,H*1.5),(.38,0,H*1.4),(.42,0,H*1.1)],.01,.006,(1,0,0)));p.append(sphere(.42,0,H*1.05,.04,(0,0,1)))
    for s in(1,-1):p.append(eye(.2,s*W*.55,H*.45,.03))
    for s in(1,-1):p.append(fin('pec',[(.0,-.05),(-.12,-.18),(-.05,-.02)],.01,y=s*W*.9))
    done(p,name,i)
make_angler('angler',7)
# ---- shark: tall dorsal, crescent tail ----
def make_shark(name,i):
    H,W=.13,.1;x0,x1=-.5,.55
    p=[loft('b',lambda t:(W*max(.05,math.sin(math.pi*min(1,t*1.02))**.5*(1-max(0,t-.85)*2.5)),H*max(.05,math.sin(math.pi*min(1,t*1.02))**.5*(1-max(0,t-.85)*2)),0,.8),n=32,x0=x0,x1=x1)]
    p.append(fin('tail',[(x0+.02,0),(x0-.16,.28),(x0-.08,.02),(x0-.12,-.15)],.014))
    p.append(fin('dors',[(-.06,H*.85),(.12,H*.85),(-.04,H*2.2)],.014))
    p.append(fin('dors2',[(-.32,H*.6),(-.26,H*.6),(-.31,H*1.05)],.01))
    for s in(1,-1):p.append(fin('pec',[(.22,-H*.4),(.1,-H*.5),(-.02,-H*1.9)],.012,y=s*W*.85))
    for s in(1,-1):p.append(eye(.4,s*W*.55,H*.2,.018))
    for k in range(5):
        for s in(1,-1):p.append(fin('gill',[(.24-k*.03,s*W*.97*0+0),(.24-k*.03+.004,0)],0) if False else sphere(.25-k*.03,s*W*.9,0,.004,(1,0,0),(1,.3,4)))
    done(p,name,i)
make_shark('shark',8)

bpy.ops.object.select_all(action='DESELECT')
for o in objs:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_vertex_color='ACTIVE',export_all_vertex_colors=True)
print('FISH OK',sum(tri_count(o) for o in objs))
