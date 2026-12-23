"""Render isolated equipment or complete posed infantry for art review in Blender."""
import sys, os, struct, subprocess
from pathlib import Path
import math
import argparse
import bpy
import numpy as np
from mathutils import Quaternion, Vector

HERE=Path(__file__).resolve().parent
MODELS=HERE.parent.parent/'Content'/'Models'
F32=np.float32
VERT=np.dtype([('pos','<3f4'),('normal','<3f4'),('uv','<2f4'),('rgba','4u1'),('prop','<4f4')])
def read(path):
    with open(path,'rb') as fp:
        tag,n,k=struct.unpack('<4sII',fp.read(12))
        assert tag==b'BWM1'
        r=np.fromfile(fp,VERT,n)
        faces=np.fromfile(fp,'<u4',k).reshape(-1,3)
    return r,faces
def coord(v):
    x,y,z=v
    return Vector((x,-y,z))
def quat(q):
    x,y,z,w=q
    return Quaternion((w,-x,y,-z))

def shader(path):
    m=bpy.data.materials.new(name='Cloth')
    m.use_nodes=True
    nodes=m.node_tree.nodes
    surface=nodes.get('Principled BSDF')
    links=m.node_tree.links
    def prop(name):
        n=nodes.new('ShaderNodeAttribute')
        n.attribute_name=name
        return n
    base=prop('BaseColor').outputs['Color']
    if path and path.is_file():
        source=nodes.new('ShaderNodeTexImage')
        source.image=bpy.data.images.load(str(path),check_existing=True)
        tint=nodes.new('ShaderNodeMixRGB')
        tint.blend_type='MULTIPLY'
        tint.inputs[0].default_value=1
        links.new(base,tint.inputs[1]);links.new(source.outputs['Color'],tint.inputs[2])
        base=tint.outputs[0]
    links.new(base,surface.inputs['Base Color'])
    links.new(prop('Rough').outputs['Fac'],surface.inputs['Roughness'])
    links.new(prop('Metal').outputs['Fac'],surface.inputs['Metallic'])
    return m

def mesh(path,material,origin,q):
    r,f=read(path)
    name=path.stem
    data=bpy.data.meshes.new(name)
    data.vertices.add(len(r));data.loops.add(len(f)*3);data.polygons.add(len(f))
    data.vertices.foreach_set('co',(r['pos']*[1,-1,1]).astype(F32).ravel())
    faces=f[:,::-1].astype(np.int32)
    data.loops.foreach_set('vertex_index',faces.ravel())
    data.polygons.foreach_set('loop_start',np.arange(0,len(f)*3,3,dtype=np.int32))
    data.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    data.update()
    uv=data.uv_layers.new(name='Cloth')
    tex=r['uv'][faces]
    tex[:,:,1]=1-tex[:,:,1]
    uv.uv.foreach_set('vector',tex.ravel())
    color=data.color_attributes.new(name='BaseColor',type='FLOAT_COLOR',domain='POINT')
    raw=r['rgba']/255.
    c=np.where(raw>.04045,((raw+.055)/1.055)**2.4,raw/12.92)
    color.data.foreach_set('color',c.astype(F32).ravel())
    for i,k in enumerate(['Rough','Metal']):
        attr=data.attributes.new(name=k,type='FLOAT',domain='POINT')
        attr.data.foreach_set('value',np.ascontiguousarray(r['prop'][:,i],F32))
    data.normals_split_custom_set_from_vertices((r['normal']*[1,-1,1]).tolist())
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(material)
    obj.location=coord(origin)
    obj.rotation_mode='QUATERNION'
    obj.rotation_quaternion=quat(q)
    return obj

def lamp(name,focus,pos,power,radius,hue):
    la=bpy.data.lights.new(name,'AREA')
    la.energy=power
    la.shape='DISK'
    la.size=radius
    la.color=hue
    ob=bpy.data.objects.new(name,la)
    bpy.context.collection.objects.link(ob)
    ob.location=focus+coord(pos)
    ob.rotation_euler=(focus-ob.location).to_track_quat('-Z','Y').to_euler()
    return ob

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',default='review.png')
    parser.add_argument('--width',type=int,default=800)
    parser.add_argument('--height',type=int,default=900)
    parser.add_argument('--samples',type=int,default=6)
    parser.add_argument('--yaw',type=float,default=29)
    parser.add_argument('--elev',type=float,default=8)
    parser.add_argument('--lens',type=float,default=66)
    parser.add_argument('--target',type=float,nargs=3,default=[0,0,90])
    parser.add_argument('--span',type=float,default=205)
    parser.add_argument('--mesh',type=str,nargs='+')
    parser.add_argument('--low',action='store_true')
    parser.add_argument('--study',action='store_true')
    parser.add_argument('--ground',action='store_true')
    parser.add_argument('--helmet',action='store_true')
    parser.add_argument('--head')
    parser.add_argument('--palette',type=int,default=0)
    parser.add_argument('--pose',default='0')
    parser.add_argument('--layout',default='single')
    parser.add_argument('--exposure',type=float,default=.4)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES';s.cycles.device='CPU'
    s.cycles.samples=args.samples
    s.cycles.max_bounces=3
    s.cycles.use_denoising=True
    s.render.threads_mode='FIXED';s.render.threads=3
    s.render.resolution_x=args.width;s.render.resolution_y=args.height
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.render.film_transparent=False
    s.world=bpy.data.worlds.new('Backdrop')
    s.world.use_nodes=True
    bg=s.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value=(.24,.29,.34,1)
    bg.inputs['Strength'].default_value=.65
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=args.exposure
    def candidate(p):
        alt=HERE/'tmp'/p.name
        return alt if args.study and alt.is_file() else p
    palettes={}
    for i in range(3): palettes[i]=shader(candidate(MODELS/('Man%s.png'%(i if i else ''))))
    blank=shader(MODELS/'Arm.png')
    def load_part(name,pos,q,j):
        path=MODELS/(name+('Low' if args.low and name.startswith('Man') and not name.startswith('ManFar') else '')+'.bwm')
        path=candidate(path)
        if not path.is_file():
            if name=='ArmCarbineLow':print('NOTE Missing rifle');return
            print('SKIP',name);return
        m=palettes[j] if name.startswith('Man') else blank
        part=mesh(path,m,pos,q[:4])
        if len(q)>4:part.scale=q[4:7]
    def human(pose,offset,j):
        raw=subprocess.check_output([str(HERE/'pose')]+pose.split(',')).decode().splitlines()
        for row in raw:
            name,*vals=row.split()
            if name not in ('Eye','Muzzle'):
                nums=np.array(vals,dtype=float)
                if args.head and name.startswith('ManHead'):name=args.head
                if args.helmet and name.startswith('ManHead'):name='ManHead'
                load_part(name,nums[:3]+offset,nums[3:],j)
                if args.helmet and name=='ManHead':
                    for child in ('ArmNVRail','ArmNVPair'):
                        load_part(child+('Low' if args.low else ''),nums[:3]+offset,nums[3:],j)
    if args.mesh:
        for name in args.mesh: load_part(name,[0,0,0],[0,0,0,1],args.palette)
    elif args.layout=='line':
        for k,pose in enumerate(args.pose.split('/')):
            human(pose,np.array([0,(1-k)*120,0]),k%3)
    elif args.layout=='cabin':
        for k in range(5):human('1,2.1,0,%d'%(k*2),np.array([0,(2-k)*88,0]),k%3)
    elif args.layout=='distant':
        keys='Aim Run Pass Run2 Pass2 Crouch Fly Glide Swim Ladder Down Dive'.split()
        for k,suffix in enumerate(keys):
            y=(2.5-k%6)*167
            z=(.5-k//6)*210+(91 if suffix=='Swim' else 0)
            load_part('ManFar'+suffix,[0,y,z],[0,0,0,1],k%3)
    else:human(args.pose,np.zeros(3),args.palette)
    if args.ground:
        bpy.ops.mesh.primitive_plane_add(size=3500,location=(0,0,-.02))
        ground=bpy.context.object
        m=bpy.data.materials.new(name='Deck')
        m.use_nodes=True
        nodes=m.node_tree.nodes
        surface=nodes.get('Principled BSDF')
        surface.inputs['Base Color'].default_value=(.102,.106,.112,1.)
        surface.inputs['Roughness'].default_value=.86
        noise=nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=155
        noise.inputs['Detail'].default_value=4.3
        bump=nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.31
        bump.inputs['Distance'].default_value=.21
        m.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        m.node_tree.links.new(bump.outputs['Normal'],surface.inputs['Normal'])
        ground.data.materials.append(m)
    focus=coord(args.target)
    lamp('Overhead',focus,[170,-190,235],2600000,190,(1,.90,.76))
    lamp('Fill',focus,[80,270,115],740000,140,(.61,.80,1))
    lamp('Rim',focus,[-140,90,160],2300000,112,(.97,.91,.85))
    lamp('Back',focus,[-145,-230,160],820000,120,(.81,.87,1))
    camera=bpy.data.cameras.new('Review')
    camera.lens=args.lens
    camera.clip_start=.1;camera.clip_end=5000
    camera.sensor_fit='VERTICAL';camera.sensor_height=32
    obj=bpy.data.objects.new('Review',camera)
    bpy.context.collection.objects.link(obj)
    s.camera=obj
    yaw=math.radians(args.yaw);el=math.radians(args.elev)
    dist=args.span*camera.lens/camera.sensor_height
    obj.location=focus+coord([dist*math.cos(el)*math.cos(yaw),dist*math.cos(el)*math.sin(yaw),dist*math.sin(el)])
    obj.rotation_euler=(focus-obj.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(HERE/args.out)
    bpy.ops.render.render(write_still=True)

if __name__=='__main__':main()
