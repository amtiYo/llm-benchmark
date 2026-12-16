"""Collision and archive geometry regression tests for the island power station."""
import math
import numpy as np
from volta import (WORKS_LAYOUT,WORKS_PATH,WORKS_PARTS,WORKS_CACHES,FLOOR,
                   TRANSFER,MEZZ,polar)

def ring_route():
    return [polar(13.18,math.radians(15*j)-.5*math.pi,TRANSFER) for j in range(25)]

def routes(key):
    if key=='stack':
        return [ring_route(),
                [(-16.1,0.,0.),(-11.83,0.,FLOOR),(0.,0.,FLOOR),(11.83,0.,FLOOR),(16.1,0.,0.)],
                [(0.,-16.1,0.),(0.,-11.83,FLOOR),(0.,0.,FLOOR),(0.,11.83,FLOOR),(0.,16.1,0.)]]
    if key=='vent':
        return [[(-3.65,0.,FLOOR),(0.,0.,FLOOR),(3.65,0.,FLOOR)],
                [(0.,-3.65,FLOOR),(0.,0.,FLOOR),(0.,3.65,FLOOR)]]
    if key=='dynamo':
        return [WORKS_PATH,[(-12.4,0.,0.),(0.,0.,FLOOR),(11.86,0.,0.)]]
    if key=='conduit':
        return [[(-2.608,0.,TRANSFER),(2.426,0.,TRANSFER)]]
    if key=='wellhead':
        return [[(-11.8,0.,0.),(0.,0.,FLOOR),(11.8,0.,0.)]]
    return []

def launch_intrusion(xyz):
    """Clip the cylinder as a circumscribed regular polygon. Its apothem is
    6.5 m, so a clear test establishes that the round volume is also clear.
    """
    poly=xyz[np.logical_and((xyz[:,:,2]>.37).any(1),(abs(xyz[:,:,:2].mean(1))<19.).all(1))]
    if not len(poly):
        return False
    for i in range(40):
        a=i*math.tau/40
        poly=poly[(math.cos(a)*poly[:,:,0]+math.sin(a)*poly[:,:,1]<6.5).any(1)]
        if not len(poly): return False
    return True


def works_geometry(key,name,entry,xyz):
    issues=[]
    if key in ('stack','vent') and launch_intrusion(xyz):
        issues.append(f'{name} obstructs the 6.5 m radius launch shaft')
    if key=='flywheel':
        pts=xyz.reshape(-1,3)
        if np.hypot(pts[:,1],pts[:,2]).max()>2.146 or abs(pts[:,0]).max()>.739:
            issues.append(f'{name} exceeds the moving flywheel volume')
    if key=='dynamo':
        blocked=rotor_intersection(xyz)
        if blocked is not None:issues.append(f'{name} fouls the rotating wheel at {blocked}')
    issues.extend(steam_clear(key,name,xyz))
    p0,yaw,_=WORKS_LAYOUT[key]
    p=xyz.reshape(-1,3)
    a=math.radians(yaw)
    x=p0[0]+math.cos(a)*p[:,0]-math.sin(a)*p[:,1]
    y=p0[1]+math.cos(a)*p[:,1]+math.sin(a)*p[:,0]
    if np.hypot(x,y).max()>53.0:
        issues.append(f'{name} would extend beyond the level site')
    if (y.min()<8. and key!='wellhead') or (key=='wellhead' and y.max()>-8.):
        issues.append(f'{name} interferes with the centre road or aircraft lane')
    return issues

def sections(key,entry,walk,collide,offset):
    issues=[]
    if key in WORKS_PARTS:
        assert [p['mesh'] for p in entry['parts']]==['town_'+key+'_'+s for s in WORKS_PARTS[key]]
        assert entry['loot']==[list(p) for p in WORKS_CACHES[key]]
    if key=='flywheel':
        if entry['loot'] or any(p['boxes'] for p in entry['parts']):
            issues.append('The animated flywheel needs a clear static envelope')
        return issues
    if key in ('stack','vent'):
        bx=collide(entry)
        dx,dy=offset(bx[:,0],bx[:,1],bx[:,3],bx[:,4],bx[:,6],bx[:,7])
        r=np.hypot(np.maximum(0,dx),np.maximum(0,dy))
        if ((r<6.5)&(bx[:,2]+bx[:,5]*.5>.37)).any():
            issues.append('A solid blocks the upward launch volume')
    for i,points in enumerate(routes(key)):
        if key=='stack' and i:continue
        issues.extend(walk(entry,points))
        if key in ('stack','dynamo'):
            bare=dict(parts=entry['parts'][:(2 if key=='stack' else 3)])
            issues.extend(walk(bare,points))
    return issues

def campus(layout,walk):
    """Repeat the crossing with the five fixed cases in their in-game poses."""
    issues=assembled_route(layout,walk)
    if issues or 'chest' not in layout or any(k not in layout for k in WORKS_LAYOUT):
        return issues
    equipped=dict(layout)
    for key,slots,yaw in (('stack',(0,5),90.),('dynamo',(2,5),0.),('wellhead',(1,),0.)):
        entry=layout[key]
        cases=[]
        angle=math.radians(yaw)
        c,s=math.cos(angle),math.sin(angle)
        for i in slots:
            x,y,z=entry['loot'][i]
            for part in layout['chest']['parts']:
                boxes=[]
                for b in part['boxes']:
                    u,v,h=b[:3]
                    boxes.append([x+c*u-s*v,y+s*u+c*v,z+h,*b[3:6],yaw+(b[6] if len(b)==7 else 0.)])
                cases.append(dict(boxes=boxes))
        equipped[key]=dict(parts=entry['parts']+cases)
    issues.extend(assembled_route(equipped,walk))
    for path in routes('wellhead'):
        issues.extend(walk(equipped['wellhead'],path))
    return issues

def assembled_route(layout,walk):
    from copy import deepcopy
    if 'stack' in layout and 'vent' in layout:
        both=dict(parts=layout['stack']['parts']+layout['vent']['parts'])
        for path in routes('stack')[1:]:
            issues=walk(both,path)
            if issues:return issues
    if not all(name in layout for name in ('stack','dynamo','conduit')):return []
    def point(name,p):
        origin,yaw,size=WORKS_LAYOUT[name]
        a=math.radians(yaw)
        x,y,z=p
        return origin[0]+x*math.cos(a)-y*math.sin(a),origin[1]+x*math.sin(a)+y*math.cos(a),origin[2]+z
    parts=[]
    for key in ('stack','dynamo','conduit'):
        for part in deepcopy(layout[key]['parts']):
            for b in part['boxes']:
                b[:3]=point(key,b[:3])
                b[6:]=[WORKS_LAYOUT[key][1]+(b[6] if len(b)==7 else 0.)]
            parts.append(part)
    path=[point('dynamo',p) for p in WORKS_PATH]
    path.extend([point('conduit',p) for p in reversed(routes('conduit')[0])])
    path.extend([point('stack',p) for p in ring_route()])
    return walk(dict(parts=parts),path)


def rotor_intersection(xyz):
    """Clip the complete hull of the swept wheel against all stationary
    parts. An axle of 0.215 m radius may enter from either end. The test
    cylinder is slightly larger and wider than any rotating surface.
    """
    poly=xyz-np.asarray((-3.2,-6.2,2.65))
    planes=[(np.array((1.,0.,0.)),.699),(np.array((-1.,0.,0.)),.699)]
    for i in range(40):
        a=i*math.tau/40
        planes.append((np.array((0.,math.cos(a),math.sin(a))),2.153))
    for normal,d in planes:
        poly=poly[(poly@normal<d).any(1)]
        if not len(poly): return None
    for tri in poly:
        shape=list(tri)
        for normal,d in planes:
            temp=[]
            for a,b in zip(shape,shape[1:]+shape[:1]):
                r,s=a@normal-d,b@normal-d
                if r<=0.:temp.append(a)
                if r*s<0:temp.append(a+(b-a)*r/(r-s))
            shape=temp
        for p in shape:
            if math.hypot(*p[1:])>.215:return p+(-3.2,-6.2,2.65)
    return None

STEAM_POINTS={
    'stack':(('base',(8.491,-5.474,1.746),.32),),
    'wellhead':(('north',(3.83,5.26,15.48),2.195*.259),('south',(-4.938,-7.26,13.58),1.951*.259)),
    'dynamo':(('roof',(3.916,-7.921,17.42),.617),),
}

def steam_clear(key,name,xyz):
    issues=[]
    for owner,p,r in STEAM_POINTS.get(key,()):
        # Each outlet carries a ring of vertices at the actual plume height.
        near=xyz-np.asarray(p)
        if name.startswith('town_'+key+'_'+owner):
            cap=(np.abs(near[:,:,2])<.009)&(np.abs(np.linalg.norm(near[:,:,:2],axis=2)-r)<.073)
            if cap.sum()<4:
                issues.append(f'{name} has a missing outlet at {p}')
        clear=(near[:,:,2]>.036).any(1)&(near[:,:,2]<2.65).any(1)
        for i in range(24):
            a=math.tau*i/24
            clear&=(math.cos(a)*near[:,:,0]+math.sin(a)*near[:,:,1]<.429*r).any(1)
        if clear.any():
            issues.append(f'{name} covers the plume at {p}')
    return issues
