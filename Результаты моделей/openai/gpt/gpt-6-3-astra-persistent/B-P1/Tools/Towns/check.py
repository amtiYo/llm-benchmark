"""Re-read the packaged geometry and test access using the game's collision data."""
from pathlib import Path
import math
import json
import struct
import argparse
import numpy as np
from scipy import ndimage
from build import LAYOUT,KIT
from ripmesh import FORGE
from basalt import LOWER_Y,CAVE_FLOOR,RISE,SADDLE,LANDING_X,START_X,TRAIL_END,spine,staircase
from hotel import LEVELS,LANDINGS,INNER,OUTER,HALF,RUN,PARTS
from pavement import WALKS,TOP,COURT,LOW
from highline import DECKS,TOWER_PARTS,TOWER_RUN,TOWER_HALF
from departures import TERMINAL_PARTS,soffit,HALL_FLOOR,HINGE
import works_test
import quarter_test
import civic_test
import pressure_test

# Straight approach from the road to just inside each main entrance. The two
# smallest structures use their rear and side openings respectively.
ENTRANCES={
    'villa': [((-5.7,0),(-2.31,0))],
    'casita': [((-5.7,0),(-2.49,0))],
    'cabana': [((-4.7,-.417),(-1.79,-.417))],
    'cantina': [((-5.7,0),(-2.47,0))],
    'clinic': [((-6.2,-1.419),(-3.82,-1.419))],
    'depot': [((-6.7,-1.767),(-4.96,-1.767)),((-6.7,4.516),(-4.96,4.516))],
    'hangar': [((-10.2,0),(-8.54,0))],
    'relay': [((-5.7,0),(-3.89,0))],
    'lighthouse': [((-5.2,0),(-2.67,0))],
    'observatory': [((-13.2,0),(-8.23,0))],
    'stall': [((1.7,0),(.54,0))],
    'kiosk': [((-.193,2.2),(-.193,0))],
    'container_red': [((-3.4,0),(3.4,0))],
    'hotel': [((-13.7,0),(-6.411,0)),((11.67,0),(6.314,0))],
    'pool': [((-7.74,0),(7.74,0)),((0,-12.63),(0,12.63))],
    'pavilion': [((-4.511,0),(.392,0))],
    'cafe': [((-2.791,0),(.187,0))],
    'shelter': [((-1.993,0),(-.639,0))],
    'tower': [((-8.8,0),(-4.937,0)),((7.882,0),(4.859,0))],
    'terminal': [((-7.6,0),(7.6,0)),((-.736,9.23),(-.736,.0))],
    'stack': [((-16.1,0),(16.1,0)),((0,-16.1),(0,16.1))],
    'vent': [((-3.9,0),(3.9,0))],
    'conduit': [((0,-3.84),(0,3.84))],
    'dynamo': [((-12.4,0),(11.86,0))],
    'wellhead': [((-11.8,0),(11.8,0))],
}
ENTRANCES.update(quarter_test.ENTRIES)
ENTRANCES.update(civic_test.ENTRIES)
ENTRANCES.update(pressure_test.ENTRIES)
CASITA_WALK=[(-6.07,5.777,0), (3.062,5.777,3.68), (3.062,1.292,3.68),
             (.58,.21,3.68),(-4.17,.02,3.68),(-4.17,-3.778,3.68)]

def collision_table(entry):
    rows=[b if len(b)==7 else b+[0.] for part in entry['parts'] for b in part['boxes']]
    data=np.asarray(rows,dtype=float)
    angles=np.deg2rad(data[:,6])
    return np.column_stack((data[:,:6],np.cos(angles),np.sin(angles)))

def signed_offsets(dx,dy,sx,sy,ux,uy):
    """Signed distance to each pair of edges, relative to local box axes."""
    return np.abs(dx*ux+dy*uy)-sx*.5,np.abs(dy*ux-dx*uy)-sy*.5

def verify_entrances(key,boxes):
    """Check a 1.4 m approach lane through the main doorway collision."""
    for (x0,y0),(x1,y1) in ENTRANCES.get(key,[]):
        cx,cy=(x0+x1)*.5,(y0+y1)*.5
        x,y=abs(x1-x0)*.5,abs(y1-y0)*.5
        for u,v,h,a,b,c,ux,uy in boxes:
            if h-c*.5>2.145 or h+c*.5<.365:
                continue
            rx,ry=(abs(ux)*a+abs(uy)*b)*.5,(abs(uy)*a+abs(ux)*b)*.5
            gap=math.hypot(max(0,abs(u-cx)-x-rx),max(0,abs(v-cy)-y-ry))
            if gap<.699 and abs(uy)>.001:
                # The closest points lie either at the ends of the lane or
                # at a box corner, unless the segments themselves overlap.
                xx,yy=np.linspace((x0,y0),(x1,y1),math.ceil((x+y)*800)+2).T
                dx,dy=signed_offsets(xx-u,yy-v,a,b,ux,uy)
                gap=np.hypot(np.maximum(0,dx),np.maximum(0,dy)).min()
            if gap<.699:
                return [f'Main approach blocked near {(u,v)}. Clear radius {gap:.3f} m']
    return []

def intrusion(xyz,planes):
    """Clip against a convex volume. Vertex tests alone miss diagonal members."""
    for dim,sign,distance in planes:
        xyz=xyz[(xyz[:,:,dim]*sign<distance).any(axis=1)]
    for triangle in xyz:
        shape=list(triangle)
        for dim,sign,distance in planes:
            clipped=[]
            for a,b in zip(shape,shape[1:]+shape[:1]):
                u,v=sign*a[dim]-distance,sign*b[dim]-distance
                if u<=0:
                    clipped.append(a)
                if u*v<0:
                    clipped.append(a+u/(u-v)*(b-a))
            shape=clipped
        if shape:
            return shape[0]
    return None

def verify_crossing(name,entry,triangles):
    """Measure the road corridor, bearing height and modular expansion seam."""
    issues=[]
    xyz=triangles[:,:,:3].astype(float)
    if name.startswith('town_pylon'):
        zs=xyz[:,:,2]
        if abs(zs.max()+1.08)>.001 or abs(zs.min()+30.)>.001:
            issues.append(f'{name} has a discontinuity at its bearing or base')
        return issues
    bounds=xyz.reshape(-1,3)
    if abs(bounds[:,2].min()+1.08)>.001:
        issues.append(f'{name} girders do not meet the bearing')
    if max(abs(bounds[:,0].min()+8.),abs(bounds[:,0].max()-8.))>.001:
        issues.append(f'{name} is outside the 16 m module boundary')
    boxes=np.array([b for p in entry['parts'] for b in p['boxes']])
    lo,hi=boxes[:,:3]-boxes[:,3:]/2,boxes[:,:3]+boxes[:,3:]/2
    support=(lo[:,0]<=-8)&(hi[:,0]>=8)&(lo[:,1]<=-3.9)&(hi[:,1]>=3.9)&(abs(hi[:,2])<.001)
    if not support.any():
        issues.append(f'{name} has a gap in its road support')
    if ((lo[:,1]<3.899)&(hi[:,1]>-3.899)&(hi[:,2]>.039)&(lo[:,2]<5.6)).any():
        issues.append(f'{name} has a collision box intruding into the road')
    # Clip triangles against the YZ section of the 7.8 m x 5.6 m road.
    point=intrusion(xyz,((1,1,3.899),(1,-1,3.899),(2,1,5.60),(2,-1,-.04)))
    if point is not None:
        issues.append(f'{name} intrudes into the road at {point}')
    return issues

def verify_ruins(name,entry,triangles):
    """Keep enough space to sprint through the middle of a collapsed building."""
    xyz=triangles[:,:,:3].astype(float)
    point=intrusion(xyz,((1,1,.8),(1,-1,.8),(2,-1,-.407)))
    if point is not None:
        return [f'{name} has tall debris across the centre at {point}']
    boxes=np.array([b for p in entry['parts'] for b in p['boxes']])
    lo,hi=boxes[:,:3]-boxes[:,3:]/2,boxes[:,:3]+boxes[:,3:]/2
    issues=[]
    if ((lo[:,1]<.8)&(hi[:,1]>-.8)&(hi[:,2]>.394)).any():
        issues.append(f'{name} blocks the centre path')
    if abs(xyz[:,:,0]).max()>2.01 or abs(xyz[:,:,1]).max()>3.01:
        issues.append(f'{name} has debris outside the 4 by 6 m envelope')
    if xyz[:,:,2].min()>-1.6:
        issues.append(f'{name} has no buried skirt')
    return issues

def verify_sidewalk(key,name,entry,triangles,lod):
    """Keep the planting clear of traffic and the 5 m pavement joints level."""
    xyz=triangles[:,:,:3].astype(float)
    points=xyz.reshape(-1,3)
    issues=[]
    if key=='pennants':
        for side in (-1,1):
            anchor=np.array([9.5*side,0.,0.])
            if np.linalg.norm(points-anchor,axis=1).min()>.031:
                issues.append(f'{name} has a missing pole attachment')
        if points[:,2].min()<-1.579:
            issues.append(f'{name} hangs below the market clearance')
    if key in WALKS:
        if abs(points[:,1]).max()>2.5001 or abs(points[:,0]).max()>1.216:
            issues.append(f'{name} overlaps the adjacent footpath or extends into the road')
        for side in (-1,1):
            end=points[points[:,1]*side>2.475]
            if len(end)==0 or abs(end[:,2].max()-TOP)>.017:
                issues.append(f'{name} fails to meet the next length of pavement')
        if key=='walk_drop' and lod<2:
            front=points[(points[:,0]<-1.)&(abs(points[:,1])<.81)]
            if not len(front) or abs(front[:,2].max()-LOW)>.016:
                issues.append(f'{name} does not meet the street at the ramp')
        if not lod:
            for x in (-.79,0.,.79):
                issues.extend(verify_walk(entry,[(x,-2.433,TOP),(x,2.433,TOP)]))
            for y in (-1.,0.,1.):
                issues.extend(verify_walk(entry,[(-1.834,y,0.),(.713,y,TOP)]))
    if key=='apron' and not lod:
        for y in (-1.36,.0,1.36):
            issues.extend(verify_walk(entry,[(-3.01,y,.0),(.0,y,COURT),(3.01,y,.0)]))
    if key in ('vines','thicket','fronds','litter','pennants'):
        if entry['loot'] or any(p['boxes'] for p in entry['parts']):
            issues.append(f'{name} needs to stay visual only')
    return issues

def coastal_walks():
    a,b,c=LOWER_Y
    z=CAVE_FLOOR
    # Each landing, the summit, the far lookout, plus a separate beach-cave walk.
    return [
        [(-42.,a,2.3),(START_X,a,z),(LANDING_X,a,z+RISE),(LANDING_X,b,z+RISE),
         (START_X,b,z+2*RISE),(START_X,c,z+2*RISE),(LANDING_X,c,SADDLE),
         (LANDING_X,0,SADDLE),(0,0,float(spine(0.))),(TRAIL_END-.615,0,SADDLE)],
        [(-42.4,0,2.3),(-40.4,0,z),(-17.51,0,z)],
    ]

def hotel_walks():
    a,b=LANDINGS
    z0,z1,z2,z3=LEVELS
    paths=[]
    for side in (-1,1):
        i,j=INNER*side,OUTER*side
        paths.append([(-13.85,0,0),(a,0,z0),(a,i,z0),(b,i,z1),(b,j,z1),
                      (a,j,z2),(a,i,z2),(b,i,z3),(b,0,z3),(0,0,z3)])
    paths.append([(-13.85,0,0),(0,0,z0),(11.668,0,0)])
    return paths

def tower_walks():
    """Five flights, a complete exterior patrol circuit and the gallery turn."""
    route=[(-8.8,0.,0.),(-5.04,0.,.17)]
    for k in range(5):
        x,y=(-5.04,-1.28) if not k%2 else (5.04,1.28)
        route.extend([(x,y,DECKS[k]),(-x,y,DECKS[k+1])])
    z=DECKS[-1]
    route.extend([(5.04,1.28,z),(0,1.28,z),(-4.96,1.28,z),(-4.96,0,z),(-7.32,0,z)])
    ring=[route[-1]]
    for a,b in [(-1,1),(1,1),(1,-1),(-1,-1)]:
        for i in range(6):
            t=(i if a!=b else 5-i)*math.pi/10
            ring.append((a*(3.52+3.8*math.cos(t)),b*(2.48+3.909*math.sin(t)),z))
    ring.append(route[-1])
    y=4.461
    gallery=[(-5.04,1.28,DECKS[2]),(-5.04,y,DECKS[2]),(0,y,DECKS[2]),
             (5.04,y,DECKS[2]),(5.04,-y,DECKS[2]),(-5.04,-y,DECKS[2]),(-5.04,-1.28,DECKS[2])]
    return [route,ring,gallery]

def terminal_walks():
    z=HALL_FLOOR
    wing=8.778-(8.778-HINGE)/32.
    return [
        [(-7.573,0,0),(-.736,0,z),(7.527,0,0)],
        [(-.736,0,z),(-.736,9.344,0)],
        [(-3.693,0,z),(-3.693,-4.451,z),(-2.828,-5.671,z),(3.547,-5.671,z),
         (3.842,-4.508,z),(3.842,0,z)],
        [(-5.319,-wing,soffit(wing)+.603),(-5.319,0,soffit(0)+.603),(-5.319,wing,soffit(wing)+.603)],
    ]

def verify_geometry(key,name,entry,triangles):
    """Clip the actual rendering mesh at each LOD against accessible spaces."""
    if not entry['loot'] and key not in ENTRANCES:
        return []
    xyz=triangles[:,:,:3].astype(float)
    if key=='arch':
        point=intrusion(xyz,((0,1,15.),(0,-1,15.),(2,1,20.)))
        if point is not None:
            return [f'{name} obstructs the 30 m by 20 m passage at {point}']
    for (x0,y0),(x1,y1) in ENTRANCES.get(key,[]):
        x,y=abs(x1-x0)*.5,abs(y1-y0)*.5
        x+=.699 if x==0 else .03
        y+=.699 if y==0 else .03
        cx,cy=(x0+x1)*.5,(y0+y1)*.5
        point=intrusion(xyz,((0,1,cx+x),(0,-1,-cx+x),(1,1,cy+y),(1,-1,-cy+y),
                             (2,1,2.145),(2,-1,-.369)))
        if point is not None:
            return [f'{name} obstructs the 1.4 m main approach at {point}']
    # A probe at standing eye level catches an intrusive side wall, stair
    # railing, ceiling, plant or decorative boulder even if it has no collision.
    probes=[(x,y,z+.042,.611,.633) for x,y,z in entry['loot']]
    paths={'arch':coastal_walks(),'hotel':hotel_walks(),'casita':[CASITA_WALK],
           'post':[CASITA_WALK],
           'tower':tower_walks(),'terminal':terminal_walks()}.get(key,[])
    if key in works_test.WORKS_LAYOUT:
        paths=works_test.routes(key)
    if key in civic_test.PLOTS:
        paths=civic_test.headroom(key,entry)
    if key in pressure_test.PLOTS:
        paths=pressure_test.headroom(key,entry)
    for points in paths:
        for (x,y,z),(u,v,w) in zip(points,points[1:]):
            count=math.ceil(math.hypot(u-x,v-y)/.44)
            for a,b,c in np.linspace((x,y,z),(u,v,w),count):
                if key in ('casita','post') and b==v==y==5.777:
                    c=.17+3.51*np.clip((a+4.905)/6.26,0.,1.)
                elif key=='hotel' and y==b==v and abs(y) in (INNER,OUTER) and u!=x:
                    c=z+(w-z)*np.clip((a+HALF)/RUN if u>x else (HALF-a)/RUN,0.,1.)
                elif key=='tower' and abs(w-z)>1. and y==v:
                    c=z+(w-z)*np.clip((a+TOWER_HALF)/TOWER_RUN if u>x else (TOWER_HALF-a)/TOWER_RUN,0.,1.)
                elif key=='terminal' and c>4.:
                    c=soffit(b)+.603
                elif key=='dynamo' and abs(w-z)>1 and y==v:
                    c=z+(w-z)*np.clip((a+5.84)/11.68 if u>x else (5.84-a)/11.68,0.,1.)
                elif key=='arch' and b==0 and a>=LANDING_X:
                    c=float(spine(a))
                elif b in LOWER_Y and b==v==y and (x,u) in ((START_X,LANDING_X),(LANDING_X,START_X)):
                    c=float(staircase(a,LOWER_Y.index(b)))
                probes.append((a,b,c+.598,.353,1.341))
    minimum=xyz.min(axis=1)
    maximum=xyz.max(axis=1)
    for x,y,z,r,h in probes:
        relevant=(minimum[:,0]<x+r)&(maximum[:,0]>x-r)&(minimum[:,1]<y+r)&(maximum[:,1]>y-r)
        if not relevant.any():
            continue
        point=intrusion(xyz[relevant],((0,1,x+r),(0,-1,-x+r),(1,1,y+r),(1,-1,-y+r),
                                      (2,1,z+h),(2,-1,-z)))
        if point is not None:
            return [f'{name} intrudes into pedestrian or cache clearance at {point}']
    return []

def verify_walk(entry,points,ground=0.):
    """Follow a designated path over steps, through the grotto or across the crown.

    Check both approaches with body clearance a few cm larger than in the game.
    The route uses the same floor support disk and step limits as Walk.
    """
    bx=collision_table(entry)
    lo,hi=bx[:,:3]-bx[:,3:6]/2,bx[:,:3]+bx[:,3:6]/2
    cx,cy,cz,sx,sy,sz,ux,uy=bx.T
    for route in [points,list(reversed(points))]:
        h=route[0][2]
        for start,end in zip(route,route[1:]):
            count=math.ceil(math.dist(start,end)/.048)
            for x,y,_ in np.linspace(start,end,count):
                dx,dy=signed_offsets(x-cx,y-cy,sx,sy,ux,uy)
                distance=np.maximum(0,dx)**2+np.maximum(0,dy)**2
                blocked=(distance<.375**2)&(hi[:,2]>=h+.443)&(lo[:,2]<=h+1.846)
                if blocked.any():
                    return [f'Blocked staircase path at {x:.2f} {y:.2f} {h:.2f}, box {bx[np.argmax(blocked)]}']
                support=hi[:,2][(distance<.32**2)&(hi[:,2]<=h+.49)]
                z=max(ground,max(support,default=ground))
                if abs(z-h)>.44:
                    return [f'Staircase discontinuity at {x:.2f} {y:.2f} {h:.2f}']
                h=z
            if abs(h-end[2])>.015:
                return [f'Missing support at {end}, reached height {h:.2f}']
    return []

def validate_routes(key,entry):
    works=key in works_test.WORKS_LAYOUT
    issues=works_test.sections(key,entry,verify_walk,collision_table,signed_offsets) if works else []
    if key in quarter_test.PLOTS:
        issues.extend(quarter_test.plan(key,entry,verify_walk,CASITA_WALK))
    if key in civic_test.PLOTS:
        issues.extend(civic_test.plan(key,entry,verify_walk))
    if key in pressure_test.PLOTS:
        issues.extend(pressure_test.plan(key,entry,verify_walk))
    if not entry['loot']:
        if works and key!='flywheel':
            issues.extend(verify_entrances(key,collision_table(entry)))
        return issues
    boxes=collision_table(entry)
    x,y,h=entry['size']
    floors=np.unique([round(p[-1],1) for p in entry['loot']])
    issues.extend(verify_entrances(key,boxes))
    if key in ('casita','post'):
        issues.extend(verify_walk(entry,CASITA_WALK))
    if key=='tower':
        assert [p['mesh'] for p in entry['parts']]==['town_tower_'+p for p in TOWER_PARTS]
        for points in tower_walks():
            issues.extend(verify_walk(entry,points))
            issues.extend(verify_walk(dict(parts=entry['parts'][:5]),points))
    if key=='terminal':
        assert [p['mesh'] for p in entry['parts']]==['town_terminal_'+p for p in TERMINAL_PARTS]
        for points in terminal_walks():
            issues.extend(verify_walk(entry,points))
    if key=='arch':
        lo,hi=boxes[:,:3]-boxes[:,3:6]/2,boxes[:,:3]+boxes[:,3:6]/2
        if ((lo[:,0]<15.)&(hi[:,0]>-15.)&(lo[:,2]<20.)).any():
            issues.append('The flight channel is obstructed by arch collision')
        for points in coastal_walks():
            issues.extend(verify_walk(entry,points,ground=2.3))
    if key=='hotel':
        assert [p['mesh'] for p in entry['parts']]==['town_hotel_'+p for p in PARTS]
        for points,missing in zip(hotel_walks(),('east','west',None)):
            # Upper routes must remain reachable after the opposite wing falls.
            parts=[p for p in entry['parts'] if not missing or missing not in p['mesh']]
            issues.extend(verify_walk(dict(parts=parts),points))
    resolution=.0833
    xlo,xhi=(-.45,x+.45) if key=='pier' else (-x/2-.969,x/2+.969)
    xcoords=np.arange(xlo,xhi,resolution)
    ycoords=np.arange(-y/2-.97,y/2+.97,resolution)
    xx,yy=np.meshgrid(xcoords,ycoords,indexing='ij')
    for floor in floors:
        # Keep a navigation clearance disk around every solid intersecting the torso.
        allowed=np.ones_like(xx,dtype=bool)
        for cx,cy,cz,sx,sy,sz,ux,uy in boxes:
            if cz-sz*.5>floor+1.89 or cz+sz*.5<floor+.239:
                continue
            dx,dy=signed_offsets(xx-cx,yy-cy,sx,sy,ux,uy)
            allowed &= np.maximum(0,dx)**2+np.maximum(0,dy)**2>.371**2
        if key in ('hotel','tower','stack','dynamo','post','apex','forecast') and floor>1.:
            support=np.zeros_like(xx,dtype=bool)
            for cx,cy,cz,sx,sy,sz,ux,uy in boxes:
                if abs(cz+sz*.5-floor)<.107:
                    dx,dy=signed_offsets(xx-cx,yy-cy,sx,sy,ux,uy)
                    support|=(dx<=.191)&(dy<=.191)
            allowed&=support
        connected,n=ndimage.label(allowed)
        if key=='hotel' and floor>1.:
            landing=LANDINGS[0] if abs(floor-LEVELS[2])<.1 else LANDINGS[1]
            side=OUTER if landing<0 else INNER
            outside=connected[np.abs(xcoords-landing).argmin(),np.abs(ycoords-side).argmin()]
        elif key=='post' and floor>1.:
            outside=connected[np.abs(xcoords-3.062).argmin(),np.abs(ycoords-5.777).argmin()]
        elif key in ('apex','forecast') and floor>1.:
            x,y=pressure_test.landing(key,floor)
            outside=connected[np.abs(xcoords-x).argmin(),np.abs(ycoords-y).argmin()]
        elif key=='tower' and floor>1.:
            x=5.04 if np.abs(np.asarray(DECKS)-floor).argmin()%2 else -5.04
            outside=connected[np.abs(xcoords-x).argmin(),np.abs(ycoords).argmin()]
        elif key in ('stack','dynamo') and floor>1.:
            x,y=(0.,-13.18) if key=='stack' else (7.42,6.54) if floor<5 else (-7.42,9.58)
            outside=connected[np.abs(xcoords-x).argmin(),np.abs(ycoords-y).argmin()]
        else:
            outside=connected[0,len(ycoords)//2]
        for x,y,z in entry['loot']:
            if round(z,1)!=floor:
                continue
            a=np.abs(xcoords-x).argmin()
            b=np.abs(ycoords-y).argmin()
            if connected[a,b]!=outside or outside==0:
                issues.append(f'Inaccessible loot {x,y,z}')
            # The gantry crane has no raised slab. Its supplies rest on the quay.
            supported=key=='crane' and abs(z)<.012
            for cx,cy,cz,sx,sy,sz,ux,uy in boxes:
                dx,dy=signed_offsets(x-cx,y-cy,sx,sy,ux,uy)
                if dx<=0 and dy<=0 and abs(cz+sz*.5-z)<.048:
                    supported=True
                # The rescue case may be rotated arbitrarily during placement.
                if cz-sz*.5>z+.599 or cz+sz*.5<=z+.011:
                    continue
                gap=math.hypot(max(0,dx),max(0,dy))
                if gap<.609:
                    issues.append(f'Loot {x,y,z} leaves {gap:.2f}m for a .61m radius case')
            if not supported:
                issues.append(f'No support below loot {x,y,z}')
    return issues

def inspect(key,entry):
    lodstats=np.zeros(3,dtype=np.int64)
    total_bytes=0
    bounds=[]
    issues=[]
    for part in entry['parts']:
        assert part['role'] in ('wall','base','prop','roof')
        assert all(len(b) in (6,7) and min(b[3:6])>0 and np.isfinite(b).all() for b in part['boxes'])
        for lod in range(3):
            suffix=f'_lod{lod}' if lod else ''
            name=part['mesh']+suffix
            path=FORGE/(name+'.rip')
            data=path.read_bytes()
            magic,nv,nt=struct.unpack_from('<4sII',data)
            assert magic==b'RIP1' and len(data)==12+52*nv+12*nt
            total_bytes+=len(data)
            lodstats[lod]+=nt
            v=np.frombuffer(data,'<f',count=13*nv,offset=12).reshape((-1,13))
            indices=np.frombuffer(data,'<I',count=3*nt,offset=12+52*nv).reshape((-1,3))
            attr=v[:,:12]
            assert np.isfinite(attr).all() and indices.max()<nv and indices.min()>=0
            assert np.linalg.norm(attr[:,3:6],axis=1).min()>.99
            assert 0<=attr[:,8:10].min() and attr[:,8:10].max()<=1
            q=attr[indices]
            if key in ('bridge','span','pylon'):
                issues.extend(verify_crossing(name,entry,q))
            if key.startswith('ruin_'):
                issues.extend(verify_ruins(name,entry,q))
            if key in (*WALKS,'apron','vines','thicket','fronds','litter','pennants'):
                issues.extend(verify_sidewalk(key,name,entry,q,lod))
            if key in ('mast','sock','lights','beacon','turn','turn_left') or key.startswith('guide_'):
                issues.extend(verify_airside(key,name,entry,q,lod))
            if key in works_test.WORKS_LAYOUT:
                issues.extend(works_test.works_geometry(key,name,entry,q[:,:,:3].astype(float)))
            if key in quarter_test.PLOTS:
                issues.extend(quarter_test.exterior(key,name,lod,q,verify_geometry))
            if key in civic_test.PLOTS:
                issues.extend(civic_test.exterior(key,name,q,intrusion))
            if key in pressure_test.PLOTS:
                issues.extend(pressure_test.inspect(key,name,lod,q,intrusion))
            issues.extend(verify_geometry(key,name,entry,q))
            tri=np.cross(q[:,1,:3]-q[:,0,:3],q[:,2,:3]-q[:,0,:3])
            assert (tri*q[:,:,3:6].mean(1)).sum(1).min()>0,name+' winding'
            packed=q[:,:,6:8].astype(np.float16).astype(np.float32)
            a,b=packed[:,1]-packed[:,0],packed[:,2]-packed[:,0]
            count=np.count_nonzero(abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])<1.e-11)
            if count:
                issues.append(f'{name} has {count} triangles losing UVs at half precision')
            points=np.round(q[:,:,:3]*1e5).astype(np.int64)
            normals=(q[:,:,3:6].mean(1)*100).round().astype(np.int64)
            key3d=np.sort(points@np.array([13987123,2273849291,34537242]),axis=1)
            exact=nt-np.unique(np.column_stack((key3d,normals)),axis=0).shape[0]
            if exact:
                issues.append(f'{name} has {exact} overlapping identical faces')
            if not lod:
                bounds.append(attr[:,:3].copy())
    p=np.concatenate(bounds)
    lo,hi=p.min(0),p.max(0)
    dims=np.array(entry['size'],dtype=float)
    limit=dims*np.array([.5,.5,1.])
    if key in ('pier','lamp','wires'):
        center={'pier':16,'lamp':-.924,'wires':6}[key]
        lo[0]-=center
        hi[0]-=center
    if key!='rotor':
        coverage=np.array([max(abs(lo[0]),abs(hi[0])),max(abs(lo[1]),abs(hi[1])),hi[2]])-limit
        if coverage.max()>.092:
            issues.append(f'Outside footprint by {coverage.round(3)}m')
    if lodstats[0]<lodstats[1] or lodstats[1]<lodstats[2]:
        issues.append('LOD progression')
    print(f'{key:<17} {len(entry["parts"]):2} parts, {len(entry["loot"])} loot, {len([b for p in entry["parts"] for b in p["boxes"]]):2} boxes, {lodstats[0]:5d}/{lodstats[1]:5d}/{lodstats[2]:4d} tris, {total_bytes/1048576:.2f} MiB')
    issues.extend(validate_routes(key,entry))
    for issue in issues:
        print('  ',issue)
    return lodstats,total_bytes,issues

def verify_airside(key,name,entry,q,lod):
    """Verify the physical envelope of moving parts, fixtures and route signs."""
    issues=[]
    xyz=q[:,:,:3]
    points=xyz.reshape(-1,3)
    if key in ('beacon','sock'):
        if entry['loot'] or any(p['boxes'] for p in entry['parts']):
            issues.append(f'{name} must rotate free of static collision')
        radius=np.hypot(points[:,0],points[:,1])
        if key=='beacon' and (radius.max()>1.32 or points[:,2].min()<-.02):
            issues.append(f'{name} exceeds the turntable envelope')
        if key=='sock' and (radius.max()>3.8 or points[:,0].max()<3.54 or points[:,2].min()<-1.34):
            issues.append(f'{name} wind cone exceeds the clear space above the mast')
    if key=='lights' and points[:,2].max()>1.14:
        issues.append(f'{name} rises above the runway verge')
    if key.startswith('guide_'):
        if intrusion(xyz,((1,1,1.01),(1,-1,1.01),(2,1,2.13))) is not None:
            issues.append(f'{name} interferes with pedestrian passage')
        if not lod:
            issues.extend(verify_walk(entry,[(-.86,0,0),(.86,0,0)]))
        s=-1 if key.endswith('_left') else 1
        # Arrow tip is a unique corner of the white enamel silhouette.
        if np.linalg.norm(points-(-.121,1.684*s,2.736),axis=1).min()>.002:
            issues.append(f'{name} points away from the designated branch')
    if key in ('turn','turn_left'):
        s=-1 if key.endswith('_left') else 1
        if np.linalg.norm(points-(-.129,.414*s,2.383),axis=1).min()>.002:
            issues.append(f'{name} has a missing or reversed turn arrow')
    return issues

def verify_inventory(layout):
    """Detect stale exports before the importer spends time baking assets."""
    issues=[]
    missing=sorted(set(KIT)-set(layout))
    stale=sorted(set(layout)-set(KIT))
    if missing or stale:
        issues.append(f'Prefab inventory has missing {missing} or stale {stale} names')
    expected=set()
    for key,entry in layout.items():
        if key in KIT and entry['size']!=KIT[key][0]:
            issues.append(f'Placement size of {key} differs from its generator')
        if not entry['parts']:
            issues.append(f'{key} has no destruction parts')
        for part in entry['parts']:
            mesh=part['mesh']
            if not mesh.startswith('town_'+key):
                issues.append(f'Unexpected mesh name {mesh} on {key}')
            for tail in ('','_lod1','_lod2'):
                path=mesh+tail+'.rip'
                if path in expected:
                    issues.append(f'Multiple parts export {path}')
                expected.add(path)
    actual={p.name for p in FORGE.glob('town_*.rip')}
    for problem,files in [('Missing',expected-actual),('Orphaned',actual-expected)]:
        if files:
            issues.append(f'{problem} archives {sorted(files)}')
    if issues:
        raise SystemExit('\n'.join(issues))
    print(f'{len(expected)} RIP1 archives in {len(expected)//3} mesh sets match the generator inventory')

def run():
    ap=argparse.ArgumentParser()
    global FORGE
    ap.add_argument('names',nargs='*')
    ap.add_argument('--staging',action='store_true')
    args=ap.parse_args()
    if args.staging:
        from forge import TEMP
        FORGE=TEMP/'Staging'
    layout=json.loads((FORGE/LAYOUT.name).read_text())
    if (FORGE/'town_rotor.rip').exists():
        layout['rotor']=dict(size=KIT['rotor'][0],loot=[],parts=[dict(role='prop',boxes=[],mesh='town_rotor')])
    if (FORGE/'town_wires.rip').exists():
        layout['wires']=dict(size=KIT['wires'][0],loot=[],parts=[dict(role='prop',boxes=[],mesh='town_wires')])
    if not args.names and not args.staging:
        verify_inventory(layout)
    tasks=args.names or list(layout)
    found=[]
    total=np.zeros(3,dtype=np.int64)
    size=0
    for key in tasks:
        stats,nb,issues=inspect(key,layout[key])
        total+=stats
        size+=nb
        found+=issues
    if any(key in works_test.WORKS_LAYOUT for key in tasks):
        issues=works_test.campus(layout,verify_walk)
        if issues:
            print('Campus',issues)
        found+=issues
    if any(key in pressure_test.PLOTS for key in tasks):
        issues=pressure_test.campus(layout,verify_walk)
        if issues:
            print('APEX',issues)
        found+=issues
    print(f'{len(tasks)} prefabs, {total.tolist()} triangles by LOD, {size/1048576:.2f} MiB, {len(found)} issues')
    if found:
        raise SystemExit(1)

if __name__=='__main__':
    run()
