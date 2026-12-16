"""Aperture compatibility, case access and shell traversal for the public halls."""
from civic import PLOTS,REPLACE,SECTORS,ROLES
from quarter_test import source
import numpy as np

ENTRIES={k:[((-6.4,-1.419),(6.4,-1.419)),((.281,-8.461),(.281,-5.481))]
         for k in ('library','ferry')}
ENTRIES['citrus']=[((-6.79,-1.767),(6.79,-1.767)),((-6.79,4.516),(-3.93,4.516)),
                   ((0.,8.941),(0.,5.718))]

# Part index, transverse axis, aperture centre and full width. Compare the
# section of the original host directly, including the soffit of each lintel.
HEADERS={
    'clinic':[(1,1,-1.419,2.633),(2,1,-1.419,2.244),(3,0,.281,2.104)],
    'depot':[(1,1,-1.767,4.946),(1,1,4.516,2.088),(2,1,-1.767,4.946),(4,0,0.,2.217)],
}


def routes(key):
    """Designated paths with all five cases spawned, in either direction."""
    if key=='citrus':
        return [
            [(-6.79,-3.016,0.),(-4.37,-3.016,.17),(4.37,-3.016,.17),(6.79,-3.016,0.)],
            [(-6.79,4.516,0.),(0.,4.516,.17),(0.,8.941,0.)],
            [(0.,4.516,.17),(0.,.124,.17),(-1.211,.124,.17),(-1.211,-3.016,.17)],
            [(-3.559,-3.016,.17),(-3.559,-4.194,.17)],
            [(0.,.124,.17),(-2.801,.124,.17),(-2.801,1.477,.17)],
            [(0.,.124,.17),(3.794,.124,.17),(3.794,2.859,.17)],
            [(3.295,-3.016,.17),(3.295,-3.598,.17)],
            [(.157,-3.016,.17),(.157,-2.712,.17)],
        ]
    lanes=[
        [(-6.4,-1.419,0.),(-4.17,-1.419,.17),(4.17,-1.419,.17),(6.4,-1.419,0.)],
        [(.281,-8.461,0.),(.281,-5.248,.17),(1.318,-5.248,.17),(1.318,-1.419,.17)],
        [(-3.161,-1.419,.17),(-3.161,-2.789,.17)],
        [(1.318,-4.399,.17),(1.521,-4.399,.17)],
        [(3.326,-1.419,.17),(3.326,.845,.17)],
        [(-2.806,-1.419,.17),(-2.806,1.266,.17)],
        [(1.318,-3.392,.17),(1.254,-3.392,.17)],
    ]
    if key=='library':
        lanes.append([(-1.577,-1.419,.17),(-1.577,5.351,.17),(2.064,5.351,.17),(2.064,-1.419,.17)])
    return lanes


def roofs(key):
    """Landing surfaces measured on the exported profiles, including laps."""
    if key=='library':
        return [
            [(-4.2,-1.419,4.6992),(4.763,-1.419,4.6992)],
            [(-.774,-7.276,6.0974),(-.774,4.187,6.1817)],
            [(-4.444,6.034,3.799),(4.986,6.034,3.799)],
        ]
    if key=='ferry':
        return [
            [(-.617,-7.387,4.6885),(-.617,6.213,4.208)],
            [(-4.982,-2.433,6.1302),(5.151,-2.433,6.1302)],
        ]
    # A northlight clerestory is a real drop. Traverse each broad pitch
    # independently, never ask the Walker to ascend a vertical skylight.
    paths=[]
    for y in (-8.227,-2.741,2.745):
        paths.append([(.31,y+.539,6.115),(.31,y+4.326,7.525)])
        paths.append([(-4.77,y+2.301,6.679),(4.77,y+2.301,6.679)])
    return paths


def lintel(entry,record):
    slot,axis,center,width=record
    for b in entry['parts'][slot]['boxes']:
        if abs(b[axis]-center)<.0002 and abs(b[3+axis]-width)<.0002:
            bottom=b[2]-b[5]*.5
            if bottom>2.495:
                return b[:2]+b[3:5]+[round(bottom,3)]
    return None


def plan(key,entry,walk):
    issues=[]
    host=REPLACE[key]
    original=source()[host]
    if entry['size']!=original['size'] or entry['loot']!=original['loot']:
        issues.append('The public building plot or its supply anchors changed')
    parts=entry['parts']
    if parts[0]['boxes'][0]!=original['parts'][0]['boxes'][0]:
        issues.append('Slab changed')
    if [p['mesh'] for p in parts]!=['town_'+key+'_'+s for s in SECTORS] or tuple(p['role'] for p in parts)!=ROLES:
        issues.append('Destruction slots changed')
    for p in parts:
        if not p['boxes']:issues.append('Missing collision on '+p['mesh'])
    for record in HEADERS[host]:
        new=lintel(entry,record)
        if not new or new!=lintel(original,record):
            issues.append(f'Incompatible lintel at slot and aperture {record}')
    for lo,hi in clearance(key):
        for p in parts:
            b=np.asarray(p['boxes'])
            if ((b[:,:3]+b[:,3:6]*.5>lo)&(b[:,:3]-b[:,3:6]*.5<hi)).all(axis=1).any():
                issues.append(p['mesh']+' has a collider inside an original portal')
    payload=dict(boxes=[[x,y,z+.313,1.22,1.22,.626] for x,y,z in entry['loot']])
    for route in routes(key):
        for sections in (parts+[payload],parts[:1]):
            issues.extend(walk(dict(parts=sections),route))
    for route in roofs(key):
        issues.extend(walk(entry,route))
    return issues


def clearance(key):
    """Clear the whole wall thickness plus door jambs to within 3 cm of trim."""
    host=REPLACE[key]
    original=source()[host]
    for desc in HEADERS[host]:
        slot,axis,center,width=desc
        ref=lintel(original,desc)
        if ref is None:continue
        x,y,w,d,h=ref
        w=.5*w+(.417 if axis else -.03)
        d=.5*d+(-.03 if axis else .417)
        if key=='citrus' and width>4.9:
            x,w=.0,6.51
        yield np.asarray((x-w,y-d,.231)),np.asarray((x+w,y+d,h-.03))


def exterior(key,name,q,intrusion):
    xyz=q[:,:,:3]
    size=PLOTS[key]
    high=xyz[:,:,2].max()
    reach=np.max(abs(xyz[:,:,:2]),axis=(0,1))
    if (reach>np.asarray(size[:2])*.5+.002).any() or high>size[2]+.002:
        return [f'{name} extends outside its plot, {reach} by {high:.3f} m']
    for lo,hi in clearance(key):
        planes=[(i,s,hi[i] if s>0 else -lo[i]) for i in range(3) for s in (-1,1)]
        hit=intrusion(xyz.astype(float),planes)
        if hit is not None:
            return [f'{name} obstructs an original aperture at {hit}']
    return []


def headroom(key,entry):
    """Probe the real roof mesh at its local walking height through each turn."""
    paths=routes(key)
    boxes=np.asarray(entry['parts'][-1]['boxes'])
    for a,b in roofs(key):
        path=[]
        count=int(np.ceil(np.linalg.norm(np.subtract(a,b))/.366))+1
        for x,y,z in np.linspace(a,b,count):
            d=np.maximum(abs(boxes[:,:2]-(x,y))-boxes[:,3:5]*.5,.0)
            support=boxes[(d*d).sum(axis=1)<.32**2]
            if len(support):z=np.max(support[:,2]+support[:,5]*.5)
            path.append((x,y,z))
        paths.append(path)
    return paths
