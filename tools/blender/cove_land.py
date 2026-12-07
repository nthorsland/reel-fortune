# Blossom Cove landmarks: the lighthouse body and the ancient blossom tree -> one atlas, one GLB
import sys, math, random
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh
from kit import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/cove_land.glb'
RES=int(args[1]) if len(args)>1 else 2048
reset(12)
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
exec(open('/home/claude/blend/cove_kit.py').read().split('# ---------------- materials ----------------')[1].split('BLOS=m_blossom()')[0])

def m_plaster():
    m,N,L,bs=new_mat('Plaster');oc=coord(N)
    bk=N.new('ShaderNodeTexBrick');bk.inputs['Scale'].default_value=2.2;bk.offset=.5;bk.inputs['Mortar Size'].default_value=.012;bk.inputs['Brick Width'].default_value=.5;bk.inputs['Row Height'].default_value=.25
    bk.inputs['Color1'].default_value=lin('#f4eee0');bk.inputs['Color2'].default_value=lin('#e8e0cc');bk.inputs['Mortar'].default_value=lin('#c8bea8');L.new(oc,bk.inputs['Vector'])
    # rain streaks running down the walls
    mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(9,9,.6);L.new(oc,mp.inputs['Vector'])
    sn=noise(N,L,mp.outputs['Vector'],2.2,4);sr=ramp(N,[(.45,(1,1,1,1)),(.75,lin('#b8b0a4'))]);L.new(sn.outputs['Fac'],sr.inputs['Fac'])
    col=mix(N,L,bk.outputs['Color'],sr.outputs['Color'],.7,'MULTIPLY')
    layers(N,L,col,bs,rough=.85,dirt=.45,wear=.2,moss=lin('#7aa85a'),moss_amt=(.7,.95),hmin=0,hmax=3,hdark=lin('#a8a090'),bump=bk.outputs['Fac'],bump_str=.25);return m
def m_paint(name,hexc):
    m,N,L,bs=new_mat(name);oc=coord(N)
    ch=noise(N,L,oc,6,6);cr=ramp(N,[(.64,(0,0,0,1)),(.7,(1,1,1,1))]);L.new(ch.outputs['Fac'],cr.inputs['Fac'])
    col=mix(N,L,lin(hexc),cr.outputs['Color'],1.0,'MIX') if False else mix(N,L,lin(hexc),lin('#e8e0cc'),bw(N,L,cr.outputs['Color']),'MIX')
    layers(N,L,col,bs,rough=.6,dirt=.4,wear=.35,hdark=None,bump=ch.outputs['Fac'],bump_str=.08);return m
def m_copper():
    m,N,L,bs=new_mat('Copper');oc=coord(N)
    pn=noise(N,L,oc,5,5);pr=ramp(N,[(.4,lin('#a8301f')),(.66,lin('#c8382a')),(.74,lin('#5aa89a'))]);L.new(pn.outputs['Fac'],pr.inputs['Fac'])
    layers(N,L,pr.outputs['Color'],bs,rough=.5,dirt=.45,wear=.12,hdark=None,bump=pn.outputs['Fac'],bump_str=.1);return m

BARK=m_bark();BLOS=m_blossom();ROCK=m_rock();IRON=m_flat('Iron','#34343c',.45,.45);GOLD=m_flat('Gold','#ffd23f',.3,.2)
PLAS=m_plaster();RED=m_paint('RedPaint','#c8382a');DOORW=m_wood('DoorW','#4a2a16','#6a4024','Z',4,None,0,1.5);COP=m_copper();DARKG=m_flat('Window','#22303c',.25,.2)
assets=[]
def done(o,name,grid):o.name=name;o.data.name=name;o.location=(grid[0]*12,grid[1]*12,0);assets.append(o);print(name,'tris',tri_count(o))

# ---------------- lighthouse (local origin at ground; front door faces -Y = +Z in game) ----------------
P=[]
base=cyl(1.5,.55,(0,0,.2),verts=20,mat=ROCK,bevel=.05);P.append(base)
for k in range(14):
    a=k/14*6.283;P.append(blob(.24,(math.cos(a)*1.48,math.sin(a)*1.48,.08),(1.2,1,.8),2,.4,1.2,80+k,ROCK))
bpy.ops.mesh.primitive_cone_add(radius1=1.05,radius2=.84,depth=5,vertices=24,location=(0,0,2.75));tw=active();tw.data.materials.append(PLAS);P.append(tw)
for z,r in((1.6,1.04),(3.65,.96)):P.append(cyl(r+.02,.45,(0,0,z),verts=24,mat=RED,bevel=.01))
P.append(box((.72,.2,1.2),(0,-1.0,.86),bevel=.03,mat=ROCK));P.append(box((.56,.12,1.04),(0,-1.07,.8),bevel=.02,mat=DOORW))
P.append(cyl(.29,.12,(0,-1.07,1.32),rot=(math.pi/2,0,0),verts=12,mat=DOORW,bevel=.01))
P.append(box((1.0,.5,.12),(0,-1.25,.33),bevel=.03,mat=ROCK))
for h in(2.6,4.3):
    rr=1.05-(h-.25)/5*.21
    P.append(box((.36,.12,.5),(0,-rr+.02,h),bevel=.02,mat=ROCK));P.append(box((.26,.08,.38),(0,-rr-.03,h),bevel=0,mat=DARKG))
    P.append(box((.44,.16,.06),(0,-rr-.02,h-.27),bevel=.01,mat=ROCK))
P.append(cyl(1.22,.2,(0,0,5.35),verts=24,mat=IRON,bevel=.02))
for k in range(10):
    a=k/10*6.283;P.append(box((.12,.32,.3),(math.cos(a)*.95,math.sin(a)*.95,5.1),rot=(0,0,a+math.pi/2),bevel=.02,mat=IRON))
    P.append(cyl(.03,.42,(math.cos(a)*1.12,math.sin(a)*1.12,5.64),verts=6,mat=IRON,bevel=0))
bpy.ops.mesh.primitive_torus_add(major_radius=1.12,minor_radius=.035,major_segments=32,minor_segments=6,location=(0,0,5.84));t=active();t.data.materials.append(IRON);P.append(t)
bpy.ops.mesh.primitive_torus_add(major_radius=1.12,minor_radius=.02,major_segments=32,minor_segments=4,location=(0,0,5.62));t=active();t.data.materials.append(IRON);P.append(t)
for k in range(6):
    a=k/6*6.283;P.append(box((.07,.07,1.08),(math.cos(a)*.63,math.sin(a)*.63,6.0),rot=(0,0,a),bevel=.01,mat=IRON))
P.append(cyl(.76,.14,(0,0,6.56),verts=20,mat=IRON,bevel=.02))
bpy.ops.mesh.primitive_cone_add(radius1=.9,radius2=.06,depth=.92,vertices=20,location=(0,0,7.08));rf=active();rf.data.materials.append(COP);P.append(rf)
for k in range(10):
    a=k/10*6.283;P.append(box((.05,.05,1.0),(math.cos(a)*.5,math.sin(a)*.5,7.06),rot=(0,math.atan2(.84,.92)*1.0,a),bevel=0,mat=COP)) if False else None
P.append(blob(.13,(0,0,7.62),(1,1,1),2,0,1,0,GOLD))
lh=join(P,'lighthouse');done(lh,'lighthouse',(0,0))

# ---------------- ancient blossom tree (origin at the islet centre, water level) ----------------
random.seed(7);Pt=[];E=[];Rr=[]
def v(p,r):Pt.append(p);Rr.append(r);return len(Pt)-1
a=v((0,0,.3),.95);b=v((.1,.05,2.4),.78);c=v((.05,.15,4.4),.62);d=v((0,0,5.6),.5);E+=[(a,b),(b,c),(c,d)]
for k in range(6):
    ang=k*1.05+.2;r1=v((math.cos(ang)*1.4,math.sin(ang)*1.4,.55),.35);r2=v((math.cos(ang)*2.4,math.sin(ang)*2.4,.6),.18);E+=[(a,r1),(r1,r2)]
for k in range(5):
    ang=k*1.257+.3;L=random.uniform(2.3,3.1);m1=v((math.cos(ang)*L*.45,math.sin(ang)*L*.45,5.9+random.uniform(0,.6)),.34);m2=v((math.cos(ang)*L,math.sin(ang)*L,7.0+random.uniform(0,.7)),.18)
    E+=[(c if k%2 else d,m1),(m1,m2)]
tr=skin_tree(Pt,E,Rr,BARK);done(tr,'bigtrunk',(1,0))
parts=[]
for k in range(18):
    ang=random.uniform(0,6.28);dd=random.uniform(0,3.4) if k else 0;r=random.uniform(1.6,2.6)
    parts.append(blob(r,(math.cos(ang)*dd,math.sin(ang)*dd,random.uniform(7.4,9.6)),(1,1,.82),3,.45,.7,200+k,BLOS))
cn=join(parts,'bigcanopy');done(cn,'bigcanopy',(2,0))
bake_export(assets,OUT,RES,'land')
print('LAND OK tris',sum(tri_count(o) for o in assets))
