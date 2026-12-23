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
    'Map':((-438,-1009,175),(-465,-1354,125),31,(1232,841),1.03),
    'Control':((-447,1114,598),(-838,1082,544),33,(1272,877),.78),
    'Cot':((-101,1269,168),(-511,976,88),35,(1276,843),1.1),
    'Well':((127,27,164),(-113,383,136),32,(1274,870),.64),
    'Gun':((692,1073,602),(284,1300,505),36,(1270,860),.23),
    'Fly':((17,-1307,607),(614,-1094,566),33,(1274,860),.37),
    'Table':((406,-1097,603),(678,-1115,528),26,(1229,813),.86),
    'Range':((-124,784,603),(787,1239,515),34,(1252,823),.27),
    'Perch':((1038,1244,592),(187,925,568),23,(1252,829),.63),
    'EntryHall':((517,-14,146),(499,-1314,196),26,(1244,863),1.2),
    'Quarters':((-841,1209,168),(-463,991,105),27,(1244,863),1.2),
    'Stay':((-282,-1006,619),(-751,-1241,627),31,(1248,862),.49),
    'Front':((3681,544,312),(0,0,292),42,(1436,855),.23),
    'Gate':((1590,124,182),(710,0,252),33,(1221,885),.31),
    'Yard':((339,-80,188),(-209,118,237),22,(1280,881),.62),
    'West':((-421,105,181),(441,221,265),25,(1334,863),.56),
    'Stairs':((79,-132,169),(193,521,286),24,(1322,883),.63),
    'Entry':((1164,43,161),(86,-71,175),25,(1326,860),.59),
    'Rear':((-2870,1903,361),(-841,-36,316),35,(1319,849),.29),
    'Arcade':((-792,-1095,171),(461,-1255,174),26,(1269,859),1.31),
    'Casemate':((634,1251,169),(-429,1230,178),25,(1269,859),1.52),
    'Hall':((-806,853,175),(-706,-496,194),24,(1254,836),1.35),
    'Tunnel':((571,647,178),(558,-773,189),23,(1254,836),1.29),
    'Hold':((-176,1660,177),(-69,138,223),27,(1225,860),.72),
    'Wall':((2010,1748,192),(654,1119,347),28,(1233,831),.27),
    'North':((2819,2494,1434),(53,119,302),38,(1420,891),.19),
    'Site':((3060,-3210,2440),(-70,44,278),44,(1380,908),.21),
    'Plan':((0,-1,4680),(0,0,0),51,(1376,1007),.24),
    'Deck':((948,-1175,603),(-584,1029,541),30,(1251,849),.27),
    'Tower':((513,746,606),(1025,1275,584),32,(1274,857),.26),
    'Office':((-103,1244,601),(-808,1133,551),34,(1290,854),.45),
    'Radio':((433,-1152,602),(-655,-1214,541),28,(1280,875),.44),
    'Crown':((1102,43,631),(553,0,498),36,(1280,877),.33),
    'RearTop':((-2308,-2704,1866),(0,0,278),38,(1397,894),.24),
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
    m=shader(ROOT/'Content/Models'/'Fort.png')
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
        prefix='Fort'
        if prefix!=previous:
            for part in old:bpy.data.objects.remove(part,do_unlink=True)
            old=[]
            directory=HERE/'review' if args.scratch else ROOT/'Content/Models'
            paths=list(sorted(directory.glob(prefix+'*.bwm')))
            assert paths,prefix
            for path in paths:
                if path.stem in args.omit:continue
                if (path.stem=='FortLow')!=args.proxy:continue
                if args.level and not args.scratch and not args.proxy:path=ROOT/'Art/World/LOD'/(path.stem+'_'+str(args.level)+'.bwm')
                part=mesh(path,m,[0,0,0],[0,0,0,1])
                v=read(path)[0]
                attr=part.data.attributes.new(name='Glow',type='FLOAT',domain='POINT')
                attr.data.foreach_set('value',np.ascontiguousarray(v['prop'][:,2],np.float32))
                old.append(part)
            for x in [-696,-84,479]:
                for y in [-1172,1172]:
                    old.append(lamp('Side gallery',coord((x,y,93)),(0,0,183),625000,258,(1,.79,.57)))
            for x in [-771,581]:
                for y in [-468,406]:
                    old.append(lamp('Vestibule',coord((x,y,89)),(0,0,190),412000,197,(.91,.94,1)))
            old.append(lamp('Desk lamp',coord((-684,1094,492)),(0,0,153),427000,156,(.89,.94,1)))
            previous=prefix
        pos,focus,lens,size,exposure=CAMERAS[name]
        obj.location=coord(pos)
        obj.rotation_euler=(coord(focus)-obj.location).to_track_quat('-Z','Y').to_euler()
        camera.lens=lens
        s.render.resolution_x,s.render.resolution_y=size;s.view_settings.exposure=exposure
        s.render.filepath=str(HERE/(name+('Proxy' if args.proxy else str(args.level))+'.png'))
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':main()
