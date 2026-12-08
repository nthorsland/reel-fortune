# Villager remodel (polish 14): every villager's own procedural body, joint by joint, re-sculpted in Blender.
# Input folk_dump.json (from tools/test folkdump.js): per villager, per joint group, triangle soup + colours in group space.
# Each piece is voxel-remeshed into one soft solid (no more stacked primitives), smoothed, decimated, then gets its colours back
# from the nearest original surface and a baked ambient-occlusion pass multiplied in. Output: one mesh per villager joint,
# named <key>_<joint>, vertex coloured, same pivots, so the game's walk and talk animations drive them unchanged.
import sys, json, math
sys.path.insert(0,'/home/claude/blend')
import bpy, bmesh, mathutils
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/claude/blend/folk_npc.glb'
ONLY=args[1].split(',') if len(args)>1 and args[1] else None
D=json.load(open('/home/claude/blend/folk_dump.json'))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.device='CPU'
VOX={'head':.0062,'core':.0085}
TARGET={'head':1100,'core':1000}
def g2b(x,y,z):return (x,-z,y)
def soup(G,name):
    bm=bmesh.new();p=G['p'];c=G['c'];cols=[]
    for t in range(len(p)//9):
        vs=[bm.verts.new(g2b(p[t*9+k*3],p[t*9+k*3+1],p[t*9+k*3+2])) for k in range(3)]
        try:f=bm.faces.new(vs)
        except ValueError:continue
        cols.append(tuple(c[t*9:t*9+3]) if c else (1,1,1))
    bm.faces.ensure_lookup_table()
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);return o,cols
def sel(o):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def piece(id,jn,G):
    src,cols=soup(G,'src')
    # thin face planes (stripes, tongues, brims) need a little body before remeshing
    o=src.copy();o.data=src.data.copy();sc.collection.objects.link(o);sel(o)
    so=o.modifiers.new('s','SOLIDIFY');so.thickness=.006;so.offset=0
    rm=o.modifiers.new('r','REMESH');rm.mode='VOXEL';rm.voxel_size=VOX.get(jn,.0075);rm.adaptivity=0
    for m in('s','r'):bpy.ops.object.modifier_apply(modifier=m)
    sm=o.modifiers.new('c','CORRECTIVE_SMOOTH');sm.iterations=6;sm.factor=.5;sm.use_only_smooth=True;bpy.ops.object.modifier_apply(modifier='c')
    tgt=TARGET.get(jn,300);n=len(o.data.polygons)
    if n>tgt:
        dc=o.modifiers.new('d','DECIMATE');dc.ratio=max(.02,tgt/n);bpy.ops.object.modifier_apply(modifier='d')
    bpy.ops.object.shade_smooth()
    # colours back from the original parts
    bvh=BVHTree.FromObject(src,bpy.context.evaluated_depsgraph_get())
    ca=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for v in o.data.vertices:
        loc,nor,fi,d=bvh.find_nearest(v.co)
        c=cols[fi] if fi is not None and fi<len(cols) else (1,1,1)
        ca.data[v.index].color=(c[0],c[1],c[2],1)
    bpy.data.objects.remove(src,do_unlink=True)
    o.name=o.data.name='%s_%s'%(id,jn);return o
def piece2(id,jn,G):
    src,cols=soup(G,'src_'+jn)
    ca=src.data.color_attributes.new('Col','FLOAT_COLOR','CORNER')
    for pi,pg in enumerate(src.data.polygons):
        c=cols[pi]
        for li in pg.loop_indices:ca.data[li].color=(c[0],c[1],c[2],1)
    o=src.copy();o.data=src.data.copy();sc.collection.objects.link(o);sel(o)
    so=o.modifiers.new('s','SOLIDIFY');so.thickness=.006;so.offset=0
    rm=o.modifiers.new('r','REMESH');rm.mode='VOXEL';rm.voxel_size=VOX.get(jn,.0075);rm.adaptivity=0
    for m in('s','r'):bpy.ops.object.modifier_apply(modifier=m)
    sm=o.modifiers.new('c','CORRECTIVE_SMOOTH');sm.iterations=6;sm.factor=.5;sm.use_only_smooth=True;bpy.ops.object.modifier_apply(modifier='c')
    tgt=TARGET.get(jn,300);n=len(o.data.polygons)
    if n>tgt:
        dc=o.modifiers.new('d','DECIMATE');dc.ratio=max(.02,tgt/n);bpy.ops.object.modifier_apply(modifier='d')
    for a in list(o.data.color_attributes):o.data.color_attributes.remove(a)
    bpy.ops.object.shade_smooth();o.data.materials.clear()
    o.name=o.data.name='%s_%s'%(id,jn);return src,o
PAR={'core':None,'legL':None,'legR':None,'armL':None,'armR':None,'head':None,'knL':'legL','knR':'legR','elL':'armL','elR':'armR'}
def world_off(G,jn):
    p=G[jn]['pos'];q=[p[0],p[1],p[2]]
    if PAR[jn]:pp=G[PAR[jn]]['pos'];q=[q[0]+pp[0],q[1]+pp[1],q[2]+pp[2]]
    return q
# ---- one shared atlas for every villager: colours baked from the original parts, AO multiplied in ----
RES=int(args[2]) if len(args)>2 else 2048
def emat(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;[N.remove(n) for n in list(N)]
    o=N.new('ShaderNodeOutputMaterial');e=N.new('ShaderNodeEmission');va=N.new('ShaderNodeVertexColor');va.layer_name='Col'
    L.new(va.outputs['Color'],e.inputs['Color']);L.new(e.outputs['Emission'],o.inputs['Surface']);return m
SRCM=emat('Src')
IMC=bpy.data.images.new('folk_c',RES,RES,float_buffer=True);IMC.colorspace_settings.name='Non-Color'
IMA=bpy.data.images.new('folk_ao',RES,RES,float_buffer=True);IMA.colorspace_settings.name='Non-Color'
LOWM=bpy.data.materials.new('Folk');LOWM.use_nodes=True;N=LOWM.node_tree.nodes;L=LOWM.node_tree.links
bs=N['Principled BSDF'];TX=N.new('ShaderNodeTexImage');TX.image=IMC;L.new(TX.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.85
out=[];pairs=[];vi=0
for id,V in D.items():
    if ONLY and id not in ONLY:continue
    key=V['key'];G=V['G'];base=(vi*1.6,0,0);vi+=1
    for jn,g in G.items():
        if not g:continue
        src,lo=piece2(key,jn,g)
        s=g['sc'];off=world_off(G,jn);w=g2b(*off)
        for o in(src,lo):o.scale=(s,s,s);o.location=(w[0]+base[0],w[1],w[2])
        lo.data.materials.append(LOWM);src.data.materials.append(SRCM);out.append(lo);pairs.append((src,lo))
        print(id,jn,len(lo.data.polygons),flush=True)
# UVs: every low piece packed into the one atlas
bpy.ops.object.select_all(action='DESELECT')
for o in out:o.select_set(True)
bpy.context.view_layer.objects.active=out[0];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.004,scale_to_bounds=False)
bpy.ops.uv.pack_islands(margin=.003,rotate=True)
bpy.ops.object.mode_set(mode='OBJECT')
bk=sc.render.bake;bk.margin=6;bk.use_clear=False
for o in out:TX.image=IMC
# colours: each piece from its own source
sc.cycles.samples=1
for src,lo in pairs:
    bpy.ops.object.select_all(action='DESELECT');src.select_set(True);lo.select_set(True);bpy.context.view_layer.objects.active=lo
    bk.use_selected_to_active=True;bk.cage_extrusion=.02;bk.max_ray_distance=.05;bk.target='IMAGE_TEXTURES'
    bpy.ops.object.bake(type='EMIT')
print('colour baked',flush=True)
# hide sources, bake AO on the assembled villagers
for src,lo in pairs:src.hide_render=True
TX.image=IMA;sc.cycles.samples=32;bk.use_selected_to_active=False
bpy.ops.object.select_all(action='DESELECT')
for o in out:o.select_set(True)
bpy.context.view_layer.objects.active=out[0]
bpy.ops.object.bake(type='AO')
print('ao baked',flush=True)
import numpy as np
c=np.array(IMC.pixels[:]).reshape(-1,4);a=np.array(IMA.pixels[:]).reshape(-1,4)
k=.5+.5*a[:,:1];c[:,:3]*=k;c[:,3]=1
IMG=bpy.data.images.new('folk_atlas',RES,RES);IMG.colorspace_settings.name='Non-Color';IMG.pixels[:]=c.ravel()
IMG.filepath_raw='/tmp/folk_atlas.png';IMG.file_format='PNG';IMG.save()
TX.image=IMG
for src,lo in pairs:bpy.data.objects.remove(src,do_unlink=True)
for o in out:o.location=(0,0,0);o.scale=(1,1,1)
bpy.ops.object.select_all(action='DESELECT')
for o in out:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_image_format='WEBP',export_image_quality=88)
print('FOLK OK',len(out),'pieces',sum(len(o.data.polygons) for o in out),'tris')
