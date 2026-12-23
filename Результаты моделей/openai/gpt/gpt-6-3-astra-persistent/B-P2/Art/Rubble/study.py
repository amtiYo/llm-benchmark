"""Offline studio and representative floor views of Breakwater debris."""
import os,sys,math,argparse
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/'People'))
from show import shader,mesh,lamp,coord,read

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('names',nargs='+')
    parser.add_argument('--out',default='review.png')
    parser.add_argument('--width',type=int,default=980)
    parser.add_argument('--height',type=int,default=615)
    parser.add_argument('--samples',type=int,default=5)
    parser.add_argument('--yaw',type=float,default=64)
    parser.add_argument('--elev',type=float,default=26)
    parser.add_argument('--lens',type=float,default=72)
    parser.add_argument('--level',type=int,default=0)
    parser.add_argument('--zoom',type=float,default=1)
    parser.add_argument('--focus',nargs=3,type=float)
    parser.add_argument('--distance',type=float)
    parser.add_argument('--exposure',type=float,default=.21)
    parser.add_argument('--nofloor',action='store_true')
    parser.add_argument('--chunks',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=args.samples
    s.cycles.max_bounces=3;s.cycles.use_denoising=True
    s.render.threads_mode='FIXED';s.render.threads=3
    s.render.resolution_x=args.width;s.render.resolution_y=args.height
    s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
    s.world=bpy.data.worlds.new('Studio');s.world.use_nodes=True
    bg=s.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value=(.24,.31,.39,1)
    bg.inputs['Strength'].default_value=.69
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=args.exposure
    prefix='Rubble'
    m=shader(ROOT/'Content/Models'/(prefix+'.png'))
    light=[]
    for key,power,radius,h in [('Sun',1,5,(1,.9,.77)),('Fill',.25,8,(.68,.8,1)),('Rim',.66,4,(1,.87,.75))]:
        la=bpy.data.lights.new(key,'AREA');la.shape='DISK';la.color=h
        obj=bpy.data.objects.new(key,la);bpy.context.collection.objects.link(obj)
        light.append((obj,power,radius))
    camera=bpy.data.cameras.new('Review')
    camera.lens=args.lens;camera.clip_start=.1;camera.clip_end=180000
    camera.sensor_fit='VERTICAL';camera.sensor_height=32
    obj=bpy.data.objects.new('Review',camera);bpy.context.collection.objects.link(obj);s.camera=obj
    if not (args.nofloor or args.chunks):
        bpy.ops.mesh.primitive_plane_add(size=160000,location=(0,0,-.18))
        floor=bpy.context.object
        fm=bpy.data.materials.new(name='Base');fm.use_nodes=True
        fm.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.105,.096,.081,1)
        fm.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.9
        floor.data.materials.append(fm)
    if args.chunks:
        for i,name in enumerate(args.names):
            path=ROOT/'Content/Models'/(prefix+name+'.bwm') if not args.level else ROOT/'Art/World/LOD'/(prefix+name+'_'+str(args.level)+'.bwm')
            part=mesh(path,m,[0,62*(3-i%7),77-67*(i//7)],[0,0,0,1])
            part.rotation_mode='XYZ';part.rotation_euler=(.91+(i%3)*.51,.72-.33*(i%4),-1.11+.19*(i%5))
        focus=coord((0,0,47))
        lamp('High',focus,[220,-180,320],2290000,163,(1,.91,.74))
        lamp('Side',focus,[110,236,99],980000,110,(.76,.86,1))
        lamp('Rim',focus,[-240,81,172],1340000,134,(1,.96,.89))
        obj.location=focus+coord([394,0,183])
        obj.rotation_euler=(focus-obj.location).to_track_quat('-Z','Y').to_euler()
        s.render.filepath=str(HERE/args.out)
        bpy.ops.render.render(write_still=True)
        return
    for name in args.names:
        path=ROOT/'Content/Models'/(prefix+name+'.bwm') if not args.level else ROOT/'Art/World/LOD'/(prefix+name+'_'+str(args.level)+'.bwm')
        part=mesh(path,m,[0,0,0],[0,0,0,1])
        points=read(path)[0]['pos'].astype(float)*np.array([1,-1,1])
        yaw=math.radians(args.yaw);el=math.radians(args.elev)
        normal=np.array([math.cos(el)*math.cos(yaw),-math.cos(el)*math.sin(yaw),math.sin(el)])
        axis=np.array([math.sin(yaw),math.cos(yaw),0])
        vert=np.cross(normal,axis)
        center=(points.max(axis=0)+points.min(axis=0))*.5
        span=max(np.ptp(points@vert),np.ptp(points@axis)*args.height/args.width)
        depth=np.ptp(points@normal)
        dist=(span*camera.lens/camera.sensor_height*1.12+depth*.39)/args.zoom
        focus=coord(args.focus) if args.focus else Vector(center)
        if args.distance:dist=args.distance
        obj.location=focus+Vector(normal)*dist
        obj.rotation_euler=(focus-obj.location).to_track_quat('-Z','Y').to_euler()
        for (ob,energy,radius),loc in zip(light,[(.81,.62,1.14),(.35,-.84,.49),(-.83,-.4,.74)]):
            ob.location=focus+Vector(loc)*span*2.1
            ob.rotation_euler=(focus-ob.location).to_track_quat('-Z','Y').to_euler()
            ob.data.size=radius*span*.19
            ob.data.energy=energy*span*span*87
        s.render.filepath=str(HERE/(args.out if len(args.names)==1 else name+'_'+str(args.level)+'.png'))
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(part,do_unlink=True)
if __name__=='__main__':main()
