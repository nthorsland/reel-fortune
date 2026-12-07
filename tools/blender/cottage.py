# Reel Fortune: Blossom Cove cottage, layered procedural materials baked to one atlas, exported as GLB
import bpy, bmesh, math, sys, time
from mathutils import Vector
T0=time.time()
OUT=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '/home/claude/blend/cottage.glb'
RES=int(sys.argv[sys.argv.index('--')+2]) if '--' in sys.argv and len(sys.argv)>sys.argv.index('--')+2 else 1024
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=16;sc.unit_settings.system='METRIC'

def obj_box(name,size,loc,rot=(0,0,0),bevel=.03,mat=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot);o=bpy.context.object;o.name=name;o.scale=size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:m=o.modifiers.new('bev','BEVEL');m.width=bevel;m.segments=2;m.limit_method='ANGLE'
    if mat:o.data.materials.append(mat)
    return o
def obj_cyl(name,r,depth,loc,rot=(0,0,0),verts=12,mat=None,bevel=.01):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=depth,vertices=verts,location=loc,rotation=rot);o=bpy.context.object;o.name=name
    if bevel:m=o.modifiers.new('bev','BEVEL');m.width=bevel;m.segments=2;m.limit_method='ANGLE'
    if mat:o.data.materials.append(mat)
    return o
def obj_sphere(name,r,loc,mat=None,scale=(1,1,1)):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=r,subdivisions=2,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;bpy.ops.object.transform_apply(scale=True)
    if mat:o.data.materials.append(mat)
    return o

# ---------- layered materials ----------
def new_mat(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;return m,nt.nodes,nt.links,nt.nodes['Principled BSDF']
def ramp(N,cols):
    r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements
    e[0].position=cols[0][0];e[0].color=cols[0][1];e[1].position=cols[-1][0];e[1].color=cols[-1][1]
    for p,c in cols[1:-1]:x=e.new(p);x.color=c
    return r
def mix(N,L,a,b,fac,mode='MIX'):
    m=N.new('ShaderNodeMix');m.data_type='RGBA';m.blend_type=mode
    if isinstance(fac,float):m.inputs['Factor'].default_value=fac
    else:L.new(fac,m.inputs['Factor'])
    for i,v in ((6,a),(7,b)):
        if isinstance(v,tuple):m.inputs[i].default_value=v
        else:L.new(v,m.inputs[i])
    return m.outputs[2]
def common_layers(N,L,col,bs,rough=.8,dirt=.45,wear=.35,moss=None,bump_from=None,bump_str=.25):
    # cavity dirt: ambient occlusion, cool blue-purple
    ao=N.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.35
    aor=ramp(N,[(0,(.3,.28,.45,1)),(1,(1,1,1,1))]);L.new(ao.outputs['AO'],aor.inputs['Fac'])
    col=mix(N,L,col,aor.outputs['Color'],dirt,'MULTIPLY')
    # edge wear: pointiness
    geo=N.new('ShaderNodeNewGeometry');pr=ramp(N,[(.5,(0,0,0,1)),(.56,(1,1,1,1))]);L.new(geo.outputs['Pointiness'],pr.inputs['Fac'])
    col=mix(N,L,col,(1,.98,.94,1),N.new('ShaderNodeMath').outputs[0] if False else None,'MIX') if False else mix(N,L,col,(1,.97,.92,1),_scale(N,L,pr.outputs['Color'],wear),'SCREEN')
    # big soft variation
    nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=1.6;nz.inputs['Detail'].default_value=3
    nr=ramp(N,[(.35,(.9,.9,.9,1)),(.65,(1.08,1.06,1.02,1))]);L.new(nz.outputs['Fac'],nr.inputs['Fac'])
    col=mix(N,L,col,nr.outputs['Color'],1.0,'MULTIPLY')
    if moss:
        sep=N.new('ShaderNodeSeparateXYZ');L.new(geo.outputs['Normal'],sep.inputs['Vector'])
        mr=ramp(N,[(.55,(0,0,0,1)),(.85,(1,1,1,1))]);L.new(sep.outputs['Z'],mr.inputs['Fac'])
        mn=N.new('ShaderNodeTexNoise');mn.inputs['Scale'].default_value=6;mn.inputs['Detail'].default_value=6
        mm=ramp(N,[(.45,(0,0,0,1)),(.6,(1,1,1,1))]);L.new(mn.outputs['Fac'],mm.inputs['Fac'])
        mk=mix(N,L,mr.outputs['Color'],mm.outputs['Color'],1.0,'MULTIPLY')
        col=mix(N,L,col,moss,_bw(N,L,mk),'MIX')
    # height gradient: darker at the bottom
    tc=N.new('ShaderNodeTexCoord');sz=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Object'],sz.inputs['Vector'])
    hr=ramp(N,[(0,(.8,.8,.88,1)),(.6,(1,1,1,1))]);mp=N.new('ShaderNodeMapRange');mp.inputs['From Min'].default_value=-.6;mp.inputs['From Max'].default_value=3.5
    L.new(sz.outputs['Z'],mp.inputs['Value']);L.new(mp.outputs['Result'],hr.inputs['Fac'])
    col=mix(N,L,col,hr.outputs['Color'],1.0,'MULTIPLY')
    L.new(col,bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=rough
    if bump_from is not None:
        b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump_str;b.inputs['Distance'].default_value=.02;L.new(bump_from,b.inputs['Height']);L.new(b.outputs['Normal'],bs.inputs['Normal'])
def _scale(N,L,sock,f):
    m=N.new('ShaderNodeMix');m.data_type='RGBA';m.blend_type='MULTIPLY';m.inputs['Factor'].default_value=1;L.new(sock,m.inputs[6]);m.inputs[7].default_value=(f,f,f,1);return _bw(N,L,m.outputs[2])
def _bw(N,L,sock):
    r=N.new('ShaderNodeRGBToBW');L.new(sock,r.inputs['Color']);return r.outputs['Val']

def m_walls():
    m,N,L,bs=new_mat('Walls')
    tc=N.new('ShaderNodeTexCoord');wv=N.new('ShaderNodeTexWave');wv.wave_type='BANDS';wv.bands_direction='X';wv.inputs['Scale'].default_value=1.1;wv.inputs['Distortion'].default_value=.6
    L.new(tc.outputs['Object'],wv.inputs['Vector'])
    br=ramp(N,[(0,(.42,.38,.36,1)),(.14,(.93,.88,.8,1)),(1,(.98,.95,.88,1))]);L.new(wv.outputs['Fac'],br.inputs['Fac'])
    grain=N.new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=24;grain.inputs['Detail'].default_value=8;g2=ramp(N,[(.3,(.94,.94,.94,1)),(.7,(1,1,1,1))]);L.new(grain.outputs['Fac'],g2.inputs['Fac'])
    col=mix(N,L,br.outputs['Color'],g2.outputs['Color'],1.0,'MULTIPLY')
    common_layers(N,L,col,bs,rough=.85,dirt=.4,wear=.3,bump_from=wv.outputs['Fac'],bump_str=.35);return m
def m_roof():
    m,N,L,bs=new_mat('Roof')
    tc=N.new('ShaderNodeTexCoord');bk=N.new('ShaderNodeTexBrick');bk.inputs['Scale'].default_value=1.5;bk.offset=.5;bk.inputs['Mortar Size'].default_value=.025;bk.inputs['Brick Width'].default_value=.45;bk.inputs['Row Height'].default_value=.2
    bk.inputs['Color1'].default_value=(.95,.93,.9,1);bk.inputs['Color2'].default_value=(.72,.68,.66,1);bk.inputs['Mortar'].default_value=(.3,.27,.32,1);bk.inputs['Bias'].default_value=-.2;L.new(tc.outputs['Object'],bk.inputs['Vector'])
    common_layers(N,L,bk.outputs['Color'],bs,rough=.7,dirt=.35,wear=.4,moss=(.5,.7,.42,1),bump_from=bk.outputs['Fac'],bump_str=.7);return m
def m_stone():
    m,N,L,bs=new_mat('Stone')
    tc=N.new('ShaderNodeTexCoord');vo=N.new('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=2.4;vo.feature='DISTANCE_TO_EDGE';L.new(tc.outputs['Object'],vo.inputs['Vector'])
    vc=N.new('ShaderNodeTexVoronoi');vc.inputs['Scale'].default_value=2.4;L.new(tc.outputs['Object'],vc.inputs['Vector'])
    cr=ramp(N,[(0,(.5,.46,.44,1)),(.5,(.72,.64,.55,1)),(1,(.62,.6,.58,1))]);L.new(vc.outputs['Color'],cr.inputs['Fac'])
    mr=ramp(N,[(0,(.22,.2,.26,1)),(.09,(1,1,1,1))]);L.new(vo.outputs['Distance'],mr.inputs['Fac'])
    col=mix(N,L,cr.outputs['Color'],mr.outputs['Color'],1.0,'MULTIPLY')
    common_layers(N,L,col,bs,rough=.78,dirt=.45,wear=.3,moss=(.38,.58,.27,1),bump_from=vo.outputs['Distance'],bump_str=.9);return m
def m_trim():
    m,N,L,bs=new_mat('Trim')
    nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=12;r=ramp(N,[(.4,(.9,.88,.84,1)),(.6,(.97,.95,.92,1))]);L.new(nz.outputs['Fac'],r.inputs['Fac'])
    common_layers(N,L,r.outputs['Color'],bs,rough=.55,dirt=.4,wear=.5,bump_from=nz.outputs['Fac'],bump_str=.08);return m
def m_wood(name,c1,c2):
    m,N,L,bs=new_mat(name)
    tc=N.new('ShaderNodeTexCoord');wv=N.new('ShaderNodeTexWave');wv.inputs['Scale'].default_value=2.5;wv.inputs['Distortion'].default_value=7;wv.inputs['Detail'].default_value=4
    L.new(tc.outputs['Object'],wv.inputs['Vector']);r=ramp(N,[(0,c1),(1,c2)]);L.new(wv.outputs['Fac'],r.inputs['Fac'])
    common_layers(N,L,r.outputs['Color'],bs,rough=.75,dirt=.45,wear=.35,bump_from=wv.outputs['Fac'],bump_str=.25);return m
def m_flat(name,c,rough=.6,metal=0):
    m,N,L,bs=new_mat(name);common_layers(N,L,c,bs,rough=rough,dirt=.3,wear=.25);bs.inputs['Metallic'].default_value=metal;return m

WALL=m_walls();ROOF=m_roof();STONE=m_stone();TRIM=m_trim();DOOR=m_wood('Door',(.33,.18,.1,1),(.5,.3,.16,1));SHUT=m_wood('Shutter',(.2,.42,.48,1),(.3,.55,.6,1))
DARK=m_flat('Dark',(.13,.13,.15,1),.5,.4);FLW=m_flat('Flowers',(.95,.45,.62,1),.6);LEAF=m_flat('Leaves',(.3,.58,.25,1),.7)
GLASS=bpy.data.materials.new('Glass');GLASS.use_nodes=True;gb=GLASS.node_tree.nodes['Principled BSDF'];gb.inputs['Base Color'].default_value=(.55,.8,.92,1);gb.inputs['Roughness'].default_value=.1
gb.inputs['Emission Color'].default_value=(.9,.75,.45,1);gb.inputs['Emission Strength'].default_value=.6

# ---------- model (Blender: Z up, front faces -Y) ----------
parts=[]
P=parts.append
P(obj_box('plinth',(3.9,2.8,.95),(0,0,-.15),bevel=.06,mat=STONE))
P(obj_box('walls',(3.6,2.5,1.9),(0,0,1.27),bevel=.02,mat=WALL))
for sx in(-1,1):
    for sy in(-1,1):P(obj_box('post',(.17,.17,1.96),(sx*1.8,sy*1.25,1.28),bevel=.02,mat=TRIM))
for sy in(-1,1):P(obj_box('beam',(3.72,.12,.12),(0,sy*1.26,2.21),bevel=.02,mat=TRIM))
a=.62;top=2.22;hd=1.55;rh=math.tan(a)*hd;Lr=hd/math.cos(a)+.16
for s in(1,-1):
    P(obj_box('roof',(4.35,Lr,.14),(0,s*hd/2*.97,top+rh/2+.02),rot=(-s*a,0,0),bevel=.03,mat=ROOF))
P(obj_cyl('ridge',.09,4.42,(0,0,top+rh+.06),rot=(0,math.pi/2,0),mat=DARK))
# gables (triangles) at both ends
for sx in(-1,1):
    bm=bmesh.new();vs=[bm.verts.new(v) for v in((0,-1.26,0),(0,1.26,0),(0,0,rh-.04))];bm.faces.new(vs)
    me=bpy.data.meshes.new('gable');bm.to_mesh(me);o=bpy.data.objects.new('gable',me);bpy.context.collection.objects.link(o);o.location=(sx*1.8,0,top)
    so=o.modifiers.new('sol','SOLIDIFY');so.thickness=.08;o.data.materials.append(WALL);P(o)
    P(obj_cyl('vent',.17,.08,(sx*1.84,0,top+.42),rot=(0,math.pi/2,0),verts=16,mat=TRIM))
# chimney
P(obj_box('chimney',(.5,.5,1.6),(1.15,.55,3.2),bevel=.03,mat=STONE));P(obj_box('cap',(.62,.62,.1),(1.15,.55,4.02),bevel=.02,mat=DARK))
# door (front, -Y)
P(obj_box('doorframe',(1.12,.12,1.62),(0,-1.27,1.1),bevel=.02,mat=TRIM));P(obj_box('door',(.9,.1,1.44),(0,-1.31,1.03),bevel=.015,mat=DOOR))
P(obj_sphere('knob',.04,(.3,-1.38,1.0),mat=DARK))
P(obj_box('step',(1.3,.5,.18),(0,-1.55,.26),bevel=.03,mat=STONE))
glass=[]
for wx in(-1.15,1.15):
    P(obj_box('wframe',(.72,.1,.72),(wx,-1.27,1.42),bevel=.015,mat=TRIM));g=obj_box('glass',(.58,.04,.58),(wx,-1.33,1.42),bevel=0,mat=GLASS);glass.append(g)
    P(obj_box('mullion',(.05,.06,.6),(wx,-1.34,1.42),bevel=0,mat=TRIM));P(obj_box('mullion',(.6,.06,.05),(wx,-1.34,1.42),bevel=0,mat=TRIM))
    for sx in(-1,1):P(obj_box('shutter',(.3,.06,.78),(wx+sx*.53,-1.29,1.42),bevel=.015,mat=SHUT))
    P(obj_box('flowerbox',(.78,.22,.18),(wx,-1.38,.98),bevel=.02,mat=DOOR))
    for k in range(5):P(obj_sphere('leaf',.07,(wx-.3+k*.15,-1.39,1.1),mat=LEAF,scale=(1,1,.8)));P(obj_sphere('flower',.05,(wx-.27+k*.14,-1.42,1.17),mat=FLW))
for sx in(-1,1):
    P(obj_box('wframe',(.1,.62,.62),(sx*1.8,0,1.42),bevel=.015,mat=TRIM));glass.append(obj_box('glass',(.04,.5,.5),(sx*1.86,0,1.42),bevel=0,mat=GLASS));P(obj_box('mullion',(.06,.05,.5),(sx*1.87,0,1.42),bevel=0,mat=TRIM));P(obj_box('mullion',(.06,.5,.05),(sx*1.87,0,1.42),bevel=0,mat=TRIM))
# back window
P(obj_box('wframe',(.62,.1,.62),(0,1.27,1.42),bevel=.015,mat=TRIM));glass.append(obj_box('glass',(.5,.04,.5),(0,1.33,1.42),bevel=0,mat=GLASS))

# ---------- join, unwrap, bake ----------
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.convert(target='MESH');bpy.ops.object.join();body=bpy.context.object;body.name='cottage'
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.008);bpy.ops.uv.pack_islands(margin=.004);bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.shade_auto_smooth() if hasattr(bpy.ops.object,'shade_auto_smooth') else None
imgs={}
for nm,cs in(('base','sRGB'),('nrm','Non-Color'),('rgh','Non-Color')):
    im=bpy.data.images.new('cottage_'+nm,RES,RES);im.colorspace_settings.name=cs;imgs[nm]=im
mats=[s.material for s in body.material_slots]
def set_target(im):
    for m in mats:
        N=m.node_tree.nodes;t=N.get('BAKE') or N.new('ShaderNodeTexImage');t.name='BAKE';t.image=im;N.active=t
bk=sc.render.bake;bk.margin=12;bpy.ops.object.select_all(action='DESELECT');body.select_set(True);bpy.context.view_layer.objects.active=body
set_target(imgs['base']);bk.use_pass_direct=False;bk.use_pass_indirect=False;bk.use_pass_color=True;bpy.ops.object.bake(type='DIFFUSE')
set_target(imgs['nrm']);bpy.ops.object.bake(type='NORMAL')
set_target(imgs['rgh']);sc.cycles.samples=8;bpy.ops.object.bake(type='ROUGHNESS')
# ---------- clean glTF materials sharing one atlas ----------
for m in mats:
    nt=m.node_tree;keep=nt.nodes['Principled BSDF'];out=nt.nodes['Material Output']
    for n in list(nt.nodes):
        if n not in(keep,out):nt.nodes.remove(n)
    L=nt.links;tb=nt.nodes.new('ShaderNodeTexImage');tb.image=imgs['base'];L.new(tb.outputs['Color'],keep.inputs['Base Color'])
    tr=nt.nodes.new('ShaderNodeTexImage');tr.image=imgs['rgh'];L.new(tr.outputs['Color'],keep.inputs['Roughness'])
    tn=nt.nodes.new('ShaderNodeTexImage');tn.image=imgs['nrm'];nm=nt.nodes.new('ShaderNodeNormalMap');L.new(tn.outputs['Color'],nm.inputs['Color']);L.new(nm.outputs['Normal'],keep.inputs['Normal'])
    keep.inputs['Metallic'].default_value=0
for im in imgs.values():im.filepath_raw='/home/claude/blend/'+im.name+'.png';im.file_format='PNG';im.save()
bpy.ops.object.select_all(action='DESELECT');body.select_set(True)
for g in glass:g.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_image_format='WEBP',export_image_quality=88)
print('COTTAGE OK',round(time.time()-T0,1),'s', 'tris', sum(len(p.vertices)-2 for p in body.data.polygons))
