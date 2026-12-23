"""Frame the production rig exactly as it is posed by the C++ driver."""
from pathlib import Path
import math,sys,argparse,subprocess
import numpy as np
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/'People'))
from show import shader,mesh,read,coord,lamp
# Age, landed seconds, opened, eye, focus, vertical focal length in mm, size
VIEWS={
    'Impact':(22,.17,False,(140,811,173),(-98,0,151),48,(1110,833)),
    'Release2':(21.3,.99,False,(491,1711,412),(-227,0,454),44,(1080,941)),
    'Crumple':(22,1.51,False,(81,1003,236),(-185,0,124),54,(1110,843)),
    'Touch':(22,1.63,False,(81,1003,236),(-185,0,124),54,(1110,843)),
    'Rest':(22,1.81,False,(81,1003,236),(-185,0,124),54,(1110,843)),
    'Cargo':(23,3,False,(342,271,173),(0,0,66),58,(1154,895)),
    'Short':(23,3,False,(279,-129,105),(57,0,83),49,(1142,875)),
    'Manifest':(23,3,False,(-54,-218,139),(2,-61,86),42,(1142,875)),
    'Open':(23,3,True,(312,-217,266),(0,0,23),53,(1154,895)),
    'Down':(23,3,False,(137,611,455),(-167,0,46),42,(1149,858)),
    'Silk':(23,3,False,(-464,416,271),(-272,-5,18),43,(1149,858)),
    'Loose':(23,3,True,(-167,-566,470),(-212,1,16),44,(1149,858)),
    'Flight':(7,-1,False,(1876,2865,593),(0,0,893),51,(925,1162)),
    'Under':(7,-1,False,(1028,876,211),(-123,0,1150),42,(1172,899)),
    'Dome':(7,-1,False,(-1231,794,2022),(-140,0,1319),45,(1144,871)),
    'Tension':(7,-1,False,(321,322,121),(0,0,157),36,(906,1058)),
    'Pilot':(.26,-1,False,(392,534,147),(-79,0,157),48,(971,847)),
    'Half':(1.34,-1,False,(1457,2195,637),(0,0,833),46,(944,1070)),
    'Release':(21.3,.73,False,(751,1881,421),(-206,0,579),44,(989,995)),
    'Fold':(21.8,1.31,False,(224,1268,334),(-180,0,248),58,(1187,885)),
    'Final':(22.2,1.72,False,(31,791,251),(-182,0,99),49,(1172,877)),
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
    bg.inputs['Color'].default_value=(.24,.34,.47,1)
    bg.inputs['Strength'].default_value=.82
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    m=shader(ROOT/'Content/Models'/'Relief.png')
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
    sun.rotation_euler=Vector((-.9,.41,-.68)).to_track_quat('-Z','Y').to_euler()
    old=[]
    for name in args.views:
        age,landed,opened,pos,focus,lens,size=VIEWS[name]
        for part in old:bpy.data.objects.remove(part,do_unlink=True)
        old=[]
        values=[age,landed,int(opened),int(args.low),args.seed]
        poses=subprocess.check_output([str(HERE/'inspect'),*map(str,values)]).decode()
        floor.hide_render=landed<0
        for line in poses.splitlines():
            model,*row=line.split()
            r=np.asarray(row,float)
            path=ROOT/'Content/Models'/(model+'.bwm')
            part=mesh(path,m,r[:3],r[3:7])
            part.scale=r[7:10]
            v=read(path)[0]
            attr=part.data.attributes.new(name='Glow',type='FLOAT',domain='POINT')
            attr.data.foreach_set('value',np.ascontiguousarray(v['prop'][:,2],np.float32))
            old.append(part)
        obj.location=coord(pos)
        obj.rotation_euler=(coord(focus)-obj.location).to_track_quat('-Z','Y').to_euler()
        camera.lens=lens
        s.render.resolution_x,s.render.resolution_y=size;s.view_settings.exposure=.29 if landed>=0 else .43
        s.render.filepath=str(HERE/(name+('Low' if args.low else '')+'.png'))
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':main()
