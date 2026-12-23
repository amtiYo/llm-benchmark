"""Headless art review using exported geometry, UVs and vertex channels."""
from pathlib import Path
import math,sys,argparse,re
import numpy as np
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/'People'))
from show import shader,mesh,read,coord,lamp
# Position, focus, vertical focal length in mm, size, exposure
CAMERAS={
    'Coffee':((388,843,574),(269,1083,551),23,(1306,862),1.01),
    'Cups':((489,994,577),(405,1106,563),26,(1277,857),1.14),
    'Bar':((-123,634,575),(226,1253,564),24,(1306,862),1.11),
    'Bistro':((142.,565.,574.),(285.,-349.,537.),28,(1279,856),.81),
    'Boardwalk':((1624.,1441.,587.),(1602.,-67.,548.),27,(1296,858),.61),
    'Seats':((1757.,118.,586.),(1561.,-323.,548.),26,(1296,858),.54),
    'Kiosk':((-1118,-434,164),(-1343,-459,114),27,(1282,852),.87),
    'Tickets':((-426,891,171),(84,1312,154),24,(1282,852),1.08),
    'Waiting':((-509,-83,162),(-931,-369,108),24,(1282,852),1.07),
    'Gate':((334,-399,161),(788,-431,144),24,(1282,852),.84),
    'Clock':((2353,182,162),(1532,202,199),24,(1274,857),.64),
    'Counter':((114,947,167),(131,1270,162),21,(1282,852),1.29),
    'Reader':((693,-401,164),(483,-252,123),22,(1282,852),.84),
    'Land':((-5328,1051,240),(-1186,245,453),36,(1444,857),.33),
    'Port':((5271,-338,362),(1172,121,452),34,(1432,873),.23),
    'Plaza':((-3634,2353,178),(-877,142,402),27,(1324,871),.44),
    'Waves':((3853,3470,1824),(340,235,405),36,(1397,908),.27),
    'Site':((-4497,-3950,2239),(-76,-78,442),39,(1421,938),.24),
    'Door':((-2364,94,175),(-1402,265,321),22,(1280,874),.59),
    'Hall':((-1511,259,155),(-16,461,237),22,(1321,888),.84),
    'Arc':((-911,452,187),(-88,-78,618),22,(1280,876),1.01),
    'Foyer':((629,237,182),(-1259,341,306),22,(1311,874),.97),
    'Mural':((94,521,168),(127,1349,181),27,(1330,880),1.01),
    'Inland':((-28,-3131,213),(-132,-711,303),30,(1311,881),.31),
    'Lane':((-2708,-1441,169),(-368,-1487,251),23,(1306,862),.37),
    'Drive':((1532,-1438,184),(6,-1545,295),24,(1294,882),.54),
    'Arch':((2514,585,178),(927,292,359),24,(1257,848),.47),
    'Turn':((1254,74,164),(713,-607,225),24,(1294,878),.67),
    'Departure':((-298,215,164),(599,-339,182),25,(1282,852),.87),
    'Plan':((0,-1,6554),(0,0,0),43,(1447,1067),.26),
    'Walk':((-96,2897,187),(-147,1184,314),24,(1324,882),.56),
    'Steps':((-821,-241,168),(-1045,831,279),22,(1277,857),.88),
    'Bridge':((-1037,1332,594),(479,326,539),25,(1230,834),.81),
    'Lounge':((509,-486,591),(-477,554,631),26,(1277,866),.91),
    'Terrace':((1854,-57,603),(370,540,569),27,(1322,878),.42),
    'Lookout':((1560,1325,585),(1341,-703,584),24,(1293,865),.46),
    'Cafe':((18,475,583),(191,1155,549),27,(1321,847),.88),
    'Aerial':((3001,-3220,2847),(0,0,341),28,(1373,906),.21),
    'Entry':((-944,1065,177),(-521,1530,224),26,(1259,852),.92),
    'Signs':((-3117,87,381),(-1563,295,437),36,(1302,867),.44),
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
    parser.add_argument('--breach',action='store_true')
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
    bg.inputs['Strength'].default_value=.79
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    m=shader(ROOT/'Content/Models'/'Terminal.png')
    nodes=m.node_tree.nodes;surface=nodes.get('Principled BSDF');links=m.node_tree.links
    em=nodes.new('ShaderNodeAttribute');em.attribute_name='Glow'
    links.new(surface.inputs['Base Color'].links[0].from_socket,surface.inputs['Emission Color'])
    links.new(em.outputs['Fac'],surface.inputs['Emission Strength'])
    # Match the game renderer's backface culling on open glazing.
    geo=nodes.new('ShaderNodeNewGeometry')
    clear=nodes.new('ShaderNodeBsdfTransparent')
    mix=nodes.new('ShaderNodeMixShader')
    out=nodes.get('Material Output')
    links.new(geo.outputs['Backfacing'],mix.inputs[0])
    links.new(surface.outputs[0],mix.inputs[1]);links.new(clear.outputs[0],mix.inputs[2])
    links.new(mix.outputs[0],out.inputs['Surface'])
    camera=bpy.data.cameras.new('Review')
    camera.clip_start=.1;camera.clip_end=160000
    camera.sensor_fit='VERTICAL';camera.sensor_height=32
    obj=bpy.data.objects.new('Review',camera);bpy.context.collection.objects.link(obj);s.camera=obj
    for name,height,pos,tint in [('Quay',-5,(-71600,0),(.28,.266,.229,1)),('Ocean',-201,(0,0),(.064,.19,.25,1))]:
        bpy.ops.mesh.primitive_plane_add(size=160000,location=(*pos,height))
        floor=bpy.context.object
        fm=bpy.data.materials.new(name=name);fm.diffuse_color=tint
        floor.data.materials.append(fm)
    light=bpy.data.lights.new('Sun','SUN');light.energy=3.41;light.angle=.094
    light.color=(1,.891,.746)
    sun=bpy.data.objects.new('Sun',light);bpy.context.collection.objects.link(sun)
    directory=HERE/'review' if args.scratch else ROOT/'Content/Models'
    paths=list(sorted(directory.glob('Terminal*.bwm')))
    assert paths
    if args.breach:
        # Follow the same parent-child dependencies exported to the game.
        omit={'TerminalArchWestN','TerminalLandSouth','TerminalPaneTopWestC'}
        links=re.findall(r'\{TEXT\("(Terminal\w+)"\),TEXT\("(Terminal\w+)"\)\}',(HERE/'Terminal.inl').read_text())
        assert links
        previous=set()
        while omit!=previous:
            previous=omit.copy()
            omit.update(child for parent,child in links if parent in previous)
        args.omit.extend(sorted(omit))
    for path in paths:
        if path.stem in args.omit:continue
        if (path.stem=='TerminalLow')!=args.proxy:continue
        if args.level and not args.scratch and not args.proxy:path=ROOT/'Art/World/LOD'/(path.stem+'_'+str(args.level)+'.bwm')
        part=mesh(path,m,[0,0,0],[0,0,0,1])
        v=read(path)[0]
        attr=part.data.attributes.new(name='Glow',type='FLOAT',domain='POINT')
        attr.data.foreach_set('value',np.ascontiguousarray(v['prop'][:,2],np.float32))
    for x in [-924,310,1191]:
        for y in [-487,321,1031]:
            lamp('Ticket hall',coord((x,y,46)),(0,0,237),620000,271,(1,.82,.59))
    for y in [-440,338,1080]:
        lamp('Mezzanine',coord((-45,y,488)),(0,0,263),630000,301,(1,.87,.71))
    for name in args.views:
        pos,focus,lens,size,exposure=CAMERAS[name]
        dx=1. if pos[0]<-700 else -.7
        sun.rotation_euler=Vector((dx,.47,-.74)).to_track_quat('-Z','Y').to_euler()
        obj.location=coord(pos)
        obj.rotation_euler=(coord(focus)-obj.location).to_track_quat('-Z','Y').to_euler()
        camera.lens=lens
        s.render.resolution_x,s.render.resolution_y=size;s.view_settings.exposure=exposure
        suffix='Proxy' if args.proxy else ('Breach' if args.breach else str(args.level))
        s.render.filepath=str(HERE/(name+suffix+'.png'))
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':main()
