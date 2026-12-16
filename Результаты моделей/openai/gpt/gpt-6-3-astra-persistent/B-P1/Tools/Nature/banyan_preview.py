"""Blender inspection of the generated figs and the island leaf atlas.

Run the generator with --preview, then call this script with Python,
optionally specifying a subset of the camera names defined in VIEWS.
"""
from pathlib import Path
import math
import os
import struct
import subprocess
import sys

TOOLS = Path(__file__).resolve().parents[1]
CACHE = TOOLS.parent/'Saved'/'Tests'/'Suits'/'Banyan'
BLENDER = '/Applications/Blender.app/Contents/MacOS/Blender'
VIEWS = {
    # Variant, detail level, camera, target, horizontal angle
    'river': (0,0,(3.,-23.,2.7),(1.,0.,6.1),58.),
    'court': (1,0,(-9.,-21.,2.),(1.,0.,6.6),59.),
    'shade': (0,0,(4.25,-5.7,1.56),(.83,0.,2.98),79.),
    'roots': (0,0,(-3.71,1.48,1.15),(-.32,0.,1.62),69.),
    'gate': (1,0,(1.9,-6.02,1.69),(2.2,-.12,3.98),83.),
    'arch': (0,0,(7.,2.7,1.67),(2.34,-1.,4.9),85.),
    'fern': (1,0,(-1.6,2.,1.54),(-.17,.73,1.64),71.),
    'rear': (0,0,(-8.1,19.5,4.7),(1.,0.,5.8),63.),
    'crown': (1,0,(-9.,4.,22.),(1.,0.,7.6),78.),
    'bough': (0,0,(12.,-5.,6.),(7.,0.,6.5),74.),
}
for i in range(4):
    VIEWS[f'lod{i}'] = (0,i,(6.,-27.,4.),(1.,0.,6.1),57.)
    VIEWS[f'aloft{i}'] = (1,i,(16.,-11.,26.),(1.,0.,7.),57.)

if '--' not in sys.argv:
    CACHE.mkdir(parents=True,exist_ok=True)
    env = dict(os.environ, TMPDIR=str(CACHE), BLENDER_USER_CONFIG=str(CACHE/'Blender'),
               BLENDER_USER_SCRIPTS=str(CACHE/'Scripts'))
    log = CACHE/'preview.log'
    with log.open('wb') as file:
        code = subprocess.call([BLENDER,'-b','-t','3','--factory-startup','--python-exit-code','1',
                                '-P',str(Path(__file__).resolve()),'--',*sys.argv[1:]],env=env,
                               stdout=file,stderr=subprocess.STDOUT)
    if code:
        print(log.read_text()[-2500:])
    raise SystemExit(code)

import numpy as np
import bpy
import mathutils

views = sys.argv[sys.argv.index('--')+1:] or ('river','court','shade','gate')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine='CYCLES'
small = all(v.startswith(('lod','aloft')) for v in views)
sc.cycles.samples=3 if small else 6
sc.cycles.device='CPU'
sc.cycles.use_denoising=True
sc.cycles.max_bounces=2
sc.cycles.diffuse_bounces=1
sc.cycles.glossy_bounces=1
sc.cycles.transparent_max_bounces=22
sc.render.resolution_percentage=58 if small else 100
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


def shader(wood):
    mat=bpy.data.materials.new('Bark' if wood else 'Foliage')
    mat.use_nodes=True
    nd=mat.node_tree.nodes
    link=mat.node_tree.links.new
    bs=nd['Principled BSDF']
    bs.inputs['Roughness'].default_value=.8
    bs.inputs['Specular IOR Level'].default_value=.19
    if wood:
        values=load_texture('T_Bark')
        xy=(values[:,:,:2]-.5)*1.24
        z=np.ones_like(values[:,:,2:3])
        normal=np.concatenate((xy,z),axis=-1)
        normal=normal/np.linalg.norm(normal,axis=-1,keepdims=True)
        detail=texture(nd,np.concatenate((.5+.5*normal,z),axis=-1),'Ridges')
        slot=nd.new('ShaderNodeNormalMap')
        link(detail.outputs['Color'],slot.inputs['Color'])
        link(slot.outputs['Normal'],bs.inputs['Normal'])
        values[:,:,:3]=np.clip(.24+1.6*values[:,:,2:3],.24,1.85)
        values[:,:,3]=1.
        albedo=texture(nd,values,'Bark')
    else:
        values=load_texture('T_Leaves')
        values[:,:,:3]=linear(values[:,:,:3])
        albedo=texture(nd,values,'Leaf atlas')
        test=nd.new('ShaderNodeMath')
        test.operation='GREATER_THAN'
        test.inputs[1].default_value=.333
        link(albedo.outputs['Alpha'],test.inputs[0])
    tint=nd.new('ShaderNodeAttribute')
    tint.attribute_name='leafColor'
    blend=nd.new('ShaderNodeMixRGB')
    blend.blend_type='MULTIPLY'
    blend.inputs[0].default_value=1.
    link(tint.outputs['Color'],blend.inputs[1])
    link(albedo.outputs['Color'],blend.inputs[2])
    link(blend.outputs[0],bs.inputs['Base Color'])
    if not wood:
        link(blend.outputs[0],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=.081
        through=nd.new('ShaderNodeMixRGB')
        through.blend_type='MULTIPLY'
        through.inputs[0].default_value=1.
        through.inputs[2].default_value=(.59,.68,.39,1.)
        link(blend.outputs[0],through.inputs[1])
        translucent=nd.new('ShaderNodeBsdfTranslucent')
        link(through.outputs[0],translucent.inputs['Color'])
        add=nd.new('ShaderNodeAddShader')
        link(bs.outputs[0],add.inputs[0])
        link(translucent.outputs[0],add.inputs[1])
        opacity=nd.new('ShaderNodeMixShader')
        link(test.outputs[0],opacity.inputs[0])
        link(nd.new('ShaderNodeBsdfTransparent').outputs[0],opacity.inputs[1])
        link(add.outputs[0],opacity.inputs[2])
        link(opacity.outputs[0],nd['Material Output'].inputs[0])
    return mat


material=[shader(True),shader(False)]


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
    wood=kind<0
    uv[~wood]=(uv[~wood]+np.stack((kind[~wood]%4,kind[~wood]//4),axis=1))*[.25,.5]
    color=linear(a['c'][:,:3].astype(float)/255.)
    color*=(.79+.23*color[:,1:2])
    color[wood]*=(.94,.94,.87)
    color[~wood]*=(.71,.81,.74)
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(xyz.tolist(),[],tri.tolist())
    mesh.shade_smooth()
    mesh.normals_split_custom_set_from_vertices(norm.tolist())
    for slot in material:
        mesh.materials.append(slot)
    indices=(~wood[tri[:,0]]).astype(np.int32)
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
ramp.color_ramp.elements[0].color=(.087,.110,.051,1.)
ramp.color_ramp.elements[1].position=.72
ramp.color_ramp.elements[1].color=(.31,.27,.15,1.)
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
tree=None
previous=None
for name in views:
    key,lod,source,target,angle=VIEWS[name]
    if (key,lod)!=previous:
        if tree is not None:
            mesh=tree.data
            bpy.data.objects.remove(tree,do_unlink=True)
            bpy.data.meshes.remove(mesh)
        figure=f'leaf_banyan{key}'+(f'_lod{lod}' if lod else '')
        tree=bpy.data.objects.new(figure,instance(figure))
        sc.collection.objects.link(tree)
        previous=key,lod
    eye.location=vec(source)
    eye.rotation_euler=(vec(target)-vec(source)).to_track_quat('-Z','Y').to_euler()
    cam.angle=math.radians(angle)
    sc.render.filepath=str(CACHE/(name+'.png'))
    bpy.ops.render.render(write_still=True)
