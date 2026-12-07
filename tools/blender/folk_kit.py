# Townsfolk body kit: detailed Blender versions of the game's character base shapes, same sizes and pivots,
# baked light so the game tints each with the villager's own colors (shirt, pants, skin, hair).
# Blender +Z = game up, -Y = game forward. Lathe shapes spin around Z exactly like the game's LatheGeometry.
import sys, math
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh, mathutils
from kit import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/folk_kit.glb'
RES=int(args[1]) if len(args)>1 else 2048
reset(12)
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)

# ---------------- materials (light, to be tinted in game) ----------------
def cloth():
    m,N,L,bs=new_mat('Cloth');oc=coord(N)
    w1=N.new('ShaderNodeTexWave');w1.bands_direction='DIAGONAL';w1.inputs['Scale'].default_value=260;L.new(oc,w1.inputs['Vector'])
    fl=noise(N,L,oc,10,3,.5,1.0);fr=ramp(N,[(.3,lin('#d6d6d6')),(.7,lin('#f6f6f6'))]);L.new(fl.outputs['Fac'],fr.inputs['Fac'])
    col=mix(N,L,fr.outputs['Color'],w1.outputs['Color'],.07,'OVERLAY')
    ang=N.new('ShaderNodeTexGradient');ang.gradient_type='RADIAL';L.new(oc,ang.inputs['Vector'])
    sm=N.new('ShaderNodeMath');sm.operation='PINGPONG';sm.inputs[1].default_value=.25;L.new(ang.outputs['Fac'],sm.inputs[0])
    sr=ramp(N,[(0,lin('#9a9a9a')),(.012,(1,1,1,1))]);L.new(sm.outputs[0],sr.inputs['Fac']);col=mix(N,L,col,sr.outputs['Color'],1.0,'MULTIPLY')
    h=N.new('ShaderNodeMath');h.operation='MULTIPLY_ADD';L.new(fl.outputs['Fac'],h.inputs[0]);h.inputs[1].default_value=4;L.new(w1.outputs['Fac'],h.inputs[2])
    layers(N,L,col,bs,rough=.85,dirt=.45,wear=.1,ao_dist=.06,vary=.04,hdark=None,bump=h.outputs[0],bump_str=.3,bump_dist=.003);return m
def skin():
    m,N,L,bs=new_mat('Skin');oc=coord(N)
    n=noise(N,L,oc,40,4);r=ramp(N,[(.3,lin('#f0e0d6')),(.7,lin('#fbf2ec'))]);L.new(n.outputs['Fac'],r.inputs['Fac'])
    po=noise(N,L,oc,180,2)
    layers(N,L,r.outputs['Color'],bs,rough=.6,dirt=.3,wear=0,ao_dist=.03,ao_col=lin('#b08070'),vary=.03,hdark=None,bump=po.outputs['Fac'],bump_str=.1,bump_dist=.0015);return m
def hair():
    m,N,L,bs=new_mat('Hair');oc=coord(N)
    ang=N.new('ShaderNodeTexGradient');ang.gradient_type='RADIAL';L.new(oc,ang.inputs['Vector'])
    k=N.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=70;L.new(ang.outputs['Fac'],k.inputs[0])
    wob=noise(N,L,oc,30,2);k2=N.new('ShaderNodeMath');k2.operation='MULTIPLY_ADD';L.new(wob.outputs['Fac'],k2.inputs[0]);k2.inputs[1].default_value=1.5;L.new(k.outputs[0],k2.inputs[2])
    sn=N.new('ShaderNodeMath');sn.operation='SINE';L.new(k2.outputs[0],sn.inputs[0])
    r=ramp(N,[(0,lin('#9a9a9a')),(1,lin('#ffffff'))]);mp=N.new('ShaderNodeMapRange');mp.inputs['From Min'].default_value=-1;L.new(sn.outputs[0],mp.inputs['Value']);L.new(mp.outputs['Result'],r.inputs['Fac'])
    layers(N,L,r.outputs['Color'],bs,rough=.6,dirt=.5,wear=0,ao_dist=.03,vary=.05,hdark=None,bump=mp.outputs['Result'],bump_str=.35,bump_dist=.002);return m
def white():
    m,N,L,bs=new_mat('White');bs.inputs['Base Color'].default_value=(1,1,1,1);bs.inputs['Roughness'].default_value=.79;return m
CLOTH=cloth();SKIN=skin();HAIR=hair();WHITE=white()

# ---------------- helpers ----------------
def lathe(name,prof,steps=28,mat=CLOTH,n=48,folds=None):
    """Spin a (radius,height) profile around Z, resampled smooth, with optional cloth folds pushed along the normals."""
    pts=[mathutils.Vector((r,0,y)) for r,y in prof];seg=[];tot=0
    for a,b in zip(pts,pts[1:]):seg.append((a,b,(b-a).length));tot+=(b-a).length
    out=[];
    for i in range(n+1):
        d=tot*i/n
        for a,b,l in seg:
            if d<=l+1e-9:out.append(a.lerp(b,d/l if l else 0));break
            d-=l
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(p) for p in out],[(i,i+1) for i in range(len(out)-1)],[]);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
    sc=o.modifiers.new('s','SCREW');sc.steps=steps;sc.render_steps=steps;sc.use_merge_vertices=True;sc.merge_threshold=.0005;sc.use_normal_calculate=True
    bpy.ops.object.convert(target='MESH')
    if folds:
        amp,fz,lo,hi=folds;bm=bmesh.new();bm.from_mesh(o.data);bm.normal_update()
        for v in bm.verts:
            r=math.hypot(v.co.x,v.co.y)
            if r<1e-4:continue
            a=math.atan2(v.co.y,v.co.x);z=v.co.z;w=1.0 if lo is None else max(0,min(1,(z-lo)/(hi-lo))) if hi>lo else max(0,min(1,(lo-z)/(lo-hi)))
            f=(math.sin(z*fz+math.sin(a*3)*1.2)*.6+math.sin(z*fz*1.7+a*2)*.4)*amp*w
            v.co.x+=math.cos(a)*f;v.co.y+=math.sin(a)*f
        bm.to_mesh(o.data);bm.free()
    bpy.ops.object.shade_smooth();o.data.materials.append(mat);return o
def tcap(r1,r2,ln):
    p=[]
    for k in range(5):a=-math.pi/2+k/4*math.pi/2;p.append((math.cos(a)*r2,math.sin(a)*r2-ln))
    for k in range(5):a=k/4*math.pi/2;p.append((math.cos(a)*r1,math.sin(a)*r1))
    return p
assets=[];SCALE_BACK={}
def done(o,name,i):o.name=name;o.data.name=name;o.location=(i%7*1.0,-8-(i//7)*1.2,0);assets.append(o);print(name,'tris',tri_count(o))

# ---------------- clothing / limb shapes (same profiles as the game's CGN shapes) ----------------
i=0
done(lathe('torso',[(0,.80),(.15,.81),(.155,.9),(.15,.98),(.166,1.07),(.188,1.17),(.186,1.24),(.152,1.3),(.07,1.345),(0,1.35)],24,CLOTH,34,(.0018,90,.86,1.05)),'torso',i);i+=1
done(lathe('pelvis',[(0,.71),(.11,.725),(.145,.78),(.15,.87),(0,.875)],20,CLOTH,14,(.002,120,None,None)),'pelvis',i);i+=1
done(lathe('skirt',[(.225,.55),(.205,.68),(.18,.8),(.17,.88)],20,CLOTH,10,(.006,40,.8,.55)),'skirt',i);i+=1
for nm,(r1,r2,ln),fl in(('thigh',(.105,.085,.38),(.004,70,-.2,-.42)),('shin',(.083,.068,.33),(.004,70,-.1,.05)),('uarm',(.075,.064,.25),(.0035,80,-.1,-.28)),('farm',(.066,.056,.2),(.0035,80,-.08,.04))):
    done(lathe(nm+'_c',tcap(r1,r2,ln),14,CLOTH,20,fl),nm+'_c',i);i+=1
    done(lathe(nm+'_s',tcap(r1,r2,ln),14,SKIN,16,None),nm+'_s',i);i+=1
done(lathe('sleeve',tcap(.083,.078,.1),14,CLOTH,12,(.004,80,-.02,-.16)),'sleeve',i);i+=1

# ---------------- head (unit sphere like the game's, face toward -Y), hair cap ----------------
bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=28,ring_count=20);hd=active()
def bump(co,c,rad,amt):
    d=(co-mathutils.Vector(c)).length;return amt*math.exp(-(d/rad)**2)
for v in hd.data.vertices:
    p=v.co.copy();n=p.normalized();k=0
    for sx in(-1,1):
        k+=bump(p,(sx*.36,-.9,.08),.2,-.05)      # eye sockets
        k+=bump(p,(sx*.38,-.88,.3),.18,.03)      # brow ridge
        k+=bump(p,(sx*.58,-.72,-.12),.26,.035)   # cheekbones
        k+=bump(p,(sx*.75,-.35,.05),.3,-.02)     # temples
        k+=bump(p,(sx*.5,-.62,-.55),.3,.03)      # jaw corners
    k+=bump(p,(0,-.85,-.62),.3,.04)              # chin
    k+=bump(p,(0,.55,-.2),.6,.03)                # back of skull
    v.co=p+n*k
bpy.ops.object.shade_smooth();hd.data.materials.append(SKIN)
hd.scale=(.14,.14,.14);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);SCALE_BACK['head']=1/.14;done(hd,'head',i);i+=1
bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=22,ring_count=14);hc=active()
bm=bmesh.new();bm.from_mesh(hc.data);lim=math.cos(math.pi*.56)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<lim-.02],context='VERTS');bm.to_mesh(hc.data);bm.free()
for v in hc.data.vertices:
    if v.co.z<lim+.03:v.co.z=max(v.co.z,lim)
bpy.ops.object.shade_smooth();hc.data.materials.append(HAIR)
hc.scale=(.15,.15,.15);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);SCALE_BACK['hairc']=1/.15;done(hc,'hairc',i);i+=1
# small shared shapes: beard/hair clumps, the round shape used for hands, noses and ears, beard base, collar ring
def unit(o,name,s):
    o.scale=(s,s,s);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);SCALE_BACK[name]=1/s
ch=blob(1,(0,0,0),(1,1,1),2,.35,1.0,7,HAIR);unit(ch,'chunk',.08);done(ch,'chunk',i);i+=1
bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=16,ring_count=12);sp=active();bpy.ops.object.shade_smooth();sp.data.materials.append(SKIN);unit(sp,'sph',.06);done(sp,'sph',i);i+=1
bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=16,ring_count=12);lw=active();bm=bmesh.new();bm.from_mesh(lw.data)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>.02],context='VERTS');bm.to_mesh(lw.data);bm.free();bpy.ops.object.shade_smooth();lw.data.materials.append(HAIR);unit(lw,'low',.13);done(lw,'low',i);i+=1
bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=.3,major_segments=20,minor_segments=8);tr=active();tr.rotation_euler=(math.pi/2,0,0);bpy.ops.object.transform_apply(location=False,rotation=True,scale=False)
bpy.ops.object.shade_smooth();tr.data.materials.append(CLOTH);unit(tr,'tor',.09);done(tr,'tor',i);i+=1
wh=box((.3,.3,.3),bevel=0,mat=WHITE);done(wh,'white',i);i+=1

def unscale():
    for o in assets:
        s=SCALE_BACK.get(o.name)
        if s:
            for v in o.data.vertices:v.co*=s
bake_export(assets,OUT,RES,'folk',samples=10,pre_export=unscale)
print('FOLK OK tris',sum(tri_count(o) for o in assets))
