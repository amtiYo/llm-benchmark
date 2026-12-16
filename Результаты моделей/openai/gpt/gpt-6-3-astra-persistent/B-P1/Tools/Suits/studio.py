"""Blender background preview, reading only geometry made for this game.

  Blender -t 3 -b -P Tools/Suits/studio.py -- saved_scene.json
"""
import sys
import json
from pathlib import Path
import math
import struct
import numpy as np
import bpy
import mathutils

file = Path(sys.argv[sys.argv.index('--')+1]).resolve()
recipe = json.loads(file.read_text())
assets = file.parent.parent.parent.parent / 'Content' / 'Forge'
if 'staging' in recipe:
    assets = Path(__file__).resolve().parents[2] / 'Content' / 'Forge'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=recipe.get('samples',5)
sc.cycles.use_denoising=True
sc.cycles.device='CPU'
sc.cycles.max_bounces=2
sc.cycles.diffuse_bounces=1
sc.cycles.glossy_bounces=1
sc.render.resolution_percentage=100
sc.render.resolution_x=recipe.get('size',[1280,720])[0]
sc.render.resolution_y=recipe.get('size',[1280,720])[1]
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=recipe.get('exposure',0.)
sc.world = bpy.data.worlds.new('Deck')
sc.world.use_nodes=True
nodes=sc.world.node_tree.nodes
links=sc.world.node_tree.links
nodes.clear()
def new(t): return nodes.new(t)
background = new('ShaderNodeBackground')
background.inputs[1].default_value=.9
output = new('ShaderNodeOutputWorld')
links.new(background.outputs[0],output.inputs[0])
normalize = new('ShaderNodeTexCoord')
split = new('ShaderNodeSeparateXYZ')
links.new(normalize.outputs['Normal'],split.inputs[0])
ramp = new('ShaderNodeValToRGB')
r=ramp.color_ramp
r.elements[0].color=(.055,.085,.139,1.)
r.elements[1].color=(.073,.089,.104,1.)
for f,c in [(.21,(.11,.26,.38)),(.45,(.52,.68,.77)),(.48,(.85,.89,.93)),(.53,(.23,.29,.26)),(.67,(.14,.20,.18))]:
    r.elements.new(f).color=(*c,1.)
offset = new('ShaderNodeMath')
offset.operation='MULTIPLY_ADD'
offset.inputs[1].default_value=.5
offset.inputs[2].default_value=.5
links.new(split.outputs[2], offset.inputs[0])
links.new(offset.outputs[0], ramp.inputs[0])
links.new(ramp.outputs[0],background.inputs[0])

def light(loc, power, size, color, kind='AREA'):
    light = bpy.data.lights.new('Light',kind)
    obj=bpy.data.objects.new('Light',light)
    sc.collection.objects.link(obj)
    obj.location=loc
    obj.rotation_euler=mathutils.Vector([-x for x in loc]).to_track_quat('-Z','Y').to_euler()
    light.energy=power
    light.color=color
    if kind=='AREA': light.size=size
    else: light.angle=size

light((-.5,.62,.94),3.7,.09,(1.,.84,.68),'SUN')
light((1.,-.7,1.3),45,1.7,(.61,.80,1.))
light((-.7,.14,1.4),25,2.4,(1.,.95,.86))
light((.2,.7,-.36),8,2,(.70,.84,1.))

cam=bpy.data.cameras.new('Preview')
cam.clip_start=.016
cam.clip_end=1000
cam.sensor_fit='HORIZONTAL'
cam_obj=bpy.data.objects.new('Preview',cam)
sc.collection.objects.link(cam_obj)
sc.camera=cam_obj

def to_linear(rgb):
    return np.where(rgb>.04045, ((rgb+.055)/1.055)**2.4,rgb/12.92)

def details(mat,bs):
    """Match the atlas cells and surfacing of Shell.usf in studio close-ups."""
    atlas=Path(__file__).resolve().parents[1]/'Surfaces'/'Generated'/'T_Detail.bin'
    if not atlas.exists():return
    raw=atlas.read_bytes()
    w,h=struct.unpack_from('<II',raw)
    rgba=np.frombuffer(raw,'u1',offset=8).reshape((h,w,4))[:,:,[2,1,0,3]].astype(np.float32)/255.
    chart=bpy.data.images.new('Seals, paint and textile',width=w,height=h,float_buffer=True)
    chart.colorspace_settings.name='Non-Color'
    chart.alpha_mode='CHANNEL_PACKED'
    chart.pixels.foreach_set(np.ascontiguousarray(rgba).ravel())
    node=mat.node_tree.nodes.new
    link=mat.node_tree.links.new

    def operation(op,a,b=None,vec=False):
        gate=node('ShaderNodeVectorMath' if vec else 'ShaderNodeMath')
        gate.operation=op
        link(a,gate.inputs[0])
        if b is not None:
            if isinstance(b,(tuple,float)):gate.inputs[1].default_value=b
            else:link(b,gate.inputs[1])
        return gate.outputs[0]

    def attr(name):
        x=node('ShaderNodeAttribute')
        x.attribute_name=name
        return x.outputs
    coords=node('ShaderNodeTexCoord').outputs['UV']
    cell=operation('FRACTION',coords,vec=True)
    cell=operation('MULTIPLY',cell,(.953125,.953125,0.),True)
    cell=operation('ADD',cell,(.0234375,.0234375,0.),True)
    cell=operation('ADD',cell,attr('tile')['Vector'],True)
    cell=operation('MULTIPLY',cell,(.25,.5,1.),True)
    sampler=node('ShaderNodeTexImage')
    sampler.image=chart
    link(cell,sampler.inputs['Vector'])
    channels=node('ShaderNodeSeparateXYZ')
    link(sampler.outputs['Color'],channels.inputs[0])
    tone=operation('ADD',operation('MULTIPLY',channels.outputs['Z'],1.95),.025)
    color=operation('MULTIPLY',attr('ink')['Color'],tone,True)
    link(color,bs.inputs['Base Color'])
    normal=node('ShaderNodeCombineXYZ')
    link(channels.outputs['X'],normal.inputs['X'])
    link(channels.outputs['Y'],normal.inputs['Y'])
    normal.inputs['Z'].default_value=1.
    bump=node('ShaderNodeNormalMap')
    bump.inputs['Strength'].default_value=.94
    link(normal.outputs[0],bump.inputs['Color'])
    link(bump.outputs[0],bs.inputs['Normal'])
    micro=operation('MULTIPLY',operation('SUBTRACT',sampler.outputs['Alpha'],.5),-.49)
    link(operation('ADD',attr('r')['Fac'],micro),bs.inputs['Roughness'])


def studio_surface():
    mat = bpy.data.materials.new('Forge preview')
    mat.use_nodes=True
    nd=mat.node_tree.nodes
    bs=nd['Principled BSDF']
    for key,slot,is_color in [('ink','Base Color',True),('led','Emission Color',True),('m','Metallic',False),('r','Roughness',False)]:
        node=nd.new('ShaderNodeAttribute')
        node.attribute_name=key
        mat.node_tree.links.new(node.outputs['Color' if is_color else 'Fac'],bs.inputs[slot])
    bs.inputs['Emission Strength'].default_value=1
    if recipe.get('detail'):details(mat,bs)
    return mat

def reflection_surface():
    """Transparent pane highlights use the fleet's additive M_Arc profile."""
    mat=bpy.data.materials.new('Instrument glass')
    mat.use_nodes=True
    nd=mat.node_tree.nodes
    link=mat.node_tree.links.new
    nd.clear()
    def attribute(name):
        attr=nd.new('ShaderNodeAttribute')
        attr.attribute_name=name
        return attr.outputs['Color']
    def op(kind,*args):
        math_node=nd.new('ShaderNodeMath')
        math_node.operation=kind
        for i,arg in enumerate(args):
            if isinstance(arg,(int,float)):
                math_node.inputs[i].default_value=arg
            else:
                link(arg,math_node.inputs[i])
        return math_node.outputs[0]
    split=nd.new('ShaderNodeSeparateXYZ')
    link(attribute('profile'),split.inputs[0])
    x=op('MULTIPLY_ADD',split.outputs[0],2.,-1.)
    y=op('MULTIPLY_ADD',split.outputs[1],2.,-1.)
    radius=op('MULTIPLY_ADD',op('MULTIPLY',y,y),split.outputs[2],op('MULTIPLY',x,x))
    glow=op('POWER',op('MAXIMUM',0.,op('SUBTRACT',1.,radius)),2.)
    gain=op('MULTIPLY',glow,op('MULTIPLY_ADD',op('MULTIPLY',glow,glow),1.4,.32))
    emission=nd.new('ShaderNodeEmission')
    link(attribute('ink'),emission.inputs[0])
    link(gain,emission.inputs[1])
    add=nd.new('ShaderNodeAddShader')
    link(nd.new('ShaderNodeBsdfTransparent').outputs[0],add.inputs[0])
    link(emission.outputs[0],add.inputs[1])
    link(add.outputs[0],nd.new('ShaderNodeOutputMaterial').inputs[0])
    sc.cycles.transparent_max_bounces=32
    return mat


MAT = studio_surface()
PANE = None
meshes = {}

def import_mesh(name):
    if name in meshes: return meshes[name]
    src = assets/(name+'.rip')
    if recipe.get('staging'):
        local=file.parent/recipe['staging']/(name+'.rip')
        if local.exists(): src=local
    if not src.exists(): src=file.parent/(name+'.rip')
    data=src.read_bytes()
    sig,nv,nt=struct.unpack_from('<4sII',data)
    a=np.frombuffer(data,dtype=[('v','<12f'),('c','4B')],count=nv,offset=12)
    faces=np.frombuffer(data,dtype='<u4',offset=12+52*nv).reshape((-1,3))
    pos=a['v'][:,:3].copy()
    norm=a['v'][:,3:6].copy()
    pos[:,1]*=-1
    norm[:,1]*=-1
    rgb=to_linear(a['c'][:,:3].astype(float)/255)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(pos.tolist(),[],faces[:,::-1].tolist())
    mesh.shade_smooth()
    mesh.normals_split_custom_set_from_vertices(norm.tolist())
    if name.startswith('fleet_vfx_'):
        global PANE
        if PANE is None: PANE=reflection_surface()
        mesh.materials.append(PANE)
        profile=np.column_stack((a['v'][:,6:8],np.maximum(.001,a['v'][:,9])))
        channels=[('ink',rgb),('profile',profile)]
    else:
        mesh.materials.append(MAT)
        channels=[('ink',rgb),('led',rgb*a['v'][:,10:11]),('m',a['v'][:,9]),('r',a['v'][:,8])]
        if recipe.get('detail'):
            uv=a['v'][:,6:8]
            tile=a['v'][:,11]
            channels.append(('tile',np.column_stack((tile%4,np.floor(tile/4),np.zeros(nv)))))
            layer=mesh.uv_layers.new(name='Surface')
            layer.data.foreach_set('uv',np.ascontiguousarray(uv[faces[:,::-1].ravel()]).ravel())
    for attr,values in channels:
        if values.ndim==2:
            arr=mesh.color_attributes.new(name=attr,type='FLOAT_COLOR',domain='POINT')
            values=np.column_stack((values,np.ones(nv)))
            arr.data.foreach_set('color',values.astype(np.float32).ravel())
        else:
            arr=mesh.attributes.new(attr,'FLOAT','POINT')
            arr.data.foreach_set('value',np.ascontiguousarray(values,dtype=np.float32))
    mesh.update()
    meshes[name] = mesh
    return mesh

def vec(x): return mathutils.Vector((x[0],-x[1],x[2]))

def load_frame(frame):
    for ob in list(sc.objects):
        if ob.type=='MESH': bpy.data.objects.remove(ob,do_unlink=True)
    for item in frame['objects']:
        if isinstance(item,str):
            item={'name':item}
        name=item['name']
        mesh=import_mesh(name)
        obj=bpy.data.objects.new(name,mesh)
        sc.collection.objects.link(obj)
        if 'matrix' in item:
            transform=np.array(item['matrix']).reshape((4,4))
            flip=np.diag([1,-1,1,1])
            obj.matrix_world=mathutils.Matrix((flip @ transform @ flip).tolist())
        else:
            obj.location=vec(item.get('loc',[0,0,0]))
            pitch,yaw,roll=item.get('rot',[0,0,0])
            obj.rotation_euler=mathutils.Euler((math.radians(roll),math.radians(-pitch),math.radians(-yaw)),'XYZ')
            obj.scale=item.get('scale',[1,1,1])
    c = vec(frame.get('eye',[0,0,0]))
    target = vec(frame.get('look',[1,0,0]))
    cam_obj.location=c
    cam_obj.rotation_euler=(target-c).to_track_quat('-Z','Y').to_euler()
    if 'ortho' in frame:
        cam.type='ORTHO'
        cam.ortho_scale=frame['ortho']
    else:
        cam.type='PERSP'
        cam.angle=math.radians(frame.get('fov',95))
    sc.render.filepath=str(file.parent/(frame['id']+'.png'))
    bpy.ops.render.render(write_still=True)

for frame in recipe['frames']:
    load_frame(frame)
