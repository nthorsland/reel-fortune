# Crystal Peaks environment kit: crystal clusters (glassy shell, glowing core, snowy rock base), snow-capped granite,
# frosted juniper, frost grass, ice bell flower -> one baked atlas, one GLB. Barrel, dock and lamppost come from the cove kit.
import sys, math, random, time
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh
from kit import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/frost_kit.glb'
RES=int(args[1]) if len(args)>1 else 2048
reset(12)
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def snow_over(N,L,col,lo=.5,hi=.75,amt=1.0):
    """white snow on up-facing surfaces, broken up by noise"""
    um=up_mask(N,L,lo,hi);n=noise(N,L,None,5,4);nr=ramp(N,[(.28,(0,0,0,1)),(.42,(1,1,1,1))]);L.new(n.outputs['Fac'],nr.inputs['Fac'])
    mk=mix(N,L,um,nr.outputs['Color'],1.0,'MULTIPLY');return mix(N,L,col,lin('#f4f8ff'),scaled(N,L,mk,amt),'MIX')
def m_granite():
    m,N,L,bs=new_mat('Granite');oc0=coord(N)
    wn=noise(N,L,oc0,1.8,3);wm=N.new('ShaderNodeVectorMath');wm.operation='MULTIPLY_ADD';L.new(wn.outputs['Color'],wm.inputs[0]);wm.inputs[1].default_value=(.35,.35,.35);L.new(oc0,wm.inputs[2]);oc=wm.outputs[0]
    e=voronoi(N,L,oc,2.3,'DISTANCE_TO_EDGE');c=voronoi(N,L,oc,2.3)
    cr=ramp(N,[(0,lin('#6a7488')),(.5,lin('#8692a8')),(1,lin('#9aa4b8'))]);L.new(c.outputs['Color'],cr.inputs['Fac'])
    ed=ramp(N,[(0,lin('#4a5064')),(.03,(1,1,1,1))]);L.new(e.outputs['Distance'],ed.inputs['Fac'])
    col=mix(N,L,cr.outputs['Color'],ed.outputs['Color'],.8,'MULTIPLY')
    sp=voronoi(N,L,oc0,40);sr=ramp(N,[(0,(1.25,1.25,1.3,1)),(.15,(1,1,1,1))]);L.new(sp.outputs['Distance'],sr.inputs['Fac']);col=mix(N,L,col,sr.outputs['Color'],1,'MULTIPLY')
    col=snow_over(N,L,col,.3,.55)
    fn=noise(N,L,oc0,7,3);h=N.new('ShaderNodeMath');h.operation='MULTIPLY_ADD';L.new(e.outputs['Distance'],h.inputs[0]);h.inputs[1].default_value=3;L.new(fn.outputs['Fac'],h.inputs[2])
    layers(N,L,col,bs,rough=.8,dirt=.45,wear=.3,ao_col=lin('#5a6a9a'),hmin=-.2,hmax=.9,hdark=lin('#7a84a0'),bump=h.outputs[0],bump_str=.6,bump_dist=.03);return m
def m_glass():
    """crystal shell: near white with faint inner streaks; the game renders it glassy and tints it per instance"""
    m,N,L,bs=new_mat('CrysShell');oc=coord(N)
    w=N.new('ShaderNodeTexWave');w.bands_direction='Z';w.inputs['Scale'].default_value=3;w.inputs['Distortion'].default_value=3;L.new(oc,w.inputs['Vector'])
    r=ramp(N,[(.2,(.82,.86,.92,1)),(.8,(1,1,1,1))]);L.new(w.outputs['Fac'],r.inputs['Fac'])
    L.new(r.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.15;return m
def m_juniper():
    m,N,L,bs=new_mat('Juniper');oc=coord(N)
    v=voronoi(N,L,oc,14);g=ramp(N,[(0,lin('#1e4a40')),(.5,lin('#2a5a4a')),(1,lin('#3a6e5a'))]);L.new(v.outputs['Color'],g.inputs['Fac'])
    col=snow_over(N,L,g.outputs['Color'],.25,.5)
    inv=N.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;L.new(v.outputs['Distance'],inv.inputs[1])
    layers(N,L,col,bs,rough=.75,dirt=.6,wear=0,ao_dist=.3,ao_col=lin('#102a2a'),hdark=None,bump=inv.outputs[0],bump_str=.6,bump_dist=.02);return m
def m_frost():
    m,N,L,bs=new_mat('FrostGrass');oc=coord(N);sz=N.new('ShaderNodeSeparateXYZ');L.new(oc,sz.inputs['Vector'])
    mp=N.new('ShaderNodeMapRange');mp.inputs['From Min'].default_value=0;mp.inputs['From Max'].default_value=.36;L.new(sz.outputs['Z'],mp.inputs['Value'])
    r=ramp(N,[(0,lin('#5a8a8a')),(.5,lin('#9ac4c4')),(1,lin('#f4fbff'))]);L.new(mp.outputs['Result'],r.inputs['Fac'])
    L.new(r.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.6;return m
def m_flat(name,hexc,rough=.5,dirt=.35):
    m,N,L,bs=new_mat(name);layers(N,L,lin(hexc),bs,rough=rough,dirt=dirt,wear=.2,vary=.05,hdark=None);return m
def m_bell():
    m,N,L,bs=new_mat('Bell');oc=coord(N);sz=N.new('ShaderNodeSeparateXYZ');L.new(oc,sz.inputs['Vector'])
    mp=N.new('ShaderNodeMapRange');mp.inputs['From Min'].default_value=.26;mp.inputs['From Max'].default_value=.34;L.new(sz.outputs['Z'],mp.inputs['Value'])
    r=ramp(N,[(0,(1,1,1,1)),(1,(.8,.85,.95,1))]);L.new(mp.outputs['Result'],r.inputs['Fac'])
    L.new(r.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.45;return m

GRAN=m_granite();GLASS=m_glass();CORE=m_flat('Core','#ffffff',.2,.05);JUN=m_juniper();FROST=m_frost();BELL=m_bell();STEM=m_flat('Stem','#3a6a5a',.7,.2)

assets=[]
def done(o,name,grid):o.name=name;o.data.name=name;o.location=(grid[0]*6,grid[1]*6,0);assets.append(o);print(name,'tris',tri_count(o))

# ---------------- crystal clusters: hexagonal prisms with pointed tips ----------------
def prism(base,d,L,w,seed,mat):
    """six-sided crystal from base point along unit direction d: body then a pointed cap"""
    random.seed(seed);import mathutils as mu
    D=mu.Vector(d).normalized();up=mu.Vector((0,0,1)) if abs(D.z)<.95 else mu.Vector((1,0,0));U=D.cross(up).normalized();V=D.cross(U).normalized()
    rs=[w*random.uniform(.82,1.12) for _ in range(6)];bm=bmesh.new();B=mu.Vector(base)
    lo=[];hi=[];body=L-w*1.5
    for k in range(6):
        a=k/6*2*math.pi;off=U*math.cos(a)*rs[k]+V*math.sin(a)*rs[k]
        lo.append(bm.verts.new(B+off*.9-D*.25));hi.append(bm.verts.new(B+off+D*body))
    tip=bm.verts.new(B+D*L+U*random.uniform(-.05,.05)*w)
    for k in range(6):
        j=(k+1)%6;bm.faces.new((lo[k],lo[j],hi[j],hi[k]));bm.faces.new((hi[k],hi[j],tip))
    bm.faces.new(list(reversed(lo)))
    me=bpy.data.meshes.new('p');bm.to_mesh(me);o=bpy.data.objects.new('p',me);bpy.context.collection.objects.link(o);o.data.materials.append(mat);return o
def cluster(name,grid,seed):
    random.seed(seed);shell=[];core=[];specs=[((0,0,0),(random.uniform(-.06,.06),random.uniform(-.06,.06),1),random.uniform(1.9,2.3),.26)]
    for k in range(random.choice((3,4))):
        a=k/4*2*math.pi+random.uniform(-.4,.4);t=random.uniform(.35,.7)
        specs.append(((math.cos(a)*.18,math.sin(a)*.18,0),(math.sin(t)*math.cos(a),math.sin(t)*math.sin(a),math.cos(t)),random.uniform(.8,1.5),random.uniform(.13,.18)))
    for i,(b,d,L,w) in enumerate(specs):
        shell.append(prism(b,d,L,w,seed*10+i,GLASS));core.append(prism(b,d,L*.85,w*.35,seed*10+i+5,CORE))
    s=join(shell,name);done(s,name,grid)
    c=join(core,name+'_core');done(c,name+'_core',(grid[0],grid[1]+.002))
    parts=[blob(.42,(0,0,-.08),(1,1,.45),3,.5,1.4,seed,GRAN,smooth=False)]
    for k in range(3):
        a=k*2.1+seed;parts.append(blob(.17,(math.cos(a)*.42,math.sin(a)*.42,-.02),(1,1,.6),2,.4,1.3,seed+k+3,GRAN,smooth=False))
    bs_=join(parts,name+'_base');bpy.ops.object.shade_auto_smooth(angle=math.radians(40));done(bs_,name+'_base',(grid[0],grid[1]+.004))
cluster('crys_a',(0,0),1);cluster('crys_b',(1,0),2)

# ---------------- snow-capped granite ----------------
def rock(name,grid,seed,s=(1,.8,.75)):
    o=blob(.5,(0,0,0),s,3,.55,1.4,seed,GRAN,smooth=False)
    me=o.data;zmin=min(v.co.z for v in me.vertices)
    for v in me.vertices:v.co.z-=zmin+.08
    bpy.ops.object.shade_auto_smooth(angle=math.radians(38));done(o,name,grid)
rock('rock_a',(0,1),51);rock('rock_b',(1,1),52,(1.2,.9,.6));rock('rock_c',(2,1),53,(.8,.8,.9))

# ---------------- frosted juniper ----------------
def bush(name,grid):
    random.seed(15);parts=[]
    for k,(x,y,z,r) in enumerate([(0,0,.2,.36),(.2,.1,.24,.24),(-.18,-.08,.18,.26),(.05,-.22,.14,.22),(-.05,.15,.36,.2)]):
        parts.append(blob(r,(x,y,z),(1,1,.8),3,.45,1.3,60+k,JUN))
    o=join(parts,name);done(o,name,grid)
bush('bush',(3,1))

# ---------------- frost grass ----------------
def tuft(name,grid):
    bm=bmesh.new();random.seed(29)
    for k in range(5):
        a=k*1.26+random.uniform(-.3,.3);h=random.uniform(.22,.34);w=.024;lean=random.uniform(.05,.12);ca,sa=math.cos(a),math.sin(a)
        bx,by=ca*.04,sa*.04;px,py=-sa,ca;rows=[]
        for j in range(4):
            t=j/3;ww=w*(1-t*.9);off=lean*t*t;x=bx+ca*off;y=by+sa*off;z=h*t
            rows.append((bm.verts.new((x-px*ww,y-py*ww,z)),bm.verts.new((x+px*ww,y+py*ww,z))))
        for j in range(3):bm.faces.new((rows[j][0],rows[j][1],rows[j+1][1],rows[j+1][0]))
    me=bpy.data.meshes.new(name);bm.to_mesh(me);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(FROST)
    done(o,name,grid)
tuft('tuft',(4,1))

# ---------------- ice bell flower: arched stem, nodding bell (tinted) ----------------
def bell(grid):
    pts=[(0,0,0),(0,0,.18),(.02,0,.29),(.07,0,.31)];E=[(0,1),(1,2),(2,3)]
    s=skin_tree(pts,E,[.012,.011,.01,.008],STEM,0);lf=blob(.05,(0,0,.06),(1,.35,.12),1,0,1,0,STEM)
    stem=join([s,lf],'flower_stem');done(stem,'flower_stem',grid)
    bpy.ops.mesh.primitive_cone_add(radius1=.055,radius2=.022,depth=.08,vertices=10,location=(.075,0,.27),end_fill_type='NOTHING');c=active();bpy.ops.object.shade_smooth();c.data.materials.append(BELL)
    s_=c.modifiers.new('sol','SOLIDIFY');s_.thickness=.006;bpy.ops.object.modifier_apply(modifier='sol')
    head=join([c],'flower_head');done(head,'flower_head',(grid[0],grid[1]+.12))
bell((3,2))

# crystal shells and cores render untextured in the game: shrink them so they take almost no atlas space, restore before export
SHR=[o for o in assets if o.name.startswith('crys_') and not o.name.endswith('_base')]
def scale_data(o,f):
    for v in o.data.vertices:v.co=(v.co[0]*f,v.co[1]*f,v.co[2]*f)
for o in SHR:scale_data(o,.04)
def restore():
    for o in SHR:scale_data(o,25)
T=time.time()
bake_export(assets,OUT,RES,'frost',pre_export=restore)
print('KIT OK',round(time.time()-T,1),'s total tris',sum(tri_count(o) for o in assets))
