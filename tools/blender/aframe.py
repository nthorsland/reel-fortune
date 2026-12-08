# A-frame cabin for Crystal Peaks houses (and Inferno Atoll's... no: style 2 is Crystal Peaks only).
# Built in the game's house-local units (group sits at y=.55): stone plinth, steep plank roof (material 'Roof',
# tinted per villager in game) with heavy snow, log gables, door, window frames, stone chimney, snow drifts.
# The game keeps its sign, glowing gable window and lit side windows.
import sys, math, random
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh
from kit import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/aframe.glb'
RES=int(args[1]) if len(args)>1 else 2048
reset(12)
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def g2b(x,y,z):return (x,-z,y)
def gbox(sx,sy,sz,x,y,z,mat,bevel=.015,rz=0):
    """box in game axes; rz rotates about the game Z axis (Blender -Y)"""
    return box((sx,sz,sy),g2b(x,y,z),(0,-rz,0),bevel=bevel,mat=mat)
def m_roof():
    m,N,L,bs=new_mat('Roof');oc=coord(N)
    w=N.new('ShaderNodeTexWave');w.bands_direction='Y';w.inputs['Scale'].default_value=7;w.inputs['Distortion'].default_value=.5;L.new(oc,w.inputs['Vector'])
    r=ramp(N,[(0,(.55,.52,.5,1)),(.1,(.92,.9,.88,1)),(.9,(1,1,1,1)),(1,(.6,.58,.56,1))]);L.new(w.outputs['Fac'],r.inputs['Fac'])
    gr=noise(N,L,oc,18,4);g2=ramp(N,[(.3,(.88,.88,.88,1)),(.7,(1,1,1,1))]);L.new(gr.outputs['Fac'],g2.inputs['Fac'])
    col=mix(N,L,r.outputs['Color'],g2.outputs['Color'],1,'MULTIPLY')
    layers(N,L,col,bs,rough=.75,dirt=.4,wear=.3,ao_col=lin('#6a6a7a'),hdark=None,bump=w.outputs['Fac'],bump_str=.4);return m
def m_snow():
    m,N,L,bs=new_mat('Snow');oc=coord(N);n=noise(N,L,oc,6,4);r=ramp(N,[(.3,lin('#dce6f6')),(.7,lin('#ffffff'))]);L.new(n.outputs['Fac'],r.inputs['Fac'])
    layers(N,L,r.outputs['Color'],bs,rough=.6,dirt=.25,wear=0,ao_col=lin('#8a9ad8'),ao_dist=.3,hdark=None,vary=.03,bump=n.outputs['Fac'],bump_str=.3);return m
def m_logs():
    m,N,L,bs=new_mat('Logs');oc=coord(N)
    w=N.new('ShaderNodeTexWave');w.bands_direction='Z';w.inputs['Scale'].default_value=2.6;w.inputs['Distortion'].default_value=.3;L.new(oc,w.inputs['Vector'])
    r=ramp(N,[(0,lin('#3a2214')),(.12,lin('#7a4e2e')),(.5,lin('#9a6a40')),(.88,lin('#7a4e2e')),(1,lin('#3a2214'))]);L.new(w.outputs['Fac'],r.inputs['Fac'])
    gr=N.new('ShaderNodeTexWave');gr.bands_direction='X';gr.inputs['Scale'].default_value=14;gr.inputs['Distortion'].default_value=6;L.new(oc,gr.inputs['Vector'])
    g2=ramp(N,[(.2,(.85,.85,.85,1)),(.8,(1.04,1.03,1,1))]);L.new(gr.outputs['Fac'],g2.inputs['Fac'])
    col=mix(N,L,r.outputs['Color'],g2.outputs['Color'],1,'MULTIPLY')
    layers(N,L,col,bs,rough=.8,dirt=.4,wear=.25,ao_col=lin('#3a2a2a'),hdark=None,bump=w.outputs['Fac'],bump_str=.6);return m
def m_stone():
    m,N,L,bs=new_mat('Stone');oc=coord(N)
    vo=voronoi(N,L,oc,3.2,'DISTANCE_TO_EDGE');vc=voronoi(N,L,oc,3.2)
    cr=ramp(N,[(0,lin('#6a6a74')),(.5,lin('#8a8a94')),(1,lin('#a0a0aa'))]);L.new(vc.outputs['Color'],cr.inputs['Fac'])
    mr=ramp(N,[(0,lin('#3a3a44')),(.08,(1,1,1,1))]);L.new(vo.outputs['Distance'],mr.inputs['Fac'])
    col=mix(N,L,cr.outputs['Color'],mr.outputs['Color'],1,'MULTIPLY')
    layers(N,L,col,bs,rough=.85,dirt=.45,wear=.3,ao_col=lin('#4a4a6a'),hdark=None,bump=vo.outputs['Distance'],bump_str=.8);return m
def m_flat(name,hexc,rough=.6):
    m,N,L,bs=new_mat(name);layers(N,L,lin(hexc),bs,rough=rough,dirt=.4,wear=.2,vary=.05,hdark=None);return m
def m_door():
    m,N,L,bs=new_mat('Door');oc=coord(N)
    w=N.new('ShaderNodeTexWave');w.bands_direction='X';w.inputs['Scale'].default_value=9;w.inputs['Distortion'].default_value=4;L.new(oc,w.inputs['Vector'])
    r=ramp(N,[(0,lin('#3a2416')),(1,lin('#6a4428'))]);L.new(w.outputs['Fac'],r.inputs['Fac'])
    layers(N,L,r.outputs['Color'],bs,rough=.7,dirt=.4,wear=.3,hdark=None,bump=w.outputs['Fac'],bump_str=.3);return m
ROOF=m_roof();SNOW=m_snow();LOGS=m_logs();STONE=m_stone();DARK=m_flat('Frame','#26262e',.5);DOOR=m_door();BRASS=m_flat('Brass','#c8a040',.35)

parts=[]
# stone plinth
parts.append(gbox(3.9,.5,3.0,0,.02,0,STONE,.06))
# gables: stacked logs filling the triangle, front and back
th=math.atan2(3.2,1.8)
for zc in(1.3,-1.3):
    y=.35
    while y<3.25:
        half=1.72*(1-(y-.27)/3.05);
        if half>.08:
            o=cyl(.1,half*2+.05,g2b(0,y,zc),(0,math.pi/2,0),verts=8,mat=LOGS,bevel=0);parts.append(o)
        y+=.2
# roof slabs (tinted) and snow blankets with drips
L=math.hypot(1.8,3.2)+.25
for sx in(-1,1):
    parts.append(gbox(L,.18,3.2,sx*.9,1.87,0,ROOF,.04,rz=-sx*th))
    # snow on the upper part of each slope (ragged hem), the tinted planks show below it
    off=L*.2;cx=sx*(.9-math.cos(th)*off*.5*0)-sx*math.cos(th)*off*.0
    ux,uy=-sx*math.sin(th)*0+(-sx)*math.cos(th),math.sin(th)   # unit vector up the slope toward the ridge
    parts.append(gbox(L*.62,.12,3.3,sx*.9+ux*off+sx*math.sin(th)*.13,1.87+uy*off+math.cos(th)*.13,0,SNOW,.05,rz=-sx*th))
    hx,hy=sx*.9+ux*(off-L*.31),1.87+uy*(off-L*.31)
    for k in range(8):
        z=-1.5+k*.43;parts.append(blob(.16,g2b(hx+sx*math.sin(th)*.14,hy+math.cos(th)*.14,z+random.uniform(-.08,.08)),(1.3,1.2,.5),2,.3,1,k+(5 if sx>0 else 0),SNOW))
    # icicles along the eave
    for k in range(11):
        z=-1.5+k*.3+random.uniform(-.05,.05);ln=random.uniform(.12,.28)
        bpy.ops.mesh.primitive_cone_add(radius1=.03,radius2=0,depth=ln,vertices=5,location=g2b(sx*1.86,.26-ln/2,z),rotation=(math.pi,0,0));ic=active();ic.data.materials.append(SNOW);parts.append(ic)
# ridge cap
parts.append(cyl(.11,3.35,g2b(0,3.33,0),(math.pi/2,0,0),verts=8,mat=SNOW,bevel=0))
# front: door, frame, handle, side window frames, triangle window frame with mullions
parts.append(gbox(.86,1.35,.08,0,.95,1.42,DOOR,.02))
parts.append(gbox(1.0,.09,.12,0,1.66,1.44,DARK,.01))
for sx in(-.47,.47):parts.append(gbox(.08,1.42,.12,sx,.95,1.44,DARK,.01))
bpy.ops.mesh.primitive_uv_sphere_add(radius=.045,segments=8,ring_count=6,location=g2b(.28,.95,1.5));h=active();h.data.materials.append(BRASS);parts.append(h)
for sx in(-1.15,1.15):
    for (w,hh,dx,dy) in((.56,.07,0,.28),(.56,.07,0,-.28),(.07,.56,.28,0),(.07,.56,-.28,0)):parts.append(gbox(w,hh,.09,sx+dx,1.1+dy,1.45,DARK,.01))
    parts.append(gbox(.62,.06,.2,sx,.79,1.5,SNOW,.02))
# triangle window frame
for (x0,y0,x1,y1) in((-.88,1.88,.88,1.88),(-.88,1.88,0,3.02),(.88,1.88,0,3.02)):
    mx,my=(x0+x1)/2,(y0+y1)/2;ln=math.hypot(x1-x0,y1-y0);ang=math.atan2(y1-y0,x1-x0)
    parts.append(gbox(ln+.08,.08,.08,mx,my,1.45,DARK,.01,rz=ang))
parts.append(gbox(.05,.78,.05,0,2.25,1.46,DARK,0));parts.append(gbox(1.4,.05,.05,0,2.15,1.46,DARK,0))
# chimney with snow cap
parts.append(gbox(.5,1.9,.5,.95,3.0,-.7,STONE,.03));parts.append(gbox(.62,.12,.62,.95,3.98,-.7,STONE,.03))
parts.append(blob(.3,g2b(.95,4.06,-.7),(1.05,1.05,.35),2,.2,1,3,SNOW))
# snow drifts along the front and corners
random.seed(4)
for k in range(7):
    if abs(-1.8+k*.6)<.6:continue
    x=-1.8+k*.6;parts.append(blob(.42,g2b(x,.02,1.75+(k%2)*.12),(1.5,.9,.25),2,.25,1.2,10+k,SNOW))
for sx in(-1,1):parts.append(blob(.4,g2b(sx*2.0,.05,-1.3),(1,1.3,.5),2,.35,1.2,20+sx,SNOW))
# firewood stack by the side wall
for r_ in range(3):
    for k in range(4-r_):
        parts.append(cyl(.075,.7,g2b(-2.2,.33+r_*.13,-.6+k*.16+r_*.08),(math.pi/2,0,0),verts=8,mat=LOGS,bevel=0))
o=join(parts,'aframe');print('aframe tris',tri_count(o))
bake_export([o],OUT,RES,'aframe',per_mat=True)
print('AFRAME OK')
