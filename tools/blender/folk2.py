# Villager remodel (polish 14): every villager rebuilt in Blender the way the angler was (hero.py):
# organic skin-modifier bodies, real hands, sculpted faces, cloth and knit materials, one piece per joint.
# Each villager keeps their own look: folk_looks.json holds the same look data the game uses (outfit, colours, hair, hat, extras).
# Pieces are named <key>_<joint> (key = hash of the look the game passes to makeChar), joints:
#   core (origin on the ground), legL/legR (hip), knL/knR (knee), armL/armR (shoulder), elL/elR (elbow), head (head centre, game scales 1.2x).
# Blender axes: +Z up, -Y = facing (game +Z), +X = game +X.
import sys, math, random, json
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh, mathutils
from kit import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/folk_npc.glb'
RES=int(args[1]) if len(args)>1 else 2048
ONLY=args[2].split(',') if len(args)>2 and args[2] else None
LOOKS=json.load(open('/home/claude/blend/folk_looks.json'))
reset(12)
V=mathutils.Vector
def hx(h):h=h.lstrip('#');return [int(h[i:i+2],16)/255 for i in(0,2,4)]
def tohex(c):return '#'+''.join('%02x'%max(0,min(255,round(v*255))) for v in c)
def mixh(a,b,t):A,B=hx(a),hx(b);return tohex([A[i]+(B[i]-A[i])*t for i in range(3)])
def dk(a,t):return mixh(a,'#000000',t)
def lt(a,t):return mixh(a,'#ffffff',t)
def lin(h):
    c=hx(h);return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)

# ---------------- materials (cached per colour) ----------------
MC={}
def fabric(c,weave=140,fold=6,rough=.85,bump=.3):
    k=('f',c,weave)
    if k in MC:return MC[k]
    m,N,L,bs=new_mat('Fab_'+c[1:]);oc=coord(N)
    w1=N.new('ShaderNodeTexWave');w1.bands_direction='X';w1.inputs['Scale'].default_value=weave;L.new(oc,w1.inputs['Vector'])
    w2=N.new('ShaderNodeTexWave');w2.bands_direction='Z';w2.inputs['Scale'].default_value=weave;L.new(oc,w2.inputs['Vector'])
    wv=mix(N,L,w1.outputs['Color'],w2.outputs['Color'],.5,'MIX')
    fl=noise(N,L,oc,fold,3,.5,1.2);fr=ramp(N,[(.3,lin(dk(c,.12))),(.7,lin(lt(c,.05)))]);L.new(fl.outputs['Fac'],fr.inputs['Fac'])
    col=mix(N,L,fr.outputs['Color'],wv,.08,'OVERLAY')
    h=N.new('ShaderNodeMath');h.operation='MULTIPLY_ADD';L.new(fl.outputs['Fac'],h.inputs[0]);h.inputs[1].default_value=5;L.new(bw(N,L,wv),h.inputs[2])
    layers(N,L,col,bs,rough=rough,dirt=.4,wear=.1,ao_dist=.05,vary=.04,hdark=None,bump=h.outputs[0],bump_str=bump,bump_dist=.004);MC[k]=m;return m
def stripes(c,s):
    k=('s',c,s)
    if k in MC:return MC[k]
    m,N,L,bs=new_mat('Str_'+c[1:]+s[1:]);oc=coord(N);sz=N.new('ShaderNodeSeparateXYZ');L.new(oc,sz.inputs['Vector'])
    a=N.new('ShaderNodeMath');a.operation='MULTIPLY';a.inputs[1].default_value=2*math.pi/.08;L.new(sz.outputs['Z'],a.inputs[0])
    sn=N.new('ShaderNodeMath');sn.operation='SINE';L.new(a.outputs[0],sn.inputs[0])
    st=N.new('ShaderNodeMath');st.operation='GREATER_THAN';st.inputs[1].default_value=.35;L.new(sn.outputs[0],st.inputs[0])
    n=noise(N,L,oc,8,3);fr=ramp(N,[(.3,(.88,.88,.88,1)),(.7,(1,1,1,1))]);L.new(n.outputs['Fac'],fr.inputs['Fac'])
    col=mix(N,L,mix(N,L,lin(c),lin(s),st.outputs[0],'MIX'),fr.outputs['Color'],1.0,'MULTIPLY')
    layers(N,L,col,bs,rough=.85,dirt=.35,wear=.08,ao_dist=.05,vary=.03,hdark=None,bump=n.outputs['Fac'],bump_str=.15);MC[k]=m;return m
def knit(c):
    k=('k',c)
    if k in MC:return MC[k]
    m,N,L,bs=new_mat('Knit_'+c[1:]);oc=coord(N)
    mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(70,70,28);L.new(oc,mp.inputs['Vector'])
    v=voronoi(N,L,mp.outputs['Vector'],1);r=ramp(N,[(0,lin(lt(c,.06))),(1,lin(dk(c,.15)))]);L.new(v.outputs['Distance'],r.inputs['Fac'])
    layers(N,L,r.outputs['Color'],bs,rough=.9,dirt=.4,wear=0,ao_dist=.05,vary=.04,hdark=None,bump=v.outputs['Distance'],bump_str=.4,bump_dist=.003);MC[k]=m;return m
def skin(c):
    k=('sk',c)
    if k in MC:return MC[k]
    m,N,L,bs=new_mat('Skin_'+c[1:]);oc=coord(N)
    n=noise(N,L,oc,40,4);r=ramp(N,[(.3,lin(dk(c,.04))),(.7,lin(lt(c,.04)))]);L.new(n.outputs['Fac'],r.inputs['Fac'])
    geo=N.new('ShaderNodeNewGeometry');pr=ramp(N,[(.5,(0,0,0,1)),(.62,(1,1,1,1))]);L.new(geo.outputs['Pointiness'],pr.inputs['Fac'])
    col=mix(N,L,r.outputs['Color'],lin(mixh(c,'#c0504a',.45)),scaled(N,L,pr.outputs['Color'],.5),'MIX')
    wr=noise(N,L,oc,120,3)
    layers(N,L,col,bs,rough=.6,dirt=.3,wear=0,ao_dist=.03,ao_col=lin(dk(mixh(c,'#7a3a30',.5),.3)),vary=.04,hdark=None,bump=wr.outputs['Fac'],bump_str=.1,bump_dist=.002);MC[k]=m;return m
def hairm(c):
    k=('h',c)
    if k in MC:return MC[k]
    m,N,L,bs=new_mat('Hair_'+c[1:]);oc=coord(N)
    mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(90,90,8);L.new(oc,mp.inputs['Vector'])
    s=noise(N,L,mp.outputs['Vector'],2,6,.7);r=ramp(N,[(.3,lin(dk(c,.3))),(.55,lin(c)),(.8,lin(lt(c,.18)))]);L.new(s.outputs['Fac'],r.inputs['Fac'])
    layers(N,L,r.outputs['Color'],bs,rough=.75,dirt=.4,wear=0,ao_dist=.03,ao_col=lin(dk(c,.6)),vary=.04,hdark=None,bump=s.outputs['Fac'],bump_str=.6,bump_dist=.003);MC[k]=m;return m
def flat(c,rough=.6,metal=0):
    k=('fl',c,rough,metal)
    if k in MC:return MC[k]
    m,N,L,bs=new_mat('Flat_'+c[1:]);layers(N,L,lin(c),bs,rough=rough,dirt=.35,wear=.15,ao_dist=.03,vary=.04,hdark=None);bs.inputs['Metallic'].default_value=metal;MC[k]=m;return m
def rubber(c):
    k=('r',c)
    if k in MC:return MC[k]
    m,N,L,bs=new_mat('Rub_'+c[1:]);oc=coord(N);n=noise(N,L,oc,20,3)
    layers(N,L,lin(c),bs,rough=.45,dirt=.45,wear=.3,ao_dist=.04,vary=.06,hmin=-.5,hmax=-.1,hdark=lin(dk(c,.4)),bump=n.outputs['Fac'],bump_str=.1);MC[k]=m;return m
WHITE=flat('#f8f6f0',.3);PUPIL=flat('#20140e',.15);GOLD=flat('#ffd23f',.3,.7);BLACKS=flat('#111216',.2)

# ---------------- shape helpers ----------------
def sk(P,E,R,mat,sub=1,sy=1.0):
    o=skin_tree(P,E,R,mat,sub)
    if sy!=1.0:o.scale=(1,sy,1);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return o
def ball(r,loc,scale=(1,1,1),mat=None,sub=3,disp=0,seed=0,dscale=1):return blob(r,loc,scale,sub,disp,dscale,seed,mat)
def torus(R,r,loc,mat,scale=(1,1,1),rot=(0,0,0),seg=20):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=seg,minor_segments=8,location=loc,rotation=rot);t=active();t.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);t.data.materials.append(mat);bpy.ops.object.shade_smooth();return t
def gb(x,y,z):return (x,-z,y)  # game head/body coords -> blender
def cutshell(o,keep,thick=.012):
    """keep only faces whose centre passes keep(center); give the shell some thickness"""
    loc=o.location.copy();bm=bmesh.new();bm.from_mesh(o.data);kill=[f for f in bm.faces if not keep(f.calc_center_median()+loc)]
    bmesh.ops.delete(bm,geom=kill,context='FACES');bm.to_mesh(o.data);bm.free()
    if thick:
        so=o.modifiers.new('s','SOLIDIFY');so.thickness=thick;so.offset=1;bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.modifier_apply(modifier='s')
    return o
def shell_torso(R,mat,front_gap=.05,neck=1.36,sy=.74,sleeves=True,thick=.012):
    P=[(0,0,.74 if R[0]>.19 else .8),(0,0,.98),(0,0,1.15),(0,0,1.3)]+([(-.22,0,1.27),(.22,0,1.27)] if sleeves else []);E=[(0,1),(1,2),(2,3)]+([(3,4),(3,5)] if sleeves else [])
    o=sk(P,E,R[:len(P)],mat,1,sy)
    return cutshell(o,lambda c:not((c.y<-.05 and abs(c.x)<front_gap and c.z<1.33) or (c.z>neck and abs(c.x)<.12) or (not sleeves and abs(c.x)>.17 and c.z>1.12)),thick)

assets=[];slot=[0]
def done(o,name):
    o.name=name;o.data.name=name;i=slot[0];slot[0]+=1;o.location=(i%10*1.0,-6-(i//10)*1.4,0);assets.append(o)

# ---------------- one villager ----------------
def villager(key,L,seed):
    random.seed(seed)
    S=L['skin'];SH=L['shirt'];PA=L['pants'];HR=L['hair'];top=L['top']
    longS=top in('hoodie','jacket','coat');jk=top in('jacket','coat');strp=top=='stripes'
    SKM=skin(S);PAM=fabric(PA,150,5);HRM=hairm(HR)
    SHM=stripes(SH,L['stripe']) if strp else (knit(SH) if top=='hoodie' else fabric(SH,160,6,.75))
    # ---- core ----
    C=[]
    under=SHM
    if jk:under=fabric(L.get('inner','#f4f4f4'),180,7)
    P=[(0,0,.84),(0,0,.98),(0,0,1.14),(0,0,1.3),(0,0,1.4),(-.19,0,1.26),(.19,0,1.26)];R=[.155,.15,.17,.165,.066,.076,.076];E=[(0,1),(1,2),(2,3),(3,4),(3,5),(3,6)]
    C.append(sk(P,E,R,under,1,.72))
    C.append(ball(.165,(0,0,.86),(1.08,.78,.6),PAM));C.append(cyl(.172,.035,(0,0,.88),verts=24,mat=flat(dk(PA,.4),.5),bevel=.006));bpy.ops.object.shade_smooth()
    C.append(box((.045,.012,.035),(0,-.128,.88),bevel=.004,mat=GOLD))
    nk=cyl(.064,.12,(0,0,1.42),verts=14,mat=SKM,bevel=0);bpy.ops.object.shade_smooth();C.append(nk)
    if top=='hoodie':
        C.append(torus(.1,.04,(0,.045,1.33),SHM,(1.15,1,1.1)))
        C.append(ball(.1,(0,.11,1.3),(1.1,.5,1),SHM))
        for sx in(-1,1):C.append(cyl(.006,.12,(sx*.04,-.13,1.22),verts=6,mat=WHITE,bevel=0))
        C.append(box((.18,.02,.08),(0,-.122,1.0),bevel=.01,mat=SHM))
    elif jk:
        C.append(shell_torso([.185,.175,.19,.18,.088,.088],SHM,.055))
        C.append(torus(.095,.024,(0,.01,1.36),SHM,(1.05,.8,1.3)))
        for sx in(-1,1):C.append(box((.08,.014,.06),(sx*.13,-.14,.86),rot=(0,0,sx*.3),bevel=.008,mat=fabric(dk(SH,.1),160)))
        if L.get('btn'):
            for k in range(3):C.append(cyl(.012,.008,(.075,-.14,1.18-k*.1),rot=(math.pi/2,0,0),verts=10,mat=flat(L['btn'],.3,.6),bevel=0))
        if top=='coat':
            sk_=cyl(.2,.4,(0,0,.68),verts=28,mat=SHM,bevel=0,r2=.175);bpy.ops.object.shade_smooth();sk_.scale=(1,.78,1);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
            C.append(cutshell(sk_,lambda c:not(c.y<-.08 and abs(c.x)<.06) and abs(c.z-.68)<.199,.012))
            C.append(cyl(.19,.04,(0,0,.88),verts=24,mat=flat(dk(SH,.3),.5),bevel=.006));C[-1].scale=(1,.78,1)
    else:
        C.append(torus(.07,.018,(0,0,1.34),fabric(dk(SH,.12)),(1,.85,1)))
    if L.get('vest'):
        v=L['vest'];VM=fabric(v,120,6,.8)
        C.append(shell_torso([.178,.17,.188,.18],VM,.05,1.33,.74,False,.01))
        for sx in(-1,1):C.append(box((.07,.016,.06),(sx*.09,-.138,1.12),bevel=.008,mat=fabric(dk(v,.18))))
    if L.get('scarf'):
        sm=knit(L['scarf']);C.append(torus(.085,.03,(0,0,1.35),sm,(1,.85,1)));C.append(ball(.05,(0,-.13,1.23),(.8,.35,1.6),sm,2))
    if L.get('pack'):
        pk=fabric(L['pack'],100);C.append(ball(.16,(0,.165,1.07),(1,.5,1.07),pk));C.append(box((.2,.04,.03),(0,.215,1.15),bevel=.01,mat=fabric(dk(L['pack'],.25))))
    if L.get('apron'):
        AP=fabric(L['apron'],180);ap=ball(1,(0,0,.9),(.185,.15,.3),AP,3);cutshell(ap,lambda c:c.y<-.07 and .66<c.z<1.06 and abs(c.x)<.13,.008);C.append(ap)
        C.append(torus(.18,.008,(0,0,1.02),AP,(1,.84,1)))
    done(join(C,key+'_core'),key+'_core')
    # ---- legs ----
    for jn,kn,sx in(('legL','knL',-1),('legR','knR',1)):
        shorts=L['legs']=='shorts'
        th=sk([(0,0,.07),(0,0,-.2),(0,0,-.43)],[(0,1),(1,2)],[.09,.08,.068],PAM,2) if not shorts else sk([(0,0,.07),(0,0,-.2),(0,0,-.34)],[(0,1),(1,2)],[.09,.085,.08],PAM,2)
        T=[th]
        if shorts:T.append(sk([(0,0,-.28),(0,0,-.43)],[(0,1)],[.062,.058],SKM,2))
        done(join(T,key+'_'+jn),key+'_'+jn)
        K=[]
        if shorts:K.append(sk([(0,0,.05),(0,0,-.3)],[(0,1)],[.058,.05],SKM,2))
        else:K.append(sk([(0,0,.05),(0,0,-.3)],[(0,1)],[.07,.064],PAM,2))
        if L['legs']=='joggers':K.append(torus(.055,.016,(0,0,-.31),knit(dk(PA,.18))))
        if L.get('boots'):
            B=rubber(L['boots']);K.append(sk([(0,0,-.1),(0,0,-.3),(0,-.02,-.4),(0,-.1,-.43)],[(0,1),(1,2),(2,3)],[.082,.08,.076,.062],B,1))
            K.append(cyl(.088,.035,(0,0,-.12),verts=16,mat=B,bevel=.01));bpy.ops.object.shade_smooth()
            K.append(ball(.076,(0,-.05,-.445),(1,1.75,.32),flat('#2e2420',.8),2))
        else:
            SHO=fabric(L['shoe'],200,8,.7)
            if not shorts:K.append(torus(.06,.014,(0,0,-.31),fabric(dk(PA,.2))))
            else:K.append(torus(.048,.012,(0,0,-.32),WHITE))
            K.append(sk([(0,.01,-.36),(0,-.03,-.4),(0,-.11,-.41)],[(0,1),(1,2)],[.07,.068,.058],SHO,1))
            K.append(ball(.076,(0,-.045,-.44),(1.02,1.8,.3),flat('#fbfbf8',.6),2))
            for k in range(3):K.append(cyl(.004,.06,(0,-.06-k*.022,-.375+k*.006),rot=(0,math.pi/2,0),verts=5,mat=WHITE,bevel=0))
        done(join(K,key+'_'+kn),key+'_'+kn)
    # ---- arms ----
    for jn,en,sx in(('armL','elL',-1),('armR','elR',1)):
        A=[]
        if longS or strp:A.append(sk([(0,0,.05),(0,0,-.13),(0,0,-.29)],[(0,1),(1,2)],[.074,.068,.062],SHM,2))
        else:
            A.append(sk([(0,0,.04),(0,0,-.13),(0,0,-.29)],[(0,1),(1,2)],[.062,.056,.052],SKM,2))
            sl=sk([(0,0,.05),(0,0,-.12)],[(0,1)],[.074,.07],L.get('vest') and fabric(SH,160,6,.75) or SHM,2);A.append(sl)
        done(join(A,key+'_'+jn),key+'_'+jn)
        F=[]
        if longS:
            F.append(sk([(0,0,.05),(0,0,-.17)],[(0,1)],[.064,.058],SHM,2));F.append(torus(.05,.016,(0,0,-.17),knit(dk(SH,.15)) if top=='hoodie' else fabric(dk(SH,.15))))
        else:F.append(sk([(0,0,.05),(0,0,-.19)],[(0,1)],[.052,.046],SKM,2))
        P=[(0,0,-.19),(0,-.005,-.24)];E=[(0,1)];R=[.034,.042]
        for k in range(4):
            x=-.027+k*.018;k0=len(P);P.append((x,-.028,-.268));R.append(.011);E.append((1,k0))
            a=len(P);P.append((x,-.042,-.292));R.append(.010);E.append((k0,a));b=len(P);P.append((x,-.024,-.306));R.append(.009);E.append((a,b))
        t1=len(P);P.append((sx*-.034,-.028,-.222));R.append(.013);E.append((1,t1));t2=len(P);P.append((sx*-.038,-.052,-.25));R.append(.011);E.append((t1,t2))
        F.append(sk(P,E,R,SKM,1))
        done(join(F,key+'_'+en),key+'_'+en)
    # ---- head ----
    H=[ball(1,(0,0,0),(.13,.138,.148),SKM,3)]
    covered=lambda sx:L.get('shades') or (L.get('patch') and sx<0)
    for sx in(-1,1):
        H.append(ball(.022,(sx*.127,0,-.006),(1,.8,1.6),SKM,2))
        if not covered(sx):
            H.append(ball(.019,(sx*.047,-.115,.012),(1,.55,1.25),WHITE,2))
            H.append(ball(.0125,(sx*.047,-.128,.010),(1,.5,1.2),PUPIL,2))
            H.append(ball(.004,(sx*.042,-.135,.018),(1,.6,1),WHITE,1))
        H.append(ball(.022,(sx*.05,-.128,.052),(1.7,.7,.55),HRM,2,.4,30+sx))
    H.append(ball(.026,(0,-.14,-.018),(1.,1.1,1.2),SKM,3));H.append(ball(.018,(0,-.15,-.036),(1.1,.9,.8),SKM,2))
    H.append(ball(.026,(0,-.128,-.068),(1.2,.4,.35),flat(mixh(S,'#8a3e2e',.6),.5),2))
    for sx in(-1,1):H.append(ball(.025,(sx*.075,-.11,-.03),(1,.5,.8),skin(mixh(S,'#e07a6a',.25)),2))
    # hair
    hat=L.get('hat') and L.get('hatT')
    def cap(sy=1.0,mat=HRM,cut=-.015):
        o=ball(1,(0,.006,.01),(.142,.152,.142*sy),mat,3,.05,seed+7,8)
        return cutshell(o,lambda c:c.z>cut-.6*c.y,.012)
    ht=L['hairT']
    if ht=='long':H+= [cap(),ball(.13,(0,.085,-.09),(.95,.5,1.45),HRM,3,.12,seed)]
    elif ht=='bun':H+=[cap(),ball(.062,(0,.09,.13),(1,1,1),HRM,3,.15,seed)]
    elif ht=='curly':
        H.append(cap(1.05))
        for k in range(9):a=k/9*math.pi*2;H.append(ball(.05,(math.cos(a)*.1,-(math.sin(a)*.1-.02),.1+math.sin(a*2)*.012),(1,1,1),HRM,2,.3,seed+k))
    elif ht=='swoop':H+=[cap(),ball(.1,(.03,-.075,.125),(1,.7,.4),HRM,3,.15,seed)]
    else:H.append(cap(.96))
    if L.get('beard')==2:
        br=[ball(.12,(0,-.035,-.085),(1.0,1.02,.82),HRM,3,.35,50+seed)]
        for k in range(9):
            a=-1.3+k*.33;br.append(ball(.043,(math.sin(a)*.112,-math.cos(a)*.108+.02,-.1-random.uniform(0,.06)),(1,1,1.3),HRM,2,.5,60+k))
        for sx in(-1,1):br.append(ball(.043,(sx*.043,-.138,-.052),(1.4,.7,.55),HRM,2,.4,70+sx))
        H+=br
    elif L.get('beard'):
        H.append(ball(.11,(0,-.03,-.07),(1.05,1.0,.6),HRM,3,.3,50+seed))
        for sx in(-1,1):H.append(ball(.04,(sx*.04,-.136,-.05),(1.3,.6,.5),HRM,2,.3,70+sx))
    if L.get('shades'):
        for sx in(-1,1):H.append(ball(.034,(sx*.047,-.132,.014),(1,.35,.68),BLACKS,2));H.append(cyl(.005,.13,(sx*.125,-.06,.02),rot=(math.pi/2,0,0),verts=6,mat=BLACKS,bevel=0))
        H.append(cyl(.005,.03,(0,-.136,.022),rot=(0,math.pi/2,0),verts=6,mat=BLACKS,bevel=0))
    if L.get('patch'):
        H.append(ball(.033,(-.047,-.13,.012),(1,.4,1.05),BLACKS,2));H.append(torus(.146,.005,(0,0,.045),BLACKS,(1,1.05,1),(0,.42,0),28))
    if L.get('ear'):H.append(torus(.014,.004,(-.13,0,-.05),GOLD,rot=(0,math.pi/2,0),seg=12))
    if L.get('pipe'):
        pw=flat('#4a2a18',.5);H.append(cyl(.008,.09,(.05,-.16,-.085),rot=(math.pi/2-.35,0,0),verts=8,mat=pw,bevel=0))
        H.append(cyl(.02,.035,(.06,-.205,-.07),verts=12,mat=flat('#5a3420',.5),bevel=.004));H.append(ball(.012,(.06,-.205,-.052),(1,1,.4),flat('#ff8a3a',.3),2))
    if L.get('goggles'):
        H.append(cyl(.15,.03,(0,0,.085),verts=28,mat=fabric('#2a2226',120),bevel=.004));H[-1].scale=(1,1.04,1)
        for sx in(-1,1):H.append(cyl(.042,.03,(sx*.05,-.14,.09),rot=(math.pi/2,0,0),verts=16,mat=flat('#5a4a3a',.4,.5),bevel=.006));H.append(cyl(.031,.012,(sx*.05,-.156,.09),rot=(math.pi/2,0,0),verts=16,mat=flat('#ffb03a',.1),bevel=0))
    if hat:
        h=L['hat'];t=L['hatT'];HM=fabric(h,150,6)
        if t=='cap':
            cr=ball(1,(0,0,.05),(.15,.158,.115),HM,3);cutshell(cr,lambda c:c.z>.052,.012);H.append(cr)
            br_=cyl(.13,.012,(0,-.1,.058),verts=24,mat=fabric(dk(h,.12)),bevel=.004);br_.scale=(1,.85,1);cutshell(br_,lambda c:c.y<-.02,0);H.append(br_)
            H.append(ball(.016,(0,0,.165),(1,1,.6),fabric(dk(h,.2)),2))
        elif t=='beanie':
            cr=ball(1,(0,0,.03),(.153,.16,.16),knit(h),3);cutshell(cr,lambda c:c.z>.03,.012);H.append(cr)
            H.append(cyl(.157,.05,(0,0,.045),verts=28,mat=knit(dk(h,.12)),bevel=.01));H[-1].scale=(1,1.04,1)
            H.append(ball(.035,(0,0,.2),(1,1,1),knit('#f4f4f4'),2,.3,seed))
        elif t in('bucket','boonie'):
            bpy.ops.mesh.primitive_cone_add(radius1=.148,radius2=.128,depth=.11,vertices=28,location=(0,0,.1));c=active();c.data.materials.append(HM);bpy.ops.object.shade_smooth();H.append(c)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.128,segments=28,ring_count=10,location=(0,0,.155));tp=active();tp.scale=(1,1,.3);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);tp.data.materials.append(HM);bpy.ops.object.shade_smooth();H.append(tp)
            R1=.23 if t=='boonie' else .19
            bpy.ops.mesh.primitive_cone_add(radius1=R1,radius2=.15,depth=.05,vertices=32,location=(0,0,.045),end_fill_type='NOTHING');b=active()
            so=b.modifiers.new('s','SOLIDIFY');so.thickness=.01;bpy.context.view_layer.objects.active=b;bpy.ops.object.modifier_apply(modifier='s');b.data.materials.append(fabric(dk(h,.06)));bpy.ops.object.shade_smooth();H.append(b)
            H.append(cyl(.15,.026,(0,0,.07),verts=28,mat=flat('#6a4a2a',.6),bevel=0))
            if t=='boonie':
                for (x,y,z,c1,c2,rz) in((.14,-.07,.08,'#ff5a3a','#ffd23f',.4),(.14,.03,.08,'#3aa8ff','#ff8a3a',-.3)):
                    H.append(ball(.012,(x,y,z),(1,1,2.3),flat(c1,.5),2));H.append(box((.01,.004,.04),(x+.004,y,z+.025),rot=(0,0,rz),bevel=0,mat=flat(c2,.5)))
        elif t=='bandana':
            BM_=fabric(h,170,7,.8);cr=ball(1,(0,.01,.02),(.152,.16,.15),BM_,3);cutshell(cr,lambda c:c.z>-.005-.5*c.y,.01);H.append(cr)
            H.append(ball(.035,(0,.152,.02),(1,.8,.9),BM_,2))
            for sx in(-1,1):H.append(box((.03,.01,.1),(sx*.03,.165,-.04),rot=(.4,sx*.3,0),bevel=.008,mat=BM_))
            for k in range(7):a=k*1.1;H.append(ball(.008,(math.cos(a)*.15,-math.sin(a)*.15*.98,.075+math.sin(a*2)*.02),(1,1,1),WHITE,1))
        elif t=='tricorn':
            cr=ball(1,(0,0,.06),(.142,.15,.12),HM,3);cutshell(cr,lambda c:c.z>.06,.012);H.append(cr)
            bm=bmesh.new()
            pts=[];N_=48
            for i in range(N_):
                a=i/N_*2*math.pi;r=.2+.07*max(0,math.cos(3*(a+math.pi/2)))**3;pts.append((math.cos(a)*r,math.sin(a)*r))
            vs=[bm.verts.new((x,y,.07+.07*(math.hypot(x,y)-.15)/.12)) for x,y in pts];ins=[bm.verts.new((x*.62,y*.62,.065)) for x,y in pts]
            for i in range(N_):j=(i+1)%N_;bm.faces.new((ins[i],ins[j],vs[j],vs[i]))
            me=bpy.data.meshes.new('tri');bm.to_mesh(me);bm.free();tri=bpy.data.objects.new('tri',me);bpy.context.collection.objects.link(tri)
            bpy.context.view_layer.objects.active=tri;bpy.ops.object.select_all(action='DESELECT');tri.select_set(True)
            so=tri.modifiers.new('s','SOLIDIFY');so.thickness=.012;bpy.ops.object.modifier_apply(modifier='s');sm=tri.modifiers.new('ss','SUBSURF');sm.levels=1;bpy.ops.object.modifier_apply(modifier='ss')
            bpy.ops.object.shade_smooth();tri.data.materials.append(HM);H.append(tri)
            H.append(ball(.035,(.09,-.11,.13),(1,1.4,.7),WHITE,2,.3,seed))
        elif t=='captain':
            H.append(cyl(.165,.08,(0,0,.11),verts=28,mat=fabric(h,160),bevel=.01));H.append(cyl(.155,.035,(0,0,.065),verts=28,mat=flat('#1a1a22',.4),bevel=.006))
            v=cyl(.12,.012,(0,-.1,.05),verts=24,mat=flat('#1a1a22',.25),bevel=.004);v.rotation_euler=(-.15,0,0);bpy.ops.object.transform_apply(location=False,rotation=True,scale=False);cutshell(v,lambda c:c.y<-.03,0);H.append(v)
            H.append(ball(.02,(0,-.165,.09),(1,.4,1),GOLD,2))
    done(join(H,key+'_head'),key+'_head')

for i,(id,V_) in enumerate(LOOKS.items()):
    if ONLY and id not in ONLY:continue
    villager(V_['key'],V_['L'],i*17+3);print('built',id,flush=True)
bake_export(assets,OUT,RES,'folk',samples=8)
print('FOLK OK',len(assets),'pieces',sum(tri_count(o) for o in assets),'tris')
