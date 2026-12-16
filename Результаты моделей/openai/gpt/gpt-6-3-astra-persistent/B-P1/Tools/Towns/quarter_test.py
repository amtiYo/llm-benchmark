"""Regression contracts for the old town plots and the single-draw dressings."""
from quarter import PLOTS,REPLACE,PARENTS,SECTORS,ROLES
import numpy as np
from functools import lru_cache
import json

THROUGH={'post':5.89,'fisher':4.91,'bakery':5.91}
ENTRIES={k:[((-x,0.),(x,0.))] for k,x in THROUGH.items()}
ENTRIES['post'].append(((1.917,-7.411),(1.917,-4.271)))
ENTRIES['fisher'].append(((1.541,-5.11),(1.541,-3.58)))
ENTRIES['bakery'].append(((1.293,7.37),(1.293,3.39)))

# Conservative paths when every case has spawned. A 1.22 m square around
# each supply is larger than a case at any heading.
LOADED={
    'post':[[(-5.89,0,0),(.0,0,.17),(5.89,0,0)],
            [(1.917,-7.411,0.),(1.917,-4.271,.17),(1.616,-3.417,.17),(1.616,0,.17)],
            [(-6.07,5.777,0),(3.062,5.777,3.68),(3.062,2.573,3.68),(1.673,2.573,3.68),
             (1.673,0,3.68),(-4.17,0,3.68),(-4.17,-2.61,3.68)]],
    'fisher':[[(-4.91,0.,0.),(.027,0.,.17),(1.671,-.558,.17),(3.836,-.633,.17),(4.91,-.633,0.)],
              [(1.541,-5.11,0.),(1.541,-3.58,.17),(1.541,0.,.17)]],
    'bakery':[[(-5.91,0.,0.),(.082,0.,.17),(5.91,0.,0.)],
              [(1.293,7.37,0.),(1.293,3.39,.17),(1.293,0.,.17)]],
}

@lru_cache(maxsize=1)
def source():
    from build import LAYOUT
    return json.loads(LAYOUT.read_text())

def plan(key,entry,check_walk,walk):
    issues=[]
    original=source()
    layout=original[REPLACE[key] if key in REPLACE else PARENTS[key][0]]
    if entry['size']!=layout['size']:
        issues.append('The replacement no longer fits its host plot')
    parts=entry['parts']
    if key in PARENTS:
        host=layout['parts'][PARENTS[key][1]]
        primary={'dress_clinic':'east','dress_villa':'back','dress_cabana':'west'}[key]
        if len(parts)!=1 or parts[0]['boxes'] or entry['loot'] or parts[0]['role']!='prop':
            issues.append('Dressing must be one visual-only mesh')
        if not host['mesh'].endswith('_'+primary):
            issues.append('The original support wall changed')
        return issues
    if entry['loot']!=layout['loot'] or parts[0]['boxes'][0]!=layout['parts'][0]['boxes'][0]:
        issues.append('The slab or supply anchors changed')
    if [p['mesh'] for p in parts]!=['town_'+key+'_'+s for s in SECTORS] or tuple(p['role'] for p in parts)!=ROLES:
        issues.append('Destruction slots changed')
    for p in parts:
        if not p['boxes']:
            issues.append('Missing collision on '+p['mesh'])
    x=THROUGH[key]
    approach=[(-x,0.,0.),(0.,0.,.17),(x,0.,0.)]
    issues.extend(check_walk(entry,approach))
    issues.extend(check_walk(dict(parts=parts[:1]),approach))
    cargo=dict(boxes=[[u,v,z+.313,1.22,1.22,.626] for u,v,z in entry['loot']])
    for route in LOADED[key]:
        issues.extend(check_walk(dict(parts=parts+[cargo]),route))
    if key=='post':
        # The upper deck and all stair risers remain after a wall breach.
        issues.extend(check_walk(dict(parts=parts[:1]),walk))
        old=layout['parts'][0]['boxes']
        stairs=[b for b in old if abs(b[1]-5.8095)<.001 and abs(b[4]-1.683)<.001]
        if len(stairs)!=19 or not all(b in parts[0]['boxes'] for b in stairs):
            issues.append('Stair run no longer matches the original path')
    return issues

def exterior(key,name,lod,q,geometry):
    """Stand in the host world and verify cache access and a very small far LOD."""
    xyz=q[:,:,:3]
    issues=[]
    size=PLOTS[key]
    if (np.max(abs(xyz[:,:,:2]),axis=(0,1))>np.asarray(size[:2])*.5+.002).any() or xyz[:,:,2].max()>size[2]+.002:
        issues.append(f'{name} extends outside its plot')
    if key in PARENTS:
        host=PARENTS[key][0]
        if lod and len(q)>2:
            issues.append(f'{name} does not cull at medium range')
        if xyz[:,:,2].min()<.169:
            issues.append(f'{name} is below the household floor')
        issues.extend(geometry(host,name,source()[host],q))
        issues.extend(supporting_surface(key,xyz.astype(float),lod))
    return issues


# Ray checks use points on the original artwork, independently of dressing
# placement code. For each probe both the host face and the appropriate
# accessory must be present at the expected support plane.
CONTACTS={
    'dress_clinic':[(2,(-.452,1.8495,1.234),'desk lamp'),
                    (2,(1.903,1.6935,1.234),'files'),
                    (2,(2.498,5.1575,.9855),'folded cover 1'),
                    (2,(-1.874,5.1575,.9855),'folded cover 2'),
                    (1,(2.498,7.0995,1.699),'visitor panel')],
    'dress_villa':[(2,(4.188,-3.978,1.142),'kettle'),
                   (2,(4.2,-5.163,1.142),'herbs'),
                   (0,(4.594,-5.157,2.736),'pan bar'),
                   (0,(4.594,-2.14,1.916),'jar shelf')],
    'dress_cabana':[(2,(.546,-3.5725,1.1345),'chart'),
                    (2,(-.727,-3.6795,1.1345),'lamp'),
                    (1,(2.545,-4.0765,2.189),'shelf')],
}


def supporting_surface(key,q,lod):
    host,part=PARENTS[key]
    support=source()[host]['parts'][part]
    if lod:
        boxes=np.asarray(support['boxes'])
        delta=abs(q[:,:,:,None]-boxes[:,:3].T)
        inside=(delta<.5*boxes[:,3:6].T-.001).all((0,1,2))
        return [] if inside.any() else ['Lower LOD backing lies outside '+support['mesh']]
    from build import LAYOUT
    blob=(LAYOUT.parent/(support['mesh']+'.rip')).read_bytes()
    nv,nt=np.frombuffer(blob,'<I',count=2,offset=4)
    points=np.frombuffer(blob,'<f',count=13*nv,offset=12).reshape((-1,13))
    indices=np.frombuffer(blob,'<I',count=3*nt,offset=12+52*nv).reshape((-1,3))
    old=points[indices,:3].astype(float)
    def hit(tri,origin,axis):
        # A perpendicular through the known attachment point intersects
        # only those triangles covering the location in the other two axes.
        points=tri-origin
        a,b=(axis+1)%3,(axis+2)%3
        area=points[:,:,a]*np.roll(points[:,:,b],-1,axis=1)-points[:,:,b]*np.roll(points[:,:,a],-1,axis=1)
        weight=area.sum(1)
        keep=(np.abs(weight)>1.e-10)&((area>=-1.e-9).all(1)|(area<=1.e-9).all(1))
        if not keep.any():return np.inf
        gap=(area[keep]*np.roll(points[keep,:,axis],1,axis=1)).sum(1)/weight[keep]
        return abs(gap).min()
    issues=[]
    for axis,origin,label in CONTACTS[key]:
        for tri,limit in ((old,.0005),(q,.017 if axis!=2 else .0041)):
            gap=hit(tri,origin,axis)
            if gap>limit:
                issues.append(f'Absent attachment at {label} on {support["mesh"]}, {gap:.4f} m error')
    return issues
