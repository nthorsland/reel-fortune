# Verdant Tangle environment kit: jungle trees (buttress roots, layered canopy, hanging vines; one with sunfruit),
# fern, glowing jungle bloom (stem + tinted glowing petals), moss mound, mossy stones, broadleaf bush, jungle grass,
# orchid -> one atlas, one GLB. Barrel, dock and lamppost come from the cove kit.
import sys, math, random, time
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh
from kit import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/jungle_kit.glb'
RES=int(args[1]) if len(args)>1 else 2048
reset(12)
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def m_bark():
    m,N,L,bs=new_mat('JBark');oc=coord(N)
    w=N.new('ShaderNodeTexWave');w.bands_direction='X';w.inputs['Scale'].default_value=10;w.inputs['Distortion'].default_value=10;w.inputs['Detail'].default_value=5;L.new(oc,w.inputs['Vector'])
    mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,.25);L.new(oc,mp.inputs['Vector']);L.new(mp.outputs['Vector'],w.inputs['Vector'])
    r=ramp(N,[(0,lin('#3a2c1e')),(.5,lin('#5a4630')),(1,lin('#7a6040'))]);L.new(w.outputs['Fac'],r.inputs['Fac'])
    layers(N,L,r.outputs['Color'],bs,rough=.85,dirt=.5,wear=.1,moss=lin('#3a7a2a'),moss_amt=(.45,.8),hmin=-1,hmax=2.5,hdark=lin('#5a6a4a'),bump=w.outputs['Fac'],bump_str=.6);return m
def m_canopy():
    m,N,L,bs=new_mat('Canopy');oc=coord(N)
    v=voronoi(N,L,oc,8);g=ramp(N,[(0,lin('#1e6a22')),(.4,lin('#2a7a26')),(.7,lin('#358a2c')),(1,lin('#4aa234'))]);L.new(v.outputs['Color'],g.inputs['Fac'])
    col=mix(N,L,g.outputs['Color'],lin('#7ac24a'),up_mask(N,L,.4,1),'MIX')
    inv=N.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;L.new(v.outputs['Distance'],inv.inputs[1])
    layers(N,L,col,bs,rough=.65,dirt=.6,wear=0,ao_dist=.5,ao_col=lin('#0e2a14'),hdark=None,bump=inv.outputs[0],bump_str=.6,bump_dist=.03);return m
def m_vine():
    m,N,L,bs=new_mat('Vine');oc=coord(N);n=noise(N,L,oc,20,3);r=ramp(N,[(.3,lin('#22561e')),(.7,lin('#3a7a2a'))]);L.new(n.outputs['Fac'],r.inputs['Fac'])
    layers(N,L,r.outputs['Color'],bs,rough=.7,dirt=.3,wear=0,hdark=None);return m
def m_leaf(name,c1,c2):
    m,N,L,bs=new_mat(name);oc=coord(N);n=noise(N,L,oc,5,3);g=ramp(N,[(.3,lin(c1)),(.8,lin(c2))]);L.new(n.outputs['Fac'],g.inputs['Fac'])
    col=mix(N,L,g.outputs['Color'],lin('#8ad05a'),up_mask(N,L,.6,1),'MIX')
    layers(N,L,col,bs,rough=.5,dirt=.4,wear=0,ao_dist=.25,ao_col=lin('#0e2a1a'),hdark=None);return m
def m_flat(name,hexc,rough=.5,dirt=.35):
    m,N,L,bs=new_mat(name);layers(N,L,lin(hexc),bs,rough=rough,dirt=dirt,wear=.2,vary=.05,hdark=None);return m
def m_stone():
    m,N,L,bs=new_mat('JStone');oc0=coord(N)
    e=voronoi(N,L,oc0,2.2,'DISTANCE_TO_EDGE');c=voronoi(N,L,oc0,2.2)
    cr=ramp(N,[(0,lin('#5a5a4e')),(.5,lin('#727260')),(1,lin('#86846e'))]);L.new(c.outputs['Color'],cr.inputs['Fac'])
    ed=ramp(N,[(0,lin('#3a3a30')),(.03,(1,1,1,1))]);L.new(e.outputs['Distance'],ed.inputs['Fac'])
    col=mix(N,L,cr.outputs['Color'],ed.outputs['Color'],.8,'MULTIPLY')
    layers(N,L,col,bs,rough=.85,dirt=.55,wear=.3,moss=lin('#3a8a2a'),moss_amt=(.25,.55),hmin=-.2,hmax=.9,hdark=lin('#5a6a4a'),bump=e.outputs['Distance'],bump_str=.6);return m
def m_grass():
    m,N,L,bs=new_mat('JGrass');oc=coord(N);sz=N.new('ShaderNodeSeparateXYZ');L.new(oc,sz.inputs['Vector'])
    mp=N.new('ShaderNodeMapRange');mp.inputs['From Min'].default_value=0;mp.inputs['From Max'].default_value=.34;L.new(sz.outputs['Z'],mp.inputs['Value'])
    r=ramp(N,[(0,lin('#1e5a1e')),(.55,lin('#3a8a2a')),(1,lin('#9ad25a'))]);L.new(mp.outputs['Result'],r.inputs['Fac'])
    L.new(r.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.7;return m
BARK=m_bark();CAN=m_canopy();VINE=m_vine();FERN=m_leaf('JFern','#1e6a26','#3fa032');BROAD=m_leaf('Broad','#1a5a26','#2e8a3a');MOSS=m_leaf('MossM','#2a6a22','#4a9a32')
FRUIT=m_flat('Sunfruit','#ffb020',.4,.2);TIP=m_flat('Glow','#ffffff',.3,.05);CENT=m_flat('Center','#ffe066',.4,.2);STEMM=m_flat('JStem','#2f7a24',.7,.2);STONE=m_stone();GRS=m_grass();PET=m_flat('Orchid','#ffffff',.5,.2)

assets=[]
def done(o,name,grid):o.name=name;o.data.name=name;o.location=(grid[0]*6,grid[1]*6,0);assets.append(o);print(name,'tris',tri_count(o))
def tube(pts,r0,r1,mat,verts=5):
    """thin tube along a polyline (vines)"""
    bm=bmesh.new();rings=[]
    for i,p in enumerate(pts):
        t=i/(len(pts)-1);r=r0+(r1-r0)*t;rings.append([bm.verts.new((p[0]+math.cos(k/verts*2*math.pi)*r,p[1]+math.sin(k/verts*2*math.pi)*r,p[2])) for k in range(verts)])
    for i in range(len(rings)-1):
        for k in range(verts):
            j=(k+1)%verts;bm.faces.new((rings[i][k],rings[i][j],rings[i+1][j],rings[i+1][k]))
    me=bpy.data.meshes.new('vine');bm.to_mesh(me);o=bpy.data.objects.new('vine',me);bpy.context.collection.objects.link(o);o.data.materials.append(mat);return o

# ---------------- jungle trees, built for a height of 3 (the game scales by its own random height) ----------------
def jtree(name,grid,seed,fruit=False):
    random.seed(seed);H=3.0;P=[(0,0,0),(.03,0,H*.4),(-.02,.03,H*.75),(0,0,H-.15)];R=[.2,.17,.15,.12];E=[(0,1),(1,2),(2,3)]
    def add(p,r,par):P.append(p);R.append(r);E.append((par,len(P)-1));return len(P)-1
    for k in range(4):
        a=k*1.57+seed;m=add((math.cos(a)*.18,math.sin(a)*.18,.28),.09,0);add((math.cos(a)*.42,math.sin(a)*.42,-.04),.05,m)
    for k in range(3):
        a=k*2.1+seed*.7;add((math.cos(a)*.55,math.sin(a)*.55,H-.05+random.uniform(-.1,.15)),.05,3)
    t=skin_tree(P,E,R,BARK);dm=t.modifiers.new('dec','DECIMATE');dm.ratio=.5;bpy.context.view_layer.objects.active=t;bpy.ops.object.modifier_apply(modifier='dec');parts=[t]
    for k in range(7):
        a=seed+k*1.7;d=0 if k==0 else random.uniform(.55,.85);r=(1.0-k*.07)*(.8 if k>4 else 1);z=H-.1+k*.14-(.35 if k>4 else 0)
        parts.append(blob(r,(math.cos(a)*d,math.sin(a)*d,z),(1,1,.58),3,.5,.9,seed*10+k,CAN))
    for k in range(5):
        a=seed+k*1.3+.4;d=random.uniform(.6,.85);l=random.uniform(.6,1.5);x,y=math.cos(a)*d,math.sin(a)*d
        pts=[(x+math.sin(j*.9)*.03,y,H-.2-l*j/5) for j in range(6)];parts.append(tube(pts,.022,.012,VINE))
        parts.append(blob(.05,(x,y,H-.2-l),(1,1,1.6),1,.2,1,k,VINE))
    for k in range(3):
        a=seed+k*2.1;bl=[];n=6
        for j in range(n+1):
            t=j/n;bl.append((math.cos(a)*(.25+t*.4),math.sin(a)*(.25+t*.4),.05+t*.5-t*t*.35))
        parts.append(tube(bl,.07,.01,FERN,4))
    if fruit:
        for k in range(4):
            a=seed+k*1.6+.8;parts.append(blob(.1,(math.cos(a)*.9,math.sin(a)*.9,H-.62),(1,1,1.2),2,.1,1,k,FRUIT))
    o=join(parts,name);done(o,name,grid)
jtree('jungle_a',(0,0),1);jtree('jungle_b',(1,0),3,True)

def blade(cx,cy,a,L,W,tilt,mat,z0=.03):
    n=8;ca,sa=math.cos(a),math.sin(a);px,py=-sa,ca;V=[];F=[];mid=[];l=[];r=[]
    for i in range(n+1):
        t=i/n;d=L*t*math.cos(tilt);z=z0+L*t*math.sin(tilt)-L*.45*t*t;w=W*math.sin(math.pi*t)**.8
        x,y=cx+ca*d,cy+sa*d;mid.append(len(V));V.append((x,y,z+.012));l.append(len(V));V.append((x+px*w,y+py*w,z-.03*w/W));r.append(len(V));V.append((x-px*w,y-py*w,z-.03*w/W))
    for i in range(n):F.append((mid[i],mid[i+1],l[i+1],l[i]));F.append((mid[i],r[i],r[i+1],mid[i+1]))
    me=bpy.data.meshes.new('bl');me.from_pydata(V,[],F);o=bpy.data.objects.new('bl',me);bpy.context.collection.objects.link(o);o.data.materials.append(mat);return o
def fern(name,grid):
    random.seed(41);parts=[]
    for k in range(7):
        a=k*.9+random.uniform(-.15,.15);n=9;ca,sa=math.cos(a),math.sin(a);px,py=-sa,ca;V=[];F=[];sp=[]
        for i in range(n+1):
            t=i/n;d=.6*t;z=.04+.55*t-.6*t*t;x,y=ca*d,sa*d;w=.09*math.sin(math.pi*min(1,t*1.05))**.6*(1 if i%2 else .55)
            V+= [(x,y,z+.01),(x+px*w,y+py*w,z-.03),(x-px*w,y-py*w,z-.03)]
            if i:b=(i-1)*3;c=i*3;F+= [(b,c,c+1,b+1),(b,b+2,c+2,c)]
        me=bpy.data.meshes.new('f');me.from_pydata(V,[],F);o=bpy.data.objects.new('f',me);bpy.context.collection.objects.link(o);o.data.materials.append(FERN);parts.append(o)
    o=join(parts,name);done(o,name,grid)
fern('fern',(2,0))
def jflower(name,grid):
    s=cyl(.025,.4,(0,0,.2),verts=6,mat=STEMM,bevel=0);lv=[blade(0,0,a,.18,.05,.5,STEMM,.08) for a in(.3,3.4)];c=blob(.05,(0,0,.44),(1,1,1),2,.1,1,0,CENT)
    o=join([s,*lv,c],name);done(o,name,grid)
    ps=[]
    for k in range(5):
        a=k*1.257;bpy.ops.mesh.primitive_uv_sphere_add(radius=.1,segments=10,ring_count=5,location=(math.cos(a)*.12,math.sin(a)*.12,.42));p=active();p.scale=(.9,.8,.4);bpy.ops.object.transform_apply(scale=True);bpy.ops.object.shade_smooth();p.data.materials.append(TIP);ps.append(p)
    t=join(ps,name+'_tips');done(t,name+'_tips',(grid[0],grid[1]+.002))
jflower('jflower',(3,0))
def mound(name,grid):
    parts=[blob(.3,(0,0,.02),(1,1,.45),3,.35,1.2,51,MOSS),blob(.18,(.1,.02,.12),(1,1,.6),2,.35,1.2,52,MOSS)]
    o=join(parts,name);done(o,name,grid)
mound('mound',(4,0))
def rock(name,grid,seed,s=(1,.8,.75)):
    o=blob(.5,(0,0,0),s,3,.55,1.4,seed,STONE,smooth=False)
    me=o.data;zmin=min(v.co.z for v in me.vertices)
    for v in me.vertices:v.co.z-=zmin+.08
    bpy.ops.object.shade_auto_smooth(angle=math.radians(38));done(o,name,grid)
rock('rock_a',(0,1),81);rock('rock_b',(1,1),82,(1.2,.9,.6));rock('rock_c',(2,1),83,(.8,.8,.9))
def bush(name,grid):
    random.seed(17);parts=[blade(math.cos(k*2.4)*.04,math.sin(k*2.4)*.04,k*2.4+random.uniform(-.2,.2),random.uniform(.5,.75),random.uniform(.13,.18),random.uniform(.8,1.2),BROAD) for k in range(12)]
    o=join(parts,name);done(o,name,grid)
bush('bush',(3,1))
def tuft(name,grid):
    bm=bmesh.new();random.seed(59)
    for k in range(6):
        a=k*1.05+random.uniform(-.3,.3);h=random.uniform(.24,.36);w=.026;lean=random.uniform(.08,.16);ca,sa=math.cos(a),math.sin(a)
        bx,by=ca*.04,sa*.04;px,py=-sa,ca;rows=[]
        for j in range(4):
            t=j/3;ww=w*(1-t*.9);off=lean*t*t;x=bx+ca*off;y=by+sa*off;z=h*t
            rows.append((bm.verts.new((x-px*ww,y-py*ww,z)),bm.verts.new((x+px*ww,y+py*ww,z))))
        for j in range(3):bm.faces.new((rows[j][0],rows[j][1],rows[j+1][1],rows[j+1][0]))
    me=bpy.data.meshes.new(name);bm.to_mesh(me);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(GRS)
    done(o,name,grid)
tuft('tuft',(4,1))
def orchid(grid):
    pts=[(0,0,0),(0,0,.2),(.03,0,.3)];s=skin_tree(pts,[(0,1),(1,2)],[.011,.01,.008],STEMM,0);lv=blade(0,0,.4,.1,.03,.4,STEMM,.02)
    stem=join([s,lv],'flower_stem');done(stem,'flower_stem',grid)
    ps=[]
    for k in range(5):
        a=k*1.257;bpy.ops.mesh.primitive_uv_sphere_add(radius=.04,segments=8,ring_count=4,location=(.03+math.cos(a)*.04,math.sin(a)*.04,.31));p=active();p.scale=(1.2,.7,.25);p.rotation_euler=(0,0,a);bpy.ops.object.transform_apply(scale=True,rotation=True);bpy.ops.object.shade_smooth();p.data.materials.append(PET);ps.append(p)
    head=join(ps,'flower_head');done(head,'flower_head',(grid[0],grid[1]+.12))
orchid((3,2))

SHR=[o for o in assets if o.name.endswith('_tips')]
def scale_data(o,f):
    for v in o.data.vertices:v.co=(v.co[0]*f,v.co[1]*f,v.co[2]*f)
for o in SHR:scale_data(o,.04)
def restore():
    for o in SHR:scale_data(o,25)
T=time.time()
bake_export(assets,OUT,RES,'jungle',pre_export=restore)
print('KIT OK',round(time.time()-T,1),'s total tris',sum(tri_count(o) for o in assets))
