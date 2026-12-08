# The seven boats, same sizes, waterline (z=0) and bow direction as the game's (bow toward -Y = game +Z).
# boatN = the boat, boatN_glow = parts that glow (drawn unlit in game), one shared atlas.
import sys, math, random
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh, mathutils
from kit import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/boats.glb'
RES=int(args[1]) if len(args)>1 else 2048
reset(12)
V=mathutils.Vector
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)

# ---------------- materials ----------------
def m_hull(name,top,stripe=None,bottom='#5a2a22',s0=None,s1=None,wood=False,wl=.03):
    """Painted (or plank) hull: antifouling below the waterline, optional stripe band, chipped paint, grime streaks."""
    m,N,L,bs=new_mat(name);oc=coord(N);sz=N.new('ShaderNodeSeparateXYZ');L.new(oc,sz.inputs['Vector'])
    if wood:
        w=N.new('ShaderNodeTexWave');w.bands_direction='Z';w.inputs['Scale'].default_value=22;w.inputs['Distortion'].default_value=1.5;L.new(oc,w.inputs['Vector'])
        g=N.new('ShaderNodeTexWave');g.bands_direction='Y';g.inputs['Scale'].default_value=6;g.inputs['Distortion'].default_value=8;g.inputs['Detail'].default_value=4;L.new(oc,g.inputs['Vector'])
        r=ramp(N,[(0,lin('#5a3418')),(.5,lin(top)),(1,lin('#b07a48'))]);L.new(g.outputs['Fac'],r.inputs['Fac'])
        pl=ramp(N,[(0,(.55,.5,.5,1)),(.08,(1,1,1,1))]);L.new(w.outputs['Fac'],pl.inputs['Fac'])
        col=mix(N,L,r.outputs['Color'],pl.outputs['Color'],1.0,'MULTIPLY');bumpf=w.outputs['Fac']
    else:
        col=lin(top)
        if stripe:
            a=N.new('ShaderNodeMath');a.operation='GREATER_THAN';a.inputs[1].default_value=s0;L.new(sz.outputs['Z'],a.inputs[0])
            b=N.new('ShaderNodeMath');b.operation='LESS_THAN';b.inputs[1].default_value=s1;L.new(sz.outputs['Z'],b.inputs[0])
            k=N.new('ShaderNodeMath');k.operation='MULTIPLY';L.new(a.outputs[0],k.inputs[0]);L.new(b.outputs[0],k.inputs[1])
            col=mix(N,L,col,lin(stripe),k.outputs[0],'MIX')
        ch=noise(N,L,oc,9,6);cr=ramp(N,[(.66,(0,0,0,1)),(.7,(1,1,1,1))]);L.new(ch.outputs['Fac'],cr.inputs['Fac'])
        col=mix(N,L,col,lin('#6a5a4a'),scaled(N,L,cr.outputs['Color'],.6),'MIX');bumpf=ch.outputs['Fac']
    wlm=N.new('ShaderNodeMath');wlm.operation='LESS_THAN';wlm.inputs[1].default_value=wl;L.new(sz.outputs['Z'],wlm.inputs[0])
    col=mix(N,L,col,lin(bottom),wlm.outputs[0],'MIX')
    mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(14,14,1.2);L.new(oc,mp.inputs['Vector'])
    st=noise(N,L,mp.outputs['Vector'],3,4);sr=ramp(N,[(.5,(1,1,1,1)),(.75,lin('#9a8a7a'))]);L.new(st.outputs['Fac'],sr.inputs['Fac'])
    col=mix(N,L,col,sr.outputs['Color'],.5,'MULTIPLY')
    layers(N,L,col,bs,rough=.6 if not wood else .8,dirt=.45,wear=.3,ao_dist=.15,hdark=None,bump=bumpf,bump_str=.3);return m
def m_paint(name,hexc,rough=.55,metal=0,rivet=0):
    m,N,L,bs=new_mat(name);oc=coord(N);ch=noise(N,L,oc,8,6);cr=ramp(N,[(.68,(0,0,0,1)),(.72,(1,1,1,1))]);L.new(ch.outputs['Fac'],cr.inputs['Fac'])
    col=mix(N,L,lin(hexc),lin('#5a4a3a'),scaled(N,L,cr.outputs['Color'],.5),'MIX');bump=ch.outputs['Fac']
    if rivet:
        mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,1);L.new(oc,mp.inputs['Vector'])
        bk=N.new('ShaderNodeTexBrick');bk.inputs['Scale'].default_value=3;bk.inputs['Mortar Size'].default_value=.012;L.new(oc,bk.inputs['Vector'])
        bk.inputs['Color1'].default_value=(1,1,1,1);bk.inputs['Color2'].default_value=(.9,.9,.92,1);bk.inputs['Mortar'].default_value=(.45,.45,.5,1)
        col=mix(N,L,col,bk.outputs['Color'],1.0,'MULTIPLY');bump=bk.outputs['Fac']
    layers(N,L,col,bs,rough=rough,dirt=.45,wear=.35,ao_dist=.12,hdark=None,bump=bump,bump_str=.25);bs.inputs['Metallic'].default_value=metal;return m
def m_wood(name,c1,c2,direction='Y',scale=5):
    m,N,L,bs=new_mat(name);oc=coord(N)
    w=N.new('ShaderNodeTexWave');w.bands_direction=direction;w.inputs['Scale'].default_value=scale;w.inputs['Distortion'].default_value=7;w.inputs['Detail'].default_value=4;L.new(oc,w.inputs['Vector'])
    r=ramp(N,[(0,lin(c1)),(1,lin(c2))]);L.new(w.outputs['Fac'],r.inputs['Fac'])
    layers(N,L,r.outputs['Color'],bs,rough=.8,dirt=.5,wear=.35,ao_dist=.1,hdark=None,bump=w.outputs['Fac'],bump_str=.3);return m
def m_canvas(name,hexc):
    m,N,L,bs=new_mat(name);oc=coord(N)
    w=N.new('ShaderNodeTexWave');w.bands_direction='Z';w.inputs['Scale'].default_value=7;L.new(oc,w.inputs['Vector'])
    r=ramp(N,[(0,(.8,.78,.74,1)),(.04,(1,1,1,1)),(.96,(1,1,1,1)),(1,(.8,.78,.74,1))]);L.new(w.outputs['Fac'],r.inputs['Fac'])
    n=noise(N,L,oc,4,3);nr=ramp(N,[(.3,(.9,.88,.84,1)),(.7,(1,1,1,1))]);L.new(n.outputs['Fac'],nr.inputs['Fac'])
    col=mix(N,L,mix(N,L,lin(hexc),r.outputs['Color'],1.0,'MULTIPLY'),nr.outputs['Color'],1.0,'MULTIPLY')
    layers(N,L,col,bs,rough=.9,dirt=.3,wear=0,ao_dist=.1,hdark=None,bump=w.outputs['Fac'],bump_str=.15);return m
def m_flat(name,hexc,rough=.5,metal=0):
    m,N,L,bs=new_mat(name);layers(N,L,lin(hexc),bs,rough=rough,dirt=.4,wear=.3,ao_dist=.08,vary=.05,hdark=None);bs.inputs['Metallic'].default_value=metal;return m
GLOWM=m_flat('Glow','#ffffff',.5)
WOOD=m_wood('Deck','#8a5a30','#b88a58');DARKW=m_wood('DarkWood','#4a2a14','#6a4024');OAR=m_wood('Oar','#b88a58','#d8b080','Z',4)
ROPE=m_flat('Rope','#c8a870',.9);IRON=m_flat('Iron','#3a3a40',.45,.5);BRASS=m_flat('Brass','#c8a040',.3,.8);GLASS=m_flat('Glass','#7ab8e8',.15,.2)
WHITE=m_paint('WhitePaint','#f0e8d8');CREAM=m_paint('Cream','#f4efe4');RED=m_paint('RedPaint','#c0392b');BLACK=m_paint('Black','#1a1a1a',.6)
GRAY=m_paint('Steel','#6a7078',.5,.3,1);LGRAY=m_paint('LightSteel','#8a9098',.5,.3,1);YEL=m_paint('Yellow','#ffd23f',.4,.1,1);YEL2=m_paint('Yellow2','#ffc21a',.4,.1)
OBS=m_paint('Obsidian','#2a2230',.35,.2);SAIL=m_canvas('Sail','#fff6e0');FLAG=m_flat('Flag','#2a7a3a',.8);LIFE=m_flat('LifeRing','#ff6a3a',.6);NET=m_flat('Net','#5a6a5a',.9)

assets=[]
def done(o,name,i):o.name=name;o.data.name=name;o.location=(i%4*6,-10-(i//4)*7,0);assets.append(o);print(name,'tris',tri_count(o))

def hull(W,L,zb,zt,mat,shell=.035,sheer=.12,transom=.82,nS=26,nP=9,deck=None):
    """Lofted hull: rounded bilge, fine bow, sheer rising toward the bow. Open top with a thin shell, or decked."""
    bm=bmesh.new();rows=[]
    for i in range(nS+1):
        u=i/nS;y=L/2-u*L
        hw=W/2*(transom+(1-transom)*min(1,u/.35)) if u<.55 else W/2*max(0.0,math.cos((u-.55)/.45*math.pi/2))**.7
        hw=max(hw,.004);top=zt+sheer*u*u;bot=zb*(1-.35*(u-.5)**2*4)+(zt-zb)*.35*max(0,u-.8)/.2
        row=[]
        for j in range(-nP,nP+1):
            a=j/nP*math.pi/2;x=hw*math.sin(a);z=bot+(top-bot)*(1-math.cos(a))**1.0 if True else 0
            row.append(bm.verts.new((x,y,z)))
        rows.append(row)
    for i in range(nS):
        for j in range(2*nP):bm.faces.new((rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j]))
    bm.faces.new(list(reversed(rows[0])))  # transom
    if deck is not None:
        dz=deck;edge=[]
        for i in range(nS+1):
            r=rows[i];edge.append((r[0].co.copy(),r[-1].co.copy()))
    me=bpy.data.meshes.new('hull');bm.normal_update();bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new('hull',me);bpy.context.collection.objects.link(o);bpy.context.view_layer.objects.active=o
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
    if shell:so=o.modifiers.new('s','SOLIDIFY');so.thickness=shell;so.offset=-1;bpy.ops.object.modifier_apply(modifier='s')
    bpy.ops.object.shade_auto_smooth(angle=math.radians(50));o.data.materials.append(mat)
    return o
def deck(W,L,z,mat,inset=.04):
    """Flat deck matching the hull outline at height z."""
    bm=bmesh.new();pts=[]
    nS=20
    for i in range(nS+1):
        u=i/nS;y=L/2-u*L;hw=W/2*(.82+.18*min(1,u/.35)) if u<.55 else W/2*max(0.0,math.cos((u-.55)/.45*math.pi/2))**.7
        pts.append((max(hw-inset,.003),y))
    vs=[bm.verts.new((x,y,z)) for x,y in pts]+[bm.verts.new((-x,y,z)) for x,y in reversed(pts)]
    bm.faces.new(vs);me=bpy.data.meshes.new('deck');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('deck',me);bpy.context.collection.objects.link(o)
    o.data.materials.append(mat);return o
def g2b(x,y,z):return (x,-z,y)   # game coords -> blender
def gbox(sx,sy,sz,x,y,z,mat,bev=.02,rz=0):return box((sx,sz,sy),g2b(x,y,z),rot=(0,0,0) if not rz else (0,-rz,0),bevel=bev,mat=mat)
def gcyl(r,h,x,y,z,mat,r2=None,verts=12,rot=(0,0,0)):
    o=cyl(r,h,g2b(x,y,z),rot=rot,verts=verts,mat=mat,bevel=.008,r2=r2);bpy.ops.object.shade_smooth();return o


# ---------------- detail helpers (polish 14) ----------------
def hwat(W,L,gz,tr=.82):
    u=min(1,max(0,(gz+L/2)/L));return W/2*(tr+(1-tr)*min(1,u/.35)) if u<.55 else W/2*max(0.0,math.cos((u-.55)/.45*math.pi/2))**.7
def topat(L,zt,sheer,gz):u=min(1,max(0,(gz+L/2)/L));return zt+sheer*u*u
def ptube(pts,r,mat,verts=6,closed=False,smooth=True):
    """tube along a path of game-space points, rings oriented to the path"""
    bm=bmesh.new();Q=[V(g2b(*p)) for p in pts];n=len(Q);rings=[]
    for i,q in enumerate(Q):
        a=Q[(i-1)%n] if (closed or i>0) else q;b=Q[(i+1)%n] if (closed or i<n-1) else q
        t=(b-a);t=t.normalized() if t.length>1e-6 else V((0,1,0))
        up=V((0,0,1)) if abs(t.z)<.9 else V((1,0,0));u=t.cross(up).normalized();w=t.cross(u).normalized()
        rr=r(i/(n-1)) if callable(r) else r
        rings.append([bm.verts.new(q+(u*math.cos(k/verts*6.283)+w*math.sin(k/verts*6.283))*rr) for k in range(verts)])
    m=n if closed else n-1
    for i in range(m):
        A=rings[i];B=rings[(i+1)%n]
        for k in range(verts):j=(k+1)%verts;bm.faces.new((A[k],A[j],B[j],B[k]))
    if not closed:bm.faces.new(list(reversed(rings[0])));bm.faces.new(rings[-1])
    me=bpy.data.meshes.new('tube');bm.normal_update();bm.to_mesh(me);bm.free();o=bpy.data.objects.new('tube',me);bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
    if smooth:bpy.ops.object.shade_smooth()
    o.data.materials.append(mat);return o
def gunwale(W,L,zt,sheer,mat,r=.03,dy=0,out=0,tr=.82,n=22):
    """a rub rail that follows the sheer all the way round"""
    pts=[]
    for sx in(-1,1):
        rng_=range(n+1) if sx<0 else range(n,-1,-1)
        for i in rng_:
            gz=-L/2+.01+i/n*(L-.02);hw=hwat(W,L,gz,tr)
            if sx>0 and i==n:continue
            pts.append((sx*max(hw+out,.0),topat(L,zt,sheer,gz)+dy,gz))
    return ptube(pts,r,mat,6,closed=True)
def strakes(W,L,zt,zb,sheer,mat,fs=(.42,.62,.8),r=.011,tr=.82):
    """lapped plank edges on the hull sides (clinker look), following the hull loft"""
    out=[]
    for f in fs:
        a=f*math.pi/2
        for sx in(-1,1):
            pts=[]
            for i in range(21):
                u=.02+i/20*.94;gz=-L/2+u*L;hw=hwat(W,L,gz,tr);top=zt+sheer*u*u;bot=zb*(1-.35*(u-.5)**2*4)+(zt-zb)*.35*max(0,u-.8)/.2
                pts.append((sx*(hw*math.sin(a)+.006),bot+(top-bot)*(1-math.cos(a)),gz))
            out.append(ptube(pts,r,mat,4))
    return out
def railing(W,L,y0,h,mat,z0,z1,step=.32,inset=.08,r=.014,tr=.82,both=True):
    out=[]
    for sx in((-1,1) if both else (1,)):
        n=max(2,int((z1-z0)/step));top=[]
        for i in range(n+1):
            gz=z0+(z1-z0)*i/n;x=sx*(hwat(W,L,gz,tr)-inset);out.append(gcyl(r,h,x,y0+h/2,gz,mat,verts=6));top.append((x,y0+h,gz))
        out.append(ptube(top,r*1.25,mat,6))
    return out
def fender(x,y,z,mat,ry=0):
    o=gcyl(.07,.24,x,y,z,mat,verts=10);o.scale=(1,1,1);
    out=[o,gcyl(.075,.025,x,y+.11,z,ROPE,verts=10),gcyl(.075,.025,x,y-.11,z,ROPE,verts=10),ptube([(x,y+.12,z),(x*0.96,y+.28,z)],.008,ROPE,4)]
    return out
def cleat(x,y,z,rz=0):return [gbox(.05,.04,.16,x,y+.02,z,IRON,.012),gbox(.03,.04,.04,x,y,z,IRON,.008)]
def crate(x,y,z,s=.24,rz=0,mat=None):
    m=mat or WOOD;o=[gbox(s,s,s,x,y+s/2,z,m,.012,rz)]
    for d in(-1,1):o.append(gbox(s+.012,.03,s+.012,x,y+s/2+d*s*.36,z,DARKW,.006,rz))
    return o
def barrel(x,y,z,r=.1,h=.26):
    o=[gcyl(r,h,x,y+h/2,z,OAR,verts=14)];o[0].scale=(1,1,1)
    for f in(.2,.8):o.append(gcyl(r*1.04,.022,x,y+h*f,z,IRON,verts=14))
    return o
def coil(x,y,z,r=.1):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=.022,major_segments=18,minor_segments=6,location=g2b(x,y+.022,z));t=active();t.data.materials.append(ROPE)
    bpy.ops.mesh.primitive_torus_add(major_radius=r*.7,minor_radius=.02,major_segments=16,minor_segments=6,location=g2b(x,y+.06,z));t2=active();t2.data.materials.append(ROPE);return [t,t2]
def anchor(x,y,z,sx=1,s=1):
    o=[gcyl(.018*s,.34*s,x,y,z,IRON,verts=6),gcyl(.012*s,.16*s,x,y+.14*s,z,IRON,verts=6,rot=(0,math.pi/2,0))]
    pts=[(x,y-.14*s,z-.13*s*sx*0),(x,y-.18*s,z)]
    arc=[(x+math.sin(a)*.12*s,y-.12*s-math.cos(a)*.08*s,z) for a in [k/8*2.4-1.2 for k in range(9)]];o.append(ptube(arc,.016*s,IRON,6))
    bpy.ops.mesh.primitive_torus_add(major_radius=.035*s,minor_radius=.01*s,major_segments=10,minor_segments=4,location=g2b(x,y+.19*s,z),rotation=(math.pi/2,0,0));t=active();t.data.materials.append(IRON);o.append(t)
    for e in(-1,1):o.append(gbox(.05*s,.03*s,.03*s,x+e*.12*s,y-.12*s+.02,z,IRON,.006))
    return o
def lantern(x,y,z,G,s=1):
    """iron lantern; the glass core goes in the glow list"""
    o=[gbox(.1*s,.02*s,.1*s,x,y,z,IRON,.005),gbox(.11*s,.03*s,.11*s,x,y+.17*s,z,IRON,.005),gcyl(.02*s,.05*s,x,y+.2*s,z,IRON,verts=6)]
    for a in(-1,1):
        for b in(-1,1):o.append(gbox(.012*s,.16*s,.012*s,x+a*.042*s,y+.085*s,z+b*.042*s,IRON,0))
    G.append(gbox(.07*s,.13*s,.07*s,x,y+.085*s,z,GLOWM,.01));return o
def lifering(x,y,z,ry=0):
    bpy.ops.mesh.primitive_torus_add(major_radius=.14,minor_radius=.04,major_segments=18,minor_segments=8,location=g2b(x,y,z),rotation=(0,math.pi/2,ry));t=active();t.data.materials.append(LIFE)
    o=[t]
    for k in range(4):a=k/4*6.283+.78;bpy.ops.mesh.primitive_torus_add(major_radius=.042,minor_radius=.008,major_segments=8,minor_segments=4,location=g2b(x+(.0 if True else 0),y+math.sin(a)*.14,z+math.cos(a)*.14),rotation=(0,0,0));c=active();c.data.materials.append(WHITE);o.append(c)
    return o
def flag(x,y,z,mat,w=.36,h=.22,wave=.05):
    bm=bmesh.new();vs=[]
    for i in range(7):
        f=i/6;q=(x+math.sin(f*5)*wave*f,y,z-f*w);vs.append((bm.verts.new(g2b(q[0],q[1],q[2])),bm.verts.new(g2b(q[0],q[1]-h*(1-.15*f),q[2]))))
    for i in range(6):bm.faces.new((vs[i][0],vs[i+1][0],vs[i+1][1],vs[i][1]))
    me=bpy.data.meshes.new('flag');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('flag',me);bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o;o.select_set(True);so=o.modifiers.new('s','SOLIDIFY');so.thickness=.008;bpy.ops.object.modifier_apply(modifier='s');o.data.materials.append(mat);return o
def ribs(W,L,zt,zb,sheer,mat,n=5,tr=.82):
    out=[]
    for i in range(n):
        gz=-L/2+L*(.18+.62*i/(n-1));hw=hwat(W,L,gz,tr)-.05;top=topat(L,zt,sheer,gz)-.03
        pts=[(hw*math.sin(a),zb*.7+(top-zb*.7)*(1-math.cos(a)),gz) for a in [(k/10-.5)*math.pi for k in range(11)]]
        out.append(ptube(pts,.022,mat,4))
    return out

# ---------------- 0 rowboat ----------------
P=[hull(1.0,1.9,-.12,.22,m_hull('PlankHull','#8a5028',wood=True,bottom='#4a3020'),shell=.04,sheer=.1)]
P+=[gbox(.86,.05,.2,0,.16,.15,WOOD),gbox(.8,.05,.18,0,.16,-.45,WOOD),gbox(.6,.03,1.3,0,-.06,-.1,DARKW,.01)]
for sx in(-1,1):
    o=cyl(.022,1.6,g2b(sx*.55,.3,-.05),rot=(0,0,0),verts=8,mat=OAR,bevel=0);o.rotation_euler=(math.pi/2,-sx*.18,sx*.25);P.append(o)
    b=box((.12,.4,.02),g2b(sx*.73,.33,.62),rot=(0,sx*.2,sx*.25),bevel=.01,mat=OAR);P.append(b)
    P.append(gcyl(.025,.08,sx*.48,.26,.0,IRON,verts=8))
bpy.ops.mesh.primitive_torus_add(major_radius=.1,minor_radius=.025,major_segments=16,minor_segments=6,location=g2b(.2,.0,.6));t=active();t.data.materials.append(ROPE);P.append(t)
G=[]
P+=[gunwale(1.0,1.9,.22,.1,DARKW,.028,.0,.012)]+strakes(1.0,1.9,.22,-.12,.1,DARKW,(.38,.6,.8),.01)+ribs(1.0,1.9,.22,-.12,.1,DARKW,4)
P.append(gbox(.34,.03,.22,0,.2,.72,WOOD,.01))
P+=lantern(0,.215,.74,G,.75)+coil(-.22,-.02,-.72,.08)
P+=[gcyl(.075,.13,.24,.03,-.72,OAR,r2=.09,verts=12),gcyl(.08,.012,.24,.1,-.72,IRON,verts=12)]
P.append(blob(.06,g2b(.24,.12,-.72),(1.5,1,.5),1,.2,1,4,m_flat('FishScale','#7ab0c8',.4)))
done(join(P,'boat0'),'boat0',0);done(join(G,'boat0_glow'),'boat0_glow',9)

# ---------------- 1 skiff (sailboat) ----------------
H=m_hull('SkiffHull','#f4efe4','#3a6ea5','#2a3a5a',.12,.21)
P=[hull(1.2,2.4,-.15,.29,H,shell=.04,sheer=.1),deck(1.2,2.4,.2,WOOD,.1)]
P[-1].location.y-=0;P.append(gcyl(.05,2.35,0,1.32,-.2,DARKW,r2=.035,verts=10))
P.append(gcyl(.03,1.15,0,.48,.37,DARKW,verts=8,rot=(math.pi/2,0,0)))
bm=bmesh.new();vs=[bm.verts.new(g2b(0,.45,-.18)),bm.verts.new(g2b(0,2.28,-.18)),bm.verts.new(g2b(0,.5,.92))];bm.faces.new(vs)
me=bpy.data.meshes.new('sail');bm.to_mesh(me);bm.free();sl=bpy.data.objects.new('sail',me);bpy.context.collection.objects.link(sl)
so=sl.modifiers.new('s','SOLIDIFY');so.thickness=.01;bpy.context.view_layer.objects.active=sl;sl.select_set(True);bpy.ops.object.modifier_apply(modifier='s');sl.data.materials.append(SAIL);P.append(sl)
for a,b in(((0,2.4,-.2),(0,.3,1.18)),((0,2.4,-.2),(0,.3,-1.15)),((0,2.4,-.2),(.55,.25,-.3)),((0,2.4,-.2),(-.55,.25,-.3))):
    va,vb=V(g2b(*a)),V(g2b(*b));d=vb-va;c=cyl(.005,d.length,(0,0,0),verts=4,mat=ROPE,bevel=0);c.rotation_mode='QUATERNION';c.rotation_quaternion=V((0,0,1)).rotation_difference(d.normalized());c.location=va+d/2;P.append(c)
P.append(gbox(.04,.04,.5,0,.32,-1.25,DARKW,.01));P.append(gbox(.03,.3,.12,0,.05,-1.22,DARKW,.01))
G=[]
P+=[gunwale(1.2,2.4,.29,.1,DARKW,.03,.0,.012)]+strakes(1.2,2.4,.29,-.15,.1,m_paint('SkiffTrim','#e4ddd0'),(.55,.78),.009)
P+=cleat(.42,.2,-.85)+cleat(-.42,.2,-.85)+cleat(0,.2,.95)
for sx in(-1,1):P+=fender(sx*.63,.1,-.25,m_paint('Fender1','#3a6ea5'))
P+=coil(.3,.2,-.6,.09)+lantern(-.36,.2,-.95,G,.7)
P.append(gbox(.03,.05,.55,0,.35,-1.35,DARKW,.008));P.append(gbox(.03,.14,.03,0,.33,-1.08,DARKW,.008))
P.append(flag(0,2.42,-.2,m_flat('Pennant','#c0392b',.8),.32,.12,.04))
P.append(gbox(.44,.12,.4,0,.26,-.55,DARKW,.02));P.append(gbox(.4,.03,.36,0,.33,-.55,WOOD,.01))
done(join(P,'boat1'),'boat1',1);done(join(G,'boat1_glow'),'boat1_glow',10)

# ---------------- 2 trawler ----------------
H=m_hull('TrawlerHull','#c0392b','#f4efe4','#3a2020',.3,.4)
P=[hull(1.6,3.0,-.2,.38,H,shell=.05,sheer=.14),deck(1.6,3,.3,WOOD,.08)]
P+=[gbox(1,.8,1,0,.7,-.5,CREAM,.03),gbox(1.15,.1,1.15,0,1.15,-.5,m_paint('CabinRoof','#7a1e14'),.03)]
for z in(-.75,-.25):
    for sx in(-1,1):P.append(gbox(.03,.22,.28,sx*.505,.85,z,GLASS,.01))
P.append(gbox(.8,.24,.03,0,.85,.005,GLASS,.01))
P.append(gcyl(.045,2.2,0,1.4,.7,DARKW,r2=.035,verts=8));P.append(gcyl(.025,1.4,.0,1.9,.7,DARKW,verts=6,rot=(0,math.pi/2,0)))
bpy.ops.mesh.primitive_torus_add(major_radius=.16,minor_radius=.045,major_segments=16,minor_segments=8,location=g2b(.51,.75,-.5),rotation=(0,math.pi/2,0));t=active();t.data.materials.append(LIFE);P.append(t)
P.append(blob(.28,g2b(.2,.42,.85),(1.2,1,.45),2,.5,.5,3,NET))
for k in range(2):P.append(gbox(.3,.18,.24,-.35+k*.05,.4,.25+k*.3,WOOD,.015))
G=[]
P+=[gunwale(1.6,3.0,.38,.14,m_paint('TrawlRail','#f4efe4'),.035,.0,.012)]
P+=railing(1.6,3.0,.39,.26,IRON,.15,1.15,.3,.07)
for sx in(-1,1):
    for z in(-.9,.0):P+=fender(sx*.81,.15,z,m_flat('Tire','#22201e',.85))
P+=crate(.45,.3,-1.15)+crate(.42,.3,-.88,.2)+barrel(-.45,.3,-1.15)+barrel(-.5,.3,-.9,.09,.22)+coil(-.42,.3,.4,.1)
P+=anchor(.66,.2,1.0,1,.9)
P+=lantern(.38,1.2,-.1,G,.75)+lantern(-.38,1.2,-.1,G,.75)
P+=[gcyl(.05,.14,0,1.27,-.9,BRASS,r2=.08,verts=10,rot=(math.pi/2,0,0)),gcyl(.02,.12,0,1.24,-.82,BRASS,verts=6)]
P.append(gbox(.32,.55,.03,0,.6,-1.005,DARKW,.01));P.append(gcyl(.025,.03,.1,.62,-1.02,BRASS,verts=8,rot=(math.pi/2,0,0)))
P.append(ptube([(0,1.9,.7),(.6,.75,-1.0)],.006,ROPE,4));P.append(ptube([(0,1.9,.7),(-.6,.75,-1.0)],.006,ROPE,4));P.append(ptube([(0,2.1,.7),(0,.6,1.45)],.006,ROPE,4))
P.append(flag(0,2.12,.7,m_flat('Pennant2','#f4efe4',.8),.3,.14,.04))
done(join(P,'boat2'),'boat2',2);done(join(G,'boat2_glow'),'boat2_glow',11)

# ---------------- 3 steamship ----------------
H=m_hull('SteamHull','#2a2a3a','#c0392b','#3a2020',.2,.32)
P=[hull(1.8,3.4,-.22,.44,H,shell=.05,sheer=.12),deck(1.8,3.4,.36,WOOD,.08)]
P+=[gbox(1.2,.7,1.6,0,.72,-.3,m_paint('Cabin3','#f0e8d8'),.03),gbox(1.3,.06,1.7,0,1.08,-.3,WOOD,.02)]
for k in range(4):
    for sx in(-1,1):P.append(gcyl(.07,.04,sx*.61,.8,-.95+k*.42,BRASS,verts=12,rot=(0,math.pi/2,0)))
for k in range(3):
    for sx in(-1,1):P.append(gcyl(.05,.03,sx*.88,.16,-.9+k*.9,GLASS,verts=10,rot=(0,math.pi/2,0)))
P.append(gcyl(.26,1.0,0,1.5,-.4,RED,r2=.22,verts=16));P.append(gcyl(.235,.18,0,1.98,-.4,BLACK,verts=16))
for sx in(-1,1):
    for k in range(7):P.append(gcyl(.012,.18,sx*.82,.5,-1.2+k*.35,IRON,verts=4))
    P.append(gcyl(.01,2.3,sx*.82,.58,-.1,IRON,verts=4,rot=(math.pi/2,0,0)))
P.append(blob(.2,g2b(0,1.2,.9),(2.2,1,.8),2,0,1,0,WHITE))
G=[]
P+=[gunwale(1.8,3.4,.44,.12,DARKW,.035,.0,.012),gunwale(1.8,3.4,.44,.12,BRASS,.018,-.18,.006)]
for z in(-.9,-.1):
    for sx in(-1,1):P+=lifering(sx*.62,.7,z) if z<-.5 else []
P+=[gcyl(.27,.06,0,1.3,-.4,BLACK,verts=16),gcyl(.25,.05,0,1.7,-.4,m_paint('Band3','#f4efe4'),verts=16)]
for sx in(-1,1):
    vp=[(sx*.45,1.08,.45),(sx*.45,1.4,.45),(sx*.45,1.52,.38)];P.append(ptube(vp,.05,RED,10));P.append(gcyl(.09,.12,sx*.45,1.52,.33,RED,r2=.11,verts=12,rot=(math.pi/2,0,0)))
P+=anchor(.72,.3,1.15,1,1)+anchor(-.72,.3,1.15,-1,1)
P+=lantern(.6,1.11,.42,G,.7)+lantern(-.6,1.11,.42,G,.7)+lantern(0,.36,1.45,G,.7)
LB=hull(.5,1.0,-.08,.1,m_paint('LifeBoat','#f4efe4'),shell=.02,sheer=.04);LB.location=g2b(0,1.18,-.65);P.append(LB)
P+=barrel(.55,.36,-1.35)+barrel(-.55,.36,-1.35)+crate(0,.36,1.0,.22)
P.append(flag(0,.92,-1.62,m_flat('Ensign','#c0392b',.8),.34,.2,.05));P.append(gcyl(.012,.6,0,.66,-1.62,DARKW,verts=6))
done(join(P,'boat3'),'boat3',3);done(join(G,'boat3_glow'),'boat3_glow',12)

# ---------------- 4 submarine ----------------
bpy.ops.mesh.primitive_uv_sphere_add(radius=.48,segments=28,ring_count=16,location=g2b(0,.15,0));sb=active();sb.scale=(1,2.75,1);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
bpy.ops.object.shade_smooth();sb.data.materials.append(YEL)
P=[sb,gbox(.5,.5,.8,0,.68,-.1,YEL2,.08),gbox(.54,.05,.84,0,.95,-.1,BRASS,.02),gcyl(.03,.55,0,1.2,.1,IRON,verts=8),gcyl(.05,.08,0,1.46,.14,IRON,verts=8,rot=(math.pi/2,0,0))]
for k in range(3):
    for sx in(-1,1):
        P.append(gcyl(.1,.05,sx*.455,.2,-.6+k*.6,BRASS,verts=14,rot=(0,math.pi/2,0)));P.append(gcyl(.075,.06,sx*.47,.2,-.6+k*.6,GLASS,verts=12,rot=(0,math.pi/2,0)))
P.append(gbox(.04,.55,.4,0,.15,-1.45,YEL2,.02));P.append(gbox(.7,.04,.3,0,.15,-1.4,YEL2,.02))
for k in range(3):a=k/3*6.283;P.append(box((.05,.03,.22),g2b(0,.15+math.sin(a)*.1,-1.72),rot=(math.pi/2,a,0),bevel=.01,mat=BRASS))
P.append(gcyl(.05,.12,0,.15,-1.68,BRASS,verts=10,rot=(math.pi/2,0,0)))
G=[]
for z in(-1.05,-.5,.05,.6,1.0):
    rr=.48*math.sqrt(max(0,1-(z/1.32)**2))+.012
    bpy.ops.mesh.primitive_torus_add(major_radius=rr,minor_radius=.016,major_segments=28,minor_segments=4,location=g2b(0,.15,z),rotation=(math.pi/2,0,0));t=active();t.data.materials.append(BRASS);t.scale=(1,1,1);P.append(t)
P+=railing(.56,1.3,.62,.2,IRON,-.75,.55,.26,-.02)
P.append(gbox(.5,.03,1.4,0,.6,-.1,m_paint('SubDeck','#a07a3a',.6,.2,1),.01))
P.append(gcyl(.1,.06,0,1.14,-.15,BRASS,verts=14));bpy.ops.mesh.primitive_torus_add(major_radius=.08,minor_radius=.012,major_segments=14,minor_segments=4,location=g2b(0,1.19,-.15));t=active();t.data.materials.append(IRON);P.append(t)
for sx in(-1,1):P.append(gbox(.4,.03,.16,sx*.42,.05,.75,YEL2,.01,sx*.15))
P.append(gcyl(.11,.06,0,.17,1.33,BRASS,verts=14,rot=(math.pi/2,0,0)));G.append(gcyl(.085,.04,0,.17,1.36,GLOWM,verts=14,rot=(math.pi/2,0,0)))
G.append(gcyl(.025,.03,0,1.44,.2,GLOWM,verts=8,rot=(math.pi/2,0,0)))
done(join(P,'boat4'),'boat4',4);done(join(G,'boat4_glow'),'boat4_glow',13)

# ---------------- 5 ironclad ----------------
H=m_hull('IronHull','#4a5058','#2a2e34','#2a2020',.22,.32)
P=[hull(1.9,3.7,-.22,.48,H,shell=.05,sheer=.1),deck(1.9,3.7,.4,GRAY,.08)]
P+=[gbox(1.2,.6,1.4,0,.62,-.4,GRAY,.03),gbox(1,.42,.8,0,1.1,-.55,LGRAY,.03),gbox(1.24,.05,1.44,0,.93,-.4,BRASS,.01)]
for z in(-.15,.35):P+=[gcyl(.2,.9,0,1.3,z,m_paint('Funnel5','#2a2e34',.5,.3),r2=.16,verts=14),gcyl(.17,.1,0,1.62,z,BRASS,verts=14)]
P.append(gcyl(.03,1.4,0,1.9,-.9,IRON,verts=6));P.append(gbox(.02,.28,.5,.26,2.4,-.9,FLAG,.005))
G=[]
for k in range(3):G.append(gbox(.04,.14,.18,.51,1.15,-.8+k*.25,GLOWM,.01));G.append(gbox(.04,.14,.18,-.51,1.15,-.8+k*.25,GLOWM,.01))
P+=[gunwale(1.9,3.7,.48,.1,LGRAY,.035,.0,.012)]
P+=railing(1.9,3.7,.41,.28,IRON,.35,1.55,.3,.08)
for sx in(-1,1):
    for k in range(9):gz=-1.6+k*.38;P.append(gcyl(.018,.02,sx*(hwat(1.9,3.7,gz)+.003),.32,gz,LGRAY,verts=6,rot=(0,math.pi/2,0)))
P+=anchor(.8,.32,1.25,1,1)+anchor(-.8,.32,1.25,-1,1)
LB=hull(.5,1.0,-.08,.1,m_paint('LifeBoat5','#d8d0c0'),shell=.02,sheer=.04);LB.location=g2b(.0,.98,-1.3);P.append(LB)
P+=[gcyl(.11,.1,.0,1.38,-.55,BRASS,verts=12,rot=(math.pi/2,0,0)),gbox(.06,.08,.06,0,1.33,-.55,IRON,.01)]
G.append(gcyl(.085,.03,0,1.38,-.49,GLOWM,verts=12,rot=(math.pi/2,0,0)))
for sx in(-1,1):G+=[]
P+=lantern(.75,.41,-1.55,G,.65)+lantern(-.75,.41,-1.55,G,.65)
P+=crate(.5,.41,.9,.22)+crate(-.5,.41,.95,.2)+coil(.0,.41,1.15,.1)
done(join(P,'boat5'),'boat5',5);done(join(G,'boat5_glow'),'boat5_glow',6)

# ---------------- 6 magma barge ----------------
H=m_hull('ObsidianHull','#16121a',None,'#100c10')
P=[hull(2.0,3.9,-.22,.5,H,shell=.05,sheer=.1),deck(2.0,3.9,.42,OBS,.08)]
for sx in(-1,1):
    for k in range(4):bpy.ops.mesh.primitive_cone_add(radius1=.09,radius2=0,depth=.38,vertices=6,location=g2b(sx*.9,.4,-1.1+k*.6),rotation=(0,sx*.5,0));c=active();c.data.materials.append(OBS);P.append(c)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.62,segments=24,ring_count=12,location=g2b(0,.42,-.4));d=active();bm=bmesh.new();bm.from_mesh(d.data)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.01],context='VERTS');bm.to_mesh(d.data);bm.free();bpy.ops.object.shade_smooth();d.data.materials.append(OBS);P.append(d)
P+=[gcyl(.24,.9,0,1.05,.7,OBS,r2=.18,verts=10)]
G=[]
bpy.ops.mesh.primitive_torus_add(major_radius=.63,minor_radius=.04,major_segments=24,minor_segments=6,location=g2b(0,.45,-.4));t=active();t.data.materials.append(GLOWM);G.append(t)
for k in range(4):a=k/4*6.28+.4;G.append(box((.04,.2,.14),g2b(math.cos(a)*.55,.66,-.4+math.sin(a)*.55),rot=(0,0,-a),bevel=.01,mat=GLOWM))
G.append(gcyl(.19,.08,0,1.5,.7,GLOWM,verts=10));G.append(gbox(.08,.08,.5,0,.25,1.95,GLOWM,.01))
for sx in(-1,1):
    for k in range(7):
        gz=-1.3+k*.33;u=(1.95-gz)/3.9;hw=1.0*(.82+.18*min(1,u/.35)) if u<.55 else 1.0*max(0.0,math.cos((u-.55)/.45*math.pi/2))**.7
        G.append(gbox(.02,.035,.28,sx*(hw+.01),.22,gz,GLOWM,.005))
P+=[gunwale(2.0,3.9,.5,.1,OBS,.04,.0,.014)]
for sx in(-1,1):
    for f in(.35,.62):
        a=f*math.pi/2;pts=[]
        for i in range(17):
            u=.08+i/16*.84;gz=-3.9/2+u*3.9;hw=hwat(2.0,3.9,gz);top=.5+.1*u*u;bot=-.22*(1-.35*(u-.5)**2*4)
            pts.append((sx*(hw*math.sin(a)+.012),bot+(top-bot)*(1-math.cos(a))+math.sin(i*1.7+f*9)*.03,gz))
        G.append(ptube(pts,.018,GLOWM,4))
for k in range(6):
    gz=-1.5+k*.6;P.append(ptube([(sx2*(hwat(2.0,3.9,gz)+.01),.4,gz) for sx2 in(-1,)]+[(-(hwat(2.0,3.9,gz)+.03),.1,gz+.05)],.012,IRON,4))
P+=lantern(.82,.42,-1.6,G,.7)+lantern(-.82,.42,-1.6,G,.7)+lantern(0,.42,1.65,G,.7)
P+=anchor(.85,.3,1.3,1,1)
done(join(P,'boat6'),'boat6',7);done(join(G,'boat6_glow'),'boat6_glow',8)

bake_export(assets,OUT,RES,'boats',samples=10)
print('BOATS OK tris',sum(tri_count(o) for o in assets))
