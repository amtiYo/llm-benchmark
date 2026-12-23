"""Segmented road wheels and track links for the animated Cairn running gear."""
from tank_core import *

RUB=paint('45463e',.86,.02,0,.98,'grit')
LINK=paint('817d6a',.67,.43,0,.98,'grit')
SOLE=paint('d5cbb7',.87,.04,0,.96,'shoe')
ROAD=WHITE.uv('road').m(rough=.72,metal=.14,detail=.89)*.79
DRIVE=WHITE.uv('sprocket').m(rough=.57,metal=.37,detail=.89)*.83
PIN=WHITE.uv('pin').m(rough=.58,metal=.42,detail=.83)*.71
def rolling(drive=False,idler=False):
    tooth=drive or idler
    for side in S:
        with frame((0.,side*SPAN,.0),axes=(X,Y*side,Z)):
            # Interleaved discs leave clearance for the centre guide horns.
            col=LUG if drive else RUB
            n=24 if tooth else 22
            cylinder((.0,-29.,.0),(.0,21.3,.0),21.1,FIELD,12)
            cylinder((.0,-24.3,.0),(.0,-6.8,.0),34.45 if tooth else 35.8,col,16)
            lathe(O,Y,[(6.4,32.6),(8.2,35.6),(21.2,35.6),(23.,34.6),(23.9,30.1)],col,n,False)
            disk((0.,6.37,0.),-Y,32.7,ASH,14,ref=X)
            disk((0.,24.08,0.),Y,34.4,DRIVE if drive else ROAD,n,ref=X)
            # Narrow turned lip, domed centre and recessed wheel nuts.
            lip=28.1 if not drive else 31.7
            lathe(O,Y,[(23.9,lip+1.4),(25.1,lip+1.1),(25.4,lip),(24.12,lip-.82)],
                  LINK if drive else STEADY,n,False)
            if drive:
                for i in range(16):
                    with frame(O,Y,360.*i/16.):
                        box((36.3,17.4,0.),(5.1,9.3,5.2),LUG,omit=(-1,-2))
                        box((29.7,24.76,0.),(5.,2.11,4.87),BOLT,omit=(-2,))
            if idler:
                for i in range(8):
                    with frame(O,Y,45.*i):box((20.,24.49,0.),(11.,1.4,3.8),STEADY,omit=(-2,))
            lathe(O,Y,[(23.84,12.81),(25.2,12.18),(25.3,8.1),(27.3,7.44),(27.54,5.11)],
                  FIELD if drive else RIB,13,False)
            disk((0.,27.61,0.),Y,5.31,PIN,11,ref=X)
            for i in range(8):
                r=10.44
                a=tau*i/8.
                p=V(cos(a)*r,25.44,sin(a)*r)
                cylinder(p,p+Y*.95,1.14,IRON,5,flat=True)
            disk((9.7,24.3,21.1),Y,1.42,IRON,6,ref=X)
def shoe(lite=False):
    # +X is along travel, -Z is toward the ground. All stations share
    # precisely the same silhouette and UVs for a seamless phase wrap.
    box((0.,0.,1.4),(PITCH*.872,59.,4.91),LINK)
    if lite:
        box((0.,0.,-2.6),(PITCH*.723,47.,3.23),SOLE,omit=(3,))
    else:
        for s in S:
            box((.0,s*13.3,-2.61),(PITCH*.737,22.94,2.*(PAD-2.61)),SOLE,omit=(3,))
        prism([(-5.4,-2.4,3.),(5.1,-2.4,3.),(2.86,-2.4,12.4),(-2.1,-2.4,12.4)],Y*4.8,TRACK)
    for s in S:
        # Outer connecting ears and pin boss.
        box((-PITCH*.46,s*29.1,.94),(PITCH*.72,6.6,6.56),LUG,omit=(2 if s<0 else -2,))
        disk((-PITCH*.46,s*32.54,.95),s*Y,3.18,PIN,7,ref=X)
def strip(n):
    for i in range(n):
        with frame(((i-(n-1)*.5)*PITCH,.0,.0)):shoe()

def path():
    # Path boundary points in local XZ coordinates.
    for sign in S:
        road=V(sign*STEP*3.,.0,ROAD_Z)
        hub=V(sign*HUB_X,.0,HUB_Z)
        for k in range(2):
            a=sign*CLIMB*k
            yield sign,road,a
        for k in range(8):
            a=sign*CLIMB*(k+1)
            yield sign,hub,a

def loop_point(p,a,r=CURVE):
    return p+V(sind(a)*r,.0,-cosd(a)*r)
def belt(side,full):
    # A continuous, slightly recessed steel ribbon behind the moving links.
    pts=[[],[]]
    for sign,p,a in path():
        r=2.41 if full else PAD
        q=CURVE+1.1 if full else CURVE
        bottom=loop_point(p,a,q+r)+Y*SPAN*side
        top=loop_point(p,a,q-r)+Y*SPAN*side
        pts[0 if sign<0 else 1].append((bottom,top))
    around=list(reversed(pts[0]))+pts[1]
    width=27.91 if full else 31.8
    for (a,b),(d,e) in run(around):
        out=((a-b)+(d-e)).unit()
        u=Y*width
        quad(a+u,d+u,d-u,a-u,GRIME,out)
        quad(b+u,e+u,e-u,b-u,ASH,-out)
        for v in S:
            quad(a+u*v,b+u*v,e+u*v,d+u*v,LUG if full else GRIME,v*Y)
    if not full:return
    # Front and rear wrap sections, largely protected by the skirts.
    for sign,p,a in path():
        if abs(a)>=180.-.1 or (abs(p.x)<HUB_X-1. and abs(a)>.1):continue
        angle=a+sign*.5*CLIMB
        with frame(loop_point(p,angle)+Y*side*SPAN,Y,-angle):
            shoe(True)
    # The return is visible through damaged skirts.
    high=HUB_Z+CURVE
    box((.0,SPAN*side,high),(HUB_X*2.,61.,7.53),LUG)
    for j in range(17):
        x=(j-8.)*2.*PITCH
        box((x,side*(SPAN+31.02),high),(PITCH*1.25,4.8,6.81),GRIME)
def fixed():
    for s in S:
        belt(s,True)
        y=s*SPAN
        # Dark suspension arms and axle stubs visible behind the running wheels.
        for j in range(7):
            x=(j-3.)*STEP
            p=V(x,y,ROAD_Z)
            cylinder(p-Y*s*53,p-Y*s*17.,10.7,FIELD,9)
            bar(p-Y*s*34.,p+V(22.,-s*37.,38.),11.,10.7,SPRING)
            box(p+V(29.,-s*34.,34.),(17.6,16.3,21.7),LUG)
        for j in S:
            p=V(j*HUB_X,y,HUB_Z)
            cylinder(p-Y*s*51,p-Y*s*11,16.31,SPRING,9)
        for i in (-2.,.0,2.):
            p=V(i*STEP,y,91.)
            cylinder(p-Y*s*24,p+Y*s*20.,18.5,RUB,11)
            disk(p+Y*s*20.17,Y*s,13.4,ROAD,11,ref=X)
def simple(belts=True):
    for s in S:
        if belts:belt(s,False)
        y=s*SPAN
        for j in range(9):
            end=j in (0,8)
            x=(j-4)*STEP if not end else (HUB_X if j==8 else -HUB_X)
            z=HUB_Z if end else ROAD_Z
            r=35.1 if end else 36.
            c=V(x,y,z)
            cylinder(c-Y*s*23,c+Y*s*23,r,RUB,12,cap=False)
            disk(c+Y*s*23.11,Y*s,r,DRIVE if end else ROAD,12,ref=X)
            disk(c-Y*s*23.11,-Y*s,r,CHAR,9,ref=X)
def build():
    for tag in ('Road','Idler','Drive','Run','Ramp','Gear'):
        m=open_mesh(tag)
        if tag=='Gear':simple(False)
        elif tag in ('Run','Ramp'):strip(30 if tag=='Run' else 5)
        else:rolling(tag=='Drive',tag=='Idler')
        finish(m,19,25.,.42)
if __name__=='__main__':build()
