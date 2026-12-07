# Tileable ground detail (grass / sand / path / macro) and water ripple height, made with Blender procedurals.
# Seamless tiling: UV (u,v) is wrapped onto a 4D torus (cos u, sin u, cos v, sin v) and fed to 4D noise and Voronoi.
import sys, math
sys.path.insert(0,'/home/claude/blend')
import bpy, numpy as np
from kit import reset, ramp, noise, voronoi
from PIL import Image
RES=int(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else 512
OUT='/home/claude/blend/'
sc=reset(8);sc.cycles.samples=4
bpy.ops.mesh.primitive_plane_add(size=1);P=bpy.context.object
m=bpy.data.materials.new('G');m.use_nodes=True;nt=m.node_tree;N,L=nt.nodes,nt.links
for n in list(N):N.remove(n)
out=N.new('ShaderNodeOutputMaterial');em=N.new('ShaderNodeEmission');L.new(em.outputs[0],out.inputs['Surface']);P.data.materials.append(m)
uv=N.new('ShaderNodeTexCoord').outputs['UV'];sep=N.new('ShaderNodeSeparateXYZ');L.new(uv,sep.inputs[0])
def tor(R):
    """UV -> 4D torus point (vector xyz + w), radius R controls feature count per tile"""
    def trig(src,op):
        a=N.new('ShaderNodeMath');a.operation='MULTIPLY';a.inputs[1].default_value=2*math.pi;L.new(src,a.inputs[0])
        t=N.new('ShaderNodeMath');t.operation=op;L.new(a.outputs[0],t.inputs[0])
        k=N.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=R;L.new(t.outputs[0],k.inputs[0]);return k.outputs[0]
    cu,su,cv,sv=trig(sep.outputs['X'],'COSINE'),trig(sep.outputs['X'],'SINE'),trig(sep.outputs['Y'],'COSINE'),trig(sep.outputs['Y'],'SINE')
    cmb=N.new('ShaderNodeCombineXYZ');L.new(cu,cmb.inputs[0]);L.new(su,cmb.inputs[1]);L.new(cv,cmb.inputs[2]);return cmb.outputs[0],sv
def n4(R,scale,detail=4,rough=.55):
    v,w=tor(R);n=N.new('ShaderNodeTexNoise');n.noise_dimensions='4D';n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough
    L.new(v,n.inputs['Vector']);L.new(w,n.inputs['W']);return n
def v4(R,scale,feature='F1'):
    v,w=tor(R);n=N.new('ShaderNodeTexVoronoi');n.voronoi_dimensions='4D';n.feature=feature;n.inputs['Scale'].default_value=scale
    L.new(v,n.inputs['Vector']);L.new(w,n.inputs['W']);return n
def mth(op,a,b=None):
    x=N.new('ShaderNodeMath');x.operation=op
    for i,s in enumerate((a,b)):
        if s is None:continue
        if isinstance(s,(int,float)):x.inputs[i].default_value=s
        else:L.new(s,x.inputs[i])
    return x.outputs[0]
def bake(sock,name):
    L.new(sock,em.inputs['Color']);im=bpy.data.images.new(name,RES,RES,float_buffer=True);im.colorspace_settings.name='Non-Color'
    t=N.get('BAKE') or N.new('ShaderNodeTexImage');t.name='BAKE';t.image=im;N.active=t
    bpy.context.view_layer.objects.active=P;P.select_set(True);bpy.ops.object.bake(type='EMIT',margin=0)
    a=np.array(im.pixels[:],dtype=np.float32).reshape(RES,RES,4)[...,0];print(name,a.min(),a.max());return a
# grass: soft clumps, blade streaks, clover blotches
cl=v4(1,2.4,'SMOOTH_F1');gs=mth('SUBTRACT',1,cl.outputs['Distance'])
st=n4(1,9,5,.6);grass=mth('ADD',mth('MULTIPLY',gs,.55),mth('MULTIPLY',st.outputs['Fac'],.6))
clv=v4(1,4.5);cv=mth('LESS_THAN',clv.outputs['Distance'],.18);grass=mth('ADD',grass,mth('MULTIPLY',cv,.12))
G=bake(grass,'g')
# sand: wind ripples (sine across v with a wobble) plus grains
wob=n4(1,3,2);ph=mth('ADD',mth('MULTIPLY',sep.outputs['Y'],14),mth('MULTIPLY',wob.outputs['Fac'],1.6))
rip=mth('SINE',mth('MULTIPLY',ph,2*3.14159265));rip=mth('MULTIPLY_ADD',rip,.5) if False else mth('ADD',mth('MULTIPLY',rip,.25),.5)
gr=n4(1,30,2);sand=mth('ADD',mth('MULTIPLY',rip,.7),mth('MULTIPLY',gr.outputs['Fac'],.4))
S=bake(sand,'s')
# path: packed pebbles in dirt
pb=v4(1,3.6);peb=mth('SUBTRACT',1,mth('MULTIPLY',pb.outputs['Distance'],1.5))
dirt=n4(1,6,5);path=mth('ADD',mth('MULTIPLY',mth('MAXIMUM',peb,0),.8),mth('MULTIPLY',dirt.outputs['Fac'],.45))
Pp=bake(path,'p')
# macro variation (breaks up tiling far away)
mac=n4(1,2.2,3);M=bake(mac.outputs['Fac'],'m')
def norm(a):lo,hi=np.percentile(a,1),np.percentile(a,99);return np.clip((a-lo)/(hi-lo),0,1)
rgba=np.stack([norm(G),norm(S),norm(Pp),norm(M)],-1)
Image.fromarray((np.flipud(rgba)*255).astype(np.uint8),'RGBA').save(OUT+'ground_det.png')
# water ripple height -> normal map
w1=n4(1,5,3,.5);w2=v4(1,6,'SMOOTH_F1');wh=mth('ADD',mth('MULTIPLY',w1.outputs['Fac'],.6),mth('MULTIPLY',w2.outputs['Distance'],.5))
H=norm(bake(wh,'w'))
dx=(np.roll(H,-1,1)-np.roll(H,1,1))*RES/64;dy=(np.roll(H,-1,0)-np.roll(H,1,0))*RES/64
n=np.stack([-dx,-dy,np.ones_like(H)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
Image.fromarray((np.flipud(n*.5+.5)*255).astype(np.uint8),'RGB').save(OUT+'water_n.png')
print('GROUND OK')
