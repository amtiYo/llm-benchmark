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
    'Site':((5782,-5636,3478),(-252,-135,971),42,(1430,920),.23),
    'Front':((6517,-990,582),(566,0,1063),45,(1430,920),.21),
    'Door':((3932,-339,174),(1387,0,405),30,(1424,920),.24),
    'Drive':((2720,2656,175),(2153,-1056,391),30,(1424,920),.28),
    'Garden':((-6927,4352,3196),(-944,32,685),39,(1427,920),.43),
    'Rear':((-4936,712,268),(-1526,-85,836),35,(1355,889),.54),
    'Plan':((0,1,9931),(0,0,0),45,(1370,981),.27),
    'Crown':((3609,2077,3807),(124,0,1417),37,(1367,892),.18),
    'Side':((3013,6451,599),(186,1403,826),41,(1424,920),.15),
    'Pool':((-3342,2028,275),(-2669,-401,169),26,(1388,897),.47),
    'Stage':((-2626,-374,216),(-2670,-1818,304),36,(1321,882),.47),
    'Dive':((-1747,-1822,303),(-2722,371,145),32,(1363,881),.31),
    'Terrace':((1207,-830,1717),(558,691,1724),25,(1280,878),.3),
    'Roof':((-778,-1381,2061),(-130,236,1984),27,(1280,873),.23),
    'Stairs':((-689,2228,622),(123,2500,716),22,(1280,888),.71),
    'Window':((1234,248,995),(827,-149,917),26,(1272,883),.71),
    'Room':((486,209,619),(753,-136,539),25,(1280,866),.65),
    'Hall':((75,1662,625),(63,-723,583),24,(1280,866),.89),
    'Office':((-137,1163,161),(763,1388,157),26,(1251,858),.89),
    'Mural':((1114,1096,168),(371,1062,175),29,(1274,870),.88),
    'Lobby':((1320,-312,166),(-313,363,174),24,(1356,893),.78),
    'Restaurant':((1194,-598,170),(329,-1171,167),25,(1326,884),.74),
    'Counter':((691,131,166),(147,807,169),26,(1296,862),.69),
    'Apartments':((2569,2098,886),(1098,31,1215),39,(1300,865),.17),
    'Welcome':((424,-1113,171),(667,992,169),25,(1287,870),.84),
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
    m=shader(ROOT/'Content/Models'/'Hotel.png')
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
        prefix='Hotel'
        if prefix!=previous:
            for part in old:bpy.data.objects.remove(part,do_unlink=True)
            old=[]
            directory=HERE/'review' if args.scratch else ROOT/'Content/Models'
            paths=list(sorted(directory.glob(prefix+'*.bwm')))
            assert paths,prefix
            for path in paths:
                if path.stem in args.omit:continue
                if (path.stem=='HotelLow')!=args.proxy:continue
                if args.level and not args.scratch and not args.proxy:path=ROOT/'Art/World/LOD'/(path.stem+'_'+str(args.level)+'.bwm')
                part=mesh(path,m,[0,0,0],[0,0,0,1])
                v=read(path)[0]
                attr=part.data.attributes.new(name='Glow',type='FLOAT',domain='POINT')
                attr.data.foreach_set('value',np.ascontiguousarray(v['prop'][:,2],np.float32))
                old.append(part)
            for x,y,z in [(233,0,96),(-740,-911,82),(565,1228,122),(812,-1038,81),(1748,10,106),(-828,875,103),(-649,2168,512),(689,0,537),(544,-1444,526),(687,0,864),(5,416,607),(380,1034,1598),(358,2331,612),(-26,1718,503),(-150,723,607),(691,264,1637)]:
                old.append(lamp('Interior',coord((x,y,z)),(0,0,159),528000,239,(1,.79,.57)))
            previous=prefix
        pos,focus,lens,size,exposure=CAMERAS[name]
        obj.location=coord(pos)
        obj.rotation_euler=(coord(focus)-obj.location).to_track_quat('-Z','Y').to_euler()
        camera.lens=lens
        s.render.resolution_x,s.render.resolution_y=size;s.view_settings.exposure=exposure
        s.render.filepath=str(HERE/(name+('Proxy' if args.proxy else str(args.level))+'.png'))
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':main()
