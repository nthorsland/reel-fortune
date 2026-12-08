# Neon Reef environment kit: palms, branching corals (body + glowing tips, tinted per instance), giant clam,
# starfish, brain-coral lumps, limestone rocks, tropical bush, dune grass, hibiscus -> one baked atlas, one GLB.
# Barrel, dock and lamppost come from the Blossom Cove kit.
import sys, math, random, time
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh
from kit import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/reef_kit.glb'
RES=int(args[1]) if len(args)>1 else 2048
reset(12)
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def mk(name,verts,faces,mat,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.validate();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    if mat:o.data.materials.append(mat)
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    if smooth:bpy.ops.object.shade_smooth()
    return o

# ---------------- materials ----------------
def m_palmbark():
    m,N,L,bs=new_mat('PalmBark');oc=coord(N)
    w=N.new('ShaderNodeTexWave');w.bands_direction='Z';w.inputs['Scale'].default_value=4.2;w.inputs['Distortion'].default_value=1.2;w.inputs['Detail'].default_value=3;L.new(oc,w.inputs['Vector'])
    r=ramp(N,[(0,lin('#7a5a36')),(.45,lin('#a88050')),(.8,lin('#c8a474')),(1,lin('#8a6640'))]);L.new(w.outputs['Fac'],r.inputs['Fac'])
    fib=N.new('ShaderNodeTexWave');fib.bands_direction='X';fib.inputs['Scale'].default_value=30;fib.inputs['Distortion'].default_value=8;L.new(oc,fib.inputs['Vector'])
    fr=ramp(N,[(.2,(.86,.84,.82,1)),(.8,(1.04,1.03,1,1))]);L.new(fib.outputs['Fac'],fr.inputs['Fac'])
    col=mix(N,L,r.outputs['Color'],fr.outputs['Color'],1.0,'MULTIPLY')
    layers(N,L,col,bs,rough=.85,dirt=.45,wear=.15,hmin=0,hmax=2.8,hdark=lin('#8a7a6a'),bump=w.outputs['Fac'],bump_str=.5);return m
def m_frond():
    m,N,L,bs=new_mat('Frond');oc=coord(N)
    n=noise(N,L,oc,3,3);g=ramp(N,[(.3,lin('#24803a')),(.55,lin('#33a04a')),(.8,lin('#58c060'))]);L.new(n.outputs['Fac'],g.inputs['Fac'])
    col=mix(N,L,g.outputs['Color'],lin('#9ad86a'),up_mask(N,L,.5,1),'MIX')
    st=N.new('ShaderNodeTexWave');st.inputs['Scale'].default_value=16;st.inputs['Distortion'].default_value=2;L.new(oc,st.inputs['Vector'])
    sr=ramp(N,[(.3,(.84,.86,.84,1)),(.7,(1.05,1.06,1.02,1))]);L.new(st.outputs['Fac'],sr.inputs['Fac']);col=mix(N,L,col,sr.outputs['Color'],1,'MULTIPLY')
    layers(N,L,col,bs,rough=.6,dirt=.35,wear=0,ao_dist=.3,ao_col=lin('#123a20'),hdark=None,bump=st.outputs['Fac'],bump_str=.2);return m
def m_coral():
    """near-white porous coral: the game tints it per instance"""
    m,N,L,bs=new_mat('Coral');oc=coord(N)
    p=voronoi(N,L,oc,38);pr=ramp(N,[(0,(.55,.5,.55,1)),(.12,(1,1,1,1))]);L.new(p.outputs['Distance'],pr.inputs['Fac'])
    n=noise(N,L,oc,4,3);nr=ramp(N,[(.3,lin('#e2d6dc')),(.7,lin('#fff8f4'))]);L.new(n.outputs['Fac'],nr.inputs['Fac'])
    col=mix(N,L,nr.outputs['Color'],pr.outputs['Color'],.8,'MULTIPLY')
    layers(N,L,col,bs,rough=.7,dirt=.45,wear=.25,ao_dist=.25,ao_col=lin('#6a5a7a'),vary=.06,hdark=None,bump=p.outputs['Distance'],bump_str=.5,bump_dist=.01);return m
def m_shell():
    m,N,L,bs=new_mat('Shell');oc=coord(N);sep=N.new('ShaderNodeSeparateXYZ');L.new(oc,sep.inputs['Vector'])
    g=N.new('ShaderNodeTexGradient');g.gradient_type='SPHERICAL';L.new(oc,g.inputs['Vector'])
    gr=N.new('ShaderNodeMath');gr.operation='MULTIPLY';gr.inputs[1].default_value=22;L.new(g.outputs['Fac'],gr.inputs[0])
    fr=N.new('ShaderNodeMath');fr.operation='SINE';L.new(gr.outputs[0],fr.inputs[0])
    bands=ramp(N,[(0,(.86,.82,.8,1)),(1,(1.02,1,1,1))]);mr=N.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=-1;L.new(fr.outputs[0],mr.inputs['Value']);L.new(mr.outputs['Result'],bands.inputs['Fac'])
    n=noise(N,L,oc,3,3);base=ramp(N,[(.3,lin('#e8dcd2')),(.7,lin('#fff6ee'))]);L.new(n.outputs['Fac'],base.inputs['Fac'])
    col=mix(N,L,base.outputs['Color'],bands.outputs['Color'],1,'MULTIPLY')
    layers(N,L,col,bs,rough=.55,dirt=.5,wear=.3,ao_dist=.3,ao_col=lin('#7a6a6a'),hdark=None,bump=fr.outputs[0],bump_str=.15);return m
def m_mantle():
    m,N,L,bs=new_mat('Mantle');oc=coord(N)
    w=N.new('ShaderNodeTexWave');w.wave_type='RINGS';w.inputs['Scale'].default_value=6;w.inputs['Distortion'].default_value=6;L.new(oc,w.inputs['Vector'])
    r=ramp(N,[(0,lin('#3a1aa0')),(.4,lin('#2a8ad8')),(.7,lin('#30e0c8')),(1,lin('#a8fff0'))]);L.new(w.outputs['Fac'],r.inputs['Fac'])
    sp=voronoi(N,L,oc,18);sr=ramp(N,[(0,(1.4,1.4,1.4,1)),(.12,(1,1,1,1))]);L.new(sp.outputs['Distance'],sr.inputs['Fac'])
    col=mix(N,L,r.outputs['Color'],sr.outputs['Color'],1,'MULTIPLY')
    layers(N,L,col,bs,rough=.35,dirt=.3,wear=0,hdark=None,vary=.05,bump=w.outputs['Fac'],bump_str=.25);return m
def m_star():
    m,N,L,bs=new_mat('Star');oc=coord(N)
    v=voronoi(N,L,oc,26);vr=ramp(N,[(0,lin('#fff0d8')),(.16,lin('#ff9a6a')),(.3,lin('#f07a4a'))]);L.new(v.outputs['Distance'],vr.inputs['Fac'])
    layers(N,L,vr.outputs['Color'],bs,rough=.7,dirt=.5,wear=.2,ao_dist=.1,ao_col=lin('#8a3a2a'),hdark=None,bump=v.outputs['Distance'],bump_str=.6,bump_dist=.01);return m
def m_brain():
    """maze-grooved brain coral, near white: tinted per instance"""
    m,N,L,bs=new_mat('Brain');oc=coord(N)
    wn=noise(N,L,oc,2.5,2);wm=N.new('ShaderNodeVectorMath');wm.operation='MULTIPLY_ADD';L.new(wn.outputs['Color'],wm.inputs[0]);wm.inputs[1].default_value=(.6,.6,.6);L.new(oc,wm.inputs[2])
    w=N.new('ShaderNodeTexWave');w.wave_type='RINGS';w.inputs['Scale'].default_value=7;w.inputs['Distortion'].default_value=14;w.inputs['Detail'].default_value=2;L.new(wm.outputs[0],w.inputs['Vector'])
    r=ramp(N,[(.25,(.6,.55,.62,1)),(.55,(1,1,1,1))]);L.new(w.outputs['Fac'],r.inputs['Fac'])
    layers(N,L,r.outputs['Color'],bs,rough=.75,dirt=.4,wear=.2,ao_dist=.2,ao_col=lin('#5a4a6a'),hdark=None,vary=.06,bump=w.outputs['Fac'],bump_str=.7,bump_dist=.02);return m
def m_lime():
    m,N,L,bs=new_mat('Limestone');oc0=coord(N)
    wn=noise(N,L,oc0,1.6,3);wm=N.new('ShaderNodeVectorMath');wm.operation='MULTIPLY_ADD';L.new(wn.outputs['Color'],wm.inputs[0]);wm.inputs[1].default_value=(.3,.3,.3);L.new(oc0,wm.inputs[2]);oc=wm.outputs[0]
    pit=voronoi(N,L,oc,9);pr=ramp(N,[(0,lin('#8a7a62')),(.1,(1,1,1,1))]);L.new(pit.outputs['Distance'],pr.inputs['Fac'])
    st=N.new('ShaderNodeTexWave');st.bands_direction='Z';st.inputs['Scale'].default_value=3;st.inputs['Distortion'].default_value=3;L.new(oc0,st.inputs['Vector'])
    sr=ramp(N,[(0,lin('#c8b48e')),(.5,lin('#e2d2b0')),(1,lin('#d4c09c'))]);L.new(st.outputs['Fac'],sr.inputs['Fac'])
    col=mix(N,L,sr.outputs['Color'],pr.outputs['Color'],1,'MULTIPLY')
    fn=noise(N,L,oc0,8,3);fr=ramp(N,[(.35,(.88,.88,.88,1)),(.65,(1.05,1.04,1.02,1))]);L.new(fn.outputs['Fac'],fr.inputs['Fac']);col=mix(N,L,col,fr.outputs['Color'],1,'MULTIPLY')
    h=N.new('ShaderNodeMath');h.operation='MULTIPLY_ADD';L.new(pit.outputs['Distance'],h.inputs[0]);h.inputs[1].default_value=1.5;L.new(fn.outputs['Fac'],h.inputs[2])
    layers(N,L,col,bs,rough=.85,dirt=.55,wear=.35,moss=lin('#3a9a8a'),moss_amt=(.75,.95),hmin=-.2,hmax=.8,hdark=lin('#7a8a8a'),bump=h.outputs[0],bump_str=.6,bump_dist=.03);return m
def m_leaf():
    m,N,L,bs=new_mat('TLeaf');oc=coord(N)
    n=noise(N,L,oc,5,3);g=ramp(N,[(.3,lin('#1e6a32')),(.6,lin('#2e8a3e')),(.85,lin('#4aa84a'))]);L.new(n.outputs['Fac'],g.inputs['Fac'])
    col=mix(N,L,g.outputs['Color'],lin('#7ac860'),up_mask(N,L,.55,1),'MIX')
    layers(N,L,col,bs,rough=.5,dirt=.4,wear=0,ao_dist=.25,ao_col=lin('#0e2a1a'),hdark=None);return m
def m_flat(name,hexc,rough=.5,dirt=.35):
    m,N,L,bs=new_mat(name);layers(N,L,lin(hexc),bs,rough=rough,dirt=dirt,wear=.2,vary=.05,hdark=None);return m
def m_dune():
    m,N,L,bs=new_mat('Dune');oc=coord(N);sz=N.new('ShaderNodeSeparateXYZ');L.new(oc,sz.inputs['Vector'])
    mp=N.new('ShaderNodeMapRange');mp.inputs['From Min'].default_value=0;mp.inputs['From Max'].default_value=.42;L.new(sz.outputs['Z'],mp.inputs['Value'])
    r=ramp(N,[(0,lin('#4a7a34')),(.5,lin('#7aae4a')),(1,lin('#d8d08a'))]);L.new(mp.outputs['Result'],r.inputs['Fac'])
    L.new(r.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.7;return m
def m_petal():
    m,N,L,bs=new_mat('HPetal');oc=coord(N);g=N.new('ShaderNodeTexGradient');g.gradient_type='SPHERICAL';L.new(oc,g.inputs['Vector'])
    r=ramp(N,[(0,(1,1,1,1)),(.82,(1,1,1,1)),(.93,(.55,.35,.45,1))]);L.new(g.outputs['Fac'],r.inputs['Fac'])
    L.new(r.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.5;return m

BARK=m_palmbark();FROND=m_frond();CORAL=m_coral();TIP=m_flat('Tip','#ffffff',.3,.1);SHELL=m_shell();MANT=m_mantle();STAR=m_star();BRAIN=m_brain()
LIME=m_lime();LEAF=m_leaf();ORNG=m_flat('Bloom','#ff4a3a',.5,.3);NUT=m_flat('Coconut','#5a3a1e',.6,.4);DUNE=m_dune();PET=m_petal();STEM=m_flat('Stem','#2f7a2a',.7,.2);STAM=m_flat('Stamen','#ffd23f',.5,.2)

assets=[]
def done(o,name,grid):o.name=name;o.data.name=name;o.location=(grid[0]*6,grid[1]*6,0);assets.append(o);print(name,'tris',tri_count(o))

# ---------------- palm: curved ringed trunk leaning toward the game's +Z (Blender -Y), drooping serrated fronds ----------------
def frond(cx,cy,cz,a,L,droop,lift,seed):
    """a spine with narrow leaflets on both sides, swept forward and hanging down"""
    random.seed(seed);n=18;ca,sa=math.cos(a),math.sin(a);px,py=-sa,ca;V=[];F=[]
    def sp(t):return (cx+ca*L*t,cy+sa*L*t,cz+L*(lift*t-droop*t*t))
    for i in range(n):
        t=(i+.5)/n;x,y,z=sp(t);x2,y2,z2=sp(t+.6/n)
        ll=.36*math.sin(math.pi*min(1,t*1.06+.04))**.6*(1-t*.25)+.03;w=.045
        for side in(1,-1):
            hang=.25+.35*t
            ex,ey,ez=px*side,py*side,-hang
            fx,fy=ca*.35,sa*.35
            base=len(V)
            for j,u in enumerate((0,.5,1)):
                cxx=x+(ex+fx)*ll*u;cyy=y+(ey+fy)*ll*u;czz=z+ez*ll*u*u-.01
                V.append((cxx-ca*w*(1-u*.8),cyy-sa*w*(1-u*.8),czz));V.append((cxx+ca*w*(1-u*.8),cyy+sa*w*(1-u*.8),czz+.004))
            F.append((base,base+1,base+3,base+2) if side>0 else (base,base+2,base+3,base+1));F.append((base+2,base+3,base+5,base+4) if side>0 else (base+2,base+4,base+5,base+3))
    # rachis
    for i in range(n+1):
        t=i/n;x,y,z=sp(t);ww=.018*(1-t*.8);V.append((x+px*ww,y+py*ww,z+.01));V.append((x-px*ww,y-py*ww,z+.01))
        if i:k=len(V)-4;F.append((k,k+1,k+3,k+2))
    return mk('fr',V,F,FROND)
def palm(name,grid,seed,H=2.72,bend=.67,nf=11):
    random.seed(seed);pts=[];E=[];R=[];k=9
    for i in range(k+1):
        t=i/k;pts.append((0,-bend*t*t,H*t));R.append(.15-.06*t+(.05 if i==0 else 0))
        if i:E.append((i-1,i))
    tr=skin_tree(pts,E,R,BARK);parts=[tr]
    cx,cy,cz=0,-bend,H
    for j in range(nf):
        a=j/nf*2*math.pi+random.uniform(-.2,.2);L=random.uniform(1.15,1.4);dr=random.uniform(.6,.95);lf=random.uniform(.25,.45)
        parts.append(frond(cx,cy,cz-.04,a,L,dr,lf,seed*20+j))
    for j in range(3):
        a=j/3*2*math.pi+.4;parts.append(blob(.09,(cx+math.cos(a)*.11,cy+math.sin(a)*.11,cz-.13),(1,1,1.1),2,.08,1,j,NUT))
    parts.append(blob(.13,(cx,cy,cz-.02),(1,1,.7),2,.2,1,9,BARK))
    o=join(parts,name);done(o,name,grid)
palm('palm_a',(0,0),1);palm('palm_b',(1,0),2,H=2.55,bend=.85,nf=10)

# ---------------- branching coral: body (tinted) + tips (glowing, tinted) ----------------
def coral(name,grid,seed,nb=5):
    random.seed(seed);P=[(0,0,0),(0,0,.45),(0,0,.75)];R=[.14,.11,.09];E=[(0,1),(1,2)];tips=[]
    def add(p,r,par):P.append(p);R.append(r);E.append((par,len(P)-1));return len(P)-1
    for k in range(nb):
        a=k/nb*2*math.pi+random.uniform(-.3,.3);tilt=random.uniform(.45,.85);L=random.uniform(.65,1.0)
        base=1 if k%2 else 2;bz=P[base][2]
        dx,dy,dz=math.sin(tilt)*math.cos(a),math.sin(tilt)*math.sin(a),math.cos(tilt)
        m=add((dx*L*.5,dy*L*.5,bz+dz*L*.5+.08),.06,base)
        e=add((dx*L,dy*L,bz+dz*L+.15),.04,m);tips.append((P[e],.085))
        for _f in range(2 if random.random()<.5 else 1):
            a2=a+random.choice((-1,1))*random.uniform(.5,.9);t2=tilt*.6;L2=L*random.uniform(.4,.6)
            e2=add((P[m][0]+math.sin(t2)*math.cos(a2)*L2,P[m][1]+math.sin(t2)*math.sin(a2)*L2,P[m][2]+math.cos(t2)*L2),.032,m);tips.append((P[e2],.07))
    tips.append(((0,0,1.05),.1));add((0,0,1.0),.06,2)
    body=skin_tree(P,E,R,CORAL);dm=body.modifiers.new('dec','DECIMATE');dm.ratio=.5;bpy.context.view_layer.objects.active=body;bpy.ops.object.modifier_apply(modifier='dec');done(body,name,grid)
    tp=[blob(r,p,(1,1,1),1,.15,1,i,TIP) for i,(p,r) in enumerate(tips)]
    t=join(tp,name+'_tips');done(t,name+'_tips',(grid[0],grid[1]+.001))
coral('coral_a',(2,0),5);coral('coral_b',(3,0),8,nb=6)

# ---------------- giant clam: fluted shell, open lid, glowing mantle (the game keeps its own pearl) ----------------
def bowl(name,rx,ry,depth,flutes,amp,mat,flip=False):
    nu,nv=36,7;V=[];F=[]
    for j in range(nv+1):
        v=j/nv
        for i in range(nu):
            th=i/nu*2*math.pi;zz=math.cos(flutes*th);zz=math.copysign(abs(zz)**.6,zz);fl=1+amp*zz*v
            r=math.sin(v*math.pi/2);z=-depth*math.cos(v*math.pi/2)+amp*1.4*zz*v**3
            V.append((math.cos(th)*rx*r*fl,math.sin(th)*ry*r*fl,z))
    for j in range(nv):
        for i in range(nu):
            a,b=j*nu+i,j*nu+(i+1)%nu;F.append((a,b,b+nu,a+nu) if not flip else (a,a+nu,b+nu,b))
    o=mk(name,V,F,mat);s=o.modifiers.new('sol','SOLIDIFY');s.thickness=.05;s.offset=-1;bpy.ops.object.modifier_apply(modifier='sol');return o
def clam(name,grid):
    lo=bowl('lo',1.05,.85,.42,6,.11,SHELL)
    up=bowl('up',1.05,.85,.3,6,.11,SHELL);up.scale=(1,1,-1);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    # hinge at the back (Blender +Y = game back); lid swings open about the X axis
    up.location=(0,-.85,0);bpy.ops.object.transform_apply(location=True,rotation=False,scale=False)
    up.rotation_euler=(math.radians(-34),0,0);bpy.ops.object.transform_apply(location=False,rotation=True,scale=False)
    up.location=(0,.85,.02);bpy.ops.object.transform_apply(location=True,rotation=False,scale=False)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=32,ring_count=8,location=(0,0,-.07));mt=active();mt.scale=(.97,.78,.12);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    bpy.ops.object.shade_smooth();mt.data.materials.append(MANT)
    o=join([lo,up,mt],name);done(o,name,grid)
clam('clam',(4,0))

# ---------------- starfish ----------------
def starfish(name,grid):
    bm=bmesh.new();n=5;ring=[];N=80
    for i in range(N):
        th=i/N*2*math.pi;r=.12+.33*(.5+.5*math.cos(n*th))**1.6;ring.append((math.cos(th)*r,math.sin(th)*r))
    top=bm.verts.new((0,0,.1));bot=bm.verts.new((0,0,0))
    vs=[bm.verts.new((x,y,.03+.05*((x*x+y*y)**.5<.2))) for x,y in ring];us=[bm.verts.new((x*.98,y*.98,0)) for x,y in ring]
    for i in range(N):
        j=(i+1)%N;bm.faces.new((top,vs[i],vs[j]));bm.faces.new((vs[i],us[i],us[j],vs[j]));bm.faces.new((bot,us[j],us[i]))
    me=bpy.data.meshes.new(name);bm.to_mesh(me);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(STAR)
    bpy.context.view_layer.objects.active=o;o.select_set(True);s=o.modifiers.new('sub','SUBSURF');s.levels=1;bpy.ops.object.modifier_apply(modifier='sub');bpy.ops.object.shade_smooth()
    done(o,name,grid)
starfish('starfish',(4,1))

# ---------------- brain coral lump (tinted) and limestone rocks ----------------
def lump(name,grid):
    o=blob(.5,(0,0,0),(1,1,.75),3,.25,1.6,31,BRAIN)
    me=o.data;zmin=min(v.co.z for v in me.vertices)
    for v in me.vertices:v.co.z-=zmin+.06
    done(o,name,grid)
lump('coral_rock',(5,0))
def rock(name,grid,seed,s=(1,.8,.75)):
    o=blob(.5,(0,0,0),s,3,.5,1.5,seed,LIME,smooth=False)
    me=o.data;zmin=min(v.co.z for v in me.vertices)
    for v in me.vertices:v.co.z-=zmin+.08
    bpy.ops.object.shade_auto_smooth(angle=math.radians(40));done(o,name,grid)
rock('rock_a',(0,1),41);rock('rock_b',(1,1),42,(1.2,.9,.6));rock('rock_c',(2,1),43,(.8,.8,.9))

# ---------------- tropical bush: broad blades with a midrib, a few orange blooms ----------------
def blade(cx,cy,a,L,W,tilt,seed):
    n=8;ca,sa=math.cos(a),math.sin(a);px,py=-sa,ca;V=[];F=[];mid=[];l=[];r=[]
    for i in range(n+1):
        t=i/n;d=L*t*math.cos(tilt);z=.05+L*t*math.sin(tilt)-L*.45*t*t;w=W*math.sin(math.pi*t)**.8
        x,y=cx+ca*d,cy+sa*d;mid.append(len(V));V.append((x,y,z+.015));l.append(len(V));V.append((x+px*w,y+py*w,z-.03*w/W));r.append(len(V));V.append((x-px*w,y-py*w,z-.03*w/W))
    for i in range(n):F.append((mid[i],mid[i+1],l[i+1],l[i]));F.append((mid[i],r[i],r[i+1],mid[i+1]))
    return mk('bl',V,F,LEAF)
def bush(name,grid):
    random.seed(7);parts=[]
    for k in range(15):
        a=k*2.4+random.uniform(-.2,.2);parts.append(blade(math.cos(a)*.04,math.sin(a)*.04,a,random.uniform(.6,.9),random.uniform(.12,.17),random.uniform(.85,1.3),k))
    for k in range(3):
        a=k*2.1+.5;parts.append(blob(.07,(math.cos(a)*.2,math.sin(a)*.2,.6+k*.05),(1,1,1.5),2,.2,1,k,ORNG))
    o=join(parts,name);done(o,name,grid)
bush('bush',(3,1))

# ---------------- dune grass ----------------
def tuft(name,grid):
    bm=bmesh.new();random.seed(19)
    for k in range(6):
        a=k*1.05+random.uniform(-.3,.3);h=random.uniform(.3,.44);w=.022;lean=random.uniform(.1,.2);ca,sa=math.cos(a),math.sin(a)
        bx,by=ca*.04,sa*.04;px,py=-sa,ca;rows=[]
        for j in range(5):
            t=j/4;ww=w*(1-t*.92);off=lean*t*t;x=bx+ca*off;y=by+sa*off;z=h*t
            rows.append((bm.verts.new((x-px*ww,y-py*ww,z)),bm.verts.new((x+px*ww,y+py*ww,z))))
        for j in range(4):bm.faces.new((rows[j][0],rows[j][1],rows[j+1][1],rows[j+1][0]))
    me=bpy.data.meshes.new(name);bm.to_mesh(me);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(DUNE)
    done(o,name,grid)
tuft('tuft',(4,2))

# ---------------- hibiscus: stem with two leaves; head = five broad petals (tinted) + stamen ----------------
def hibiscus(grid):
    s=cyl(.012,.3,(0,0,.15),verts=5,mat=STEM,bevel=0);lv=[blade(0,0,a,.12,.04,.3,i) for i,a in enumerate((0.5,3.6))]
    for l in lv:l.location=(0,0,.06);l.data.materials.clear();l.data.materials.append(STEM)
    st=cyl(.008,.09,(0,-.01,.34),rot=(math.radians(-20),0,0),verts=4,mat=STAM,bevel=0);bt=blob(.018,(0,-.03,.385),(1,1,1),1,0,1,0,STAM)
    stem=join([s,*lv,st,bt],'flower_stem');done(stem,'flower_stem',grid)
    ps=[]
    for k in range(5):
        a=k*1.2566;bpy.ops.mesh.primitive_uv_sphere_add(radius=.07,segments=8,ring_count=4,location=(math.cos(a)*.065,math.sin(a)*.065,.33))
        p=active();p.scale=(1,.8,.22);p.rotation_euler=(math.sin(a)*-.6,math.cos(a)*.6,a);bpy.ops.object.transform_apply(location=False,rotation=True,scale=True);bpy.ops.object.shade_smooth();p.data.materials.append(PET);ps.append(p)
    head=join(ps,'flower_head');done(head,'flower_head',(grid[0],grid[1]+.12))
hibiscus((5,1))

T=time.time()
bake_export(assets,OUT,RES,'reef')
print('KIT OK',round(time.time()-T,1),'s total tris',sum(tri_count(o) for o in assets))
