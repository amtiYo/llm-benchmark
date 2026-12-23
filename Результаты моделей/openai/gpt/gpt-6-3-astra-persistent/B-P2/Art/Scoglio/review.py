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
    'Site':((-6051,-5028,3863),(4,191,437),36,(1440,922),.34),
    'Gate':((-4319,-191,217),(-2560,0,323),29,(1400,910),.28),
    'Yard':((-1394,0,168),(1052,81,485),24,(1360,882),.57),
    'Stairs':((-803,-302,170),(-1016,1302,343),24,(1360,882),.58),
    'Water':((6413,3268,563),(812,-155,542),36,(1440,922),.23),
    'West':((-5679,512,749),(-566,31,432),28,(1373,914),.21),
    'Gun':((1220,1696,1105),(2025,1049,1031),31,(1280,874),.31),
    'Arcade':((-1912,2388,164),(440,2297,248),24,(1267,863),1.2),
    'Casemate':((2353,17,169),(901,15,208),23,(1267,863),1.22),
    'Upper':((1821,1764,705),(1558,-720,711),24,(1267,863),1.18),
    'Command':((2020,-1258,1101),(1586,-995,1062),23,(1280,836),.79),
    'Deck':((-1129,2325,706),(1516,1651,893),25,(1280,870),.27),
    'Tower':((2320,316,1102),(1762,-1073,1338),24,(1280,870),.38),
    'Rear':((6483,-5566,5018),(5,-24,461),42,(1430,928),.25),
    'Roof':((1660,-862,1492),(2167,-1151,1443),26,(1277,853),.31),
    'Plan':((0,1,8370),(0,0,0),36,(1390,977),.27),
    'Map':((2089,-1022,1107),(1772,-923,1016),29,(1213,808),.82),
    'Radio':((1750,-1121,1097),(1497,-1103,1044),24,(1338,872),.84),
    'Power':((1610,-624,156),(1347,-972,114),27,(1311,869),1.33),
    'Stores':((-419,2441,164),(-1007,2731,117),25,(1331,879),1.24),
    'Sight':((1801,-948,1485),(2011,-999,1440),25,(1318,857),.26),
    'Emplacement':((2451,1601,1128),(1904,1126,1085),29,(1354,888),.33),
    'Hold':((-2152,-1673,171),(-2187,632,201),24,(1280,870),1.27),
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
    m=shader(ROOT/'Content/Models'/'Scoglio.png')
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
        prefix='Scoglio'
        if prefix!=previous:
            for part in old:bpy.data.objects.remove(part,do_unlink=True)
            old=[]
            directory=HERE/'review' if args.scratch else ROOT/'Content/Models'
            paths=list(sorted(directory.glob(prefix+'*.bwm')))
            assert paths,prefix
            for path in paths:
                if path.stem in args.omit:continue
                if (path.stem=='ScoglioLow')!=args.proxy:continue
                if args.level and not args.scratch and not args.proxy:path=ROOT/'Art/World/LOD'/(path.stem+'_'+str(args.level)+'.bwm')
                part=mesh(path,m,[0,0,0],[0,0,0,1])
                v=read(path)[0]
                attr=part.data.attributes.new(name='Glow',type='FLOAT',domain='POINT')
                attr.data.foreach_set('value',np.ascontiguousarray(v['prop'][:,2],np.float32))
                old.append(part)
            for x,y,z in [(-2228,0,132),(-2240,-1043,126),(-2270,1038,128),(-1458,2304,96),(-234,2294,92),(-985,-2340,112),(273,-2350,147),(1732,32,143),(2070,-1357,113),(1860,1286,148),(1381,-701,132),(-1014,2526,122),(1680,531,659),(1660,-1423,645),(1651,-909,1074)]:
                old.append(lamp('Interior',coord((x,y,z)),(0,0,158),670000,248,(1,.79,.57)))
            previous=prefix
        pos,focus,lens,size,exposure=CAMERAS[name]
        obj.location=coord(pos)
        obj.rotation_euler=(coord(focus)-obj.location).to_track_quat('-Z','Y').to_euler()
        camera.lens=lens
        s.render.resolution_x,s.render.resolution_y=size;s.view_settings.exposure=exposure
        s.render.filepath=str(HERE/(name+('Proxy' if args.proxy else str(args.level))+'.png'))
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':main()
