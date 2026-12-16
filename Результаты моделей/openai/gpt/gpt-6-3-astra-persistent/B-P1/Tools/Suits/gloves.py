"""Tailored pressure gloves and player sleeves.

Hands are authored around a relaxed wrist, +X along the fingers, +Z towards
the thumb, +Y into the palm. Left and right geometry are baked independently.
"""
from markings import *
from textile import sleeve,skin,seam,bound_cuff,stitching
import patina

WEAVE = Surface('303a3f',.68,.022,tex=3,scale=1.29)
FLEX = Surface('1f292f',.71,.034,tex=3,scale=1.47)
CUFF = Surface('313d44',.58,.045,tex=3,scale=1.57)
SALT = Surface('4c5956',.65,.03,tex=3,scale=2.)
PAD = Surface('273237',.57,.097,tex=0,scale=1.72)
PLATE = Surface('384448',.42,.19,tex=0,scale=1.65)
THREAD = Surface('949d91',.61,.14,tex=3,scale=3)
CABLE = Surface('d68d39',.51,.16)
PIPING = Surface('f26934',.53,.1,tex=3,scale=1.27)
HARD = Surface('ccd5ca',.33,.23)
DEEP = Surface('1c5056',.62,.033,tex=3,scale=1.21)
PACIFIC = Surface('1f777d',.5,.15)
DIODE = Surface('79f7e9',.33,.12,1.9,5)


def rounded_path(path, values, n):
    t = np.linspace(0,1,len(path))
    t2 = np.linspace(0,1,n)
    return CubicSpline(t,path,bc_type='natural')(t2), PchipInterpolator(t,values)(t2)


def finger(m,path,r,idx,opened=False,thumb=False):
    """Continuous glove textile, raised plackets and gusset seams."""
    taper=[1.11,1.04,.98,1.,.945,.94,.885,.934,.883,.796,.56,.14]
    axis=(0,0,1)
    if thumb:
        axis=(0,-1,0)
        taper=[1.28,1.19,1.12,1.04,1.,1,.93,.95,.89,.82,.59,.18]
    n=21 if thumb else 17
    t=np.linspace(0,1,n)
    p=CubicSpline(np.linspace(0,1,len(path)),np.asarray(path),bc_type='natural')(t)
    radii=PchipInterpolator(np.linspace(0,1,len(taper)),taper)(t)*r
    tang=unit(np.gradient(p,axis=0))
    inside=unit(np.cross(np.tile(axis,(n,1)),tang))
    if thumb: inside=-inside
    span=unit(np.cross(tang,inside))
    skin(m,p,radii,inside,span,idx,WEAVE if idx%2==0 else CUFF,thumb)
    seam(m,p,inside,span,radii,thumb,idx)
    # Continuous leather fingertip and protective pads.
    for a,b in ([(0,7),(9,14),(15,19)] if thumb else [(0,5),(6,10),(11,15)]):
        steps=b-a+1
        offsets=np.linspace(.52,.84,steps)
        offsets[1:-1]=.90
        centers=p[a:b+1]-inside[a:b+1]*((radii[a:b+1]*offsets)[:,None])
        scale=np.r_[.77,np.ones(steps-2),.53]
        rings=[]
        for j,c in enumerate(centers):
            q=a+j
            radius=radii[q]*scale[j]
            co=orbit(radius*.37,radius*.76,8,power=.59)
            rings.append(c+co @ np.array([inside[q],span[q]]))
        m.sweep(rings,PAD if a or idx not in (0,4) else PLATE)
    # Welt follows the curved outer side of each digit.
    welt=p[1:-2]+span[1:-2]*radii[1:-2,None]*.85-inside[1:-2]*radii[1:-2,None]*.49
    m.pipe(welt,.67 if thumb else .48,SALT,5)
    # Flexible accordion strips over the largest joints.
    for j in ([7,8,14,15] if thumb else [5,6,10,11]):
        c=p[j]
        vec=inside[j]
        rr=radii[j]
        q=np.array([c-vec*rr*.65-span[j]*rr*.79,c-vec*rr*1.006,c-vec*rr*.65+span[j]*rr*.79])
        m.pipe(q, .91 if thumb else .72, FLEX if j%2==0 else SALT.tint(.77),5,samples=5)
    if not thumb:
        basis_m=np.stack([tang[1],inside[1],span[1]],1)
        with m.at(p[1]-inside[1]*radii[1]*.92,basis_m):
            m.ball((3,0,0),(11,5.4,r*.86),SEAL,8,5,.65)
            m.ball((3,-2.25,0),(8.3,4.7,r*.74),PLATE,8,5,.64)
            if idx in [0,1]:
                with face(m,(1,-7.11,0),(0,-1,0)):
                    slash(m,0,0,5.9, PIPING if idx==0 else HARD, .07,count=2)
    else:
        # Thumb grip. The inner side is layered to emulate worn rubber.
        for j in (3,10,11,12,16,17):
            c=p[j]+span[j]*radii[j]*.86
            m.pipe([c+inside[j]*i*radii[j] for i in (-.56,0,.54)],.73,
                   PIPING if j==3 else SALT.tint(.8),5)
        for side in (-1,1):
            q=p[4:-3]+span[4:-3]*radii[4:-3,None]*(.77*side)-inside[4:-3]*radii[4:-3,None]*.67
            m.pipe(q,.84,DEEP if side==1 else RUB,5)
        # Small elastomer bands bend around the thumb instead of lying flat.
        for j in (6,8,12,16,17):
            t=np.linspace(-.97,.97,7)
            c=p[j]
            rr=radii[j]
            outer=c+np.outer(rr*1.04*np.cos(t),inside[j])+np.outer(rr*.99*np.sin(t),span[j])
            m.pipe(outer,.83,RUB if j not in (8,17) else SALT,5)
        with m.at(p[13],np.stack((tang[13],inside[13],span[13]),1)):
            m.ball((-1,-10,0),(13,5,10.4),PAD,10,6,.68)


RUB = Surface('10181c',.67,.08,tex=3,scale=1.82)


def grip_lining(m,bend,focus):
    """Split leather panels let the heel flex independently from the thumb."""
    front=PchipInterpolator([-6.,4.,14.,27.,42.,57.,68.,79.,88.],
                            [25,26.9,30,33,34.5,33.2,32.2,30,24])
    def surface(x):
        return front(x)+bend*np.maximum(x-14,0)
    hide=Surface('414d4c',.53,.1,tex=3,scale=1.88)
    grippy=Surface('192123',.74,.08,tex=3,scale=2.2)
    stitches=Surface('988165',.63,.02,tex=3,scale=1.8)
    def inlay(stations,material,nstrips,side):
        # Each station stores the height over the glove and the width of
        # the panel. Ribs follow its actual surface across the curved palm.
        arr=np.array(stations,float)
        x,h,r,z,w=arr.T
        fs=PchipInterpolator(x,arr[:,1:])
        m.body([(a,c,d,surface(a)+b-c,e) for a,b,c,e,d in arr],material,
               n=14 if focus else 10,power=.67,
               shade=[.74,.97,1.,1.,.92,.74])
        if not focus:
            return

        def point(x,u):
            h,r,z,w=fs(x)
            shell=(1-abs(u)**3.)**(1/3.)
            return (x,surface(x)+h-r*(1.-shell),z+u*w)
        row=[]
        for a in np.linspace(x[0]+4,x[-1]-5,nstrips):
            pts=[point(a+2.17*u*side,u) for u in (-.73,-.42,-.09,.21,.53)]
            row.append(pts)
            m.pipe(pts,.79,grippy,5,ends=True)
        for j in (1,2):
            pts=np.array(row[j][1:4])+[1.16,.19,0]
            m.pipe(pts,.51,stitches if side<0 else PACIFIC,4)
        edge=np.linspace(x[0]+2,x[-1]-2,13)
        m.pipe([point(k,.82*side) for k in edge],1.09,FLEX,5)
        for a,b in zip(edge[::2],edge[1::2]):
            m.rod(point(a,.68*side),point(b,.68*side),.51,stitches,5)
    inlay([(-3,-.4,6.,6.,8.),(6,4.,7.,9.,14.),(15,7.8,9.3,14.,19.),
           (29,7.,9.,17.,18.),(39,3.8,7.,22.,14.),(49,-.1,4.,25.,6.)],
          hide,7,1)
    inlay([(-5,-1.,5.,-12.,7.),(6,3.7,6.,-14.,12.),(18,5.,7.,-17.,15.),
           (31,5.,7.,-20.,17.),(43,3.7,6.,-22.,14.),(55,-1.,4.,-26.,6.)],
          CUFF,8,-1)
    inlay([(47,-1.7,5.,-7.,13.),(53,3.7,6.,-3.,26.),(58,5.9,8.,-4.,35.),
           (67,5.1,7.,-3.,37.),(73,3.,6.,-4.,28.),(82,-1.,5.,-1.,12.)],
          PLATE,4,-1)


def pod_reflection(m):
    # Warm bounce on the leather surrounding the bright induction capsule.
    for block in m.v:
        d=block[:,:3]-np.array([.080,.105,0.])
        dist2=np.einsum('ij,ij->i',d,d)
        facing=np.maximum(0.,-np.einsum('ij,ij->i',unit(d),block[:,3:6]))
        glow=np.exp(-dist2/.008)*(.24+.76*facing)
        block[:,12:]+=glow[:,None]*np.array([34,24,9])


def palm(m,opened=False,canopy=False,empty=False,tap=False,drive=False,stick=False,charge=False,grip=0,index=None):
    bend=0 if opened else (.192 if grip else .26)
    # Thumb-index web and musculature are intentionally asymmetric.
    cross=[
        (-23,19,25,0,0,.80),(-14,23,29,0,0,.81),(-5,25,33,0,0,.87),
        (4,25.9,33.8,1,1,.85),(14,26,38,4,0,.76),(27,27,42,6,0,.75),
        (42,26.8,45.7,7.7,-1,.74),(57,24.7,46.6,8.5,-1,.68),
        (68,22.9,46.8,9.3,-1.7,.75),(79,20,43.2,10,-1.6,.72),
        (88,14,36.3,10,1,.67),(94,10,22,10,5,.69),(98,6,10,10,8,.75)]
    cross=[(x,ry,rz,y+max(x-14,0)*bend,z,e) for x,ry,rz,y,z,e in cross]
    m.body(cross,WEAVE,n=18,shade=[.8,.82,.94,.93,.96,.96,1,.99,.96,.96,.92,.89,.87])
    # Knitted wrist and seam lines.
    m.body([(-22,24,31),(-12,25,33),(-3,27,36),(5,26,34)],FLEX,16,power=.78)
    for x in (-17,-10,-4):
        m.body([(x-2,24,32),(x,27,35),(x+2,25,33)],SALT.tint(.69),16,ends=False,power=.8)
    grip_lining(m,bend,charge or opened or canopy)
    # Dorsal shell is curved from a set of progressive width and thickness rings.
    def back(x):
        return -24 + 13.9*(x/84)+max(x-14,0)*bend
    def shell(nodes,mat,n=12,power=.68):
        m.body([(x,ry,rz,back(x)+y,z) for x,y,z,ry,rz in nodes],mat,n,power=power)
    shell([(0,3,-2,3,22),(10,1,0,5.6,31),(33,-.1,-.8,7.3,38),(53,-.2,-1,7.7,37),
           (72,.4,0,7,32),(80,1,2,4,26)],FLEX)
    shell([(3,3,2,3,18),(14,-1,-1,6,29),(27,-3,-5,6.6,29),(44,-2,-2,7,33),
           (58,-3,-1,6.3,31),(67,-2,1,4,22)],PACIFIC)
    shell([(8,3,0,3,18),(17,-4,0,4.8,22),(27,-7,0,5.5,26),(44,-7,0,5,29),
           (55,-6,0,5,28),(62,-2,3,4,19)],PLATE,power=.48)
    # Split knuckle caps. Four padded sections articulate independently.
    for i,(x,z) in enumerate([(74,31),(79,10),(75,-11),(67,-31)]):
        y=back(x)+4
        with m.at((x,y,z),(0,0,9 if opened else 24)):
            m.ball((0,0,0),(20.2,12.4,11),RUB,10,6,.66)
            m.ball((.9,-4,0),(17.3,11.3,10.3),PAD,10,6,.62)
            m.ball((1.5,-8.6,0),(13.1,8.8,8.2),PLATE,8,6,.58)
            with face(m,(1.6,-17.3,0),(0,-1,0)):
                m.box((-.66,0,0),(2.7,16,10.8),PAD,1.11)
                for j in (-1,1):
                    m.plate(.81,rect(9.,1.4,.4,center=(0,j*2.7)),ANOD)
                m.plate(.88,rect(11.9,1.44,.36),PIPING if i==0 else RUB)
                m.plate(.87,rect(1.5,7.3,.52,center=(6.1,0.)),THREAD)
    # Center badge and embroidered reinforcement around the back of the hand.
    x=34
    n=unit(np.array([.16+bend,-1.,0.]))
    with face(m,(x,back(x)-12.3,0),n):
        m.box((-1.4,0,0),(4,27,35),SEAL,1.5)
        stitching(m,24.8,32.8,.74,SALT)
        m.box((.63,0,0),(1.85,23.5,31),CARBON,.8)
        m.plate(1.63,rect(19,1.1,.28,center=(0,-7)),SALT)
        slash(m,0,3.8,11.8,HARD,x=1.69)
        for yy in (-6.5,0,6.5):
            m.plate(1.66,rect(4.3,1.7,.28,center=(yy,-10)),PIPING)
        wear(m,[(-9.4,-14.5),(-10,14.4),(9,14.3)],246,n=5,bright=ANOD,dark=BLACK,x=1.73,width=.42)
    for side in (-1,1):
        path=[(x,back(x)+j,z*side) for x,j,z in [(7,-1,21),(23,-4,30),(38,-3,34),(51,-4,34),(62,-2,26)]]
        m.pipe(path,.86,SALT,5,samples=10)
        path=[(x,back(x)+j,z*side) for x,j,z in [(10,6,31),(27,7,40),(52,8,42),(73,8,39)]]
        m.pipe(path,1.13,DEEP,6,samples=11)
    # Fingers.
    for i,(x,z,r,length,fan) in enumerate([
        (84,31.9,11.6,88,15),(88,10.4,11.9,94,5),
        (82,-11.2,10.7,89,-8),(72,-32,9.7,71,-23)]):
        y=10+(x-14)*bend
        if opened:
            q=[(-12,4,0),(9,1,0),(33,0,1),(57,4,1),(69,9,0),(82,16,0),(88,21,0)]
            lean=fan
            path=[(x+a*length/88,y+b+i*1.8,z+c+a*lean/88) for a,b,c in q]
        else:
            q=[(-13,-3,0),(8,0,0),(24,10,0),(32,30,-1),(27,48,-1),(15,58,-1),(2,61,-2)]
            if empty or tap:
                q=[(-13,-4,0),(6,0,0),(20,9,0),(23,24,-1),(14,39,-1),(-1,43,-2),(-14,35,-2),(-17,22,-2)]
            if tap and i == 0:
                # Extended index touches the dive computer at (172,-31,47).
                q=[(-12,1,0),(9,-1,1),(33,-4,5),(56,-5,9),(68,-3,11),(81,0,14),(88,2.8,15.2)]
            path=[(x+a*length/88,y+b*(.8+length/440),z*(1-.00165*b)+c) for a,b,c in q]
            if grip:
                # The support handle is wider and has a lower lip. Roll the
                # fingers in two bends around each grip, tapering the reach of
                # the little finger. Coordinates are relative to the wrist.
                qz=([26.4,6.6,-14.5,-34.] if grip>0 else [30.,9.,-12.4,-32.])[i]
                fy=[0.,.3,-1.1,-3.3][i]
                palm_y=32.+fy
                lead=([99.3,96.2,92.1,88.6] if grip>0 else [90.,89.4,87.,82.8])[i]
                distal=([71.,61.,58.,67.] if grip>0 else [58.,53.,53.,60.])[i]
                last=([84.,86.,85.,82.] if grip>0 else [88.,91.,89.,84.])[i]
                path=[(lead-30.8,y-2.,z),(lead-16.,palm_y,qz+.8),
                      (lead-4.9,palm_y+8.65,qz),(lead,54.+fy,qz-.8),
                      (lead-.56,69.+fy,qz-1.6),(lead-4.1,last-5.62,qz-3.1),
                      (distal*.36+lead*.64,last+1.55,qz-3.4),
                      (distal,last,qz-2.9)]
            if canopy or drive:
                # Curl each digit around the toggle. The pinky travels less
                # far around the grip and the soft fingertips taper inwards.
                a=[-1.42,-1.31,-1.47,-1.81][i]
                radius=(21.4 if drive else 15.3)+r*.78
                path=[(x-12,y-3,z)]
                for j,t in enumerate(np.linspace(a,a+length/radius,7)):
                    rr=radius-([0.,0.,0.,.4,.7,1.3,3.8][j])
                    path.append((80+rr*cos(t),(61 if drive else 56)+rr*sin(t),z*(1-.008*j)-.28*j))
            if stick:
                # The flight controls have a wide, rectangular palm guard.
                # Index and middle finger rest high on its surface.
                path=[(x-12,y-4,z),(x,y,z)]
                for j,(xx,yy) in enumerate([(102,24),(122,25),(138,39),(145,56),(145,72),(138,87)]):
                    path.append((xx-i*3.1,yy+max(0,4-j)*i*1.5,z+j*(1.9-.76*i)))
            if charge:
                # The tips wrap around a round, horizontal pod. Leave room
                # for the lip and taper onto the narrower insulating waist.
                reach=[29.5,43.2,42.4,26.8][i]
                path=[(x-12,y-4,z),(x,y+1,z),
                      (80+reach*.75,36,z+.5),(80+reach*.95,49,z+1),
                      (80+reach,63,z),(80+reach*.91,76,z),
                      (80+reach*.823,87-i*1.35,z*1.06),
                      (80+reach*.687,98-i*2.7,z*1.1)]
        finger(index if index is not None and i==0 else m,path,r,i,opened)
    if opened:
        thumb=[(9,13,16),(22,24,31),(37,31,45),(55,37,59),(72,39,70),(87,42,76),(97,46,76)]
    elif empty or tap:
        thumb=[(9,12,15),(29,21,32),(51,33,45),(64,47,45),(77,64,35),(89,73,23),(95,75,12)]
    elif grip>0:
        thumb=[(9,13,16),(19,17,32),(30,16,50),(45,17,62),(68,20,68),(88,24,71),(101,29,69)]
    elif grip<0:
        thumb=[(9,13,15),(21,15,29),(32,16,39),(48,19,44),(70,23,45),(86,26,43),(97,31,40)]
    elif stick:
        thumb=[(9,13,16),(22,18,34),(34,22,55),(45,38,77),(52,59,86),(64,78,87),(75,93,76)]
    elif drive:
        thumb=[(9,13,15),(22,18,33),(34,31,51),(43,47,63),(48,66,61),(55,82,52),(63,88,36)]
    elif canopy:
        thumb=[(8,12,15),(21,17,32),(36,24,46),(46,37,54),(49,53,49),(46,65,34),(47,71,18)]
    elif charge:
        thumb=[(8,13,16),(19,17,30),(29,25,38),(37,38,39),
               (42,54,34),(45,68,28),(46,81,22),(49,92,16)]
    else:
        thumb=[(9,13,15),(20,21,35),(29,19,50),(44,15,62),(68,14,72),(90,15,77),(104,18,79)]
    finger(m,thumb,13.4,4,opened,thumb=True)
    if canopy:
        # Carbon toggle and high-visibility webbing on the risers.
        m.rod((80,56,-67),(80,56,66),15.3,FLEX,16,bevel=2)
        for i in range(-5,6):
            m.rod((80,56,i*8-1),(80,56,i*8+1),15.8,PAD,14,bevel=.8)
        for z in (-57,55):
            m.rod((80,56,z-5),(80,56,z+5),17,PLATE,12,bevel=1.6)
            m.rod((80,56,z-1),(80,56,z+1),17.4,CABLE,12)
        m.box((80,56,67),(31,19,17),ANOD,3)
        m.box((80,56,77),(24,10,26),PIPING,2)
        m.box((80,56,79),(16,11,23),FLEX,.9)
        m.rod((80,43,69),(80,69,69),5.5,NICKEL,10)
        m.pipe([(74,56,85),(74,55,93),(80,56,98),(86,56,93),(86,56,85)],3.3,STEEL,8,samples=10)
        m.pipe([(79,59,-61),(68,72,-85),(47,64,-92),(34,46,-82),(34,23,-42)],
               3.9,PIPING,8,samples=12)
    # Padding and contrast seams on the thumb base.
    m.pipe([(3,9,25),(18,9,39),(31,10,47),(37,14,49),(41,23,48)],
           [9,11.8,9.3,7,3],CUFF,10,samples=12)
    m.pipe([(6,2,24),(18,-2,33),(28,2,46),(35,8,50),(39,18,50)],1.2,PAD,6,samples=10)
    for j in range(6):
        x=11+j*3.1
        z=33+j*2.9
        y=-.9+.055*(x-18)**2
        m.rod((x,y,z),(x+1.6,y+.37,z+1.4),.52,SALT,5)


def tether(m,side):
    """Protective overmolding, a locking cap and strain relief for the wrist unit."""
    for sign in (-1,1):
        with m.at(scale=(1,sign,1)):
            with face(m,(-79,-58,0),(0,-1,0)):
                m.lathe([(-.45,7.8),(.46,7.4),(.73,6.6)],CABLE,12)
                m.lathe([(.48,6.1),(.89,5.6)],INK,12)
                m.plate(1.02,rotate(rect(8.7,1.52,.47),25),CABLE)
                m.plate(.95,rotate(rect(8.8,.53),25),NICKEL)
                for k in range(9):
                    with m.at(rot=(40*k,0,0)):
                        m.plate(-.82,rect(1.65,1.24,.19,center=(9.2,0)),HARD if k==3 else SEAL)
                m.box((-2.63,0.,15.14),(6.98,7.76,8.34),FLEX,1.22,C19)
                m.plate(1.06,[(0,13.2),(-2.2,17.1),(2.2,17.1)],HARD)
            with face(m,(-77,-51.7,0),(0,-1,0)):
                for x,z in [(-16.5,12),(16.4,6.)]:
                    screw(m,x,z,2.4,ANOD,.14,8,False)
                wear(m,[(-19,13),(-12,18),(9,14),(18,9)],347,n=9,x=.1,width=1.1)
            # Piping follows the upper side of the neoprene seam.
            seam=[(-229,-47,43),(-198,-47,39),(-171,-44,37),(-138,-37,33),(-119,-32,31)]
            m.pipe(seam,1.5,DEEP,6,samples=17)
            for x in np.linspace(-195.,-131.,11):
                y=-46.+(x+195.)*.143
                z=40.-(x+195.)*.11
                m.rod((x,y,z),(x+3.4,y+.42,z-.16),.68,THREAD,5)
    with m.at(scale=(1,side,1)):
        m.pipe([(-105,27,34),(-112,33,40),(-119,36,41),(-130,36,40),(-139,32,39)],
               3.21,FLEX,7,samples=12)
        m.pipe([(-106,28,34),(-112,34,41),(-119,38,43),(-130,38,42),(-139,33,39)],
               1.53,PIPING,6,samples=13)
        m.rod((-121,37,41),(-116,36,41),4.4,PLATE,8)
        m.rod((-135,35,41),(-131,36,41),4.21,PLATE,8)
        # A woven retaining loop on the side most visible to the player.
        m.pipe([(-54,24,34),(-46,29,39),(-40,31,37),(-36,29,32),(-34,23,29)],
               2.45,FLEX,6,samples=10)
        m.body([(-52,3.8,4.2,25,34),(-49,5.,5.6,27,37),(-46,4.,4.,29,38)],PACIFIC,8)
        m.rod((-40,29,36),(-42,30,37),3.12,NICKEL,8)
    for x,a,b in [(-33.8,41.4,36.3),(-29.,41.3,36.25)]:
        m.body([(x-.68,a-1,b-1),(x,a+.3,b+.4),(x+.68,a-1,b-1)],FLEX,18,ends=False,power=.81)
    # Braided edge stitching on the bright pressure seal.
    ring=orbit(41.8,36.7,36,power=.81)
    for i in range(0,len(ring),2):
        m.rod((-31.4,*ring[i]),(-30.8,*ring[i+1]),.53,HARD,4)


def watch(m):
    """Opaque one-piece black glass, etched keylines, two inset colour tracks."""
    vitality=Surface('62fadd',.26,.08,1.53,5)
    field=Surface('559cff',.24,.11,1.93,5)
    substrate=Surface('23383c',.41,.03,.19,5)
    m.plate(12.21,rect(45.12,38.67,1.56),Surface('0a1921',.22,.13,.024,5))
    for sign,ink in ((1.,field),(-1.,vitality)):
        y,z=-15.82,7.63*sign
        if sign>0:
            stroke(m,np.array([[-4.27,4.49],[4.27,4.49],[4.27,-.67],[3.3,-2.61],
                               [0.,-4.69],[-3.3,-2.61],[-4.27,-.67],[-4.27,4.49]])+(y,z),1.38,ink,12.58)
        else:
            arm=1.77
            cross=np.array([[-arm,-4.58],[arm,-4.58],[arm,-arm],[4.64,-arm],[4.64,arm],
                            [arm,arm],[arm,4.58],[-arm,4.58],[-arm,arm],[-4.64,arm],[-4.64,-arm],[-arm,-arm]])
            m.plate(12.58,cross+(y,z),ink)
        m.plate(12.42,rect(29.72,7.64,.74,center=(5.57,z)),substrate)
        m.plate(12.56,rect(28.24,6.51,.49,center=(5.55,z)),Surface('152227',.37,.16,tex=5))
        for i in range(1,4):
            m.plate(13.57,rect(.77,5.97,center=(-8.5+7.035*i,z)),BLACK)
    # Tiny fixed witness marks make the protective glass visible in glare.
    for sign in (-1,1):
        m.plate(12.54,rect(9.2,.73,center=(-15.,16.22*sign)),PACIFIC)
        m.plate(12.54,rect(21.3,.73,center=(8.,16.22*sign)),STEEL)


def cuff(m,side):
    # Tapered layered drysuit; no rigid cuffs terminate exactly at the wrist.
    sleeve(m,[(-482,81,75),(-381,74,71),(-317,69,69),(-278,61,65),(-253,64,61),
            (-219,60,58),(-166,53,51),(-129,48,46),(-93,44,40),(-62,38,36),
            (-36,34,32),(-11,30,30),(5,25,26),(12,18,21)],WEAVE,47,side=side)
    sleeve(m,[(-398,78,76),(-316,74,73),(-282,68,71),(-260,67,65),
            (-249,67,64),(-241,65,63),(-221,63,61),(-209,62,60)],DEEP,26,outer=True,side=side)
    for x,r,s in [(-257,69,67),(-241,67,66),(-221,65,63),(-194,59,58),
                  (-177,57,54),(-167,55,53),(-130,51,48),(-22,34,33),(-11,32,31)]:
        m.body([(x-5,r*.95,s*.98),(x-2,r,s),(x+1,r+1,s+.7),(x+5,r*.91,s*.95)],
               FLEX if x!=-241 else PIPING,16,ends=False,power=.84)
    # Reinforced armor shells, belt guides and gasket flanges.
    m.body([(-215,36,13,0,44),(-191,42,18,0,43),(-165,42,18,0,39),(-123,31,15,0,37),
            (-101,26,11,0,33)],PAD,14,power=.6)
    m.body([(-201,29,10,0,49),(-191,32,13,0,48),(-169,37,12,0,46),
            (-124,25,11,0,40),(-112,22,9,0,37)],PLATE,14,power=.62)
    for ss in (-1,1):
        with m.at(scale=(1,ss,1)):
            m.pipe([(-232,60,19),(-191,55,28),(-149,52,22),(-112,48,18)],5.4,RUB,7,samples=8)
            m.pipe([(-231,63,21),(-195,59,30),(-153,56,25),(-118,52,20)],2.5,PACIFIC,7,samples=8)
            m.body([(-194,15,17,44,4),(-179,18,35,44,2),(-145,16,27,41,1),(-107,13,19,37,0)],
                   CUFF,12,power=.69)
            m.body([(-184,10,16,53,1),(-170,12,23,53,0),(-126,10,16,44,1),(-108,7,11,39,2)],
                   PLATE,10,power=.62)
            for x in (-182,-166,-151):
                m.rod((x,46-(x+184)*.17,20),(x+7,49-(x+184)*.17,17),2.2,THREAD,6)
    bound_cuff(m)
    with face(m,(-161,0,57.6),(.14,0,1),(1,0,0)):
        m.box((-1.4,0,0),(5,43,53),FLEX,2.1,PAD)
        m.box((.77,0,0),(2.4,39,49),DEEP,1.03,SALT)
        m.plate(2.12,rect(35.6,45.6,3),Surface('212c34',.67,.022,tex=3,scale=1.21))
        stitching(m,37.4,47.73,2.14)
        slash(m,0,7,15,WHITE if side==1 else PIPING,2.25)
        text(m,'TIDE',0,-7.3,6.2,WHITE,2.28,w=.69,bold=.184,slant=.12)
        for s in (-1,1):
            m.plate(2.31,rect(1.58,15,.36,center=(13.36*s,7.1)),PIPING)
        wear(m,[(-18,-20),(-18,20),(17,20)],331,n=7,x=2.33,width=.71)
        wear(m,[(18,20),(18,-20),(-18,-20)],339,n=8,x=2.34,width=.85)
        tickrow(m,0,-15,24,3,12,STEEL,2.3)
        for i in (-1,1):
            for j in (-1,1):
                m.plate(2.31,rotate(rect(3.12,.84,center=(16.64*i,21.5*j)),i*j*-45,(16.64*i,21.5*j)),THREAD)
    for x,ry,rz,material in [(-113,53,49,C19),(-104,50,48,HARD),(-42,45,40,C19),(-31,41,36,PIPING)]:
        m.body([(x-5,ry-5,rz-4),(x-3,ry,rz),(x+3,ry,rz),(x+5,ry-5,rz-4)],
               material,18,power=.81,ends=False)
    m.body([(-106,48,46),(-98,51,47),(-50,44,39),(-39,43,39)],CUFF,16,power=.69)
    for i in range(6):
        x=-97+i*9.5
        a=50-i*1.05
        m.body([(x-1.6,a,a-4),(x,a+2,a-2),(x+1.6,a,a-4)],FLEX,16,power=.7,ends=False)
    for ss in (-1,1):
        with m.at(scale=(1,ss,1)):
            m.panel([(-109,-14),(-95,-21),(-68,-18),(-47,-11),(-42,18),(-61,32),(-107,27)],
                    -39,15,C19,4)
            m.panel([(-99,-9),(-79,-13),(-51,1),(-54,15),(-85,24),(-103,18)],
                    -47,9,PACIFIC,2)
            m.rod((-79,-50,0),(-79,-56,0),12.8,PAD,12,bevel=1)
            m.rod((-79,-55.5,0),(-79,-57,0),10.8,ANOD,12)
            m.rod((-79,-56.5,0),(-79,-58,0),7.8,PIPING,12)
    tether(m,side)
    # Dive computer and edge latch.
    with face(m,(-73,-6*side,45),(.16,-.16*side,1),(1,0,0)):
        m.box((-7,0,0),(25,72,61),BLACK,6)
        m.box((2,0,0),(13,64,57),STEEL,4)
        m.box((7,0,0),(8,57,52),C19,2.7)
        m.box((10,0,0),(4,49,43),LCD,1.8)
        for i in (-1,1):
            for j in (-1,1):
                screw(m,25*i,21*j,2.2,NICKEL,11.1,8,False)
            m.plate(11.13,rect(27,1.08,.24,center=(0,23*i)),PACIFIC)
        if side==1:
            watch(m)
        else:
            text(m,'LINK',0,6.4,6.4,DIODE,12.21,bold=.16,w=.68)
            tickrow(m,0,-5,32,8,14,TRACE,12.18)
            m.plate(12.22,rect(32,1,center=(0,-12)),PIPING)
        m.box((3.5,-35,0),(9,8,31),FLARE,2)
        for i in range(4):
            m.box((7.5,-35,-10+i*6.66),(1.7,5,2),CARBON)
        m.box((4,34,5),(6,7,14),BLACK,1.6)
        m.box((7.6,34,5),(1.8,5,11),HARD,.75)
        wear(m,[(-26,-23.5),(-26,22),(26,22)],574,n=7,x=11.15,width=.85)
        wear(m,[(26,22),(26,-23),(-23,-23)],539,n=7,x=11.17,width=.78)


def build_driving(samples=48):
    for side,name in [(1,'l'),(-1,'r')]:
        for stick in (False,True):
            glove=Mesh()
            with glove.at(scale=(1,side,1)):
                palm(glove,drive=True,stick=stick)
            glove.write(('stick_' if stick else 'drive_')+name,ao=samples,reach=.036,weight=.61,close=True)


def build_probe(samples=48):
    """The camera operator rolls an index finger onto the luminous hub.

    The centre knuckle is an articulated joint. Split existing geometry at
    the wrist-local crease, keeping the complete authored tip on the distal
    side. A collapsed elastic knuckle hides the seam during flexion.
    """
    palm_part=Mesh()
    index=Mesh()
    palm(palm_part,tap=True,index=index)
    p,t=index.arrays()
    long=p[t,0].mean(1)>.117
    palm_part.write('probe_l',ao=samples,reach=.036,weight=.61,close=True)
    for name,piece in (('index',t[~long]),('tip',t[long])):
        m=Mesh()
        m.v.append(p.copy());m.t.append(piece.copy());m.count=len(p)
        if name=='index':
            m.ball((117.,24.,37.),(11.12,10.96,10.73),FLEX,n=14,h=9,power=.93)
            with m.at((117.,24.,37.),(0.,-9.,-3.)):
                for sign in (-1.,1.):
                    m.rod((0.,-.12,sign*8.46),(0.,-.12,sign*11.31),6.02,CUFF,10,5.25,.84)
                    m.rod((0.,-.12,sign*10.99),(0.,-.12,sign*11.81),2.71,SALT,10,2.1,.38)
        m.write('probe_'+name,ao=min(samples,48),reach=.022,weight=.52,close=True)


def build_gloves(samples=48):
    build_probe(samples)
    build_driving(samples)
    build_charge(samples)
    tap=Mesh()
    with tap.at(scale=(1,-1,1)):
        palm(tap,tap=True)
    tap.write('tap_r',ao=samples,reach=.036,weight=.61,close=True)
    for side,name in [(1,'l'),(-1,'r')]:
        for suffix,opened,canopy in [('grip',False,False),('fall',True,False),('line',False,True),('idle',False,False)]:
            m=Mesh()
            with m.at(scale=(1,side,1)):
                with m.at(rot=(-90 if opened else 0,0,0)):
                    palm(m,opened=opened,canopy=canopy,empty=suffix=="idle",grip=side if suffix=="grip" else 0)
            m.write(suffix+'_'+name,ao=samples,reach=.036,weight=.61,close=True)
        m=Mesh()
        cuff(m,side)
        patina.finish(m,5547+side,66)
        m.write('arm_'+name,ao=samples,reach=.047,weight=.61,close=True)


def build_charge(samples=48):
    glove=Mesh()
    palm(glove,charge=True)
    pod_reflection(glove)
    glove.write('charge_l',ao=samples,reach=.036,weight=.61,close=True)

if __name__=='__main__':
    import sys
    build_gloves(int(sys.argv[1]) if len(sys.argv)>1 else 48)
