"""Frame the gull rig exactly as it is posed by the C++ driver."""
from pathlib import Path
import math,sys,argparse,subprocess
import numpy as np
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/'People'))
from show import shader,mesh,read,coord,lamp
# Time, launch age, seed, eye, target, lens, resolution
wide=(1144,846)
VIEWS={
    'Perch':(1.34,-1.,2.,(57,-86,37),(-4,0,18),62,wide),
    'SeaWall':(2.84,-1.,7.,(94,71,26),(0,0,19),66,wide),
    'Back':(3.,-1.,1.,(-77,61,55),(-7,0,16),61,wide),
    'Look':(4.41,-1.,1.,(55,46,43),(11,0,29),81,wide),
    'Rest':(2.89,-1.,2.,(-9,-97,28),(-6,0,19),58,wide),
    'Feet':(.53,-1.,4.,(53,31,9),(3,0,7),74,wide),
    'Alert':(2.1,.089,4.,(11,97,28),(-6,0,17),51,wide),
    'Stretch':(2.1,.16,4.,(41,104,62),(-7,0,19),47,wide),
    'Run':(2.2,.199,4.,(111,71,60),(-12,0,26),44,wide),
    'Launch':(2.25,.285,4.,(141,88,44),(-6,0,45),47,wide),
    'Flight':(7.5,4.,2.,(96,-168,51),(0,0,23),59,wide),
    'Glide':(8.,7.,2.,(191,61,117),(0,0,21),55,wide),
    'Wing':(8.,7.,2.,(38,61,222),(-2,4,18),43,wide),
    'Pale':(6.1,7.,2.,(189,73,109),(0,0,21),55,wide),
    'Profile':(1.34,-1.,2.,(34,-49,37),(12,0,30),77,wide),
    'Front':(8.,7.,2.,(214,17,43),(0,0,18),54,wide),
    'Belly':(8.,7.,2.,(-43,41,-175),(1,0,21),48,wide),
    'Recover':(2.74,.582,4.,(165,86,-23),(0,0,23),51,wide),
    'Down':(2.56,.471,4.,(165,86,-23),(0,0,11),53,wide),
    'Crown':(3.21,1.3,1.,(-82,61,172),(0,0,27),49,wide),
}
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('views',nargs='+',choices=VIEWS)
    parser.add_argument('--low',action='store_true')
    parser.add_argument('--seed',type=float,default=0)
    parser.add_argument('--scale',type=int,default=100)
    parser.add_argument('--samples',type=int,default=5)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=args.samples
    s.cycles.max_bounces=4;s.cycles.use_denoising=True
    s.render.threads_mode='FIXED';s.render.threads=3
    s.render.resolution_percentage=args.scale;s.render.image_settings.file_format='PNG'
    s.world=bpy.data.worlds.new('Studio');s.world.use_nodes=True
    bg=s.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value=(.24,.39,.61,1)
    bg.inputs['Strength'].default_value=.82
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    m=shader(ROOT/'Content/Models'/'Gull.png')
    nodes=m.node_tree.nodes;surface=nodes.get('Principled BSDF');links=m.node_tree.links
    em=nodes.new('ShaderNodeAttribute');em.attribute_name='Glow'
    links.new(surface.inputs['Base Color'].links[0].from_socket,surface.inputs['Emission Color'])
    links.new(em.outputs['Fac'],surface.inputs['Emission Strength'])
    camera=bpy.data.cameras.new('Review')
    camera.clip_start=.1;camera.clip_end=160000
    camera.sensor_fit='VERTICAL';camera.sensor_height=32
    obj=bpy.data.objects.new('Review',camera);bpy.context.collection.objects.link(obj);s.camera=obj
    bpy.ops.mesh.primitive_plane_add(size=160000,location=(0,0,-.17))
    floor=bpy.context.object
    fm=bpy.data.materials.new(name='Base');fm.diffuse_color=(.19,.178,.14,1)
    fm.use_nodes=True
    fm.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.26,.267,.233,1)
    floor.data.materials.append(fm)
    light=bpy.data.lights.new('Sun','SUN');light.energy=3.87;light.angle=.094
    light.color=(1,.885,.724)
    sun=bpy.data.objects.new('Sun',light);bpy.context.collection.objects.link(sun)
    sun.rotation_euler=Vector((-.69,.67,-.77)).to_track_quat('-Z','Y').to_euler()
    old=[]
    for name in args.views:
        time,age,seed,pos,focus,lens,size=VIEWS[name]
        for part in old:bpy.data.objects.remove(part,do_unlink=True)
        old=[]
        values=[time,age,seed+args.seed,int(args.low)]
        poses=subprocess.check_output([str(HERE/'inspect'),*map(str,values)]).decode()
        floor.hide_render=age>=.2
        for line in poses.splitlines()[1:]:
            model,*row=line.split()
            r=np.asarray(row,float)
            path=ROOT/'Content/Models'/(model+'.bwm')
            part=mesh(path,m,r[:3],r[3:7])
            part.scale=r[7:10]
            old.append(part)
        obj.location=coord(pos)
        obj.rotation_euler=(coord(focus)-obj.location).to_track_quat('-Z','Y').to_euler()
        camera.lens=lens
        s.render.resolution_x,s.render.resolution_y=size;s.view_settings.exposure=.29 if age<.2 else .43
        s.render.filepath=str(HERE/(name+('Low' if args.low else '')+'.png'))
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':main()
