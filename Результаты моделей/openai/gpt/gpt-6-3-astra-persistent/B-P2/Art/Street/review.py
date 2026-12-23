"""Offline look development. Original Casa walls in the actual game positions.
The neutral environment deliberately avoids baking a particular town layout.
"""
from pathlib import Path
import math,sys,argparse,re
import numpy as np
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1];MODELS=ROOT/'Content/Models';LOD=ROOT/'Art/World/LOD'
sys.path.insert(0,str(HERE.parent/'People'))
from show import shader,mesh,read,coord,lamp
import show
def consistent(path):
    # Casa exports include both triangle windings. Apply the same normal
    # check as IslandImportCommandlet before reflecting the Y axis for Blender.
    r,f=read(path)
    xyz=r['pos'][f]
    cross=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
    bad=np.sum(cross*np.sum(r['normal'][f],axis=1),axis=1)<0
    f[bad]=f[bad,::-1]
    return r,f
show.read=consistent
SHOPS=['Forno','Cesta','Cala','Berto','Levante','Sole']
STYLE=[1,0,3,2,1,2]
CAMERAS={
    'Street':((1188,213,162),(0,0,196),36,(1542,807),.47),
    'Angle':((935,-763,174),(26,-31,192),34,(1466,831),.41),
    'Walk':((305,-958,155),(80,-263,176),24,(1362,861),.47),
    'Dusk':((836,571,174),(16,44,149),28,(1351,844),.84),
    'Door':((326,-315,154),(-89,-109,157),23,(1301,874),.59),
    'Display':((276,416,161),(2,240,129),28,(1322,878),.51),
    'Counter':((-311,-75,163),(-117,279,126),23,(1305,859),1.01),
    'Aisle':((-352,-344,155),(-179,221,122),23,(1291,855),1.11),
    'Window':((-306,-224,165),(-69,-486,111),23,(1320,864),1.11),
    'Stock':((-309,291,167),(-367,59,126),22,(1311,877),1.13),
    'Shelf':((-303,-11,159),(-478,191,134),22,(1294,843),1.08),
    'Back':((-557,457,169),(-146,48,128),25,(1281,854),1.11),
    'Reverse':((-237,556,157),(-146,-271,143),23,(1289,847),1.09),
    'Rear':((-287,-292,154),(-194,-597,121),24,(1291,867),1.04),
    'Entry':((42,-170,161),(-284,-53,138),21,(1288,843),1.11),
    'Lane':((-382,24,164),(-88,-161,136),24,(1307,851),1.07),
    'Side':((-263,273,158),(-135,581,131),24,(1318,868),1.17),
    'Threshold':((114,-67,158),(-73,-182,139),25,(1306,862),.74),
    'Right':((316,661,165),(54,371,125),21,(1316,858),.57),
    'Left':((265,-677,157),(56,-487,121),22,(1299,853),.59),
    'Plan':((-233,0,1680),(-234,0,0),34,(1491,923),.44)
}
def viewMaterial():
    m=shader(None)
    links=m.node_tree.links;nodes=m.node_tree.nodes
    surface=nodes.get('Principled BSDF')
    links.remove(surface.inputs['Roughness'].links[0]);surface.inputs['Roughness'].default_value=.79
    links.remove(surface.inputs['Metallic'].links[0]);surface.inputs['Metallic'].default_value=.073
    return m
def equipment(path):
    m=shader(path)
    nodes=m.node_tree.nodes;surface=nodes.get('Principled BSDF');links=m.node_tree.links
    em=nodes.new('ShaderNodeAttribute');em.attribute_name='Glow'
    links.new(surface.inputs['Base Color'].links[0].from_socket,surface.inputs['Emission Color'])
    links.new(em.outputs['Fac'],surface.inputs['Emission Strength'])
    geo=nodes.new('ShaderNodeNewGeometry');clear=nodes.new('ShaderNodeBsdfTransparent')
    mix=nodes.new('ShaderNodeMixShader')
    out=nodes.get('Material Output')
    links.new(geo.outputs['Backfacing'],mix.inputs[0])
    links.new(surface.outputs[0],mix.inputs[1]);links.new(clear.outputs[0],mix.inputs[2])
    links.new(mix.outputs[0],out.inputs['Surface'])
    return m
def environment(style,depth,cut):
    m=viewMaterial()
    def casa(name,x,y,z,yaw=0):
        a=math.radians(yaw)*.5
        mesh(MODELS/('Casa'+name+'.bwm'),m,[x,y,z],[0,0,math.sin(a),math.cos(a)])
    for name,height,size,tint in [('Paving',-13,19000,(.27,.254,.231,1)),('Street',-21,27000,(.13,.14,.14,1))]:
        bpy.ops.mesh.primitive_plane_add(size=size,location=(277-size*.5 if name=='Paving' else 0,0,height))
        floor=bpy.context.object
        fm=bpy.data.materials.new(name=name);fm.diffuse_color=tint;floor.data.materials.append(fm)
    for k in range(depth):
        x=-170-340*k
        for sign in (-1,1):
            t='View' if k==depth-1 or (k==0 and sign<0) else 'Wall'
            casa(t+str(style),x,680*sign,0,90*sign)
            if not cut:casa(t+str(style),x,680*sign,315,90*sign)
        for i in range(4):
            y=(i+.5)*340-680
            casa('Floor'+str(style%2),x,y,0)
            casa('Base',x,y,-18)
            if k==0 and not cut:
                casa(('Entry' if i==1 else 'View')+str(style),0,y,315)
                if i==1:casa('Balcony'+str(style%2),0,y,315)
            if (k!=depth-1 or i in (0,3)) and not cut:casa('Floor'+str(style%2),x,y,315)
            if not cut:casa('Floor3',x,y,630)
    for sign in (-1,1):
        for z in ([0] if cut else [0,315]):
            casa('Post'+str(style),0,680*sign,z)
            casa('Drain',0,665*sign,z)
    for i in range(4):
        y=(i+.5)*340-680
        if depth==3:casa(('Entry' if i in (0,3) else 'Wall')+'5',-680,y,0)
        t='Entry' if i==3 else ('View' if i%2==0 else 'Wall')
        casa(t+str(style),-340*depth,y,0,180)
        if not cut:casa('View'+str(style),-340*depth,y,315,180)
    casa('Stair0',-340*depth+163,0,0,90)

def render(args,key):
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
    m=equipment(MODELS/'Street.png' if args.game else HERE/'proof.png')
    camera=bpy.data.cameras.new('Review')
    camera.clip_start=.1;camera.clip_end=160000
    camera.sensor_fit='VERTICAL';camera.sensor_height=32
    obj=bpy.data.objects.new('Review',camera);bpy.context.collection.objects.link(obj);s.camera=obj
    light=bpy.data.lights.new('Sun','SUN');light.energy=3.41;light.angle=.094
    light.color=(1,.891,.746)
    sun=bpy.data.objects.new('Sun',light);bpy.context.collection.objects.link(sun)
    directory=(LOD if args.level and not args.proxy else MODELS) if args.game else HERE/'proof'
    paths=list(sorted(directory.glob('Street'+key+'*.bwm')))
    assert paths
    environment(STYLE[SHOPS.index(key)],args.depth,args.views==['Plan'])
    for path in paths:
        name=path.stem[len('Street'+key):]
        if name.split('_')[0] in args.omit:continue
        if (name=='Low')!=args.proxy:continue
        if not args.proxy:
            if args.level and not name.endswith('_'+str(args.level)):continue
            if not args.level and '_' in name:continue
        part=mesh(path,m,[0,0,0],[0,0,0,1])
        v=read(path)[0]
        attr=part.data.attributes.new(name='Glow',type='FLOAT',domain='POINT')
        attr.data.foreach_set('value',np.ascontiguousarray(v['prop'][:,2],np.float32))
    for y in [-469,24,427]:
        lamp('Interior',coord((-198,y,66)),(0,0,184),287000,154,(1,.79,.51) if key not in ('Cala','Berto') else (.68,.85,1.))
    for name in args.views:
        pos,focus,lens,size,exposure=CAMERAS[name]
        dx=-1.
        sun.rotation_euler=Vector((dx,-.43,-.78)).to_track_quat('-Z','Y').to_euler()
        light.energy=3.64 if name!='Dusk' else .16
        bg.inputs['Strength'].default_value=.79 if name!='Dusk' else .22
        obj.location=coord(pos)
        obj.rotation_euler=(coord(focus)-obj.location).to_track_quat('-Z','Y').to_euler()
        camera.lens=lens
        s.render.resolution_x,s.render.resolution_y=size;s.view_settings.exposure=exposure
        suffix='Proxy' if args.proxy else ('Breach' if args.omit else str(args.level))
        s.render.filepath=str(HERE/(key+name+suffix+'.png'))
        bpy.ops.render.render(write_still=True)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('views',nargs='+',choices=CAMERAS)
    parser.add_argument('--level',type=int,default=0)
    parser.add_argument('--depth',type=int,default=3)
    parser.add_argument('--scale',type=int,default=74)
    parser.add_argument('--samples',type=int,default=5)
    parser.add_argument('--omit',nargs='+',default=[])
    parser.add_argument('--keys',nargs='+',default=SHOPS)
    parser.add_argument('--proxy',action='store_true')
    parser.add_argument('--game',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    for name in args.keys:render(args,name)
if __name__=='__main__':main()
