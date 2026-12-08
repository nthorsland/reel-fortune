# Stilt bungalow for Neon Reef and Verdant Tangle houses. Built in the game's house-local units
# (group sits at y=.55): stilts, plank deck, bamboo walls, layered thatch roof, door, round window frames,
# front steps and torch posts. The game keeps its sign, string lights, torch flames and glowing window glass.
import sys, math, random
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh
from kit import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/bungalow.glb'
RES=int(args[1]) if len(args)>1 else 2048
reset(12)
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def g2b(x,y,z):return (x,-z,y)
def gbox(sx,sy,sz,x,y,z,mat,bevel=.015,ry=0):
    o=box((sx,sz,sy),g2b(x,y,z),(0,0,-ry),bevel=bevel,mat=mat);return o
def gcyl(r,h,x,y,z,mat,verts=10,r2=None,rot=(0,0,0)):
    return cyl(r,h,g2b(x,y,z),rot,verts=verts,mat=mat,bevel=0,r2=r2)

def m_bamboo():
    m,N,L,bs=new_mat('Bamboo');oc=coord(N)
    st=N.new('ShaderNodeTexWave');st.bands_direction='X';st.inputs['Scale'].default_value=6.5;st.inputs['Distortion'].default_value=.4;L.new(oc,st.inputs['Vector'])
    sr=ramp(N,[(0,lin('#9a7a3a')),(.2,lin('#e2c47a')),(.6,lin('#f6e2a2')),(.9,lin('#d0aa66')),(1,lin('#8a6a32'))]);L.new(st.outputs['Fac'],sr.inputs['Fac'])
    nd=N.new('ShaderNodeTexWave');nd.bands_direction='Z';nd.inputs['Scale'].default_value=3.2;nd.inputs['Distortion'].default_value=.3;L.new(oc,nd.inputs['Vector'])
    nr=ramp(N,[(0,(.62,.56,.48,1)),(.08,(1,1,1,1)),(.92,(1,1,1,1)),(1,(.62,.56,.48,1))]);L.new(nd.outputs['Fac'],nr.inputs['Fac'])
    col=mix(N,L,sr.outputs['Color'],nr.outputs['Color'],1,'MULTIPLY')
    h=N.new('ShaderNodeMath');h.operation='MULTIPLY';L.new(st.outputs['Fac'],h.inputs[0]);L.new(bw(N,L,nr.outputs['Color']),h.inputs[1])
    layers(N,L,col,bs,rough=.55,dirt=.25,wear=.15,vary=.05,ao_col=lin('#8a6a40'),ao_dist=.2,hmin=0,hmax=1.6,hdark=lin('#c0a878'),bump=h.outputs[0],bump_str=.5);return m
def m_thatch():
    m,N,L,bs=new_mat('Thatch');oc=coord(N)
    wn=noise(N,L,oc,6,2);wm=N.new('ShaderNodeVectorMath');wm.operation='MULTIPLY_ADD';L.new(wn.outputs['Color'],wm.inputs[0]);wm.inputs[1].default_value=(.05,.05,.05);L.new(oc,wm.inputs[2])
    mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,.04);L.new(wm.outputs[0],mp.inputs['Vector'])
    st=noise(N,L,None,40,3);L.new(mp.outputs['Vector'],st.inputs['Vector'])
    sr=ramp(N,[(.3,lin('#8a6a2a')),(.5,lin('#c8a050')),(.7,lin('#e2c070'))]);L.new(st.outputs['Fac'],sr.inputs['Fac'])
    layers(N,L,sr.outputs['Color'],bs,rough=.9,dirt=.7,wear=.2,ao_dist=.3,ao_col=lin('#4a3418'),hmin=1.6,hmax=4.2,hdark=lin('#a08a6a'),bump=st.outputs['Fac'],bump_str=.8,bump_dist=.03);return m
def m_wood(name,c1,c2,direction='X',scale=4):
    m,N,L,bs=new_mat(name);oc=coord(N)
    w=N.new('ShaderNodeTexWave');w.bands_direction=direction;w.inputs['Scale'].default_value=scale;w.inputs['Distortion'].default_value=6;w.inputs['Detail'].default_value=4;L.new(oc,w.inputs['Vector'])
    r=ramp(N,[(0,lin(c1)),(1,lin(c2))]);L.new(w.outputs['Fac'],r.inputs['Fac'])
    layers(N,L,r.outputs['Color'],bs,rough=.8,dirt=.35,wear=.25,ao_col=lin('#5a3a22'),ao_dist=.2,hmin=-.4,hmax=1.2,hdark=lin('#8a6a4a'),bump=w.outputs['Fac'],bump_str=.35);return m
def m_flat(name,hexc,rough=.6):
    m,N,L,bs=new_mat(name);layers(N,L,lin(hexc),bs,rough=rough,dirt=.4,wear=.2,vary=.05,hdark=None);return m
BAM=m_bamboo();THA=m_thatch();DECK=m_wood('Deck','#7a4e28','#a8743e','Y',5);POST=m_wood('Stilt','#4a3018','#6a4a2a','Z',3)
DOOR=m_wood('Door','#3a2414','#5a3a20','Z',6);ROPE=m_flat('Rope','#c8a868',.9);BRASS=m_flat('Brass','#c8a040',.35);DARKB=m_wood('DarkBamboo','#7a5a2a','#a07a40','Z',8)

parts=[]
# stilts and cross braces
for x in(-1.6,0,1.6):
    for z in(-1.2,1.2):parts.append(gcyl(.1,1.4,x,.15,z,POST,8,r2=.085))
for z in(-1.2,1.2):parts.append(gbox(3.3,.08,.08,0,.2,z,POST,.01))
# deck: planks across, with a rim beam
for k in range(14):
    x=-1.95+k*.3;parts.append(gbox(.28,.08,3.3,x+random.uniform(-.01,.01),.8,0,DECK,.012))
for z in(-1.66,1.66):parts.append(gbox(4.15,.14,.12,0,.72,z,POST,.015))
for x in(-2.06,2.06):parts.append(gbox(.12,.14,3.4,x,.72,0,POST,.015))
# walls: bamboo panels with dark corner posts and a top beam
parts.append(gbox(3.2,1.5,2.3,0,1.6,0,BAM,.03))
for sx in(-1,1):
    for sz in(-1,1):parts.append(gcyl(.085,1.65,sx*1.6,1.6,sz*1.15,DARKB,10))
for z in(-1.17,1.17):parts.append(gcyl(.06,3.35,0,2.36,z,DARKB,8,rot=(0,math.pi/2,0)))
for x in(-1.62,1.62):parts.append(gcyl(.06,2.45,x,2.36,0,DARKB,8,rot=(math.pi/2,0,0)))
# door and frame, round window frames
parts.append(gbox(.84,1.24,.06,0,1.46,1.17,DOOR,.02));parts.append(gbox(.98,.08,.1,0,2.1,1.19,DARKB,.01))
for sx in(-.46,.46):parts.append(gbox(.07,1.3,.1,sx,1.46,1.19,DARKB,.01))
bpy.ops.mesh.primitive_uv_sphere_add(radius=.045,segments=8,ring_count=6,location=g2b(.27,1.45,1.22));h=active();h.data.materials.append(BRASS);parts.append(h)
for sx in(-1.05,1.05):
    bpy.ops.mesh.primitive_torus_add(major_radius=.25,minor_radius=.045,major_segments=20,minor_segments=6,location=g2b(sx,1.75,1.18),rotation=(math.pi/2,0,0));t=active();t.data.materials.append(DARKB);parts.append(t)
# layered thatch roof: three stacked four-sided tiers with ragged hems
def tier(r0,r1,y0,y1,seed,zs=.82):
    bm=bmesh.new();n=4;rows=[]
    for j,(r,y) in enumerate(((r0,y0),(r1,y1))):
        row=[]
        for i in range(32):
            a=i/32*2*math.pi+math.pi/4;c=math.cos(a);s_=math.sin(a)
            k=max(abs(c),abs(s_));x=c/k*r*.707;z=s_/k*r*.707*zs
            yy=y
            if j==0:yy=y-.07*(.5+.5*math.sin(i*2.7+seed))-.05*((i*7+seed)%3)
            row.append(bm.verts.new(g2b(x,yy,z)))
        rows.append(row)
    for i in range(32):
        a,b=i,(i+1)%32;bm.faces.new((rows[0][a],rows[0][b],rows[1][b],rows[1][a]))
    me=bpy.data.meshes.new('t');bm.to_mesh(me);o=bpy.data.objects.new('t',me);bpy.context.collection.objects.link(o);o.data.materials.append(THA)
    bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
    s=o.modifiers.new('sol','SOLIDIFY');s.thickness=.09;s.offset=1;bpy.ops.object.modifier_apply(modifier='sol')
    return o
parts.append(tier(3.1,2.15,2.05,2.75,1));parts.append(tier(2.3,1.3,2.62,3.35,2));parts.append(tier(1.45,.25,3.22,4.05,3))
bpy.ops.mesh.primitive_cone_add(radius1=.16,radius2=.0,depth=.35,vertices=8,location=g2b(0,4.12,0));c=active();c.data.materials.append(THA);parts.append(c)
parts.append(gbox(.12,.12,.12,0,4.02,0,ROPE,.02))
# roof rafters peeking under the eaves
# front steps
for k in range(3):parts.append(gbox(.9,.1,.42,.75,.62-k*.2,1.85+k*.32,DECK,.015))
for sx in(.32,1.18):
    o=box((.07,1.25,.08),g2b(sx,.38,2.15),(math.atan2(.6,1.0),0,0),bevel=.01,mat=POST);parts.append(o)
# torch posts with rope wraps (the game keeps the flames)
for sx in(-1.95,1.95):
    parts.append(gcyl(.055,1.8,sx,1.0,1.75,DARKB,8))
    for y in(1.6,1.8):
        bpy.ops.mesh.primitive_torus_add(major_radius=.062,minor_radius=.016,major_segments=10,minor_segments=4,location=g2b(sx,y,1.75));t=active();t.data.materials.append(ROPE);parts.append(t)
    parts.append(gcyl(.09,.12,sx,1.9,1.75,DOOR,8,r2=.06))
# deck railing on the sides and back
for x in(-1.95,-.65,.65,1.95):parts.append(gcyl(.035,.55,x,1.1,-1.6,DARKB,6))
for z in(-1.6,-.5,.6):
    for x in(-1.98,1.98):parts.append(gcyl(.035,.55,x,1.1,z,DARKB,6))
parts.append(gcyl(.03,3.95,0,1.36,-1.6,DARKB,6,rot=(0,math.pi/2,0)))
for x in(-1.98,1.98):parts.append(gcyl(.03,2.3,x,1.36,-.5,DARKB,6,rot=(math.pi/2,0,0)))
o=join(parts,'bungalow');print('bungalow tris',tri_count(o))
bake_export([o],OUT,RES,'bungalow')
print('BUNGALOW OK')
