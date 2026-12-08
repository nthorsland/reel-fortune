# Inferno Atoll landmarks: the volcano cone (profile matched to the game's lava rivers) and the stone forge house
# (Inferno Atoll and Cinder Sea houses) -> one atlas, one GLB. Forge built in house-local units (group sits at y=.55).
import sys, math, random
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh
from kit import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/ash_land.glb'
RES=int(args[1]) if len(args)>1 else 2048
reset(10)
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def g2b(x,y,z):return (x,-z,y)
def gbox(sx,sy,sz,x,y,z,mat,bevel=.015,rx=0):
    return box((sx,sz,sy),g2b(x,y,z),(rx,0,0),bevel=bevel,mat=mat)
def m_volc():
    m,N,L,bs=new_mat('VolcRock');oc0=coord(N);mp0=N.new('ShaderNodeMapping');mp0.inputs['Scale'].default_value=(1/.12,1/.12,1/.12);L.new(oc0,mp0.inputs['Vector']);oc=mp0.outputs['Vector']  # volcanoes are baked shrunk by .12
    sz=N.new('ShaderNodeSeparateXYZ');L.new(oc,sz.inputs['Vector'])
    st=N.new('ShaderNodeTexWave');st.bands_direction='Z';st.inputs['Scale'].default_value=.35;st.inputs['Distortion'].default_value=6;st.inputs['Detail'].default_value=5;L.new(oc,st.inputs['Vector'])
    sr=ramp(N,[(0,lin('#1a1214')),(.4,lin('#2e2226')),(.7,lin('#3e2e2c')),(1,lin('#4a3834'))]);L.new(st.outputs['Fac'],sr.inputs['Fac'])
    gul=N.new('ShaderNodeTexWave');gul.bands_direction='X';gul.wave_profile='SAW';gul.inputs['Scale'].default_value=.6;gul.inputs['Distortion'].default_value=12;L.new(oc,gul.inputs['Vector'])
    gr=ramp(N,[(.3,(.75,.72,.72,1)),(.7,(1.08,1.06,1.05,1))]);L.new(gul.outputs['Fac'],gr.inputs['Fac'])
    col=mix(N,L,sr.outputs['Color'],gr.outputs['Color'],1,'MULTIPLY')
    ash=noise(N,L,oc,.8,5);ar=ramp(N,[(.5,(0,0,0,1)),(.62,(1,1,1,1))]);L.new(ash.outputs['Fac'],ar.inputs['Fac'])
    col=mix(N,L,col,lin('#6a6266'),scaled(N,L,ar.outputs['Color'],.55),'MIX')
    hot=N.new('ShaderNodeMapRange');hot.inputs['From Min'].default_value=6;hot.inputs['From Max'].default_value=12.6;L.new(sz.outputs['Z'],hot.inputs['Value'])
    hr=ramp(N,[(0,(1,1,1,1)),(1,lin('#ff8a4a'))]);L.new(hot.outputs['Result'],hr.inputs['Fac']);col=mix(N,L,col,hr.outputs['Color'],1,'MULTIPLY')
    fn=noise(N,L,oc,3,4);h=N.new('ShaderNodeMath');h.operation='MULTIPLY_ADD';L.new(st.outputs['Fac'],h.inputs[0]);h.inputs[1].default_value=.6;L.new(fn.outputs['Fac'],h.inputs[2])
    layers(N,L,col,bs,rough=.9,dirt=.4,wear=.1,ao_dist=.2,ao_col=lin('#1a1010'),hdark=None,vary=.08,bump=h.outputs[0],bump_str=.6,bump_dist=.15);return m
def m_stone():
    m,N,L,bs=new_mat('ForgeStone');oc=coord(N)
    bk=N.new('ShaderNodeTexBrick');bk.inputs['Scale'].default_value=1.0;bk.offset=.5;bk.inputs['Mortar Size'].default_value=.02;bk.inputs['Brick Width'].default_value=.6;bk.inputs['Row Height'].default_value=.3
    bk.inputs['Color1'].default_value=lin('#5a4646');bk.inputs['Color2'].default_value=lin('#3e3030');bk.inputs['Mortar'].default_value=lin('#1e1618');bk.inputs['Bias'].default_value=0
    sp=N.new('ShaderNodeSeparateXYZ');L.new(oc,sp.inputs['Vector']);ad=N.new('ShaderNodeMath');ad.operation='ADD';L.new(sp.outputs['X'],ad.inputs[0]);L.new(sp.outputs['Y'],ad.inputs[1])
    cb=N.new('ShaderNodeCombineXYZ');L.new(ad.outputs[0],cb.inputs['X']);L.new(sp.outputs['Z'],cb.inputs['Y']);L.new(cb.outputs['Vector'],bk.inputs['Vector'])  # bricks run around the walls
    n=noise(N,L,oc,6,4);nr=ramp(N,[(.3,(.82,.82,.82,1)),(.7,(1.08,1.05,1.04,1))]);L.new(n.outputs['Fac'],nr.inputs['Fac'])
    col=mix(N,L,bk.outputs['Color'],nr.outputs['Color'],1,'MULTIPLY')
    soot=N.new('ShaderNodeSeparateXYZ');L.new(oc,soot.inputs['Vector']);mr=N.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=1.2;mr.inputs['From Max'].default_value=2.3;L.new(soot.outputs['Z'],mr.inputs['Value'])
    sr_=ramp(N,[(0,(1,1,1,1)),(1,(.55,.5,.5,1))]);L.new(mr.outputs['Result'],sr_.inputs['Fac']);col=mix(N,L,col,sr_.outputs['Color'],1,'MULTIPLY')
    layers(N,L,col,bs,rough=.85,dirt=.5,wear=.3,ao_col=lin('#1a1010'),hdark=None,bump=bk.outputs['Fac'],bump_str=.6);return m
def m_metal(name,c1,c2,rough=.45):
    m,N,L,bs=new_mat(name);oc=coord(N);n=noise(N,L,oc,4,5);r=ramp(N,[(.3,lin(c1)),(.7,lin(c2))]);L.new(n.outputs['Fac'],r.inputs['Fac'])
    rust=noise(N,L,oc,9,4);rr=ramp(N,[(.55,(0,0,0,1)),(.7,(1,1,1,1))]);L.new(rust.outputs['Fac'],rr.inputs['Fac'])
    col=mix(N,L,r.outputs['Color'],lin('#7a3a1a'),scaled(N,L,rr.outputs['Color'],.6),'MIX')
    layers(N,L,col,bs,rough=rough,dirt=.5,wear=.1,ao_col=lin('#1a1a1a'),hdark=None);bs.inputs['Metallic'].default_value=.0;return m
def m_wood():
    m,N,L,bs=new_mat('ForgeWood');oc=coord(N);w=N.new('ShaderNodeTexWave');w.bands_direction='Z';w.inputs['Scale'].default_value=5;w.inputs['Distortion'].default_value=6;L.new(oc,w.inputs['Vector'])
    r=ramp(N,[(0,lin('#3a2416')),(1,lin('#6a4428'))]);L.new(w.outputs['Fac'],r.inputs['Fac'])
    layers(N,L,r.outputs['Color'],bs,rough=.8,dirt=.4,wear=.3,hdark=None,bump=w.outputs['Fac'],bump_str=.3);return m
VOLC=m_volc();STONE=m_stone();ROOFM=m_metal('ForgeRoof','#4a4a52','#6a6a72');IRON=m_metal('Iron','#26262c','#3a3a42',.35);WOOD=m_wood()

objs=[]
# ---------------- volcano: lathe whose surface follows r = 3.35 + .9*(12.6 - y), with gullies and a crater ----------------
def volcano(name='volcano',TOP=12.6,RT=3.35,SL=.9,BOT=-3.4,crater=(3.45,3.1,2.2,.6)):
    bm=bmesh.new();nA=96;rows=[]
    n=20;ys=[TOP+.3,TOP]+[TOP-k*(TOP-BOT)/n for k in range(1,n+1)]
    random.seed(3);ph=[random.uniform(0,6.28) for _ in range(5)]
    for j,y in enumerate(ys):
        row=[]
        for i in range(nA):
            a=i/nA*2*math.pi;base=RT+SL*(TOP-y) if y<=TOP else RT+.55
            dep=min(1,(TOP-y)/3) if y<=TOP else 0
            g=.22*math.sin(a*13+ph[0])+.14*math.sin(a*29+ph[1]+y*.3)+.3*math.sin(a*5+ph[2]+y*.15)*dep
            r=base-.12+g*dep*(.6+.4*(TOP-y)/(TOP-BOT))*RT/3.35
            row.append(bm.verts.new(g2b(math.cos(a)*r,y,math.sin(a)*r)))
        rows.append(row)
    # crater: inner wall down to a floor just under the game's lava disc
    c0,c1,c2,dd=crater
    for y,r in((TOP-.1,c0),(TOP-dd,c1),(TOP-dd-.2,c2),(TOP-dd-.2,0)):
        row=[bm.verts.new(g2b(math.cos(i/nA*2*math.pi)*r,y,math.sin(i/nA*2*math.pi)*r)) for i in range(nA)];rows.insert(0,row)
    for j in range(len(rows)-1):
        for i in range(nA):
            a,b=i,(i+1)%nA;bm.faces.new((rows[j][a],rows[j][b],rows[j+1][b],rows[j+1][a]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.001)
    me=bpy.data.meshes.new(name);bm.to_mesh(me);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(VOLC)
    bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.shade_auto_smooth(angle=math.radians(50));print(name,'tris',tri_count(o));return o
v=volcano();objs.append(v)
# Cinder Sea's smaller volcano: its slope sits just under that island's lava falls
v2=volcano('volcano_c',7.5,1.35,1.105,-3.5,(1.4,1.2,.9,.4));objs.append(v2)

# ---------------- stone forge house (house-local units) ----------------
parts=[gbox(3.7,2.0,2.7,0,1.0,0,STONE,.06)]
# corner quoins and a front lintel band
for sx in(-1,1):
    for sz in(-1,1):parts.append(gbox(.24,2.04,.24,sx*1.82,1.0,sz*1.32,STONE,.03))
parts.append(gbox(3.84,.16,.12,0,2.0,1.38,IRON,.02))
# sloped metal roof with standing seams and a front gutter
rp=[gbox(4.2,.1,3.3,0,0,0,ROOFM,.03)]
for k in range(-6,7):rp.append(cyl(.025,3.3,g2b(k*.32,.07,0),(math.pi/2,0,0),verts=6,mat=ROOFM,bevel=0))
rp.append(cyl(.06,4.2,g2b(0,-.02,1.68),(0,math.pi/2,0),verts=8,mat=IRON,bevel=0))
rf=join(rp,'roof');rf.rotation_euler=(-.2,0,0);bpy.ops.object.transform_apply(location=False,rotation=True,scale=False);rf.location=g2b(0,2.25,0);bpy.ops.object.transform_apply(location=True,rotation=False,scale=False);parts.append(rf)
# stone wedge filling the gap between the wall top and the sloped roof
bm=bmesh.new();vs=[bm.verts.new(g2b(x,y,z)) for x,y,z in((-1.85,2.0,1.35),(1.85,2.0,1.35),(1.85,2.0,-1.35),(-1.85,2.0,-1.35),(-1.85,2.0,1.35),(1.85,2.0,1.35),(1.85,2.52,-1.35),(-1.85,2.52,-1.35))]
for f_ in((0,1,2,3),(4,7,6,5),(1,5,6,2),(0,3,7,4),(2,6,7,3)):bm.faces.new([vs[i] for i in f_])
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.001);me=bpy.data.meshes.new('wedge');bm.to_mesh(me);wg=bpy.data.objects.new('wedge',me);bpy.context.collection.objects.link(wg);wg.data.materials.append(STONE);parts.append(wg)
# forge mouth: iron surround and a stone hearth shelf (the game keeps the fire glow)
parts.append(gbox(1.32,.14,.18,-.85,1.5,1.36,IRON,.02));parts.append(gbox(1.32,.16,.3,-.85,.38,1.42,STONE,.03))
for sx in(-1.47,-.23):parts.append(gbox(.12,1.1,.18,sx,.95,1.36,IRON,.02))
# riveted iron door
parts.append(gbox(.84,1.42,.08,.85,.75,1.36,IRON,.02))
for y in(.25,.75,1.25):
    parts.append(gbox(.84,.06,.04,.85,y,1.41,IRON,.01))
    for x in(.55,1.15):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.03,segments=6,ring_count=4,location=g2b(x,y,1.44));r_=active();r_.data.materials.append(IRON);parts.append(r_)
# chimney: tapered stone stack with an iron band (the game keeps the glowing rim)
parts.append(cyl(.3,2.4,g2b(1.15,3.0,-.75),verts=10,mat=STONE,bevel=0,r2=.27))
bpy.ops.mesh.primitive_torus_add(major_radius=.3,minor_radius=.04,major_segments=12,minor_segments=4,location=g2b(1.15,3.6,-.75));t=active();t.data.materials.append(IRON);parts.append(t)
# anvil on a stump
parts.append(cyl(.22,.4,g2b(1.55,.2,1.95),verts=10,mat=WOOD,bevel=.01))
parts.append(gbox(.5,.14,.22,1.55,.47,1.95,IRON,.02));parts.append(gbox(.3,.12,.16,1.55,.6,1.95,IRON,.02))
bpy.ops.mesh.primitive_cone_add(radius1=.08,radius2=0,depth=.25,vertices=6,location=g2b(1.85,.6,1.95),rotation=(0,math.pi/2,0));c=active();c.data.materials.append(IRON);parts.append(c)
# quench buckets (the game keeps their glow)
for x in(-1.85,-1.45):
    parts.append(cyl(.22,.6,g2b(x,.35,1.85),verts=12,mat=WOOD,bevel=.01,r2=.2))
    for y in(.15,.55):
        bpy.ops.mesh.primitive_torus_add(major_radius=.215,minor_radius=.015,major_segments=12,minor_segments=4,location=g2b(x,y,1.85));t=active();t.data.materials.append(IRON);parts.append(t)
# coal pile and tongs by the wall
for k in range(6):parts.append(blob(.12,g2b(-1.9+k*.1,.05,-.9+(k%2)*.15),(1,1,.7),1,.3,1,k,IRON,smooth=False))
f=join(parts,'forge');print('forge tris',tri_count(f));objs.append(f)

# volcano is huge: shrink it while packing so the atlas is shared fairly, restore before export
def sd(o,k):
    for vv in o.data.vertices:vv.co=(vv.co[0]*k,vv.co[1]*k,vv.co[2]*k)
sd(v,.12);sd(v2,.12)

bake_export(objs,OUT,RES,'ashland',pre_export=lambda:(sd(v,1/.12),sd(v2,1/.12)))
print('ASHLAND OK')
