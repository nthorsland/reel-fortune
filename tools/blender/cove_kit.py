# Blossom Cove environment kit: trees, rocks, bush, barrel, dock tile, grass tuft, flower -> one baked atlas, one GLB
import sys, math, random, time
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh
from kit import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/cove_kit.glb'
RES=int(args[1]) if len(args)>1 else 2048
reset(12)
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)

# ---------------- materials ----------------
def m_blossom():
    m,N,L,bs=new_mat('Blossom');oc=coord(N)
    v=voronoi(N,L,oc,9);pk=ramp(N,[(0,lin('#ff9ac2')),(.33,lin('#ffb3d1')),(.66,lin('#ffc9de')),(1,lin('#ffe0ec'))]);L.new(v.outputs['Color'],pk.inputs['Fac'])
    col=pk.outputs['Color']
    big=noise(N,L,oc,2.2,3);br=ramp(N,[(.3,lin('#f27aa8')),(.7,(1,1,1,1))]);L.new(big.outputs['Fac'],br.inputs['Fac']);col=mix(N,L,col,br.outputs['Color'],.6,'MULTIPLY')
    col=mix(N,L,col,lin('#ffd6e6'),scaled(N,L,up_mask(N,L,.5,1),.45),'MIX')
    sp=voronoi(N,L,oc,20);sr=ramp(N,[(.9,(0,0,0,1)),(.93,(1,1,1,1))]);L.new(sp.outputs['Color'],sr.inputs['Fac']);col=mix(N,L,col,(1,1,1,1),bw(N,L,sr.outputs['Color']),'MIX')
    d=voronoi(N,L,oc,9)
    inv=N.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;L.new(d.outputs['Distance'],inv.inputs[1])
    layers(N,L,col,bs,rough=.75,dirt=.6,wear=0,ao_dist=.7,ao_col=lin('#7a2f5e'),vary=.06,hdark=None,bump=inv.outputs[0],bump_str=.55,bump_dist=.04);return m
def m_bark():
    m,N,L,bs=new_mat('Bark');oc=coord(N)
    w=N.new('ShaderNodeTexWave');w.wave_type='BANDS';w.bands_direction='X';w.inputs['Scale'].default_value=9;w.inputs['Distortion'].default_value=9;w.inputs['Detail'].default_value=5;L.new(oc,w.inputs['Vector'])
    mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,.25);L.new(oc,mp.inputs['Vector']);L.new(mp.outputs['Vector'],w.inputs['Vector'])
    r=ramp(N,[(0,lin('#3a2320')),(.5,lin('#5a3a2a')),(1,lin('#7a5040'))]);L.new(w.outputs['Fac'],r.inputs['Fac'])
    layers(N,L,r.outputs['Color'],bs,rough=.9,dirt=.5,wear=.1,moss=lin('#6a9a44'),moss_amt=(.6,.9),hmin=0,hmax=1.4,bump=w.outputs['Fac'],bump_str=.6);return m
def m_rock():
    m,N,L,bs=new_mat('Rock');oc0=coord(N)
    wn=noise(N,L,oc0,1.8,3);wm=N.new('ShaderNodeVectorMath');wm.operation='MULTIPLY_ADD';L.new(wn.outputs['Color'],wm.inputs[0]);wm.inputs[1].default_value=(.35,.35,.35);L.new(oc0,wm.inputs[2]);oc=wm.outputs[0]
    e=voronoi(N,L,oc,2.1,'DISTANCE_TO_EDGE');c=voronoi(N,L,oc,2.1)
    st=N.new('ShaderNodeTexWave');st.bands_direction='Z';st.inputs['Scale'].default_value=2.5;st.inputs['Distortion'].default_value=4;L.new(oc0,st.inputs['Vector'])
    cr=ramp(N,[(0,lin('#7d766a')),(.5,lin('#968e80')),(1,lin('#a39a8a'))]);L.new(c.outputs['Color'],cr.inputs['Fac'])
    ed=ramp(N,[(0,lin('#6a6470')),(.03,(1,1,1,1))]);L.new(e.outputs['Distance'],ed.inputs['Fac'])
    col=mix(N,L,cr.outputs['Color'],ed.outputs['Color'],.8,'MULTIPLY')
    sr=ramp(N,[(.3,(.9,.88,.86,1)),(.7,(1.05,1.04,1.02,1))]);L.new(st.outputs['Fac'],sr.inputs['Fac']);col=mix(N,L,col,sr.outputs['Color'],1.0,'MULTIPLY')
    fn=noise(N,L,oc0,7,3);fr=ramp(N,[(.35,(.86,.86,.86,1)),(.65,(1.06,1.05,1.03,1))]);L.new(fn.outputs['Fac'],fr.inputs['Fac']);col=mix(N,L,col,fr.outputs['Color'],1.0,'MULTIPLY')
    cl=N.new('ShaderNodeMath');cl.operation='MINIMUM';cl.inputs[1].default_value=.06;L.new(e.outputs['Distance'],cl.inputs[0]);h=N.new('ShaderNodeMath');h.operation='MULTIPLY_ADD';L.new(cl.outputs[0],h.inputs[0]);h.inputs[1].default_value=4;L.new(fn.outputs['Fac'],h.inputs[2])
    layers(N,L,col,bs,rough=.85,dirt=.55,wear=.4,moss=lin('#6aa84a'),moss_amt=(.5,.8),hmin=-.2,hmax=.9,hdark=lin('#6e6a78'),bump=h.outputs[0],bump_str=.7,bump_dist=.03);return m
def m_leaf():
    m,N,L,bs=new_mat('Leaf');oc=coord(N)
    v=voronoi(N,L,oc,12);g=ramp(N,[(0,lin('#2f7a26')),(.5,lin('#3f8a2c')),(1,lin('#5aa83a'))]);L.new(v.outputs['Color'],g.inputs['Fac'])
    col=mix(N,L,g.outputs['Color'],lin('#8ac85a'),up_mask(N,L,.4,1),'MIX')
    inv=N.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;L.new(v.outputs['Distance'],inv.inputs[1])
    layers(N,L,col,bs,rough=.7,dirt=.6,wear=0,ao_dist=.4,ao_col=lin('#1a3a2a'),hdark=None,bump=inv.outputs[0],bump_str=.6,bump_dist=.02);return m
def m_flat(name,hexc,rough=.5,dirt=.35):
    m,N,L,bs=new_mat(name);layers(N,L,lin(hexc),bs,rough=rough,dirt=dirt,wear=.2,vary=.05,hdark=None);return m
def m_wood(name,c1,c2,direction='X',scale=3,moss=None,hmin=-1.7,hmax=0):
    m,N,L,bs=new_mat(name);oc=coord(N)
    w=N.new('ShaderNodeTexWave');w.bands_direction=direction;w.inputs['Scale'].default_value=scale;w.inputs['Distortion'].default_value=6;w.inputs['Detail'].default_value=4;L.new(oc,w.inputs['Vector'])
    r=ramp(N,[(0,lin(c1)),(1,lin(c2))]);L.new(w.outputs['Fac'],r.inputs['Fac'])
    pl=noise(N,L,oc,4,2);pr=ramp(N,[(.3,(.85,.85,.85,1)),(.7,(1.1,1.08,1.05,1))]);L.new(pl.outputs['Fac'],pr.inputs['Fac'])
    col=mix(N,L,r.outputs['Color'],pr.outputs['Color'],1.0,'MULTIPLY')
    layers(N,L,col,bs,rough=.8,dirt=.5,wear=.15,moss=moss,moss_amt=(.7,.95),hmin=hmin,hmax=hmax,hdark=lin('#3a4a3a'),bump=w.outputs['Fac'],bump_str=.35);return m
def m_staves():
    m,N,L,bs=new_mat('Staves');oc=coord(N)
    g=N.new('ShaderNodeTexGradient');g.gradient_type='RADIAL';L.new(oc,g.inputs['Vector'])
    k=N.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=14;L.new(g.outputs['Fac'],k.inputs[0])
    f=N.new('ShaderNodeMath');f.operation='FRACT';L.new(k.outputs[0],f.inputs[0])
    s=ramp(N,[(0,(.45,.42,.45,1)),(.06,(1,1,1,1)),(.94,(1,1,1,1)),(1,(.45,.42,.45,1))]);L.new(f.outputs[0],s.inputs['Fac'])
    w=N.new('ShaderNodeTexWave');w.bands_direction='Z';w.inputs['Scale'].default_value=6;w.inputs['Distortion'].default_value=5;L.new(oc,w.inputs['Vector'])
    r=ramp(N,[(0,lin('#6a3a1c')),(1,lin('#9a5a2c'))]);L.new(w.outputs['Fac'],r.inputs['Fac'])
    col=mix(N,L,r.outputs['Color'],s.outputs['Color'],1.0,'MULTIPLY')
    layers(N,L,col,bs,rough=.75,dirt=.5,wear=.4,hmin=0,hmax=.6,bump=bw(N,L,s.outputs['Color']),bump_str=.4);return m
def m_grass():
    m,N,L,bs=new_mat('Grass');oc=coord(N);sz=N.new('ShaderNodeSeparateXYZ');L.new(oc,sz.inputs['Vector'])
    mp=N.new('ShaderNodeMapRange');mp.inputs['From Min'].default_value=0;mp.inputs['From Max'].default_value=.32;L.new(sz.outputs['Z'],mp.inputs['Value'])
    r=ramp(N,[(0,lin('#2f6a24')),(.55,lin('#5ea040')),(1,lin('#b8d86a'))]);L.new(mp.outputs['Result'],r.inputs['Fac'])
    L.new(r.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.7;return m

BLOS=m_blossom();BARK=m_bark();ROCK=m_rock();LEAF=m_leaf();BERR=m_flat('BerryR','#e8385a',.35);BERB=m_flat('BerryB','#5a6aff',.35)
PLANK=m_wood('Plank','#7a4a24','#b07a48','Y',5,None,-.2,.06);POST=m_wood('Post','#3a2414','#5a3a20','Z',3,lin('#4a7a3a'),-1.7,0)
STAV=m_staves();IRON=m_flat('Iron','#3a3a40',.45,.4);GRS=m_grass();PET=m_flat('Petal','#ffffff',.6,.2);CEN=m_flat('Center','#ffd23f',.6,.2);STEM=m_flat('Stem','#3f8a2a',.7,.2)

# ---------------- assets (built at the origin, base at z=0, then spread on a grid for baking) ----------------
assets=[]
def done(o,name,grid):o.name=name;o.data.name=name;o.location=(grid[0]*5,grid[1]*5,0);assets.append(o);print(name,'tris',tri_count(o))

def tree(name,grid,seed,spread=1.0,lean=0.0,tall=1.0):
    random.seed(seed);P=[];E=[];R=[]
    def v(p,r):P.append(p);R.append(r);return len(P)-1
    a=v((0,0,0),.16);b=v((lean*.3,0,.5*tall),.12);c=v((lean*.6,.02,.95*tall),.095);E+= [(a,b),(b,c)]
    for k in range(3):
        ang=k*2.1+seed;rt=v((math.cos(ang)*.24,math.sin(ang)*.24,-.06),.05);E.append((a,rt))
    tips=[]
    for k in range(4):
        ang=k*1.57+seed*.7+random.uniform(-.3,.3);L=random.uniform(.3,.45)*spread
        m=v((lean*.6+math.cos(ang)*L*.5,math.sin(ang)*L*.5,(1.12+random.uniform(0,.12))*tall),.06);E.append((c,m))
        t=v((lean*.6+math.cos(ang)*L,math.sin(ang)*L,(1.32+random.uniform(0,.15))*tall),.035);E.append((m,t));tips.append(P[t])
    top=v((lean*.7,0,1.5*tall),.05);E.append((c,top))
    tr=skin_tree(P,E,R,BARK);dm=tr.modifiers.new('dec','DECIMATE');dm.ratio=.45;bpy.context.view_layer.objects.active=tr;bpy.ops.object.modifier_apply(modifier='dec');parts=[tr]
    clumps=[(0,0,1.55,.78),(.5,-.15,1.35,.55),(-.45,.1,1.4,.6),(.1,.5,1.3,.5),(-.1,-.1,1.95,.55),(.35,-.3,1.8,.45),(-.3,-.35,1.7,.42)]
    for k,(x,y,z,r) in enumerate(clumps):
        x*=spread;y*=spread;z=z*tall
        parts.append(blob(r*random.uniform(.9,1.1),(x+lean*.7,y,z),(1,1,.85),3,.5,.7,seed*10+k,BLOS))
    o=join(parts,name);done(o,name,grid)
tree('tree_a',(0,0),1);tree('tree_b',(1,0),2,spread=1.18,tall=.92);tree('tree_c',(2,0),3,spread=.85,lean=.18,tall=1.12)

def rock(name,grid,seed,s=(1,.8,.75)):
    o=blob(.5,(0,0,0),s,3,.55,1.4,seed,ROCK,smooth=False)
    me=o.data;zmin=min(v.co.z for v in me.vertices)
    for v in me.vertices:v.co.z-=zmin+.08
    bpy.ops.object.shade_auto_smooth(angle=math.radians(38))
    done(o,name,grid)
rock('rock_a',(0,1),21);rock('rock_b',(1,1),22,(1.2,.9,.6));rock('rock_c',(2,1),23,(.8,.8,.9))

def bush(name,grid):
    random.seed(5);parts=[]
    for k,(x,y,z,r) in enumerate([(0,0,.18,.34),(.18,.08,.24,.22),(-.16,-.1,.16,.24),(.05,-.2,.12,.2)]):
        parts.append(blob(r,(x,y,z),(1,1,.75),3,.3,1.0,40+k,LEAF))
    for k in range(6):
        a=k*1.05;parts.append(blob(.055,(math.cos(a)*.3,math.sin(a)*.3,.24+random.uniform(0,.1)),(1,1,1),1,0,1,0,BERR if k%2 else BERB))
    o=join(parts,name);done(o,name,grid)
bush('bush',(3,1))

def barrel(name,grid):
    prof=[(0,0,0),(.2,0,0),(.235,0,.06),(.262,0,.3),(.235,0,.54),(.2,0,.6),(.17,0,.6),(.17,0,.57),(0,0,.57)]
    me=bpy.data.meshes.new('bp');me.from_pydata(prof,[(i,i+1) for i in range(len(prof)-1)],[]);o=bpy.data.objects.new('barrel',me);bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o;o.select_set(True);sc=o.modifiers.new('scr','SCREW');sc.steps=18;sc.render_steps=18;sc.use_merge_vertices=True;sc.use_smooth_shade=True
    bpy.ops.object.convert(target='MESH');o.data.materials.append(STAV)
    parts=[o]
    for z,r in((.07,.24),(.3,.265),(.53,.24)):
        bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=.014,major_segments=20,minor_segments=4,location=(0,0,z));t=active();t.data.materials.append(IRON);parts.append(t)
    o=join(parts,name);done(o,name,grid)
barrel('barrel',(3,0))

def dock(name,grid):
    parts=[]
    for k in range(5):
        y=-.41+k*.205;parts.append(box((1.0+random.uniform(-.01,.02),.19,.1),(random.uniform(-.01,.01),y,0),bevel=.015,mat=PLANK))
    for sx in(-.44,.44):
        parts.append(cyl(.075,1.7,(sx,0,-.9),verts=10,mat=POST,bevel=.01))
        bpy.ops.mesh.primitive_torus_add(major_radius=.08,minor_radius=.018,major_segments=12,minor_segments=4,location=(sx,0,-.16));t=active();t.data.materials.append(STEM);parts.append(t)
    for sy in(-.47,.47):parts.append(box((.96,.06,.08),(0,sy,-.1),bevel=.01,mat=POST))
    o=join(parts,name);done(o,name,grid)
dock('dock',(4,0))

def tuft(name,grid):
    bm=bmesh.new();random.seed(9)
    for k in range(5):
        a=k*1.26+random.uniform(-.3,.3);h=random.uniform(.2,.32);w=.025;lean=random.uniform(.06,.14);ca,sa=math.cos(a),math.sin(a)
        bx,by=ca*.04,sa*.04;px,py=-sa,ca;rows=[]
        for j in range(4):
            t=j/3;ww=w*(1-t*.9);off=lean*t*t;x=bx+ca*off;y=by+sa*off;z=h*t
            rows.append((bm.verts.new((x-px*ww,y-py*ww,z)),bm.verts.new((x+px*ww,y+py*ww,z))))
        for j in range(3):bm.faces.new((rows[j][0],rows[j][1],rows[j+1][1],rows[j+1][0]))
    me=bpy.data.meshes.new(name);bm.to_mesh(me);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(GRS)
    done(o,name,grid)
tuft('tuft',(4,1))

def flower(grid):
    s=cyl(.012,.3,(0,0,.15),verts=5,mat=STEM,bevel=0);c=blob(.035,(0,0,.31),(1,1,.7),1,0,1,0,CEN)
    stem=join([s,c],'flower_stem');done(stem,'flower_stem',grid)
    ps=[]
    for k in range(5):
        a=k*1.257;ps.append(blob(.05,(math.cos(a)*.06,math.sin(a)*.06,.3),(1,.6,.25),1,0,1,0,PET))
    head=join(ps,'flower_head');done(head,'flower_head',(grid[0],grid[1]+.12))
flower((3,2))

def lamppost(name,grid):
    # tall square dock post driven into the seabed (base at -1.1), iron-strapped, with a bracket arm and a lantern hanging from a short chain.
    # Lantern glass centre sits at (.42, 0, 1.85) so the game's glow and light line up with it.
    p=[box((.16,.16,3.55),(0,0,.675),bevel=.02,mat=POST)]
    for z in(-.25,.35,1.3,2.15):p.append(box((.18,.18,.05),(0,0,z),bevel=.008,mat=IRON))
    bpy.ops.mesh.primitive_cone_add(radius1=.12,radius2=.02,depth=.14,vertices=4,location=(0,0,2.52),rotation=(0,0,math.pi/4));c=active();c.data.materials.append(POST);p.append(c)
    p.append(box((.5,.1,.1),(.22,0,2.3),bevel=.015,mat=POST))
    p.append(box((.06,.08,.42),(.14,0,2.1),rot=(0,math.radians(-38),0),bevel=.01,mat=POST))  # diagonal brace
    p.append(box((.04,.04,.08),(.42,0,2.22),bevel=0,mat=IRON))
    for k in range(3):
        bpy.ops.mesh.primitive_torus_add(major_radius=.022,minor_radius=.006,major_segments=8,minor_segments=4,location=(.42,0,2.15-k*.04),rotation=(0 if k%2 else math.pi/2,math.pi/2 if k%2 else 0,0));t=active();t.data.materials.append(IRON);p.append(t)
    # the lantern: base, four corner posts, glass, roof, ring
    p.append(box((.24,.24,.04),(.42,0,1.7),bevel=.01,mat=IRON));p.append(box((.27,.27,.035),(.42,0,2.0),bevel=.01,mat=IRON))
    for sx in(-.105,.105):
        for sy in(-.105,.105):p.append(box((.025,.025,.3),(.42+sx,sy,1.85),bevel=0,mat=IRON))
    bpy.ops.mesh.primitive_cone_add(radius1=.19,radius2=.03,depth=.13,vertices=4,location=(.42,0,2.08),rotation=(0,0,math.pi/4));c=active();c.data.materials.append(IRON);p.append(c)
    o=join(p,name);done(o,name,grid)
lamppost('lamppost',(4,2))

T=time.time()
bake_export(assets,OUT,RES,'cove')
print('KIT OK',round(time.time()-T,1),'s total tris',sum(tri_count(o) for o in assets))
