# Inferno Atoll / Cinder Sea environment kit: charred dead trees with ember cracks, obsidian shards (glossy shell +
# glowing core), basalt rocks, lava pool rim, scorched shrub, ash grass, fire lily -> one baked atlas, one GLB.
# Barrel, dock and lamppost come from the cove kit.
import sys, math, random, time
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh
import mathutils as mu
from kit import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/ash_kit.glb'
RES=int(args[1]) if len(args)>1 else 2048
reset(12)
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def m_char():
    m,N,L,bs=new_mat('Char');oc=coord(N)
    mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(4,4,.7);L.new(oc,mp.inputs['Vector'])
    e=voronoi(N,L,mp.outputs['Vector'],3,'DISTANCE_TO_EDGE');er=ramp(N,[(0,lin('#ff8a2a')),(.03,lin('#a02a0a')),(.07,(1,1,1,1))]);L.new(e.outputs['Distance'],er.inputs['Fac'])
    w=N.new('ShaderNodeTexWave');w.bands_direction='X';w.inputs['Scale'].default_value=12;w.inputs['Distortion'].default_value=8;L.new(oc,w.inputs['Vector'])
    r=ramp(N,[(0,lin('#140e10')),(.5,lin('#2a2024')),(1,lin('#3a2e30'))]);L.new(w.outputs['Fac'],r.inputs['Fac'])
    gate=noise(N,L,oc,2,2);gr=ramp(N,[(.45,(1,1,1,1)),(.55,(0,0,0,1))]);L.new(gate.outputs['Fac'],gr.inputs['Fac'])
    crack=mix(N,L,er.outputs['Color'],(1,1,1,1),bw(N,L,gr.outputs['Color']),'MIX')
    col=mix(N,L,r.outputs['Color'],crack,1,'MULTIPLY')
    h=N.new('ShaderNodeMath');h.operation='MULTIPLY_ADD';L.new(e.outputs['Distance'],h.inputs[0]);h.inputs[1].default_value=3;L.new(w.outputs['Fac'],h.inputs[2])
    layers(N,L,col,bs,rough=.85,dirt=.3,wear=.1,ao_col=lin('#2a1a1a'),hdark=None,bump=h.outputs[0],bump_str=.7);return m
def m_obsid():
    m,N,L,bs=new_mat('Obsidian');oc=coord(N)
    n=noise(N,L,oc,5,4);r=ramp(N,[(.3,lin('#0e0a12')),(.6,lin('#1e1824')),(.8,lin('#3a2e46'))]);L.new(n.outputs['Fac'],r.inputs['Fac'])
    layers(N,L,r.outputs['Color'],bs,rough=.12,dirt=.2,wear=0,ao_col=lin('#000000'),hdark=None,vary=.05);return m
def m_basalt():
    m,N,L,bs=new_mat('Basalt');oc0=coord(N)
    wn=noise(N,L,oc0,1.8,3);wm=N.new('ShaderNodeVectorMath');wm.operation='MULTIPLY_ADD';L.new(wn.outputs['Color'],wm.inputs[0]);wm.inputs[1].default_value=(.3,.3,.3);L.new(oc0,wm.inputs[2]);oc=wm.outputs[0]
    pit=voronoi(N,L,oc0,22);pr=ramp(N,[(0,(.45,.42,.42,1)),(.12,(1,1,1,1))]);L.new(pit.outputs['Distance'],pr.inputs['Fac'])
    e=voronoi(N,L,oc,2.6,'DISTANCE_TO_EDGE');er=ramp(N,[(0,lin('#ff5a12')),(.012,lin('#6a1a0a')),(.03,(1,1,1,1))]);L.new(e.outputs['Distance'],er.inputs['Fac'])
    c=voronoi(N,L,oc,2.6);cr=ramp(N,[(0,lin('#2a2226')),(.5,lin('#3a3034')),(1,lin('#4a3e40'))]);L.new(c.outputs['Color'],cr.inputs['Fac'])
    col=mix(N,L,cr.outputs['Color'],pr.outputs['Color'],1,'MULTIPLY');col=mix(N,L,col,er.outputs['Color'],1,'MULTIPLY')
    ash=up_mask(N,L,.55,.85);an=noise(N,L,None,6,4);ar=ramp(N,[(.45,(0,0,0,1)),(.6,(1,1,1,1))]);L.new(an.outputs['Fac'],ar.inputs['Fac'])
    col=mix(N,L,col,lin('#8a8288'),scaled(N,L,mix(N,L,ash,ar.outputs['Color'],1,'MULTIPLY'),.7),'MIX')
    h=N.new('ShaderNodeMath');h.operation='MULTIPLY_ADD';L.new(pit.outputs['Distance'],h.inputs[0]);h.inputs[1].default_value=1.2;L.new(e.outputs['Distance'],h.inputs[2])
    layers(N,L,col,bs,rough=.85,dirt=.45,wear=.05,ao_col=lin('#1a1014'),hdark=None,bump=h.outputs[0],bump_str=.7,bump_dist=.03);return m
def m_flat(name,hexc,rough=.5,dirt=.35):
    m,N,L,bs=new_mat(name);layers(N,L,lin(hexc),bs,rough=rough,dirt=dirt,wear=.2,vary=.05,hdark=None);return m
def m_ashgrass():
    m,N,L,bs=new_mat('AshGrass');oc=coord(N);sz=N.new('ShaderNodeSeparateXYZ');L.new(oc,sz.inputs['Vector'])
    mp=N.new('ShaderNodeMapRange');mp.inputs['From Min'].default_value=0;mp.inputs['From Max'].default_value=.34;L.new(sz.outputs['Z'],mp.inputs['Value'])
    r=ramp(N,[(0,lin('#3a2a22')),(.6,lin('#8a6a4a')),(1,lin('#e0b070'))]);L.new(mp.outputs['Result'],r.inputs['Fac'])
    L.new(r.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.8;return m
def m_lily():
    m,N,L,bs=new_mat('Lily');oc=coord(N);sz=N.new('ShaderNodeSeparateXYZ');L.new(oc,sz.inputs['Vector'])
    mp=N.new('ShaderNodeMapRange');mp.inputs['From Min'].default_value=.27;mp.inputs['From Max'].default_value=.36;L.new(sz.outputs['Z'],mp.inputs['Value'])
    r=ramp(N,[(0,(.75,.6,.5,1)),(1,(1,1,1,1))]);L.new(mp.outputs['Result'],r.inputs['Fac'])
    L.new(r.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.5;return m
def m_thorn():
    m,N,L,bs=new_mat('Thorn');oc=coord(N);v=voronoi(N,L,oc,16);g=ramp(N,[(0,lin('#3a1a1a')),(.5,lin('#5a2a20')),(1,lin('#7a3a24'))]);L.new(v.outputs['Color'],g.inputs['Fac'])
    layers(N,L,g.outputs['Color'],bs,rough=.8,dirt=.5,wear=.2,ao_col=lin('#1a0a0a'),hdark=None);return m
CHAR=m_char();OBS=m_obsid();CORE=m_flat('Core','#ffffff',.2,.05);BAS=m_basalt();ASHG=m_ashgrass();LILY=m_lily();STEM=m_flat('Stem','#3a3a2a',.7,.2);THORN=m_thorn();EMB=m_flat('Ember','#ff6a1a',.4,.1)

assets=[]
def done(o,name,grid):o.name=name;o.data.name=name;o.location=(grid[0]*6,grid[1]*6,0);assets.append(o);print(name,'tris',tri_count(o))

# ---------------- charred dead trees (trunk top near 1.6 where the game keeps its ember) ----------------
def dead(name,grid,seed):
    random.seed(seed);P=[(0,0,0),(0,0,.55),(.03,0,1.1),(0,.02,1.6)];R=[.15,.12,.1,.06];E=[(0,1),(1,2),(2,3)]
    def add(p,r,par):P.append(p);R.append(r);E.append((par,len(P)-1));return len(P)-1
    for k in range(3):
        a=k*2.1+seed;add((math.cos(a)*.26,math.sin(a)*.26,-.06),.05,0)
    b1=add((.28,.02,1.25),.05,2);add((.52,-.05,1.5),.025,b1);add((.45,.1,1.62),.02,b1)
    b2=add((-.24,.05,.95),.045,1);add((-.42,.02,1.18),.025,b2);add((-.5,.12,1.05),.018,b2)
    b3=add((.05,-.22,1.35),.035,2);add((.1,-.34,1.55),.018,b3)
    t=skin_tree(P,E,R,CHAR);done(t,name,grid)
dead('dead_a',(0,0),1);dead('dead_b',(1,0),4)

# ---------------- obsidian shards: glossy shell + thin glowing core ----------------
def prism(base,d,L,w,seed,mat,sides=5):
    random.seed(seed);D=mu.Vector(d).normalized();up=mu.Vector((0,0,1)) if abs(D.z)<.95 else mu.Vector((1,0,0));U=D.cross(up).normalized();V=D.cross(U).normalized()
    rs=[w*random.uniform(.7,1.2) for _ in range(sides)];bm=bmesh.new();B=mu.Vector(base);lo=[];hi=[];body=L-w*1.2
    for k in range(sides):
        a=k/sides*2*math.pi;off=U*math.cos(a)*rs[k]+V*math.sin(a)*rs[k]
        lo.append(bm.verts.new(B+off-D*.2));hi.append(bm.verts.new(B+off*.8+D*body))
    tip=bm.verts.new(B+D*L+U*random.uniform(-.15,.15)*w)
    for k in range(sides):
        j=(k+1)%sides;bm.faces.new((lo[k],lo[j],hi[j],hi[k]));bm.faces.new((hi[k],hi[j],tip))
    bm.faces.new(list(reversed(lo)))
    me=bpy.data.meshes.new('p');bm.to_mesh(me);o=bpy.data.objects.new('p',me);bpy.context.collection.objects.link(o);o.data.materials.append(mat);return o
def shards(name,grid,seed,n):
    random.seed(seed);specs=[((0,0,0),(random.uniform(-.1,.1),random.uniform(-.1,.1),1),1.0,.2)]
    for k in range(n):
        a=k/n*2*math.pi+random.uniform(-.3,.3);t=random.uniform(.3,.6)
        specs.append(((math.cos(a)*.12,math.sin(a)*.12,0),(math.sin(t)*math.cos(a),math.sin(t)*math.sin(a),math.cos(t)),random.uniform(.45,.7),random.uniform(.1,.14)))
    sh=[prism(b,d,L,w,seed*10+i,OBS) for i,(b,d,L,w) in enumerate(specs)];co=[prism(b,d,L*.8,w*.3,seed*10+i+5,CORE) for i,(b,d,L,w) in enumerate(specs)]
    s=join(sh,name);bpy.ops.object.shade_flat();done(s,name,grid);c=join(co,name+'_core');done(c,name+'_core',(grid[0],grid[1]+.002))
shards('obs_a',(2,0),3,3);shards('obs_b',(3,0),6,2)

# ---------------- basalt rocks with ember seams and ash on top ----------------
def rock(name,grid,seed,s=(1,.8,.75)):
    o=blob(.5,(0,0,0),s,3,.55,1.5,seed,BAS,smooth=False)
    me=o.data;zmin=min(v.co.z for v in me.vertices)
    for v in me.vertices:v.co.z-=zmin+.08
    bpy.ops.object.shade_auto_smooth(angle=math.radians(35));done(o,name,grid)
rock('rock_a',(0,1),61);rock('rock_b',(1,1),62,(1.2,.9,.6));rock('rock_c',(2,1),63,(.8,.8,.9))

# ---------------- lava pool rim: a ring of broken basalt around the game's glowing disc ----------------
def rim(name,grid):
    parts=[];random.seed(9)
    for k in range(11):
        a=k/11*2*math.pi+random.uniform(-.1,.1);r=.6+random.uniform(-.04,.05)
        parts.append(blob(.16,(math.cos(a)*r,math.sin(a)*r,.02),(1.3,1,.55),2,.45,1.4,70+k,BAS,smooth=False))
    o=join(parts,name);bpy.ops.object.shade_auto_smooth(angle=math.radians(35));done(o,name,grid)
rim('lavarim',(3,1))

# ---------------- scorched thorn shrub with ember berries ----------------
def bush(name,grid):
    random.seed(21);P=[(0,0,0)];R=[.05];E=[]
    for k in range(14):
        a=k*.45+random.uniform(-.2,.2);t=random.uniform(.4,.9);L=random.uniform(.35,.55)
        m=(math.sin(t)*math.cos(a)*L*.5,math.sin(t)*math.sin(a)*L*.5,math.cos(t)*L*.5);P.append(m);R.append(.025);E.append((0,len(P)-1));mi=len(P)-1
        P.append((m[0]*2,m[1]*2,m[2]*2));R.append(.01);E.append((mi,len(P)-1))
    t=skin_tree(P,E,R,THORN,0);parts=[t]
    for k,(x,y,z,r) in enumerate([(0,0,.1,.13),(.1,.06,.14,.09)]):parts.append(blob(r,(x,y,z),(1,1,.8),2,.5,1.4,80+k,THORN))
    for k in range(6):
        a=k*1.05;parts.append(blob(.04,(math.cos(a)*.26,math.sin(a)*.26,.3+random.uniform(0,.1)),(1,1,1),1,0,1,0,EMB))
    o=join(parts,name);done(o,name,grid)
bush('bush',(4,1))

# ---------------- ash grass ----------------
def tuft(name,grid):
    bm=bmesh.new();random.seed(39)
    for k in range(5):
        a=k*1.26+random.uniform(-.3,.3);h=random.uniform(.18,.3);w=.022;lean=random.uniform(.08,.16);ca,sa=math.cos(a),math.sin(a)
        bx,by=ca*.04,sa*.04;px,py=-sa,ca;rows=[]
        for j in range(4):
            t=j/3;ww=w*(1-t*.9);off=lean*t*t;x=bx+ca*off;y=by+sa*off;z=h*t
            rows.append((bm.verts.new((x-px*ww,y-py*ww,z)),bm.verts.new((x+px*ww,y+py*ww,z))))
        for j in range(3):bm.faces.new((rows[j][0],rows[j][1],rows[j+1][1],rows[j+1][0]))
    me=bpy.data.meshes.new(name);bm.to_mesh(me);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(ASHG)
    done(o,name,grid)
tuft('tuft',(4,2))

# ---------------- fire lily: stem, six swept-back petals (tinted) ----------------
def lily(grid):
    s=cyl(.011,.3,(0,0,.15),verts=5,mat=STEM,bevel=0);st=[cyl(.004,.07,(math.cos(a)*.012,math.sin(a)*.012,.33),(math.sin(a)*.3,-math.cos(a)*.3,0),verts=3,mat=EMB,bevel=0) for a in(0,2.1,4.2)]
    stem=join([s,*st],'flower_stem');done(stem,'flower_stem',grid)
    ps=[]
    for k in range(6):
        a=k*1.047;bpy.ops.mesh.primitive_uv_sphere_add(radius=.05,segments=8,ring_count=4,location=(math.cos(a)*.045,math.sin(a)*.045,.32))
        p=active();p.scale=(1.3,.45,.15);p.rotation_euler=(0,-.9,a);bpy.ops.object.transform_apply(location=False,rotation=True,scale=True);bpy.ops.object.shade_smooth();p.data.materials.append(LILY);ps.append(p)
    head=join(ps,'flower_head');done(head,'flower_head',(grid[0],grid[1]+.12))
lily((3,2))

# ---------------- Cinder Sea basalt columns: hexagonal columns (textured) + glowing seams and a lava puddle (tinted glow) ----------------
def basalt(name,grid,seed,specs):
    random.seed(seed);cols=[];glow=[]
    for k,(a,d,h) in enumerate(specs):
        x,y=math.cos(a)*d,math.sin(a)*d;bpy.ops.mesh.primitive_cylinder_add(radius=.22,depth=h,vertices=6,location=(x,y,h/2),rotation=(0,0,random.uniform(0,1)));c=active()
        top=[v for v in c.data.vertices if v.co.z>0]
        for v in top:v.co.z+=random.uniform(-.05,.06)
        c.data.materials.append(BAS);bv=c.modifiers.new('b','BEVEL');bv.width=.02;bv.segments=1;cols.append(c)
        if random.random()<.75:
            g=box((.03,.236,h*.35),(x,y,h*random.uniform(.35,.6)),(0,0,random.uniform(0,3)),bevel=0,mat=CORE);glow.append(g)
    bpy.ops.mesh.primitive_cylinder_add(radius=.25,depth=.02,vertices=16,location=(0,0,.03));pd=active();pd.data.materials.append(CORE);glow.append(pd)
    o=join(cols,name);bpy.ops.object.shade_flat();done(o,name,grid);t=join(glow,name+'_tips');done(t,name+'_tips',(grid[0],grid[1]+.002))
basalt('basalt_a',(0,2),11,[(0,0,1.7),(0,.32,1.1),(2.4,.32,1.4)]);basalt('basalt_b',(1,2),12,[(0,0,2.1),(1.3,.32,1.2),(3.7,.32,.9),(5.1,.32,1.5)])
SHR=[o for o in assets if o.name.startswith('obs_') or o.name.endswith('_tips')]
def scale_data(o,f):
    for v in o.data.vertices:v.co=(v.co[0]*f,v.co[1]*f,v.co[2]*f)
for o in SHR:scale_data(o,.04)
def restore():
    for o in SHR:scale_data(o,25)
T=time.time()
bake_export(assets,OUT,RES,'ash',pre_export=restore)
print('KIT OK',round(time.time()-T,1),'s total tris',sum(tri_count(o) for o in assets))
