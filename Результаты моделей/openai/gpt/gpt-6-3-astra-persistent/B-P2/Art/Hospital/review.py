"""Headless art review using exported geometry, UVs and vertex channels."""
from pathlib import Path
import math,sys,argparse
import numpy as np
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/'People'))
from show import shader,mesh,read,coord,lamp

# position, focus, vertical focal length in mm, size, exposure
CAMERAS={
    'Tank':((-528,-1930,177),(-973,-1198,93),34,(1149,813),.27),
    'Generator':((823,-731,166),(471,-1297,106),41,(1149,813),.24),
    'ApproachWide':((2881,440,168),(-10,51,163),31,(1337,822),.24),
    'Signal':((2514,880,236),(1484,611,282),32,(1037,840),.21),
    'Stock':((2217,-1217,175),(1519,-913,85),34,(1174,829),.24),
    'Gate':((1989,-279,162),(1452,-211,119),25,(1119,805),.24),
    'Registration':((914,139,164),(664,343,112),27,(1172,839),.93),
    'Ward':((358,97,162),(145,367,110),26,(1227,857),.97),
    'Station':((117,198,154),(163,391,95),25,(1114,785),1.16),
    'Pharmacy':((577,-313,164),(695,-478,121),24,(1182,789),.97),
    'Command':((-974,102,163),(-1179,421,117),27,(1182,789),.94),
    'Map':((-1106,355,173),(-1150,497,136),22,(1182,789),1.17),
    'Monitor':((162,292,131),(87,382,102),29,(1142,817),1.09),
    'Beds':((-369,11,166),(-818,-398,66),34,(1127,845),.93),
    'TriageBeds':((637,1207,163),(279,1435,97),28,(1234,822),.47),
    'Site':((3050,2420,2250),(-90,25,184),35,(1274,870),.17),
    'Approach':((2020,539,168),(220,0,222),34,(1228,817),.22),
    'Entry':((1507,44,174),(716,0,205),26,(1228,813),.27),
    'Side':((1491,-2180,289),(-216,4,162),36,(1234,810),.32),
    'Inside':((823,41,169),(-463,12,168),23,(1234,822),.65),
    'Aisle':((-573,22,171),(317,87,165),22,(1234,822),.62),
    'Triage':((1714,1346,184),(219,1187,121),31,(1234,822),.23),
    'Rear':((-2570,673,271),(-41,678,141),32,(1234,822),.26),
}
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('views',nargs='+',choices=CAMERAS)
    parser.add_argument('--level',type=int,default=0)
    parser.add_argument('--scale',type=int,default=100)
    parser.add_argument('--samples',type=int,default=5)
    parser.add_argument('--omit',nargs='+',default=[])
    parser.add_argument('--scratch',action='store_true')
    parser.add_argument('--proxy',action='store_true')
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
    bg.inputs['Strength'].default_value=.69
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    m=shader(ROOT/'Content/Models'/'Hospital.png')
    nodes=m.node_tree.nodes;surface=nodes.get('Principled BSDF');links=m.node_tree.links
    em=nodes.new('ShaderNodeAttribute');em.attribute_name='Glow'
    links.new(surface.inputs['Base Color'].links[0].from_socket,surface.inputs['Emission Color'])
    links.new(em.outputs['Fac'],surface.inputs['Emission Strength'])
    camera=bpy.data.cameras.new('Review')
    camera.clip_start=.1;camera.clip_end=160000
    camera.sensor_fit='VERTICAL';camera.sensor_height=32
    obj=bpy.data.objects.new('Review',camera);bpy.context.collection.objects.link(obj);s.camera=obj
    bpy.ops.mesh.primitive_plane_add(size=160000,location=(0,0,-1.7))
    floor=bpy.context.object
    fm=bpy.data.materials.new(name='Base');fm.diffuse_color=(.19,.178,.14,1)
    floor.data.materials.append(fm)
    light=bpy.data.lights.new('Sun','SUN');light.energy=3.56;light.angle=.099
    light.color=(1,.885,.724)
    sun=bpy.data.objects.new('Sun',light);bpy.context.collection.objects.link(sun)
    sun.rotation_euler=Vector((-.9,.41,-.68)).to_track_quat('-Z','Y').to_euler()
    old=[];previous=None
    for name in args.views:
        prefix='Hospital'
        if prefix!=previous:
            for part in old:bpy.data.objects.remove(part,do_unlink=True)
            old=[]
            directory=HERE/'review' if args.scratch else ROOT/'Content/Models'
            paths=list(sorted(directory.glob(prefix+'*.bwm')))
            assert paths,prefix
            for path in paths:
                if path.stem in args.omit:continue
                if (path.stem=='HospitalLow')!=args.proxy:continue
                if args.level and not args.scratch and not args.proxy:path=ROOT/'Art/World/LOD'/(path.stem+'_'+str(args.level)+'.bwm')
                part=mesh(path,m,[0,0,0],[0,0,0,1])
                v=read(path)[0]
                attr=part.data.attributes.new(name='Glow',type='FLOAT',domain='POINT')
                attr.data.foreach_set('value',np.ascontiguousarray(v['prop'][:,2],np.float32))
                old.append(part)
            for x in [-260,220,700]:
                old.append(lamp('Shade bounce',coord((x,1190,115)),(47,17,114),352000,341,(.84,.93,.97)))
            for x in [-1170,-672,-240,190,694]:
                old.append(lamp('Canvas bounce',coord((x,0,101)),(57,21,161),361000,355,(.96,.81,.68)))
                old.append(lamp('Field lamp',coord((x,0,24)),(24,31,256),573000,203,(.93,.96,.97)))
            previous=prefix
        pos,focus,lens,size,exposure=CAMERAS[name]
        obj.location=coord(pos)
        obj.rotation_euler=(coord(focus)-obj.location).to_track_quat('-Z','Y').to_euler()
        camera.lens=lens
        s.render.resolution_x,s.render.resolution_y=size;s.view_settings.exposure=exposure
        s.render.filepath=str(HERE/(name+('Proxy' if args.proxy else str(args.level))+'.png'))
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':main()
