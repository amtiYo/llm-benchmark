"""Headless CPU study of the staged tide-line vegetation with game textures.

Examples from the project root
    .venv/bin/python -B Tools/Nature/coastal_preview.py mud1 knee breaker
    .venv/bin/python -B Tools/Nature/coastal_preview.py grove strand
"""
from pathlib import Path
import math
import os
import struct
import subprocess
import sys

TOOLS = Path(__file__).resolve().parents[1]
CACHE = TOOLS.parent/'Saved'/'Tests'/'Coastal'
BLENDER = '/Applications/Blender.app/Contents/MacOS/Blender'
VIEWS = {}


def plant(kind, variant, detail=0, x=0., y=0., z=0., yaw=0., scale=1.):
    prefix = 'wild_coast' if kind=='wood' else 'leaf_coast'
    stem = f'{prefix}{kind}{variant}' + (f'_lod{detail}' if detail else '')
    return [stem,x,y,z,yaw,scale]


def view(name, eye, target, fov, *plants):
    VIEWS[name]=(eye,target,fov,plants)


for i in range(2):
    view(f'mud{i}', (1.,-11.,2.15),(.47,.0,2.50),54.,plant('mangrove',i))
    view(f'hala{i}', (-1.,-10.4,1.91),(.81,.0,2.45),54.,plant('pandanus',i))
    view(f'wood{i}', (2.43,-5.27,1.54),(.0,.0,.41),56.,plant('wood',i))
    view(f'split{i}', (-2.87,-1.36,.74),(-.98,.0,.39),62.,plant('wood',i))
for i in range(3):
    view(f'sand{i}', (.15,-2.36,.61),(.01,.0,.29),63.,plant('dune',i))
for i in range(4):
    view(f'm{i}', (-6.2,-11.3,1.7),(.41,.0,2.49),46.,plant('mangrove',0,i))
    view(f'p{i}', (-6.2,-11.3,1.7),(.87,.0,2.56),46.,plant('pandanus',1,i))
    if i<3:
        view(f'd{i}', (.13,-3.3,.57),(.02,.0,.23),48.,plant('dune',1,i))
        view(f'g{i}', (.13,-3.3,.57),(.02,.0,.30),48.,plant('dune',0,i))
        view(f'w{i}', (1.7,-6.8,1.76),(.01,.0,.33),49.,plant('wood',0,i))
view('knee', (-1.9,-2.38,.73),(.15,.16,1.13),86.,plant('mangrove',0))
view('breaker', (3.45,-2.6,1.53),(1.2,-.11,1.85),79.,plant('mangrove',1))
view('treetop', (1.9,1.07,11.4),(.1,.0,2.38),79.,plant('mangrove',1))
view('trunk', (.44,-3.67,1.43),(.0,.0,1.73),81.,plant('pandanus',0))
view('rosette', (2.,-3.1,2.93),(1.,.0,2.94),76.,plant('pandanus',1))
view('fruit', (.41,-3.32,1.89),(.26,-.64,2.71),62.,plant('pandanus',0))
view('funnel', (.24,-.82,.47),(.03,.0,.1),71.,plant('dune',1))
view('tangle', (2.721,-1.37,.91),(1.286,-.127,.46),78.,plant('wood',0))
view('twigs', (-.38,-2.36,1.39),(.573,.044,.476),68.,plant('wood',1))
view('grove', (2.24,-9.6,1.22),(.26,1.03,1.89),76.,
     plant('mangrove',1,x=2.78,y=.41,z=-.12,yaw=-19.),
     plant('mangrove',0,x=-2.46,y=1.04,z=-.07,yaw=33.,scale=.83),
     plant('mangrove',0,x=1.31,y=4.97,yaw=11.,scale=1.11),
     plant('mangrove',1,x=-4.5,y=5.1,yaw=138.),
     plant('mangrove',1,x=5.4,y=6.26,yaw=-49.),
     plant('pandanus',0,x=-6.1,y=4.22,yaw=-26.,scale=1.24),
     plant('wood',1,x=-.48,y=-1.24,yaw=-23.,scale=.83))
view('strand', (3.,-6.,1.61),(.15,1.,1.41),83.,
     plant('pandanus',1,x=2.34,y=1.7,yaw=22.),
     plant('pandanus',0,x=-1.18,y=3.12,yaw=11.,scale=1.21),
     plant('pandanus',0,x=5.93,y=4.62,yaw=-13.,scale=.78),
     plant('wood',0,x=-.27,y=-.71,yaw=-24.),
     plant('wood',1,x=3.87,y=1.01,yaw=11.,scale=.87),
     *(plant('dune',i%3,x=-4.3+.89*i,y=.28+math.sin(i*1.35)*.67,yaw=i*83.,scale=.88+.16*(i%3))
       for i in range(10)))

if '--' not in sys.argv:
    CACHE.mkdir(parents=True,exist_ok=True)
    env = dict(os.environ, TMPDIR=str(CACHE), BLENDER_USER_CONFIG=str(CACHE/'Blender'),
               BLENDER_USER_SCRIPTS=str(CACHE/'Scripts'), PYTHONDONTWRITEBYTECODE='1')
    log = CACHE/'preview.log'
    with log.open('wb') as file:
        code = subprocess.call([BLENDER,'-b','-t',os.environ.get('THREADS','3'),
                                '--factory-startup','--python-exit-code','1',
                                '-P',str(Path(__file__).resolve()),'--',*sys.argv[1:]],env=env,
                               stdout=file,stderr=subprocess.STDOUT)
    if code:
        print(log.read_text()[-1600:])
    raise SystemExit(code)

import numpy as np
import bpy
import mathutils

views = sys.argv[sys.argv.index('--')+1:] or ('grove','strand')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine='CYCLES'
small = all(len(v)<3 for v in views)
sc.cycles.samples=int(os.environ.get('SAMPLES',3 if small else 4))
sc.cycles.device='CPU'
sc.cycles.use_denoising=True
sc.cycles.max_bounces=2
sc.cycles.diffuse_bounces=1
sc.cycles.glossy_bounces=1
sc.cycles.transparent_max_bounces=22
sc.render.resolution_percentage=int(os.environ.get('RES',46 if small else 76))
sc.render.resolution_x=1152
sc.render.resolution_y=832
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=.42
sc.world=bpy.data.worlds.new('Trade winds')
sc.world.use_nodes=True
world=sc.world.node_tree
nodes=world.nodes
bg=nodes.get('Background')
bg.inputs[0].default_value=(.51,.72,.95,1.)
bg.inputs[1].default_value=.82
norm=nodes.new('ShaderNodeTexCoord')
split=nodes.new('ShaderNodeSeparateXYZ')
ramp=nodes.new('ShaderNodeValToRGB')
r=ramp.color_ramp
r.elements[0].color=(.56,.80,1.,1.)
r.elements[1].color=(.064,.13,.048,1.)
for f,c in [(0.29,(.74,.94,1.23)),(.47,(1.1,1.31,1.53)),(.519,(.54,.72,.78))]:
    r.elements.new(f).color=(*c,1.)
bias=nodes.new('ShaderNodeMath')
bias.operation='MULTIPLY_ADD'
bias.inputs[1].default_value=.5
bias.inputs[2].default_value=.5
world.links.new(norm.outputs['Normal'],split.inputs[0])
world.links.new(split.outputs[2],bias.inputs[0])
world.links.new(bias.outputs[0],ramp.inputs[0])
world.links.new(ramp.outputs[0],bg.inputs[0])


def linear(rgb):
    return np.where(rgb>.04045, ((rgb+.055)/1.055)**2.4,rgb/12.92)


def load_texture(name):
    data=(TOOLS/'Surfaces'/'Generated'/(name+'.bin')).read_bytes()
    w,h=struct.unpack_from('<II',data)
    a=np.frombuffer(data,dtype='u1',offset=8).reshape((h,w,4))[:,:,[2,1,0,3]].astype(np.float32)/255
    return a


def texture(nodes,values,name):
    h,w,_=values.shape
    image=bpy.data.images.new(name,w,h,alpha=True,float_buffer=True)
    image.colorspace_settings.name='Non-Color'
    image.alpha_mode='CHANNEL_PACKED'
    image.pixels.foreach_set(np.ascontiguousarray(values,dtype=np.float32).ravel())
    image.update()
    tex=nodes.new('ShaderNodeTexImage')
    tex.image=image
    return tex


def shader(mode):
    # Approximate the game material in linear working colour. Backlighting on
    # individual solid blades is deliberately lower than on masked leaves.
    mat=bpy.data.materials.new(mode)
    mat.use_nodes=True
    nd=mat.node_tree.nodes
    link=mat.node_tree.links.new
    bs=nd['Principled BSDF']
    bs.inputs['Roughness'].default_value=.82
    bs.inputs['Specular IOR Level'].default_value=.052 if mode=='blade' else .19
    tint=nd.new('ShaderNodeAttribute')
    tint.attribute_name='leafColor'
    output=tint.outputs['Color']
    if mode in ('bark','drift','heart'):
        values=load_texture('T_Detail')[:512,1024:1536] if mode=='heart' else load_texture('T_Bark')
        xy=(values[:,:,:2]-.5)*(1.24 if mode=='bark' else 2.)
        z=np.ones_like(values[:,:,2:3])
        normal=np.concatenate((xy,z),axis=-1)
        normal=normal/np.linalg.norm(normal,axis=-1,keepdims=True)
        detail=texture(nd,np.concatenate((.5+.5*normal,z),axis=-1),'Ridges')
        slot=nd.new('ShaderNodeNormalMap')
        link(detail.outputs['Color'],slot.inputs['Color'])
        link(slot.outputs['Normal'],bs.inputs['Normal'])
        if mode=='bark':
            values[:,:,:3]=np.clip(.24+1.6*values[:,:,2:3],.24,1.85)
        else:
            values[:,:,:3]=np.clip(.025+1.95*values[:,:,2:3],.025,1.97)
        values[:,:,3]=1.
        albedo=texture(nd,values,'Wood grain')
    elif mode=='leaves':
        values=load_texture('T_Leaves')
        values[:,:,:3]=linear(values[:,:,:3])
        albedo=texture(nd,values,'Leaf atlas')
        test=nd.new('ShaderNodeMath')
        test.operation='GREATER_THAN'
        test.inputs[1].default_value=.333
        link(albedo.outputs['Alpha'],test.inputs[0])
    if mode!='blade':
        blend=nd.new('ShaderNodeMixRGB')
        blend.blend_type='MULTIPLY'
        blend.inputs[0].default_value=1.
        link(output,blend.inputs[1])
        link(albedo.outputs['Color'],blend.inputs[2])
        output=blend.outputs[0]
    link(output,bs.inputs['Base Color'])
    if mode in ('leaves','blade'):
        link(output,bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=.104 if mode=='blade' else .081
        through=nd.new('ShaderNodeMixRGB')
        through.blend_type='MULTIPLY'
        through.inputs[0].default_value=1.
        through.inputs[2].default_value=(.59,.68,.39,1.) if mode=='leaves' else (.21,.24,.14,1.)
        link(output,through.inputs[1])
        translucent=nd.new('ShaderNodeBsdfTranslucent')
        link(through.outputs[0],translucent.inputs['Color'])
        add=nd.new('ShaderNodeAddShader')
        link(bs.outputs[0],add.inputs[0])
        link(translucent.outputs[0],add.inputs[1])
        if mode=='leaves':
            opacity=nd.new('ShaderNodeMixShader')
            link(test.outputs[0],opacity.inputs[0])
            link(nd.new('ShaderNodeBsdfTransparent').outputs[0],opacity.inputs[1])
            link(add.outputs[0],opacity.inputs[2])
            link(opacity.outputs[0],nd['Material Output'].inputs[0])
        else:
            link(add.outputs[0],nd['Material Output'].inputs[0])
    return mat


material=[shader(x) for x in ('bark','leaves','blade','drift','heart')]


def instance(name):
    src=CACHE/(name+'.rip')
    if not src.is_file():
        src=TOOLS.parent/'Content'/'Forge'/(name+'.rip')
    raw=src.read_bytes()
    _,nv,nt=struct.unpack_from('<4sII',raw)
    a=np.frombuffer(raw,dtype=[('v','<12f'),('c','4B')],count=nv,offset=12)
    tri=np.frombuffer(raw,dtype='<u4',offset=12+nv*52).reshape((-1,3))[:,::-1]
    xyz=a['v'][:,:3].copy()
    norm=a['v'][:,3:6].copy()
    xyz[:,1]*=-1
    norm[:,1]*=-1
    uv=a['v'][:,6:8].copy()
    kind=a['v'][:,11].astype(int)

    categories=np.where(kind<0,0,np.where(kind>=8,2,1))
    color=linear(a['c'][:,:3].astype(float)/255.)
    if name.startswith('wild_'):
        categories=np.where(kind<8,4,3)
    else:
        mask=categories==1
        uv[mask]=(uv[mask]+np.stack((kind[mask]%4,kind[mask]//4),axis=1))*[.25,.5]
        color*=(.79+.23*color[:,1:2])
        color[categories==0]*=(.94,.94,.87)
        color[categories!=0]*=(.71,.81,.74)
        color[(categories==2)|(kind==4)]*=(.69,.78,.85)
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(xyz.tolist(),[],tri.tolist())
    mesh.shade_smooth()
    mesh.normals_split_custom_set_from_vertices(norm.tolist())
    for slot in material:
        mesh.materials.append(slot)
    indices=categories[tri[:,0]].astype(np.int32)
    mesh.polygons.foreach_set('material_index',indices)
    idx=mesh.uv_layers.new(name='Leaves')
    idx.data.foreach_set('uv',np.ascontiguousarray(uv[tri],dtype=np.float32).ravel())
    tint=mesh.color_attributes.new(name='leafColor',type='FLOAT_COLOR',domain='POINT')
    tint.data.foreach_set('color',np.column_stack((color,np.ones(nv))).astype(np.float32).ravel())
    mesh.update()
    return mesh


def vec(x):
    return mathutils.Vector((x[0],-x[1],x[2]))


ground=bpy.data.materials.new('Silt')
ground.use_nodes=True
nd=ground.node_tree.nodes
bs=nd['Principled BSDF']
tex=nd.new('ShaderNodeTexNoise')
tex.inputs['Scale'].default_value=.83
tex.inputs['Detail'].default_value=3.
tex.inputs['Roughness'].default_value=.72
ramp=nd.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position=.28
ramp.color_ramp.elements[0].color=(.17,.13,.087,1.)
ramp.color_ramp.elements[1].position=.72
ramp.color_ramp.elements[1].color=(.61,.51,.36,1.)
ground.node_tree.links.new(nd.new('ShaderNodeTexCoord').outputs['Object'],tex.inputs['Vector'])
ground.node_tree.links.new(tex.outputs[0],ramp.inputs[0])
ground.node_tree.links.new(ramp.outputs[0],bs.inputs['Base Color'])
bs.inputs['Roughness'].default_value=.94
bpy.ops.mesh.primitive_plane_add(size=140,location=(0,0,0))
bpy.context.object.data.materials.append(ground)
light=bpy.data.lights.new('Sun','SUN')
light.energy=5.
light.angle=.056
light.color=(1.,.86,.68)
sun=bpy.data.objects.new('Sun',light)
sc.collection.objects.link(sun)
sun.rotation_euler=vec((.51,.51,-.85)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('Survey')
cam.sensor_fit='HORIZONTAL'
cam.clip_start=.025
cam.clip_end=800
eye=bpy.data.objects.new('Survey',cam)
sc.collection.objects.link(eye)
sc.camera=eye
cache={}
for name in views:
    source,target,angle,items=VIEWS[name]
    parts=[]
    for stem,x,y,z,yaw,scale in items:
        if stem not in cache:
            cache[stem]=instance(stem)
        tree=bpy.data.objects.new(stem,cache[stem])
        parts.append(tree)
        tree.location=vec((x,y,z))
        tree.rotation_euler.z=-math.radians(yaw)
        tree.scale=(scale,scale,scale)
        sc.collection.objects.link(tree)
    eye.location=vec(source)
    eye.rotation_euler=(vec(target)-vec(source)).to_track_quat('-Z','Y').to_euler()
    cam.angle=math.radians(angle)
    sc.render.filepath=str(CACHE/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    for tree in parts:
        bpy.data.objects.remove(tree,do_unlink=True)
