"""Tern N-2 wearable optics. Exterior geometry and material poses in head-local cm."""
import argparse
from fit_hardware import *
from fit_optics import bezel
from dmr import glass_face
from previews import bake

HINGE=(16.534,0.,21.15)
SHROUD=(13.71,0.,23.43)
EYE_Y=3.334
EYE_Z=14.
STOW=124.3
CUP_X=14.831
GLASS_X=15.497
HANDLE=(22.541,-6.137,14.611)

CUP=M((36,36,35),.811,.016,'grip',.696,.119)
SILICONE=M((43,42,38),.686,.057,'poly',.683,.169)
DUST=M((90,87,74),.61,.324,'paint',.713,.177)
SHELL=M((67,72,65),.587,.193,'cast',.714,.191)
RING=M((87,86,79),.517,.527,'steel',.689,.269)
DARKEN=M((22,23,22),.793,.018,'poly',.671,.053)
BRONZE=M((126,109,77),.447,.58,'steel',.71,.131)
FROST=M((118,130,124),.52,.211,'paint',.61,.142)
COAT=M((41,53,58),.258,.629,None,.064,.017)
CYAN=M((51,97,96),.132,.59,None,.019,.011,.123)
INK=M((15,27,29),.171,.341,None,.013,.013,.31)
FILTER=M((79,74,93),.171,.619,None,.021,.017,.041)
COPPER=M((136,93,61),.153,.647,None,.018,.019,.09)
AMBER=M((235,141,56),.327,.071,None,.017,.03,1.71)
AQUA=M((151,215,194),.32,.076,None,.041,.013,1.18)

def base(g,q):
    """Fixed shoe fitted to the center of the operative's existing helmet plate."""
    with g.group(at=SHROUD,rot=(24.,0,0)):
        box(g,(-.27,0,0),(1.034,1.993,1.459),BLACK,b=.117,r=.154,axis='x',steps=2)
        box(g,(.461,0,0),(.531,3.187,2.117),SHELL,b=.127,r=.317,axis='x',steps=2)
        if q:
            for j in (-1,1):
                box(g,(.727,.0,j*.777),(.393,3.629,.4),RING,b=.073)
                box(g,(.568,j*1.644,0),(.821,.453,1.567),OIL,b=.06)
    x,y,z=HINGE
    for side in (-1,1):
        # Split cheeks give the bridge a free track through its full arc.
        cheek=[(13.962,22.871),(14.351,24.073),(15.029,24.327),(16.213,23.803),
               (16.861,22.521),(17.442,21.64),(17.613,21.16),(17.348,20.441),
               (16.591,20.179),(15.73,20.513),(15.241,21.611),(14.761,22.039)]
        a,b=sorted([side*1.346,side*2.014])
        profile(g,'y',cheek,a,b,SHELL,b=.128,r=.173,steps=2)
        cyl(g,'y',(x,side*1.734,z),1.054,.756,BLACK,n=18,b=.083)
        if q:
            cyl(g,'y',(x,side*2.111,z),.841,.166,GUN,n=16,b=.047)
            cyl(g,'y',(x,side*2.264,z),.597,.201,DUST,n=12,b=.061)
            cyl(g,'y',(x,side*2.378,z),.248,.058,IRON,n=6,smooth=False)
            box(g,(15.119,side*2.124,23.284),(.847,.273,.507),BLACK,b=.067)
            for k in range(2):
                box(g,(15.119+k*.269,side*2.293,23.227),(.107,.073,.464),RING,b=.027)
        if q>1:
            screw(g,mul(Y,side),(x,side*2.394,z),r=.269,m=OIL,kind='torx',out=.049)
            screw(g,mul(Y,side),(15.669,side*2.066,22.929),r=.239,m=STEEL,kind='slot',out=.044,angle=31)
    box(g,(14.832,0,23.296),(1.26,3.446,1.047),BLACK,b=.17,r=.337,steps=2)
    if q:
        box(g,(14.899,0,23.956),(1.156,2.99,.637),RING,b=.127,r=.247,steps=2)
        box(g,(14.873,0,24.336),(.733,1.951,.211),FLAT,b=.066,r=.096,steps=2)
        for k in range(4):box(g,(14.573+k*.194,0,24.466),(.089,1.53,.1),DUST)
        box(g,(15.324,.0,23.421),(.291,2.841,.777),SHELL,b=.109,r=.159,steps=2)
        cyl(g,'y',(14.947,0,23.406),.271,4.191,BLACK,n=14,b=.046)

def knuckle(g,q):
    """Main joint, sliding rail, and captive fasteners on the movable half."""
    x,y,z=HINGE
    cyl(g,'y',(x,0,z),.983,2.609,OIL,n=16,b=.074)
    arm=[(16.05,20.611),(16.747,21.874),(17.339,21.716),(18.227,20.889),
         (20.261,20.417),(21.457,20.077),(21.617,19.113),(20.751,18.614),
         (18.411,18.796),(17.433,19.361),(16.493,19.751)]
    profile(g,'y',arm,-1.153,1.153,SMOKE,b=.127,r=.194,steps=2)
    box(g,(20.339,0,19.227),(4.709,3.043,.911),GUN,b=.121,r=.376,steps=2)
    if q:
        for j in (-1,1):
            box(g,(20.129,1.417*j,19.543),(3.873,.419,.611),RING,b=.071,r=.092,steps=2)
            cyl(g,'x',(20.196,1.641*j,19.641),.184,3.756,BLACK,n=10,b=.031)
            box(g,(20.81,j*1.237,19.917),(.547,.257,.679),BRONZE,b=.073)
        box(g,(22.17,.0,19.626),(.783,2.243,.679),SHELL,b=.119)
        cyl(g,'z',(22.253,0,19.943),.597,.281,GUN,n=14,b=.043)
    if q>1:
        for j in (-1,1):
            for xx in (18.617,21.573):
                screw(g,Z,(xx,j*1.373,19.881),r=.209,m=BLAST,kind='hex',out=.061)
            screw(g,mul(Y,j),(19.814,j*1.183,20.019),r=.293,m=RING,kind='slot',out=.073,angle=17)
        screw(g,Z,(22.253,0,20.094),r=.397,m=OIL,kind='slot',out=.123,angle=24)
        with g.group(rot=(-13.,0,0),pivot=(19.17,.0,20.701)):
            box(g,(19.277,0,20.701),(2.116,1.586,.117),DARK,b=.046)
            mark(g,'fitIndex',(19.277,0,20.776),1.821,.436,'top',rot=-90.,m=WHITE.tint(.799))
        for j in range(8):
            box(g,(18.711+.261*j,-.866,20.998-.067*j),(.081,.277,.079),BRONZE,b=.03)

def lens(g,q,reverse):
    """Deep-coated convex face, ghost ring and subtle asymmetrical edge reflections."""
    n=48 if q>1 else 18 if q else 12
    x=GLASS_X if reverse else 25.953
    r=1.727 if reverse else 2.013
    s=-1. if reverse else 1.
    if not q:
        cyl(g,'x',(x,0,0),r,.147,CYAN if reverse else FILTER,n=14)
        return
    if not reverse:
        glass_face(g,x,r,back=False,n=n)
        tube(g,'x',(x+.097,0,0),r+.019,r-.111,.191,COPPER,n=n,inside=FILTER)
        return
    material=WHITE._replace(rough=.225,metal=.137,glow=.313,detail=.015)
    x0,y0,x1,y1=MARK['lens']
    rings=(0.,.26,.51,.73,.886,.949,1.) if q>1 else (0.,.656,1.)
    def point(a,k):
        return x+s*.096*(1.-k*k),k*r*cos(a),k*r*sin(a)
    for k0,k1 in zip(rings,rings[1:]):
        for i in range(n):
            p=tau*i/n;h=tau*(i+1)/n
            ps=[point(p,k0),point(p,k1),point(h,k1),point(h,k0)]
            uvs=[(mix(x0,x1,.5+.48*y/r),mix(y0,y1,.5-.48*z/r)) for a,y,z in ps]
            ns=[unit((s,.066*y,.066*z)) for _,y,z in ps]
            colors=[1.+.087*(1.-k) for k in (k0,k1,k1,k0)]
            g.face(ps,ns,material,uvs,tints=colors)
    if q>1:
        for a,b,lo,hi,mat in ((.09,.651,.972,.993,CYAN),(.671,1.913,.949,.963,COAT),
                           (2.43,3.071,.967,.988,FILTER),(4.14,5.379,.949,.969,COAT)):
            for j in range(13):
                t=mix(a,b,j/13);u=mix(a,b,(j+1)/13)
                pts=[(x-.047,k*r*cos(p),k*r*sin(p)) for p,k in ((t,lo),(t,hi),(u,hi),(u,lo))]
                g.face(pts,NX,mat)

def tube_group(g,q,side):
    if not q:
        cyl(g,'x',(20.63,0,0),2.375,10.03,SHELL,n=16)
        tube(g,'x',(15.583,0,0),2.621,1.607,1.459,CUP,n=14,inside=DARK)
        tube(g,'x',(25.703,0,0),2.571,1.933,1.377,OIL,n=14,inside=DARK)
        cyl(g,'x',(22.114,0,0),2.487,1.09,BLACK,n=16)
        lens(g,q,True);lens(g,q,False)
        return
    # Molded housing and front retaining collar.
    if q==1:
        cyl(g,'x',(20.647,0,0),2.387,9.601,SHELL,n=22)
        cyl(g,'x',(18.637,0,0),2.451,1.417,OIL,n=18)
        cyl(g,'x',(22.664,0,0),2.507,1.171,BLACK,n=18)
        tube(g,'x',(25.253,0,0),2.566,1.991,2.409,FLAT,n=18,inside=OIL)
        tube(g,'x',(25.963,0,0),2.613,2.055,.543,GUN,n=18,inside=FILTER)
        for k in range(10):
            with g.group(rot=(0,0,k*36.)):
                box(g,(24.036,0,2.536),(1.443,.446,.223),BLACK)
    else:
        body=[(16.417,0),(16.417,1.904),(16.631,2.113),(17.694,2.113),
              (17.831,2.21),(18.283,2.21),(18.379,2.337),(19.659,2.337),
              (19.736,2.227),(21.186,2.227),(21.514,2.387),(22.973,2.387),
              (23.267,2.289),(23.381,2.282),(23.583,2.527),(24.944,2.527),
              (25.069,2.451),(25.167,2.451),(25.203,2.551),(26.173,2.551),
              (26.394,2.391),(26.394,2.141),(26.301,2.069),(25.731,2.069),(25.731,0)]
        lathe(g,'x',O,body,SHELL,n=34,bands={0:DARK,1:OIL,2:FLAT,3:STEEL,4:DARK,5:RING,
            7:GUN,8:SMOKE,9:OIL,10:SHELL,11:BLACK,12:SLOT,13:OIL,14:FLAT,15:GUN,16:DARK,
            17:STEEL,18:BLACK,19:RING,20:OIL,21:BLUED,22:COAT,23:INK})
        tube(g,'x',(26.071,0,0),2.113,1.987,.184,COAT,b=.031,n=32,inside=FILTER)
        for k in range(16):
            with g.group(rot=(0,0,k*22.5)):
                box(g,(24.269,0,2.537),(1.357,.637,.213),BLACK,b=.061,r=.244,steps=2)
                if k%4==0:box(g,(24.03,0,2.644),(.577,.097,.049),DUST,b=.016)
                box(g,(25.823,0,2.557),(.744,.319,.136),SILICONE,b=.041,r=.134,steps=2)
        tube(g,'x',(23.27,0,0),2.369,2.253,.203,RING,n=30,b=.054)
        tube(g,'x',(18.433,0,0),2.396,2.117,.263,GUN,n=30,b=.043)
        for k in range(8):
            with g.group(rot=(0,0,k*45.)):
                box(g,(20.451,.0,2.246),(2.891,.431,.273),SHELL,b=.074,r=.149,steps=2)
                if k%2:screw(g,Z,(19.34,0,2.383),r=.184,m=STEEL,kind='torx',out=.073)
    # Flexible eyecup surrounding a deeply recessed glass element.
    if q==1:
        tube(g,'x',(15.691,0,0),2.633,1.678,1.713,CUP,n=22,inside=DARK)
        tube(g,'x',(16.718,0,0),2.399,1.682,1.836,BLACK,n=20,inside=OIL)
        tube(g,'x',(15.363,0,0),2.723,2.581,.327,SILICONE,n=20)
        tube(g,'x',(15.394,0,0),1.732,1.611,.168,CYAN,n=18,inside=COAT)
    else:
        rear=[(CUP_X,1.971),(CUP_X,2.497),(14.887,2.581),(15.027,2.632),
              (15.277,2.632),(15.359,2.553),(15.43,2.553),(15.544,2.619),
              (15.737,2.619),(15.793,2.561),(15.793,2.317),(16.441,2.308),
              (16.497,2.408),(17.681,2.408),(17.85,2.309),(18.043,2.309),
              (18.163,2.201),(18.163,1.471),(16.151,1.471),(15.945,1.609),
              (15.653,1.673),(15.069,1.673),(14.911,1.831)]
        lathe(g,'x',O,rear,CUP,n=46,closed=True,bands={0:SILICONE,1:FLAT,2:CUP,3:SILICONE,
            4:BLACK,5:SLOT,6:FLAT,7:CUP,8:SILICONE,9:FLAT,10:BLACK,11:OIL,12:SMOKE,13:GUN,14:DARK,
            15:OIL,16:SLOT,17:DARK,18:OIL,19:INK,20:SLOT,21:FLAT,22:DARKEN})
        tube(g,'x',(15.077,0,0),1.731,1.617,.193,COAT,n=44,inside=FILTER,rear=CYAN,b=.026)
        tube(g,'x',(15.33,0,0),1.78,1.632,.14,CYAN,n=44,inside=INK,rear=COAT,b=.021)
        tube(g,'x',(14.896,0,0),1.964,1.881,.102,DARK,n=42,inside=SLOT,b=.017)
        for idx,r in enumerate((2.112,2.433)):
            tube(g,'x',(14.847,0,0),r,r-.043,.069,BLACK,n=42,b=.012)
        for j in range(15):
            with g.group(rot=(0,0,j*24.)):
                box(g,(17.093,0,2.416),(1.103,.691,.25),FLAT,b=.083,r=.249,steps=2)
                if j%3==0:
                    box(g,(17.093,0,2.543),(.753,.112,.057),DUST,b=.016)
        # Diopter scale and asymmetrical witness dot.
        bezel(g,'nvEye',14.819,2.254,4.741,.276,ang=.0,light=.846,n=36)
        bezel(g,'nvIR' if side<0 else 'fitEye',14.819,2.254,2.133,.263,ang=180.,light=.787,n=26)
        for j in (-1,1):
            with g.group(rot=(0,0,90*j)):
                for k in range(-4,5):
                    with g.group(rot=(0,0,k*6.)):
                        box(g,(14.821,0,2.271),(.043,.061,.16 if k%2 else .261),BRONZE if k==0 else DUST)
        cyl(g,'x',(14.818,.0,2.491),.079,.066,AQUA,n=12,b=.021)
        for j in range(9):
            with g.group(rot=(0,0,j*40.+20.)):
                box(g,(15.331,0,2.63),(.567,.261,.143),SILICONE,b=.061,r=.117,steps=2)
        tube(g,'x',(16.127,0,0),2.364,2.207,.169,RING,n=30,b=.033)
    lens(g,q,True)
    lens(g,q,False)
    with g.group(rot=(0,0,side*90.)):
        box(g,(20.917,0,2.261),(3.748,2.657,.723),OIL,b=.117,r=.374,steps=2)
        box(g,(21.26,0,2.679),(2.887,2.128,.311),SHELL,b=.087,r=.241,steps=2)
        if q>1:
            mark(g,'nvPart',(21.079,.0,2.842),1.16,1.766,'top',rot=90.,m=WHITE.tint(.879))
            for j in (-1,1):screw(g,Z,(19.437,j*.811,2.643),r=.173,m=RING,kind='slot',out=.046,angle=j*21)
            for j in range(3):box(g,(22.337,-.667+j*.667,2.841),(.363,.304,.139),RING,b=.037)
        else:
            mark(g,'nvPart',(21.042,0,2.849),1.296,1.996,'top',rot=90.,m=WHITE.tint(.771))

def bridge(g,q):
    """Split lower arms, tether, weather-sealed upper box and tactile controls."""
    shoulder=[(-5.389,17.337),(-5.393,18.447),(-4.943,18.886),(4.793,18.886),
              (5.437,18.343),(5.437,17.431),(4.887,16.913),(2.697,16.913),
              (2.311,16.443),(-2.123,16.443),(-2.611,16.913),(-4.916,16.913)]
    profile(g,'x',shoulder,17.872,22.857,SHELL,b=.153,r=.214,steps=2)
    box(g,(20.213,0,18.899),(4.691,6.941,.571),DUST,b=.138,r=.463,steps=2)
    for side in (-1,1):
        block=[(1.217,15.171),(2.217,14.671),(4.276,14.902),
               (5.071,15.917),(5.071,17.421),(1.217,17.443)]
        profile(g,'x',[(y*side,z) for y,z in block],18.687,22.04,SHELL,b=.117,r=.273,steps=2)
        cyl(g,'x',(20.309,side*3.479,16.871),.837,5.896,BLACK,n=18,b=.109)
        if q:
            cyl(g,'x',(17.459,side*3.479,16.871),.647,.513,OIL,n=14,b=.046)
            cyl(g,'x',(17.248,side*3.479,16.871),.411,.327,STEEL,n=12,b=.029)
            box(g,(20.816,side*5.257,17.986),(3.477,.523,1.429),FLAT,b=.116,r=.217,axis='y',steps=2)
            for k in range(4):
                box(g,(19.596+.666*k,side*5.58,18.03),(.287,.241,.88),GUN,b=.047)
        if q>1:
            screw(g,NX,(17.071,side*3.479,16.871),r=.287,m=STEEL,kind='torx',out=.077,ring=True)
            screw(g,X,(23.233,side*3.479,16.871),r=.413,m=OIL,kind='slot',out=.071,angle=-12.)
            for xx in (18.734,21.861):
                screw(g,Z,(xx,side*2.744,19.187),r=.271,m=OIL,kind='hex',out=.044,ring=True)
    box(g,(18.037,0,17.36),(.69,4.117,1.746),OIL,b=.17,r=.337,axis='x',steps=2)
    # The projecting sensor face is visible between the two oculars.
    box(g,(18.197,0,15.914),(2.27,2.351,2.144),BLACK,b=.173,r=.581,steps=2)
    if q:
        box(g,(17.781,.0,18.017),(.391,3.911,1.213),SMOKE,b=.073,r=.247,axis='x',steps=2)
        mark(g,'nvMain',(17.568,.0,18.109),3.397,.527,'back',m=WHITE.tint(.877))
        box(g,(17.096,.0,16.19),(.497,2.189,1.363),FLAT,b=.111,r=.491,axis='x',steps=2)
        for k in (-1,1):
            cyl(g,'x',(16.864,.401*k,16.237),.347,.264,OIL,n=14,b=.041)
            cyl(g,'x',(16.706,.401*k,16.237),.213,.164,AQUA if k>0 else AMBER,n=12,b=.021)
        box(g,(22.891,0.,18.018),(.249,5.311,1.171),OIL,b=.069,r=.187,axis='x',steps=2)
        mark(g,'nvMain',(23.039,.0,18.071),4.271,.639,'front',m=WHITE.tint(.837))
        cyl(g,'x',(23.147,0,16.484),.651,.561,OIL,n=14,b=.09)
        cyl(g,'x',(23.469,0,16.484),.51,.277,COAT,n=18,b=.069)
    if q>1:
        mark(g,'nvID',(17.564,.0,17.657),3.191,.233,'back',m=WHITE.tint(.657))
        mark(g,'nvUnit',(23.043,.0,17.659),3.616,.281,'front',m=WHITE.tint(.754))
        for k in (-1,1):
            box(g,(17.437,k*2.111,17.747),(.451,.437,.957),BLACK,b=.097)
            screw(g,NX,(17.205,k*2.111,17.941),r=.171,m=IRON,kind='torx',out=.061)
            tube(g,'x',(16.649,.401*k,16.237),.233,.166,.094,BLUED,n=18,b=.019)
        with g.group(at=(23.631,0,16.484)):glass_face(g,.0,.391,False,n=18)
    # Different right and left controls read as power and gain.
    for side in (-1,1):
        xx=19.68 if side<0 else 21.163
        yy=side*4.367
        cyl(g,'z',(xx,yy,18.799),.989,.533,BLACK,n=18,b=.083)
        knurl(g,'z',(xx,yy,19.449),.914,.941 if side<0 else .704,SILICONE,n=16,b=.117)
        if q:
            cyl(g,'z',(xx,yy,19.919 if side<0 else 19.8),.751,.171,DUST,n=16,b=.029)
            box(g,(xx,yy,20.019 if side<0 else 19.9),(1.133,.176,.109),BRONZE,b=.041)
        if q>1:
            for j in range(12):
                with g.group(at=(xx,yy,18.941),rot=(0,j*26.,0)):
                    box(g,(1.107,0,.013),(.206,.076,.057),DUST if j else AMBER)
            dial_x=22.017 if side<0 else 18.797
            box(g,(dial_x,yy,18.891),(1.387,1.17,.169),BLACK,b=.049,r=.217,steps=2)
            screw(g,Z,(dial_x,yy,18.974),r=.391,m=BLAST,kind='slot',out=.109,angle=12.)
            if side<0:
                box(g,(20.237,-2.729,19.215),(1.953,.531,.133),FLAT,b=.053,r=.123,steps=2)
                mark(g,'nvLamp',(20.237,-2.729,19.291),1.551,.261,'top',rot=-90.,m=WHITE.tint(.717))
    if q:
        # A separate relief protects both ends of a short coiled lead.
        path=[(18.219,2.073,18.747),(17.753,2.3,19.226),(17.963,2.861,19.841),
              (18.544,3.472,19.994),(19.6,3.616,19.609),(20.479,3.167,19.523),
              (20.911,2.314,19.493),(20.981,2.138,18.94)]
        hose(g,path,.119,DARKEN,n=6,steps=3 if q>1 else 1)
        for xx,yy,zz in ((18.219,2.073,18.747),(20.981,2.138,18.94)):
            cyl(g,'z',(xx,yy,zz+.121),.21,.38,BLACK,n=10,b=.031)
            if q>1:tube(g,'z',(xx,yy,zz+.191),.244,.16,.073,OIL,n=10)

def pair(g,q):
    knuckle(g,q)
    bridge(g,q)
    for side in (-1,1):
        with g.group(at=(.0,EYE_Y*side,EYE_Z)):tube_group(g,q,side)

def prop(g):
    """Tern pair on a suede-lined armored carrying case, spare pouch at the side."""
    pair(g,1)
    base(g,1)
    g.low=False
    pad=M((74,79,64),.839,.01,'cord',.87,.069)
    lining=M((57,57,51),.893,.01,'suede',.887,.049)
    web=M((103,102,79),.821,.02,'nylon',.923,.033)
    box(g,(19.83,.0,10.384),(18.227,16.516,1.466),pad,b=.316,r=2.06,steps=3)
    box(g,(19.83,.0,10.609),(18.263,16.549,.491),DARKEN,b=.097,r=1.974,steps=3)
    box(g,(19.83,.0,10.769),(17.991,16.399,1.163),web,b=.284,r=1.953,steps=3)
    box(g,(19.83,.0,11.081),(16.993,15.761,.67),lining,b=.211,r=1.631,steps=2)
    for j in (-1,1):
        box(g,(19.734,j*6.867,11.497),(14.416,1.393,1.013),pad,b=.211,r=.53,steps=2)
        box(g,(19.817,j*6.844,11.996),(12.817,.481,.173),web,b=.067,r=.123,steps=2)
    for j in (-1,1):
        box(g,(18.434,j*3.361,11.414),(3.476,4.11,.718),lining,b=.239,r=.747,steps=2)
        box(g,(23.614,j*3.303,11.409),(2.834,3.874,.514),lining,b=.117,r=.763,steps=2)
    box(g,(12.54,.0,11.413),(2.113,11.81,.644),BLACK,b=.157,r=.643,steps=2)
    mark(g,'nvMain',(12.54,.0,11.759),8.801,1.172,'top',m=WHITE.tint(.89))
    for j in (-1,1):
        box(g,(12.617,j*5.13,11.743),(1.219,.536,.157),ORANGE,b=.071)
        box(g,(28.734,j*2.31,10.711),(1.733,1.623,.631),web,b=.151,r=.287,steps=2)
    hose(g,[(29.217,-2.36,10.614),(30.264,-2.47,10.614),(30.791,-1.873,10.614),
            (30.791,1.973,10.614),(30.147,2.427,10.614),(29.103,2.381,10.614)],.274,DARKEN,n=8)
    box(g,(30.711,0,10.614),(.751,2.914,.681),ORANGE,b=.141,r=.216,steps=2)

def emit(name,fn,*args,samples=88,low=False,metal=False,center=False):
    g=Mesh('ArmNV'+name,low=low)
    fn(g,*args)
    d=g.data()
    if center:
        p=d[0]['p']
        d=transform(d,at=-.5*(p.max(axis=0)+p.min(axis=0)))
    if samples:bake([d],samples=samples,strength=.34 if low else .45)
    if metal:d=distress(d,seed=sum(map(ord,g.name)))
    write(g.name,d)
    print(g.name,len(d[1]),'tri',np.ptp(d[0]['p'],axis=0).round(3),flush=True)
    return d

def build(samples=88,parts=()):
    if not parts or 'body' in parts:
        emit('View',pair,2,samples=samples,metal=True)
        for q in (1,0):
            suffix='' if q else 'Low'
            n=min(samples,54 if q else 24)
            emit('Rail'+suffix,base,q,samples=n,low=True)
            emit('Pair'+suffix,pair,q,samples=n,low=True)
    if not parts or 'loot' in parts:
        emit('',prop,samples=min(samples,64),low=True,center=True)
    if not parts or 'glove' in parts:
        from night_grip import hand,thumb
        emit('Grip',hand,samples=samples)
        emit('Thumb',thumb,samples=samples)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('parts',nargs='*')
    parser.add_argument('--ao',type=int,default=88)
    args=parser.parse_args()
    build(args.ao,args.parts)
