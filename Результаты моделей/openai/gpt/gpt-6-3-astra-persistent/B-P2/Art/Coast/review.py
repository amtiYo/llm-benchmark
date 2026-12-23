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
    'Tower':((4690,2880,1181),(0,0,1370),51,(777,1114),.21),
    'Porch':((1519,430,168),(345,0,227),42,(1112,770),.36),
    'Lamp':((1618,-657,2453),(0,0,2326),43,(1070,791),.24),
    'Crown':((1350,1135,3261),(0,0,2254),49,(1070,791),.19),
    'Ascent':((317,-20,166),(-159,107,208),23,(962,702),.54),
    'Hall':((-203,-94,171),(240,51,169),22,(962,702),.58),
    'Galley':((26,374,2297),(-157,108,2161),23,(945,690),.14),
    'Bell':((3660,-2345,670),(0,-116,735),61,(1128,885),.36),
    'Church':((3270,1820,471),(0,-61,659),49,(1112,860),.36),
    'Altar':((619,75,171),(-574,-12,251),23,(1128,800),.63),
    'Door':((-511,82,168),(630,-24,277),22,(1112,801),.51),
    'Clock':((1843,-763,975),(632,-473,1034),34,(944,1024),.24),
    'Eaves':((-1860,2053,1517),(-104,0,604),43,(1200,895),.27),
    'Mosaic':((-138,54,164),(-618,-12,175),29,(997,767),.59),
    'Landing':((752,-575,998),(573,-463,937),22,(945,690),.14)
}
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('views',nargs='+',choices=CAMERAS)
    parser.add_argument('--level',type=int,default=0)
    parser.add_argument('--scale',type=int,default=100)
    parser.add_argument('--samples',type=int,default=5)
    parser.add_argument('--omit',nargs='+',default=[])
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
    m=shader(ROOT/'Content/Models'/'CoastTown.png')
    nodes=m.node_tree.nodes;surface=nodes.get('Principled BSDF');links=m.node_tree.links
    em=nodes.new('ShaderNodeAttribute');em.attribute_name='Glow'
    links.new(surface.inputs['Base Color'].links[0].from_socket,surface.inputs['Emission Color'])
    links.new(em.outputs['Fac'],surface.inputs['Emission Strength'])
    camera=bpy.data.cameras.new('Review')
    camera.clip_start=.1;camera.clip_end=160000
    camera.sensor_fit='VERTICAL';camera.sensor_height=32
    obj=bpy.data.objects.new('Review',camera);bpy.context.collection.objects.link(obj);s.camera=obj
    bpy.ops.mesh.primitive_plane_add(size=160000,location=(0,0,-12.1))
    floor=bpy.context.object
    fm=bpy.data.materials.new(name='Base');fm.diffuse_color=(.21,.222,.227,1)
    floor.data.materials.append(fm)
    light=bpy.data.lights.new('Sun','SUN');light.energy=3.56;light.angle=.099
    light.color=(1,.885,.724)
    sun=bpy.data.objects.new('Sun',light);bpy.context.collection.objects.link(sun)
    sun.rotation_euler=Vector((-.9,.41,-.68)).to_track_quat('-Z','Y').to_euler()
    old=[];previous=None
    for name in args.views:
        prefix='CoastL' if name in list(CAMERAS)[:7] else 'CoastC'
        if prefix!=previous:
            for part in old:bpy.data.objects.remove(part,do_unlink=True)
            old=[]
            paths=list(sorted((ROOT/'Content/Models').glob(prefix+'*.bwm')))
            assert paths,prefix
            for path in paths:
                if path.stem in args.omit:continue
                if args.level:path=ROOT/'Art/World/LOD'/(path.stem+'_'+str(args.level)+'.bwm')
                part=mesh(path,m,[0,0,0],[0,0,0,1])
                v=read(path)[0]
                attr=part.data.attributes.new(name='Glow',type='FLOAT',domain='POINT')
                attr.data.foreach_set('value',np.ascontiguousarray(v['prop'][:,2],np.float32))
                old.append(part)
            if prefix=='CoastL':
                old.append(lamp('Sky bounce',coord((0,0,80)),(89,-91,273),336000,186,(.96,.79,.64)))
            else:
                for x,power in [(274,597000),(-284,517000),(-574,138000)]:
                    old.append(lamp('Skylight',coord((x,0,95)),(89,37,278),power,311,(.98,.86,.72)))
            previous=prefix
        pos,focus,lens,size,exposure=CAMERAS[name]
        obj.location=coord(pos)
        obj.rotation_euler=(coord(focus)-obj.location).to_track_quat('-Z','Y').to_euler()
        camera.lens=lens
        s.render.resolution_x,s.render.resolution_y=size;s.view_settings.exposure=exposure
        s.render.filepath=str(HERE/(name+str(args.level)+'.png'))
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':main()
