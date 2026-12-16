"""APEX route, launch, mounting and deployment checks in world metres."""
import numpy as np
from climate import (BUILDINGS,ACCESSORIES,PLOTS,PARTS,DOORS,FLOORS,CORNERS,LAND,
                     TIES,SUPPLIES,APEX_PATH,FORECAST_PATHS,HALF,LENGTH,STEP,LEVEL)

ENTRIES={k:[((-x,.0),(x,.0))] for k,x in DOORS.items()}
ENTRIES['apex'].append(((2.191,-12.35),(2.191,12.35)))
ENTRIES['forecast'].append(((-6.18,-15.86),(-6.18,15.86)))
ENTRIES['forecast'].append(((1.513,-15.86),(1.513,15.86)))
ENTRIES['sonde'].append(((-4.191,-7.81),(-4.191,1.958)))
ENTRIES['sonde'].append(((4.247,.0),(4.247,7.81)))
ENTRIES['gauge'].append(((.0,-9.41),(.0,9.41)))


def landing(key,floor):
    if key=='apex':return CORNERS[int(np.argmin(abs(np.asarray(FLOORS)-floor)))]
    return LAND,0.


def routes(key):
    if key not in BUILDINGS:return []
    x=DOORS[key]
    core=[[(-x,.0,.0),(.0,.0,.17),(x,.0,.0)]]
    if key=='apex':
        core+=[APEX_PATH,[(2.191,-12.35,0.),(2.191,.0,.17),(2.191,12.35,.0)],
               [(-3.948,-9.941,18.65),(-3.948,9.941,18.65)]]
        patrol=[]
        for i in range(4):
            t=np.pi*.5*i
            x,y=6.565*np.cos(t+.25*np.pi)*np.sqrt(2.),6.565*np.sin(t+.25*np.pi)*np.sqrt(2.)
            for a in np.linspace(t,t+.5*np.pi,8):
                patrol.append((x+3.99*np.cos(a),y+3.99*np.sin(a),18.65))
        core.append(patrol+[patrol[0]])
        for s in (-1,1):
            core.append([(10.555,.0,18.65),(3.957,.0,18.65),(3.957,3.271*s,18.65),
                         (-3.948,3.271*s,18.65),(-3.948,10.555*s,18.65)])
    elif key=='forecast':
        core+=FORECAST_PATHS
        core.append([(1.513,-15.86,.0),(1.513,.0,.17),(1.513,15.86,.0)])
        core.append([(1.513,-8.919,4.79),(1.513,.0,4.79),(1.513,8.919,4.79)])
        core.append([(1.513,.0,4.79),(6.18,.0,4.79)])
        core.append([(x,y,4.79) for x,y in ((6.18,8.879),(-8.391,8.879),(-8.391,-8.879),
                                             (6.18,-8.879),(6.18,8.879))])
    elif key=='sonde':
        core+=[[(-4.191,-7.81,.0),(-4.191,1.958,.17)],[(4.247,.0,.17),(4.247,7.81,.0)]]
    elif key=='gauge':
        core+=[[(.0,-9.41,.0),(.0,.0,.17),(.0,9.41,.0)]]
    for path in ([APEX_PATH] if key=='apex' else FORECAST_PATHS if key=='forecast' else []):
        for a,b in zip(path,path[1:]):
            if abs(a[2]-b[2])<1.:continue
            u,v=(1.,.0) if abs(a[1]-b[1])>1. else (.0,1.)
            for sign in (-1.,1.):
                core.append([(x+.607*u*sign,y+.607*v*sign,z) for x,y,z in (a,b)])
    return core


def headroom(key,entry):
    """Sample each tall flight through the full transition at either end."""
    out=[]
    for path in routes(key):
        points=[path[0]]
        for a,b in zip(path,path[1:]):
            if abs(a[-1]-b[-1])>1.:
                axis=0 if abs(b[0]-a[0])>1. else 1
                sign=np.sign(b[axis]-a[axis])
                for i in range(1,38):
                    v=np.asarray(a)+np.subtract(b,a)*(i/38.)
                    v[2]=a[2]+(b[2]-a[2])*np.clip((sign*v[axis]+HALF)/LENGTH,.0,1.)
                    points.append(tuple(v))
            points.append(b)
        out.append(points)
    return out


def plan(key,entry,walk):
    if key in ACCESSORIES:
        return [] if (len(entry['parts'])==1 and not entry['parts'][0]['boxes'] and
                      not entry['loot'] and entry['parts'][0]['mesh']=='town_'+key) else ['Weather attachment must be visual only']
    issues=[]
    parts=entry['parts']
    if tuple(p['mesh'] for p in parts)!=tuple('town_'+key+'_'+s for s in PARTS[key]):
        issues.append('Wrong assembly order for '+key)
    if entry['size']!=PLOTS[key] or entry['loot']!=list(map(list,SUPPLIES[key])):
        issues.append('Site specification mismatch for '+key)
    if any(not p['boxes'] for p in parts):issues.append('Empty collision section on '+key)
    roofs={'apex':{1,2,3,4,5},'forecast':{1,2,3,4},'sonde':{5},'gauge':set()}
    for i,part in enumerate(parts):
        expected='base' if i==0 else 'roof' if i in roofs[key] else 'wall'
        if part['role']!=expected:issues.append(f'{key} in slot {i} requires role {expected}')
    for i,targets in TIES.get(key,{}).items():
        if i not in roofs[key] or any(j<=i or j>=len(parts) for j in targets):
            issues.append(f'Inconsistent support order on {key} in slot {i}')
    if key=='sonde':
        # No side of a collision box may cross the inflated launch cylinder.
        for part in parts:
            for a,b,h,d,w,t,*rotation in part['boxes']:
                if h+t*.5<1.524:continue
                theta=np.deg2rad(rotation[0] if rotation else .0)
                c,s=np.cos(theta),np.sin(theta)
                dx=abs(a*c+(b-3.744)*s)-d*.5
                dy=abs((b-3.744)*c-a*s)-w*.5
                if np.hypot(max(.0,dx),max(.0,dy))<2.553:
                    issues.append(f"Blocked balloon launch at {part['mesh']} {(a,b,h)}")
    for x,y,z in entry['loot']:
        i=int(np.argmin(abs(np.asarray(FLOORS)-z)))
        if key!='apex':i=min(i,1)
        if not any(abs(b[2]+b[5]*.5-z)<.029 and abs(x-b[0])<b[3]*.5
                   and abs(y-b[1])<b[4]*.5 and len(b)==6 for b in parts[i]['boxes']):
            issues.append(f'Cache {(x,y,z)} has no floor in support slot {i}')
    if key=='apex':
        for i,stop in enumerate((2,3,4,5)):
            segment=APEX_PATH[:4+i]
            issues.extend(walk(dict(parts=parts[:stop]),segment))
            if i==3:
                issues.extend(walk(dict(parts=parts[:stop]),APEX_PATH))
    payload=dict(boxes=[[x,y,z+.313,1.22,1.22,.626] for x,y,z in entry['loot']])
    for route in routes(key):
        issues.extend(walk(entry,route))
        issues.extend(walk(dict(parts=parts+[payload]),route))
        bare=[p for p in parts if p['role']!='wall']
        issues.extend(walk(dict(parts=bare),route))
    if key=='forecast':
        for i,path in enumerate(FORECAST_PATHS):
            kept=[p for k,p in enumerate(parts) if k!=3-i]
            issues.extend(walk(dict(parts=kept+[payload]),path))
    return issues


def inspect(key,name,lod,q,intrusion):
    issues=[]
    xyz=q[:,:,:3].astype(float)
    limit=np.asarray(PLOTS[key])*[.5,.5,1.]
    if (np.max(xyz,(0,1))>limit+.002).any() or (np.abs(xyz[:,:,:2]).max((0,1))>limit[:2]+.002).any():
        issues.append(f'{name} outside allotted envelope at {xyz.min((0,1))}, {xyz.max((0,1))}')
    if key in ACCESSORIES:
        r=np.linalg.norm(xyz[:,:,:2],axis=2).max()
        limit={'radar':11.44,'cups':1.49,'aerostat':2.444}[key]
        if r>limit+.002:
            issues.append(f'{name} exceeds sweep radius, {r:.4f}')
        if xyz[:,:,2].min()<-.081:
            issues.append(f'{name} extends below base')
    elif key=='sonde':
        # The cavity includes lateral drift and clearance around the sensor.
        hit=intrusion(xyz,((0,1,2.553),(0,-1,2.553),(1,1,6.297),(1,-1,-1.191),(2,-1,-1.524)))
        if hit is not None:issues.append(f'{name} blocks an ascending balloon at {hit}')
    elif key=='apex' and xyz[:,:,2].max()>24.861:
        issues.append(f'{name} fouls the radar')
    elif key=='gauge' and xyz[:,:,2].max()>15.081:
        issues.append(f'{name} fouls the cup rotor')
    return issues


def campus(layout,walk):
    issues=[]
    pads=[]
    site=[]
    entries=[]
    for key,((x,y,z),yaw,(d,w,h)) in BUILDINGS.items():
        if key not in layout:continue
        far=np.hypot(abs(x)+.5*w,abs(y)+.5*d)
        if abs(y)-.5*d<8 or far>40.01:
            issues.append(key+' interferes with the road or the hillside')
        if yaw!=90*np.sign(y):issues.append(key+' faces away from the road')
        for u,v,dx,dy in pads:
            if abs(x-u)<dx+w*.5+4.999 and abs(y-v)<dy+d*.5+4.999:
                issues.append(key+' needs a five metre separation from the other plots')
        pads.append((x,y,.5*w,.5*d))
        theta=np.deg2rad(yaw)
        c,s=np.cos(theta),np.sin(theta)
        for part in layout[key]['parts']:
            solids=[]
            for a,b,v,dx,dy,dz,*angle in part['boxes']:
                solids.append([x+a*c-b*s,y+a*s+b*c,z+v,dx,dy,dz,yaw+(angle[0] if angle else .0)])
            site.append(dict(boxes=solids))
        entries.append([(x,.0,.0),(x,y,.17)])
    if site:
        assembly=dict(parts=site)
        for path in entries:issues.extend(walk(assembly,path))
        for y in (-7.27,.0,7.27):
            issues.extend(walk(assembly,[(-42.,y,.0),(42.,y,.0)]))
    return issues
