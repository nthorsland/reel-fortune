# Reel Fortune Blender kit: layered stylized-realistic materials, multi-object atlas bake, GLB export
import bpy, bmesh, math, random, time
from mathutils import Vector, Matrix

def reset(samples=12):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=samples;sc.unit_settings.system='METRIC'
    try:sc.cycles.use_denoising=False
    except Exception:pass
    return sc

# ---------------- node helpers ----------------
def new_mat(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;return m,nt.nodes,nt.links,nt.nodes['Principled BSDF']
def ramp(N,cols):
    r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements
    e[0].position=cols[0][0];e[0].color=cols[0][1];e[1].position=cols[-1][0];e[1].color=cols[-1][1]
    for p,c in cols[1:-1]:x=e.new(p);x.color=c
    return r
def mix(N,L,a,b,fac,mode='MIX'):
    m=N.new('ShaderNodeMix');m.data_type='RGBA';m.blend_type=mode
    if isinstance(fac,(float,int)):m.inputs['Factor'].default_value=fac
    else:L.new(fac,m.inputs['Factor'])
    for i,v in ((6,a),(7,b)):
        if isinstance(v,tuple):m.inputs[i].default_value=v
        else:L.new(v,m.inputs[i])
    return m.outputs[2]
def bw(N,L,sock):
    r=N.new('ShaderNodeRGBToBW');L.new(sock,r.inputs['Color']);return r.outputs['Val']
def scaled(N,L,sock,f):
    m=N.new('ShaderNodeMix');m.data_type='RGBA';m.blend_type='MULTIPLY';m.inputs['Factor'].default_value=1;L.new(sock,m.inputs[6]);m.inputs[7].default_value=(f,f,f,1);return bw(N,L,m.outputs[2])
def coord(N,kind='Object'):
    return N.new('ShaderNodeTexCoord').outputs[kind]
def noise(N,L,vec,scale,detail=4,rough=.55,dist=0):
    n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough;n.inputs['Distortion'].default_value=dist
    if vec is not None:L.new(vec,n.inputs['Vector'])
    return n
def voronoi(N,L,vec,scale,feature='F1'):
    v=N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=scale;v.feature=feature
    if vec is not None:L.new(vec,v.inputs['Vector'])
    return v
def up_mask(N,L,lo=.55,hi=.85):
    geo=N.new('ShaderNodeNewGeometry');sep=N.new('ShaderNodeSeparateXYZ');L.new(geo.outputs['Normal'],sep.inputs['Vector'])
    r=ramp(N,[(lo,(0,0,0,1)),(hi,(1,1,1,1))]);L.new(sep.outputs['Z'],r.inputs['Fac']);return r.outputs['Color']

def layers(N,L,col,bs,rough=.8,dirt=.45,wear=.3,moss=None,moss_amt=(.55,.85),bump=None,bump_str=.25,bump_dist=.02,ao_dist=.35,
           hmin=-.3,hmax=2.5,hdark=(.8,.8,.88,1),vary=.1,ao_col=(.3,.28,.45,1)):
    """Stack the shared weathering layers over a base color: cavity dirt, edge wear, broad variation, moss, height gradient."""
    ao=N.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=ao_dist;ao.samples=8
    aor=ramp(N,[(0,ao_col),(1,(1,1,1,1))]);L.new(ao.outputs['AO'],aor.inputs['Fac'])
    col=mix(N,L,col,aor.outputs['Color'],dirt,'MULTIPLY')
    if wear:
        geo=N.new('ShaderNodeNewGeometry');pr=ramp(N,[(.54,(0,0,0,1)),(.64,(1,1,1,1))]);L.new(geo.outputs['Pointiness'],pr.inputs['Fac'])
        col=mix(N,L,col,(1,.97,.92,1),scaled(N,L,pr.outputs['Color'],wear),'SCREEN')
    if vary:
        nz=noise(N,L,None,1.6,3);nr=ramp(N,[(.35,(1-vary,1-vary,1-vary,1)),(.65,(1+vary*.8,1+vary*.6,1+vary*.2,1))]);L.new(nz.outputs['Fac'],nr.inputs['Fac'])
        col=mix(N,L,col,nr.outputs['Color'],1.0,'MULTIPLY')
    if moss:
        um=up_mask(N,L,*moss_amt);mn=noise(N,L,None,6,6);mm=ramp(N,[(.45,(0,0,0,1)),(.6,(1,1,1,1))]);L.new(mn.outputs['Fac'],mm.inputs['Fac'])
        mk=mix(N,L,um,mm.outputs['Color'],1.0,'MULTIPLY');col=mix(N,L,col,moss,bw(N,L,mk),'MIX')
    if hdark:
        sz=N.new('ShaderNodeSeparateXYZ');L.new(coord(N),sz.inputs['Vector'])
        hr=ramp(N,[(0,hdark),(.6,(1,1,1,1))]);mp=N.new('ShaderNodeMapRange');mp.inputs['From Min'].default_value=hmin;mp.inputs['From Max'].default_value=hmax
        L.new(sz.outputs['Z'],mp.inputs['Value']);L.new(mp.outputs['Result'],hr.inputs['Fac'])
        col=mix(N,L,col,hr.outputs['Color'],1.0,'MULTIPLY')
    L.new(col,bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=rough
    if bump is not None:
        b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump_str;b.inputs['Distance'].default_value=bump_dist;L.new(bump,b.inputs['Height']);L.new(b.outputs['Normal'],bs.inputs['Normal'])

# ---------------- mesh helpers ----------------
def active():return bpy.context.object
def box(size,loc=(0,0,0),rot=(0,0,0),bevel=.02,mat=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot);o=active();o.scale=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bevel:m=o.modifiers.new('bev','BEVEL');m.width=bevel;m.segments=2;m.limit_method='ANGLE'
    if mat:o.data.materials.append(mat)
    return o
def cyl(r,depth,loc=(0,0,0),rot=(0,0,0),verts=12,mat=None,bevel=.01,r2=None):
    if r2 is None:bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=depth,vertices=verts,location=loc,rotation=rot)
    else:bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r2,depth=depth,vertices=verts,location=loc,rotation=rot)
    o=active()
    if bevel:m=o.modifiers.new('bev','BEVEL');m.width=bevel;m.segments=2;m.limit_method='ANGLE'
    if mat:o.data.materials.append(mat)
    return o
def blob(r,loc=(0,0,0),scale=(1,1,1),sub=2,disp=.25,dscale=1.2,seed=0,mat=None,smooth=True):
    """Noise-displaced icosphere: the base shape for foliage clumps, rocks and bushes."""
    bpy.ops.mesh.primitive_ico_sphere_add(radius=r,subdivisions=sub,location=loc);o=active();o.scale=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if disp:
        t=bpy.data.textures.new('n%d'%seed,'CLOUDS');t.noise_scale=dscale*r;t.noise_depth=2
        d=o.modifiers.new('disp','DISPLACE');d.texture=t;d.strength=disp*r;d.mid_level=.5;d.texture_coords='GLOBAL'
        o.location=(loc[0]+seed*13.7,loc[1]+seed*7.1,loc[2]);bpy.context.view_layer.update()
        bpy.ops.object.modifier_apply(modifier='disp');o.location=loc
    if smooth:bpy.ops.object.shade_smooth()
    if mat:o.data.materials.append(mat)
    return o
def skin_tree(points,edges,radii,mat=None,subsurf=1):
    """Organic trunk and branches from a vertex skeleton via the Skin modifier."""
    me=bpy.data.meshes.new('skel');me.from_pydata(points,edges,[]);o=bpy.data.objects.new('trunk',me);bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o;o.select_set(True)
    sk=o.modifiers.new('skin','SKIN');sk.use_smooth_shade=True
    for v,r in zip(o.data.skin_vertices[0].data,radii):v.radius=(r,r)
    o.data.skin_vertices[0].data[0].use_root=True
    if subsurf:s=o.modifiers.new('sub','SUBSURF');s.levels=subsurf;s.render_levels=subsurf
    bpy.ops.object.convert(target='MESH')
    if mat:o.data.materials.append(mat)
    return o
def join(objs,name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.convert(target='MESH');bpy.ops.object.join();o=active();o.name=name;o.data.name=name
    bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)  # the game reads raw geometry, so bake the active part's rotation in
    bpy.context.scene.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR');return o
def tri_count(o):return sum(len(p.vertices)-2 for p in o.data.polygons)

# ---------------- bake + export ----------------
def bake_export(objs,out,res=2048,name='kit',keep_mats=(),margin=4,pack_margin=.006,samples=12,log=print,pre_export=None,per_mat=False):
    """Pack every object's UVs into one atlas, bake color / normal / roughness from the layered materials,
    swap to one shared glTF material, export a GLB (objects keep their names)."""
    T=time.time();sc=bpy.context.scene;sc.cycles.samples=samples
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
        if not o.data.uv_layers:o.data.uv_layers.new(name='UVMap')
    bpy.context.view_layer.objects.active=objs[0]
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=pack_margin)
    bpy.ops.uv.pack_islands(margin=pack_margin,rotate=True);bpy.ops.object.mode_set(mode='OBJECT')
    log('uv packed',round(time.time()-T,1))
    imgs={}
    for nm,cs in(('base','sRGB'),('nrm','Non-Color'),('rgh','Non-Color')):
        im=bpy.data.images.new(name+'_'+nm,res,res);im.colorspace_settings.name=cs;imgs[nm]=im
    mats=list({s.material for o in objs for s in o.material_slots if s.material and s.material.name not in keep_mats})
    def target(im):
        for m in mats:
            N=m.node_tree.nodes;t=N.get('BAKE') or N.new('ShaderNodeTexImage');t.name='BAKE';t.image=im;N.active=t
    bk=sc.render.bake;bk.margin=margin;bk.use_clear=False
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    target(imgs['base']);bk.use_pass_direct=False;bk.use_pass_indirect=False;bk.use_pass_color=True;bpy.ops.object.bake(type='DIFFUSE');log('color',round(time.time()-T,1))
    sc.cycles.samples=4
    target(imgs['nrm']);bpy.ops.object.bake(type='NORMAL');log('normal',round(time.time()-T,1))
    target(imgs['rgh']);bpy.ops.object.bake(type='ROUGHNESS');log('rough',round(time.time()-T,1))
    if per_mat:
        # keep each material (by name, so the game can tint e.g. 'Roof'), all reading the one baked atlas
        for m in mats:
            nt=m.node_tree;bs=nt.nodes['Principled BSDF'];out_=nt.nodes['Material Output']
            for n in list(nt.nodes):
                if n not in(bs,out_):nt.nodes.remove(n)
            L=nt.links;tb=nt.nodes.new('ShaderNodeTexImage');tb.image=imgs['base'];L.new(tb.outputs['Color'],bs.inputs['Base Color'])
            tr=nt.nodes.new('ShaderNodeTexImage');tr.image=imgs['rgh'];L.new(tr.outputs['Color'],bs.inputs['Roughness'])
            tn=nt.nodes.new('ShaderNodeTexImage');tn.image=imgs['nrm'];nm=nt.nodes.new('ShaderNodeNormalMap');L.new(tn.outputs['Color'],nm.inputs['Color']);L.new(nm.outputs['Normal'],bs.inputs['Normal'])
            bs.inputs['Metallic'].default_value=0
        for im in imgs.values():im.filepath_raw='/home/claude/blend/'+im.name+'.png';im.file_format='PNG';im.save()
        if pre_export:pre_export()
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs:o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_image_format='WEBP',export_image_quality=86)
        log('exported',out,round(time.time()-T,1),'s');return
    K,N,L,bs=new_mat(name)
    tb=N.new('ShaderNodeTexImage');tb.image=imgs['base'];L.new(tb.outputs['Color'],bs.inputs['Base Color'])
    tr=N.new('ShaderNodeTexImage');tr.image=imgs['rgh'];L.new(tr.outputs['Color'],bs.inputs['Roughness'])
    tn=N.new('ShaderNodeTexImage');tn.image=imgs['nrm'];nm=N.new('ShaderNodeNormalMap');L.new(tn.outputs['Color'],nm.inputs['Color']);L.new(nm.outputs['Normal'],bs.inputs['Normal'])
    bs.inputs['Metallic'].default_value=0
    for o in objs:
        keep=[s.material for s in o.material_slots if s.material and s.material.name in keep_mats]
        idx=[0 if not(s.material and s.material.name in keep_mats) else 1+keep.index(s.material) for s in o.material_slots]
        for p in o.data.polygons:p.material_index=idx[p.material_index] if p.material_index<len(idx) else 0
        o.data.materials.clear();o.data.materials.append(K)
        for km in keep:o.data.materials.append(km)
    for im in imgs.values():im.filepath_raw='/home/claude/blend/'+im.name+'.png';im.file_format='PNG';im.save()
    if pre_export:pre_export()
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_image_format='WEBP',export_image_quality=86)
    log('exported',out,round(time.time()-T,1),'s')
