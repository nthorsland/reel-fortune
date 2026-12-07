# The star whale: body (with pectoral fins) and tail (tailstock + flukes, origin at the game's tail pivot z=-2.9).
# Unit size like the game's makeWhale before its overall scale; starry back, grooved pale belly.
import sys, math
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh, mathutils
from kit import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/whale.glb'
RES=int(args[1]) if len(args)>1 else 1024
reset(10)
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def g2b(x,y,z):return (x,-z,y)
def m_whale():
    m,N,L,bs=new_mat('WhaleSkin');oc=coord(N);sz=N.new('ShaderNodeSeparateXYZ');L.new(oc,sz.inputs['Vector'])
    back=noise(N,L,oc,2.5,3);br=ramp(N,[(.3,lin('#1e36b0')),(.7,lin('#3a5ae0'))]);L.new(back.outputs['Fac'],br.inputs['Fac'])
    st=voronoi(N,L,oc,11);sr=ramp(N,[(0,(1,1,1,1)),(.09,(0,0,0,1))]);L.new(st.outputs['Distance'],sr.inputs['Fac'])
    sm=ramp(N,[(.55,(0,0,0,1)),(.6,(1,1,1,1))]);L.new(st.outputs['Color'],sm.inputs['Fac'])
    sd=mix(N,L,sr.outputs['Color'],sm.outputs['Color'],1,'MULTIPLY')
    col=mix(N,L,br.outputs['Color'],lin('#fff6c8'),bw(N,L,sd),'MIX')
    gr=N.new('ShaderNodeTexWave');gr.bands_direction='X';gr.inputs['Scale'].default_value=3.2;L.new(oc,gr.inputs['Vector'])
    gc=ramp(N,[(0,lin('#90b6f2')),(.5,lin('#a2c8ff')),(1,lin('#b0d2ff'))]);L.new(gr.outputs['Fac'],gc.inputs['Fac'])
    bl=N.new('ShaderNodeMapRange');bl.inputs['From Min'].default_value=.05;bl.inputs['From Max'].default_value=-.35;L.new(sz.outputs['Z'],bl.inputs['Value'])
    col=mix(N,L,col,gc.outputs['Color'],bl.outputs['Result'],'MIX')
    layers(N,L,col,bs,rough=.4,dirt=.3,wear=0,ao_dist=.4,ao_col=lin('#1a2a6a'),vary=.04,hdark=None,bump=gr.outputs['Fac'],bump_str=.15);return m
SK=m_whale()
assets=[]
def done(o,name,i):o.name=name;o.data.name=name;o.location=(i*9,-30,0);assets.append(o);print(name,'tris',tri_count(o))
def loft(name,prof,nS=40,nA=28):
    """prof(u)->(z, half-width, half-height, y-offset); elliptical rings lofted along z."""
    bm=bmesh.new();rows=[]
    for i in range(nS+1):
        z,w,h,yo=prof(i/nS);row=[]
        for j in range(nA):
            a=j/nA*2*math.pi;x=math.cos(a)*w;y=yo+math.sin(a)*h*(1 if math.sin(a)>0 else 1.08)
            row.append(bm.verts.new(g2b(x,y,z)))
        rows.append(row)
    for i in range(nS):
        for j in range(nA):bm.faces.new((rows[i][j],rows[i][(j+1)%nA],rows[i+1][(j+1)%nA],rows[i+1][j]))
    bm.faces.new(rows[0]);bm.faces.new(list(reversed(rows[-1])))
    me=bpy.data.meshes.new(name);bm.normal_update();bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
    s=o.modifiers.new('sub','SUBSURF');s.levels=1;bpy.ops.object.modifier_apply(modifier='sub');bpy.ops.object.shade_smooth();o.data.materials.append(SK);return o
def body(u):
    z=-3.0+u*6.2;t=(z+3.0)/6.2
    w=1.18*math.sin(min(1,t*1.15)*math.pi*.5)**.55*(1-max(0,t-.82)*2.6) if t<.98 else .05
    w=max(.06,w);h=w*.9;return z,w,h,-.05*math.sin(t*math.pi)
B=loft('body',body)
fins=[]
for sx in(-1,1):
    f=blob(.5,g2b(sx*1.25,-.45,.9),(1.6*1.0,.7,.14),3,.08,1,7+sx,SK)
    f.rotation_euler=(0,sx*-.45*-1,sx*.5);bpy.ops.object.transform_apply(location=False,rotation=True,scale=False);fins.append(f)
    hump=blob(.16,g2b(0,.5,-1.6),(1,2.6,1.5),2,0,1,0,SK);fins.append(hump) if sx>0 else None
o=join([B]+fins,'whale');done(o,'whale',0)
def tailp(u):
    z=-.1-u*1.1;w=.42*(1-u*.65);return z,w,w*.75,0
T=loft('tail',tailp,16,20)
fl=[]
for sx in(-1,1):
    f=blob(.5,g2b(sx*.8,0,-1.35),(1.9*.95,.8,.18),3,.06,1,20+sx,SK);f.rotation_euler=(0,0,sx*.45);bpy.ops.object.transform_apply(location=False,rotation=True,scale=False);fl.append(f)
o=join([T]+fl,'whale_tail');done(o,'whale_tail',1)
bake_export(assets,OUT,RES,'whale',samples=8)
print('WHALE OK tris',sum(tri_count(o) for o in assets))
