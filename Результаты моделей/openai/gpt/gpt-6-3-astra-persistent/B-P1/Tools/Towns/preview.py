"""Small CPU-only look-development scene for checking exported RIP1 data.

Usage: Tools/Towns/preview.sh chest container --yaw 45 --elevation 19
"""
import bpy
import argparse
import sys
import os
import math
import json
from pathlib import Path
import numpy as np
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
TEMP=ROOT/'Saved'/'Tests'/'Towns'
FORGE=ROOT/'Content'/'Forge'
ap=argparse.ArgumentParser()
ap.add_argument('names',nargs='+')
ap.add_argument('--yaw',type=float,default=32)
ap.add_argument('--elevation',type=float,default=21)
ap.add_argument('--res',type=int,default=960)
ap.add_argument('--samples',type=int,default=7)
ap.add_argument('--lod',type=int,default=0)
ap.add_argument('--suffix',default='')
ap.add_argument('--eye',nargs=3,type=float)
ap.add_argument('--target',nargs=3,type=float)
ap.add_argument('--sun',type=float,default=26.)
ap.add_argument('--fov',type=float,default=42.)
ap.add_argument('--wide',action='store_true')
ap.add_argument('--aftermath',action='store_true',help='Arrange ruined house sections around a rubble pile')
ap.add_argument('--resort',action='store_true',help='Include the pool court and pavilions with the hotel')
ap.add_argument('--street',action='store_true',help='Dress the street at the edge of a villa plot')
ap.add_argument('--airfield',action='store_true',help='Assemble the airport concourse or the road sign lineup')
ap.add_argument('--skylight',action='store_true',help='Approximate the runtime unshadowed sky contribution in interiors')
ap.add_argument('--works',action='store_true',help='Assemble the turbine hall, steam separator, bridge and stack')
ap.add_argument('--weather',action='store_true',help='Include the APEX observatory campus around the selected building')
ap.add_argument('--bearing',type=float,default=-19.,help='Radar heading in degrees relative to the observation tower')
ap.add_argument('--lift',type=float,default=0.,help='Launch height above the radiosonde cradle, in metres')
ap.add_argument('--staging',action='store_true')
args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])

if args.staging:
    FORGE=TEMP/'Staging'
LAYOUT=json.loads((FORGE/'town_layout.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=args.samples
scene.cycles.max_bounces=4
scene.cycles.diffuse_bounces=2
scene.cycles.glossy_bounces=3
scene.cycles.use_denoising=True
scene.render.threads_mode='FIXED'
scene.render.threads=3
scene.render.resolution_x=args.res
scene.render.resolution_y=int(args.res*(9/16 if args.wide else .76))
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.15
world=scene.world=bpy.data.worlds.new('Gulf haze')
world.use_nodes=True
bg=world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(.51,.71,1.,1)
bg.inputs['Strength'].default_value=.94

def light(name,kind,position,energy,c):
    data=bpy.data.lights.new(name,kind)
    data.energy=energy
    data.color=c
    obj=bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    obj.location=position
    obj.rotation_euler=(-Vector(position)).to_track_quat('-Z','Y').to_euler()
    return obj

t=math.radians(args.sun)
sun=light('Hard afternoon key','SUN',(-math.cos(t),math.sin(t),1.25),3.7,(1.,.809,.581))
sun.data.angle=math.radians(3.)
rim=light('Sea glare','SUN',(.72,-1,.29),.72,(.75,.87,1.))
rim.data.angle=math.radians(18.)
if args.skylight:
    for i,axis in enumerate(((1,1,1.3),(-1,1,1.3),(1,-1,1.3),(-1,-1,1.3))):
        sky=light('Diffuse sky '+str(i),'SUN',axis,.517,(.745,.886,1.))
        sky.data.use_shadow=False
        sky.data.angle=math.radians(27.)
bpy.ops.mesh.primitive_plane_add(size=2000,location=(0,0,-.013))
floor=bpy.context.object
floor_mat=bpy.data.materials.new('Neutral plinth')
floor_mat.diffuse_color=(.225,.222,.207,1)
floor.data.materials.append(floor_mat)

camdata=bpy.data.cameras.new('Preview lens')
cam=bpy.data.objects.new('Preview',camdata)
scene.collection.objects.link(cam)
scene.camera=cam
camdata.angle=math.radians(args.fov)
camdata.clip_start=.01
camdata.clip_end=4000

def shader():
    mat=bpy.data.materials.new('RIP1 preview')
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    links=mat.node_tree.links
    bs=nodes.get('Principled BSDF')
    def attr(name):
        attr=nodes.new('ShaderNodeAttribute')
        attr.attribute_type='GEOMETRY'
        attr.attribute_name=name
        return attr
    c=attr('Tint')
    links.new(c.outputs['Color'],bs.inputs['Emission Color'])
    links.new(attr('Light').outputs['Fac'],bs.inputs['Emission Strength'])
    links.new(attr('Microfacet').outputs['Fac'],bs.inputs['Roughness'])
    links.new(attr('Metal').outputs['Fac'],bs.inputs['Metallic'])
    uv=nodes.new('ShaderNodeTexCoord')
    atlas=ROOT/'Tools'/'Surfaces'/'Generated'/'T_Detail.bin'
    if atlas.exists():
        blob=atlas.read_bytes()
        width,height=np.frombuffer(blob,'<I',count=2)
        pixels=np.frombuffer(blob,'u1',offset=8).reshape((height,width,4))[:,:,[2,1,0,3]].astype(np.float32)/255
        pic=bpy.data.images.new('Salt, timber and steel',width=int(width),height=int(height),float_buffer=True)
        pic.colorspace_settings.name='Non-Color'
        pic.alpha_mode='CHANNEL_PACKED'
        pic.pixels.foreach_set(np.ascontiguousarray(pixels).ravel())
        def vector_op(operation,first,second=None):
            v=nodes.new('ShaderNodeVectorMath')
            v.operation=operation
            links.new(first,v.inputs[0])
            if isinstance(second,tuple):
                v.inputs[1].default_value=second
            elif second is not None:
                links.new(second,v.inputs[1])
            return v.outputs[0]
        def math_op(operation,first,second):
            a=nodes.new('ShaderNodeMath')
            a.operation=operation
            links.new(first,a.inputs[0])
            a.inputs[1].default_value=second
            return a.outputs[0]
        chart=vector_op('FRACTION',uv.outputs['UV'])
        scaled=vector_op('MULTIPLY',chart,(.953125,.953125,0))
        shifted=vector_op('ADD',scaled,(.0234375,.0234375,0))
        texel=vector_op('ADD',shifted,attr('Pattern').outputs['Vector'])
        cell=vector_op('MULTIPLY',texel,(.25,.5,1.))
        tex=nodes.new('ShaderNodeTexImage')
        tex.image=pic
        links.new(cell,tex.inputs['Vector'])
        split=nodes.new('ShaderNodeSeparateXYZ')
        links.new(tex.outputs['Color'],split.inputs[0])
        value=math_op('ADD',math_op('MULTIPLY',split.outputs['Z'],1.95),.025)
        tone=vector_op('MULTIPLY',c.outputs['Color'],attr('Stone tint').outputs['Vector'])
        rgb=vector_op('MULTIPLY',tone,value)
        links.new(rgb,bs.inputs['Base Color'])
        norm=nodes.new('ShaderNodeCombineXYZ')
        links.new(split.outputs['X'],norm.inputs['X'])
        links.new(split.outputs['Y'],norm.inputs['Y'])
        norm.inputs['Z'].default_value=1
        bump=nodes.new('ShaderNodeNormalMap')
        bump.inputs['Strength'].default_value=.88
        links.new(norm.outputs[0],bump.inputs['Color'])
        links.new(bump.outputs[0],bs.inputs['Normal'])
    else:
        links.new(c.outputs['Color'],bs.inputs['Base Color'])
    return mat

material=shader()

def load(name,offset=(0,0,0),yaw=0.,scale=(1.,1.,1.)):
    path=FORGE/(name+('_lod'+str(args.lod) if args.lod else '')+'.rip')
    if args.street and not path.exists():
        path=ROOT/'Content'/'Forge'/path.name
    data=path.read_bytes()
    assert data[:4]==b'RIP1'
    count,tri=np.frombuffer(data,'<I',count=2,offset=4)
    val=np.frombuffer(data,'<f',count=count*13,offset=12).reshape((-1,13))
    rgb=np.frombuffer(data,'u1',count=count*52,offset=12).reshape((-1,52))[:,48:52].astype(np.float32)/255
    rgb=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    idx=np.frombuffer(data,'<I',count=tri*3,offset=12+count*52).reshape((-1,3))[:,::-1]
    a=math.radians(yaw)
    c,s=math.cos(a),math.sin(a)
    axis=np.array([[c,-s,0],[-s,-c,0],[0,0,1]])
    pos=(val[:,:3]*np.asarray(scale))@axis+np.asarray(offset)*np.array([1,-1,1])
    normals=(val[:,3:6]/np.asarray(scale))@axis
    normals/=np.linalg.norm(normals,axis=1)[:,None]
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(pos.tolist(),[],idx.tolist())
    mesh.polygons.foreach_set('use_smooth',np.ones(tri,dtype=bool))
    mesh.update()
    mesh.normals_split_custom_set_from_vertices(normals.tolist())
    uv=mesh.uv_layers.new(name='Chart')
    uv.data.foreach_set('uv',np.ascontiguousarray(val[idx.ravel(),6:8]).ravel())
    tint=mesh.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
    tint.data.foreach_set('color',np.ascontiguousarray(rgb).ravel())
    for i,channel in enumerate(('Microfacet','Metal','Light')):
        attr=mesh.attributes.new(channel,'FLOAT','POINT')
        attr.data.foreach_set('value',np.ascontiguousarray(val[:,8+i]))
    addr=mesh.attributes.new('Pattern','FLOAT_VECTOR','POINT')
    ids=val[:,11]
    coords=np.stack([ids%4,ids//4,ids*0],axis=1)
    addr.data.foreach_set('vector',np.ascontiguousarray(coords).ravel())
    shade=mesh.attributes.new('Stone tint','FLOAT_VECTOR','POINT')
    stone=np.where((ids==6)[:,None],np.array((.49,.53,.56)),1.).astype(np.float32)
    shade.data.foreach_set('vector',np.ascontiguousarray(stone).ravel())
    mesh.materials.append(material)
    obj=bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(obj)
    return obj,pos

def unreal(v):
    return Vector((v[0],-v[1],v[2]))

def compose(pos):
    if args.eye:
        cam.location=unreal(args.eye)
        cam.rotation_euler=(unreal(args.target)-cam.location).to_track_quat('-Z','Y').to_euler()
        return
    yaw=math.radians(args.yaw)
    elev=math.radians(args.elevation)
    toward=Vector((math.cos(yaw)*math.cos(elev),-math.sin(yaw)*math.cos(elev),-math.sin(elev)))
    rotation=toward.to_track_quat('-Z','Y')
    cam.rotation_euler=rotation.to_euler()
    points=pos[pos[:,2]>=floor.location.z-.12]
    center=(points.max(axis=0)+points.min(axis=0))*.5
    basis=np.array(rotation.to_matrix())
    local=(points-center)@basis
    cx,cy=(local.max(axis=0)+local.min(axis=0))[:2]*.5
    off=np.array([cx,cy,0])
    local-=off
    center+=off@basis.T
    aspect=scene.render.resolution_x/scene.render.resolution_y
    ratio=math.tan(.5*camdata.angle)
    dist=np.maximum(np.abs(local[:,0]),aspect*np.abs(local[:,1]))*1.14/ratio+local[:,2]
    cam.location=Vector(center)-toward*float(dist.max())

for name in args.names:
    floor.location.z={'pier':-2.3,'bridge':-4.3,'span':-5.8,'pylon':-8.6,'pennants':-5.99,'sock':-2.65,'flywheel':-2.65}.get(name,-.014)
    jobs=[(part['mesh'],(0,0,0)) for part in LAYOUT[name]['parts']]
    if name in ('apex','gauge','sonde','forecast'):
        sys.path.insert(0,str(ROOT/'Tools'/'Towns'))
        from weather_site import preview_site
        jobs=preview_site(LAYOUT,name,args.weather,args.bearing,args.lift)
    if name=='stack':
        def place_works(k,p,yaw=0):
            if k in LAYOUT:
                jobs.extend((part['mesh'],p,yaw) for part in LAYOUT[k]['parts'])
        place_works('vent',(0,0,0))
        if args.works:
            place_works('dynamo',(0,-34.5,0))
            place_works('wellhead',(-49,7,0),180)
            place_works('conduit',(0,-17.5,0),-90)
            place_works('flywheel',(-3.2,-40.7,2.65))
    if name=='dynamo' and 'flywheel' in LAYOUT:
        jobs.append(('town_flywheel',(-3.2,-6.2,2.65)))
    if name=='tower':
        if (FORGE/'town_beacon.rip').exists():
            jobs.append(('town_beacon',(0,0,26.28),-23))
        if args.airfield:
            def at(key,p,yaw=0):
                if key in LAYOUT:
                    jobs.extend((part['mesh'],p,yaw) for part in LAYOUT[key]['parts'])
            at('terminal',(0,-20,0))
            at('tug',(-10.31,-8.19,.01),116)
            at('cart',(-8.82,-11.25,.01),116)
            at('mast',(-7.23,7.63,0))
            at('sock',(-7.23,7.63,7.36),28.3)
            at('sedan',(-8.37,-25.61,0),-105)
            for k in range(-4,3):
                at('lights',(-15,8.5*k,0),90)
    if name=='mast' and (FORGE/'town_sock.rip').exists():
        jobs.append(('town_sock',(0,0,7.36),66))
    if args.airfield and name=='guide_air':
        jobs=[]
        for key,y in [('give_way',-8.96),('guide_air',-5.79),('turn_left',-2.471),
                      ('guide_port_left',.958),('turn',4.412),('guide_air_left',7.981)]:
            jobs.append(('town_'+key,(0,y,0)))
    if args.airfield and name=='tug' and (FORGE/'town_cart.rip').exists():
        for d in (-3.4,-6.8):
            jobs.append(('town_cart',(d,0,0)))
    if name in ('bridge','span') and (FORGE/'town_pylon.rip').exists():
        for side in (-1,1):
            jobs.append(('town_pylon',(side*8,0,0)))
            if args.wide:
                jobs.extend([('town_bridge',(side*16,0,0)),('town_pylon',(side*24,0,0))])
    if name=='pole' and (FORGE/'town_wires.rip').exists() and args.wide:
        jobs.extend([('town_wires',(0,0,8.35)),('town_pole',(12,0,0))])
    if name=='turbine':
        jobs.append(('town_rotor',(-5.25,0,64)))
    if name=='hotel' and args.resort:
        jobs.append(('town_pool',(-23,0,0)))
        jobs.extend(('town_pavilion',(-23,17.4*side,0)) for side in (-1,1))
    if name=='walk':
        jobs=[]
        walk=['walk','walk_drain','walk_drop','walk_brick']
        for i,k in enumerate(walk):
            jobs.append(('town_'+k,(0,(i-1.5)*5,0)))
        jobs.append(('town_apron',(3.51,2.5,0)))
        floor_mat.use_nodes=True
        floor_mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.265,.184,.128,1)
        if args.street:
            live=json.loads((ROOT/'Content'/'Forge'/'town_layout.json').read_text())
            def place(key,p,yaw=0):
                entry=LAYOUT.get(key,live.get(key))
                if entry:
                    jobs.extend((part['mesh'],p,yaw) for part in entry['parts'])
            for i in range(-8,8):
                if i not in (-2,-1,0,1):
                    place(walk[(i+2)%4],(0,(i+.5)*5,0))
                place(walk[(i+1)%4],(-12.1,(i+.5)*5,0),180)
            for i in range(-1,2):
                place('pole',(.11,19*i-6.282,0),90)
                place('lamp',(-11.49,19*i-3.082,0),180)
                place(('cabana','villa','cantina')[i+1],(10.169 if i!=1 else 11.113,2.5+21*i,0))
                if i:
                    place('apron',(3.51,2.5+21*i,0))
                place(('clinic','casita','villa')[i+1],(-22.713,2.5+21*i,0),180)
                place('apron',(-15.53,2.5+21*i,0),180)
                if i<1:
                    jobs.append(('town_wires',(.11,19*i-6.282,8.35),90,(19./12.,1.,1.)))
                    place('pennants',(.11,19*i+3.218,6.91),90.)
            place('shelter',(2.436,-7.631,0))
            place('cafe',(4.171,14.661,0))
            place('bikes',(2.689,7.413,0))
            place('vines',(4.467,-2.962,0))
            place('vines',(5.637,17.713,0))
            place('fence',(1.966,-1.948,0))
            place('fence',(6.414,11.793,0),-90)
            place('fence',(-14.538,-1.83,0),180)
            place('stall',(-14.98,12.763,0),180)
            place('garden',(-14.163,7.796,0),180)
            for x,y,a in ((-14.296,-6.341,0),(1.72,10.181,4),(1.879,18.792,-17),
                          (1.704,-12.226,-8),(1.693,-2.236,190),(4.793,7.319,3),
                          (9.282,11.511,87),(-15.691,17.814,11)):
                place('thicket',(x,y,0),a)
            for x,y,a in ((-2.09,2.711,8),(-9.928,7.812,-13),(1.236,26.438,15)):
                place('fronds',(x,y,0),a)
            for x,y,z,a in ((-.17,-4.271,.151,8),(-10.11,-3.53,0,-12),(-2.324,11.541,0,-2),
                            (-.232,17.786,.151,0),(2.984,4.817,0,-6)):
                place('litter',(x,y,z),a)
    if name=='arch' and args.wide and (FORGE/'town_chest.rip').exists():
        jobs.extend(('town_chest',tuple(p)) for p in LAYOUT[name]['loot'])
    if name=='rubble' and args.aftermath:
        jobs=[('town_ruin_wall',(-3.189,-3.121,0),3.7),('town_ruin_door',(-3.118,2.819,0),-2.1),
              ('town_ruin_slab',(2.617,2.226,0),181.4),('town_rubble',(.621,-1.487,0),64.1),
              ('town_rubble',(2.483,-3.836,0),162.7)]
    loaded=[load(*job) for job in jobs]
    compose(np.concatenate([arr for obj,arr in loaded],axis=0))
    path=TEMP/(name+args.suffix+'.png')
    scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    for obj,pos in loaded:
        mesh=obj.data
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.meshes.remove(mesh)
    print('Rendered',path)
