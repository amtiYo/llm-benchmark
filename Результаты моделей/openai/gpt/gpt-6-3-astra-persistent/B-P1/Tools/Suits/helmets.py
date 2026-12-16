"""Sealed expedition helmets. Millimetres around the common neck socket.

All eight use the same head volume. Their lens apertures, face gaskets,
ear protection, crown profiles and accessories are individually lofted.
"""
from dataclasses import dataclass
import numpy as np

from model import (Surface, unit, rgb, orbit, rect, rotate, face_axes, inset, ccw, SEAL, BLACK,
                   C19, STEEL, NICKEL, ANOD, ICE, INK, LCD, LIGHT, CARBON)
from markings import face, slash, tickrow, text, wear, stroke
from pressure import (stack, NEOPRENE, HARD, BELT, RIB,
                      REFLECT, AQUA, ORANGE, CLAY, TRIM)


@dataclass(frozen=True)
class Helm:
    shell: Surface
    crown: Surface
    seam: Surface
    glass: tuple
    # Lower seal, upper seal, nose lift, temple pinch, half-angle, curvature
    lens: tuple
    crown_z: int
    exponent: float
    ear: str
    mouth: str
    ridge: str


PATINA = Surface('c7c0ae', .45, .29)
FELT = Surface('404844', .71, .05, tex=3, scale=1.65)
SAFFRON = Surface('e3a739', .39, .21)
AUBERGINE = Surface('50364e', .48, .24)
FROST = Surface('95d5cb', .44, .23)
LIMESTONE = Surface('a29879', .54, .12)
VITON = Surface('141d22', .62, .08, tex=3, scale=1.5)
WET = Surface('374852', .32, .39)
PATROL = Surface('273d49', .43, .23)
DAWN = Surface('9a3420', .46, .22)
PAINT = Surface('e66838', .39, .23)

HELMETS = (
    # Rescue. Ceramic brow, crest and twin signal lights.
    Helm(CLAY, ICE, AQUA, ('442a25','b76534','ffce69','8c4135','382333','1a1924'),
         (82,203,9,16,1.66,1.),284,.80,'ring','vee','rail'),
    # Survey. Small inset sea-green lens, asymmetric optical recorder.
    Helm(FROST, PATROL, ORANGE, ('183343','3c879b','75edee','206975','17304a','111c2c'),
         (98,194,16,19,1.48,.89),279,.68,'box','ports','witness'),
    # Pressure diver. Tall domed glass and a bolted lower seal.
    Helm(SAFFRON, WET, AQUA, ('453125','9d6d3c','fbcf78','ab6030','542727','282130'),
         (54,225,2,34,1.53,1.07),293,.87,'ring','disc','lantern'),
    # Glider. A pearl crown flowing into a swept ear fairing.
    Helm(PATROL, ICE, ORANGE, ('253950','5c83ae','bedbf2','608697','2e4367','1c203c'),
         (79,219,6,24,1.69,1.08),279,.91,'wing','narrow','keel'),
    # Salvage. A narrow shield between a projecting brow and broad jaw.
    Helm(PAINT, TRIM, AQUA, ('372439','805781','f1b1a3','7d4658','4b2845','231c2e'),
         (108,192,3,7,1.38,.83),278,.59,'box','guard','cage'),
    # Radio. Textile-backed earpieces, short whip and an index light.
    Helm(LIMESTONE, FELT, ORANGE, ('413922','9a8144','ffe788','967133','603d30','382524'),
         (91,205,18,23,1.51,.94),286,.72,'radio','ports','comms'),
    # Squall. Sloping rain peak, black edge seal and fabric storm collar.
    Helm(DAWN, SAFFRON, AQUA, ('113136','417364','95ddaf','366957','174146','102a2e'),
         (77,205,9,19,1.58,.94),279,.79,'wing','vee','peak'),
    # Lookout. Offset headlamp and broad, cool rose-tinted shield.
    Helm(AUBERGINE, PATINA, AQUA, ('48324b','976f8d','f8ced9','8d6289','422d47','242036'),
         (74,213,7,12,1.65,1.04),284,.84,'ring','narrow','arch'),
)


def shell(m, h):
    n = 16 if m.detail else 8
    # The neoprene overlaps the collar through the largest head rotation.
    if m.detail:
        stack(m,[(-26,65,68),(12,86,86),(46,101,96),(92,116,112),
                 (160,116,111),(206,105,99)],
              NEOPRENE,n,power=.79)
        stack(m,[(12,90,87),(21,109,91),(37,118,103),(61,122,107),
                 (103,120,112),(135,114,114)],VITON,n,power=.68)
    else:
        stack(m,[(-26,65,68),(29,110,97),(61,122,107),(118,119,113)],
              VITON,n,power=.7)
    z = h.crown_z
    cloth = h.ridge in ('peak','comms')
    rings = [(65,109,103,-13,0),(114,123,116,-12,0),(173,129,117,-9,0),
             (211,125,114,-7,0),(z-35,103,97,-9,0),(z-13,74,73,-13,0),
             (z-4,46,46,-12,0),(z,16,17,-12,0)]
    if not m.detail:
        rings=[rings[i] for i in (0,1,3,4,5,7)]
    stack(m,rings,h.crown,20 if m.detail else 10,power=h.exponent)
    if m.detail:
        # Raised over-mould on the back of the helmet.
        stack(m,[(55,117,107,-8,0),(66,124,111,-9,0),(85,126,116,-8,0),
                 (91,119,111,-7,0)],TRIM,16,power=.73,ends=False)
        stack(m,[(62,123,110,-9,0),(64,126,113,-9,0),(70,126,114,-9,0)],
              HARD,16,power=.74,ends=False)
        stack(m,[(43,116,97,-6,0),(48,119,100,-6,0),(54,118,100,-6,0)],
              BELT if cloth else C19,16,ends=False)
        m.box((-123,0,142),(38,128,86),RIB if cloth else HARD,12)
        m.box((-143,0,151),(14,103,34),TRIM,5)
        with face(m,(-150.5,0,151)):
            tickrow(m,0,3,66,8,7,h.shell)
            for s in (-1,1):
                m.plate(.31,rect(11,6,center=(s*38,-5)),h.seam)
        m.box((-135,0,113),(17,63,29),VITON,5)
        m.box((-145,0,114),(6,33,11),STEEL,2)
        for s in (-1,1):
            with m.at(scale=(1,s,1)):
                m.pipe([(-132,-49,144),(-116,-74,156),(-90,-99,171),(-66,-103,182)],
                       5.8,SEAL,6)
                m.rod((-109,-79,165),(-94,-95,171),7,h.shell,7)
    else:
        m.box((-129,0,146),(34,117,59),HARD)


def glass(m, h):
    """Compound-curved shield. Vertex colours retain a marine horizon
    reflection in the low-cost material, with a much darker lower seal.
    """
    base, top, bridge, pinch, span, scale = h.lens
    n = 29 if m.detail else 13
    angles = np.linspace(-span, span, n)
    u = np.sin(angles)
    f = np.cos(angles)
    nose = np.maximum(0.,f)**18
    side = (np.abs(angles)/span)**2.4
    low = base + pinch * side + bridge * nose
    high = top - pinch * .78 * side - (.38 * bridge * nose if h.ridge=='peak' else 0.)
    def path(t, expand=0., zoff=0.):
        bend = np.cos((t-.495)*2.65)
        # Keep the strut and temple seal outside the underlying cowl.
        x = 14 + (122 + 19.5*bend*scale + expand)*f
        y = (116 + 10*bend + expand)*u
        z = low + (high-low)*t + zoff
        return np.stack((x,y,z),axis=-1)
    def patch(points,mat):
        p = np.array(points,float)
        norm = unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
        t = np.arange(n-1)[None,:]+np.arange(len(points)-1)[:,None]*n
        indices = np.stack((t,t+1,t+n,t+1,t+n+1,t+n),axis=-1)
        m.add(p,indices,mat,norm,p[:,:,1:])
    # Gasket has actual depth at the aperture and a continuous deep lip.
    patch([path(.0,-14,-16),path(.0,1.1,-4),path(.0,1.4,1)],VITON)
    patch([path(1.,1.4,-1),path(1.,2.,5),path(1.,-17,19)],C19)
    ts = [0,.084,.227,.403,.454,.48,.54,.622,.74,.886,1.] if m.detail else [0,.22,.46,.54,.75,1.]
    patch([path(t) for t in ts], Surface('788993',.177,.56,.052,5))
    tex = m.v[-1][:,12:]
    palette = np.array([rgb(c) for c in h.glass],float)
    for j,t in enumerate(ts):
        # A low shift between the two bands avoids a painted-on flat stripe.
        sea = np.clip(t+.026*np.sin(2.71*angles) * (.4+f*.4), .0,1.)
        ramp = np.array([1.,.736,.538,.474,.263,.0])
        col = np.column_stack([np.interp(sea,ramp[::-1],v[::-1]) for v in palette.T])
        col *= (.74+.27*f)[:,None]
        if m.detail:
            key = np.maximum(0.,np.cos(angles*1.98+.84))**12 * max(0.,1.-abs(t-.65)*2.47)
            side_glow = np.maximum(0.,np.cos(angles*2.39-2.73))**16 * max(0.,t-.34)
            col += key[:,None]*np.array((49,57,62)) + side_glow[:,None]*np.array((52,45,43))
            # Deep-blue reflected breakers below the bright horizon.
            col *= (1.-.19*np.maximum(0,np.cos(6.7*angles+.6))**4*max(0.,1.-abs(t-.35)*4))[:,None]
        tex[j*n:(j+1)*n] = col
    if not m.detail:
        return
    m.pipe(path(0.,1.6,-1.7),3.7,TRIM,5)
    m.pipe(path(1.,1.2,2.4),5.2,HARD if h.ridge!='lantern' else PATINA,6)
    if h.ridge=='lantern':
        m.pipe(path(0.,1.8,-4.8),5.8,ANOD,6)
        for p in path(.0,6,-5)[3::4]:
            m.ball(p,3.8,NICKEL,6,4)
    for lo,hi,mat,rad in ((4,12,PATINA,1.25),(18,26,h.shell,1.55),(8,11,REFLECT,.88)):
        m.pipe(path(.946 if rad>1 else .882,1.7)[lo:hi],rad,mat,5)
    if h.ridge in ('arch','witness','peak'):
        # Short diagonal scratches near the seal, outside the sight line.
        for a,b in ((5,8),(20,22),(22,26)):
            pts=[path(.105+(k-a)*.024,.62)[k] for k in range(a,b)]
            m.pipe(pts,.46,PATINA,4)


def ear(m,h,sign):
    """Headset under an articulated fairing, mirrored within the helmet."""
    d = m.detail
    shape = h.ear
    n = 14 if d else 7
    with m.at(scale=(1,sign,1)):
        m.rod((-25,-97,139),(-25,-128,139),57,SEAL,n,49)
        if shape=='ring':
            m.rod((-25,-122,139),(-25,-139,139),46,h.shell,n,43,bevel=3 if d else 0)
            m.rod((-25,-139,139),(-25,-149,139),35,TRIM,n,31)
            if d:
                with face(m,(-25,-149,139),(0,-1,0)):
                    m.plate(.36,orbit(26,26,14),h.crown)
                    m.plate(.52,orbit(21,21,14),HARD)
                    slash(m,0,0,21,REFLECT,.82)
                    for a in range(0,360,60):
                        p=rotate(np.array([[0,37.5]]),a)[0]
                        m.plate(-9.43,orbit(2.4,2.4,6,p),BLACK)
        elif shape in ('box','radio'):
            profile=rect(91,109,19,center=(-24,137)) if shape=='box' else [
                (-86,94),(-86,168),(-69,186),(-15,200),(14,179),(15,116),(-6,82),(-61,76)]
            m.panel(profile,-126,39,h.shell if shape=='box' else BELT,6 if d else 0)
            if d:
                plate=rect(62,76,11,center=(-25,136))
                m.panel(plate,-148,12,TRIM,3)
                with face(m,(-25,-154.3,136),(0,-1,0)):
                    for i in range(4):
                        m.plate(.25,rotate(rect(42,4,center=(0,22-11*i)),12),RIB)
                    m.plate(.41,rect(28,6,center=(0,-25)),h.seam if sign==1 else h.crown)
                    wear(m,rect(57,69,9),514+sign,n=7,width=1.5)
        else:
            profile=[(-130,124),(-98,159),(-59,179),(5,175),(22,159),
                     (24,130),(-12,87),(-72,81),(-113,95)]
            m.panel(profile,-123,32,h.crown,6 if d else 0)
            if d:
                m.panel([(-103,128),(-79,151),(-34,163),(5,155),(0,128),(-25,109),(-91,116)],
                        -140,11,h.shell,3)
                with face(m,(-37,-145.9,134),(0,-1,0)):
                    slash(m,6,2,24,ICE,.32)
                    stroke(m,[(47,-8),(31,-8),(23,-3)],2.8,REFLECT,.41)
        if d:
            m.pipe([(-83,-92,158),(-94,-89,123),(-90,-100,84),(-37,-108,49),(-7,-100,49)],
                   5.3,BLACK,6,samples=9)
            # Retaining strap, recess and release pin.
            m.panel([(-74,54),(-31,81),(15,68),(1,29),(-47,23)],-102,16,BELT,3)
            m.rod((-30,-107,50),(-30,-116,50),10,HARD,8)
            m.rod((-30,-115,50),(-30,-118,50),6,STEEL,8)
            m.rod((3,-121,164),(11,-125,192),4.3,C19,6)


def jaw(m,h):
    d=m.detail
    n=12 if d else 6
    broad=h.mouth in ('ports','guard')
    diver=h.mouth=='disc'
    seam=57 if diver else 97 if broad else 78
    # Paired outer struts protect the front seal from impacts.
    for sign in (-1,1):
        with m.at(scale=(1,sign,1)):
            path=[(-59,70),(-41,105),(-23,113),(18,seam-9),(83,seam-10),
                  (111,seam-3),(137,seam-27),(115,26),(40,16),(-20,25)]
            if diver:
                path=[(-59,63),(-23,97),(24,68),(111,57),(128,34),(68,14),(-21,25)]
            m.panel(path,-82,43,h.shell if h.mouth!='narrow' else h.crown,5 if d else 0)
            if d:
                for i in range(3):
                    center=(30+i*12,43+2*i)
                    m.label(rotate(rect(6,23,center=center),-24,center),-104.1,TRIM)
                m.rod((71,-87,seam-15),(123,-54,seam-12),4.8,ANOD,6)
            if broad:
                # Small water-resistant breather housings.
                with face(m,(115,-83,59),(.69,-.723,0)):
                    m.rod((-14,0,0),(21,0,0),31,C19,n,27,bevel=3 if d else 0)
                    m.rod((18,0,0),(29,0,0),23,h.crown,n)
                    if d:
                        m.plate(29.3,orbit(19,19,12),TRIM)
                        for y in range(-12,13,6):
                            m.plate(29.7,rect(3,27-abs(y)*.53,center=(y,0)),ANOD)
            if diver and d:
                m.pipe([(135,-31,39),(131,-74,31),(82,-112,35),(54,-121,58),
                        (15,-126,111)],9,VITON,8,samples=10)
                m.rod((111,-94,32),(99,-102,33),10.4,PATINA,7)
    if diver:
        with face(m,(132,0,42),(1.,0.,-.13)):
            m.rod((-23,0,0),(24,0,0),40,WET,14 if d else 8,35)
            m.rod((19,0,0),(32,0,0),33,h.shell,n,30,bevel=3 if d else 0)
            m.plate(32.4,orbit(24,24,n),BLACK)
            if d:
                for i in range(-2,3):
                    m.plate(32.81,rect(38-abs(i)*5,3.7,center=(0,i*7)),ANOD)
                m.plate(32.93,rect(9,8,2),h.seam)
        return
    if h.mouth=='narrow':
        path=[(-68,58),(-37,81),(0,84),(37,81),(68,58),(51,31),(0,17),(-51,31)]
        throat=[(-39,63),(0,72),(40,63),(28,33),(0,26),(-28,33)]
    elif h.mouth=='guard':
        path=rect(146,69,15,center=(0,61))
        throat=rect(96,63,11,center=(0,61))
    else:
        path=[(-82,seam-9),(-42,seam+1),(0,seam-6),(42,seam+1),
              (82,seam-9),(70,42),(30,14),(-30,14),(-70,42)]
        throat=[(-51,seam-7),(0,seam-14),(51,seam-7),(39,42),(20,21),(-20,21),(-39,42)]
    m.panel(path,122,43,HARD if h.mouth!='guard' else h.shell,5 if d else 0,face='yz')
    m.panel(throat,145,14,TRIM,3 if d else 0,face='yz')
    with face(m,(152,0,0),(1,0,0)):
        if h.mouth=='guard':
            for i in range(5):
                m.plate(.38,rect(65-i*4,4,center=(0,79-i*9)),RIB)
            m.plate(.53,rect(26,5,center=(0,36)),h.seam)
        elif h.mouth=='narrow':
            m.plate(.27,[(-22,61),(0,52),(22,61),(17,50),(0,42),(-17,50)],REFLECT)
            if d: m.plate(.48,rect(13,3,center=(0,37)),h.seam)
        else:
            for side in (-1,1):
                q=(side*32,47 if not broad else 60)
                m.plate(.4,rotate(rect(6,24,center=q),side*21,q),h.seam)
            if d:
                for i in range(4):
                    m.plate(.51,rect(37-i*3.1,3.8,.7,center=(0,57-7*i)),RIB)
                m.plate(.59,[(-7,63),(0,59),(7,63)],REFLECT)
        if d:
            wear(m,inset(ccw(throat),4.),115,n=8,x=.51,width=1.8)


def lamp(m,base,normal,rad,h,filter_color=LIGHT):
    """Nested optical seals and recessed lens for a small waterproof lamp."""
    with face(m,base,normal):
        m.rod((-24,0,0),(10,0,0),rad,TRIM,12 if m.detail else 7,bevel=3 if m.detail else 0)
        if m.detail:
            m.rod((7,0,0),(17,0,0),rad*.89,ANOD,12,rad*.86)
            m.rod((15,0,0),(19,0,0),rad*.73,BLACK,12)
            m.plate(19.2,orbit(rad*.6,rad*.6,14),h.shell)
            m.plate(19.4,orbit(rad*.47,rad*.47,12),filter_color)
            m.plate(19.6,orbit(rad*.11,rad*.073,8,center=(-.23*rad,.25*rad)),REFLECT)
        else:
            m.plate(10.3,orbit(rad*.6,rad*.6,7),filter_color)


def crown(m,h):
    d=m.detail
    z=h.crown_z
    n=8 if d else 5
    k=h.ridge
    # Rails are bonded to the outer cowl, with interrupted paint over
    # the spine so each profile reads in silhouette from the rear as well.
    if k in ('rail','witness','keel','cage','arch'):
        ridge=[(-138,200),(-124,z-39),(-84,z-7),(-37,z+7),(13,z+9),
               (59,z),(98,z-26),(121,219),(103,207),(67,z-46),
               (11,z-28),(-73,z-36),(-109,206)]
        stations = [-42,42] if k in ('cage','arch') else [0]
        if k=='keel':
            ridge=[(-148,171),(-140,216),(-97,z-13),(-33,z+4),(19,z+3),
                   (59,z-11),(3,z-15),(-67,z-31),(-109,182)]
        if k=='witness':
            ridge=[(-133,202),(-109,257),(-74,z-2),(9,z+8),
                   (82,z-15),(109,228),(66,230),(-65,251),(-112,194)]
        for y in stations:
            wide=53 if y==0 else 31
            if k=='keel': wide=28
            with m.at((0,y,-5 if y else 0)):
                m.panel(ridge,0,wide,(BELT if k=='witness' else HARD) if d else h.shell,3.8 if d else 0)
                if d:
                    with m.at((0,0,3.1)):
                        m.panel(ridge,0,wide*.59,h.shell,2.1)
        if k=='rail':
            # Small orange and white identification chevrons above the visor.
            with face(m,(110,0,234),(.83,0,.54),(-.54,0,.83)):
                m.box((-1,0,0),(15,74,31),C19,4 if d else 0)
                slash(m,0,0,18,REFLECT,6.8)
                for side in (-1,1):
                    m.plate(7.,rect(14,6,center=(side*23,0)),h.shell)
            if d:
                for s in (-1,1):
                    with m.at(scale=(1,s,1)):
                        m.pipe([(-66,-103,182),(-60,-117,201),(-15,-121,208),(18,-117,206)],
                               6,HARD,6,samples=6)
                        m.rod((-40,-119,205),(-14,-122,207),6.2,h.seam,6)
                        m.rod((82,-89,226),(32,-113,223),4,PAINT,5)
        elif k=='witness':
            # A single glass recording eye on the side opposite the cable.
            m.box((24,-124,208),(92,57,51),PATROL,8 if d else 0)
            m.box((3,-132,204),(43,56,39),h.shell,7 if d else 0)
            lamp(m,(62,-124,208),(1.,-.15,-.04),23,h,LCD)
            if d:
                with face(m,(4,-161,207),(0,-1,0)):
                    m.plate(.2,rect(29,12,2),INK)
                    m.plate(.39,rect(9,4,center=(6,0)),ORANGE)
                    m.plate(.39,rect(9,4,center=(-6,0)),REFLECT)
                m.pipe([(-32,-115,201),(-64,-115,206),(-91,-98,201),(-108,-76,180)],
                       5,BLACK,6,samples=7)
            m.panel([(-10,205),(79,216),(139,210),(123,228),(61,246),(6,240)],
                    0,102,h.shell,4 if d else 0)
            if d:
                with face(m,(131,0,219),(.747,0,.664)):
                    m.box((.0,0,0),(5,63,14),PATROL,2)
                    tickrow(m,0,0,39,4,4,REFLECT,2.7)
        elif k=='keel':
            # Thin interrupted markings following a swept contour.
            for s in (-1,1):
                with m.at(scale=(1,s,1)):
                    m.panel([(-116,173),(-83,233),(-43,239),(25,219),(55,187),
                             (10,190),(-50,178)],-91,36,h.crown,5 if d else 0)
                    if d:
                        path=[(-108,177),(-69,216),(-42,221),(31,209),(17,203),(-34,204)]
                        m.panel(path,-110,7,h.shell,1.8)
                        with face(m,(-42,-114,207),(0,-1,0)):
                            m.plate(.17,rotate(rect(38,5),12),REFLECT)
        elif k=='cage':
            profile=[(-55,194),(-20,223),(49,234),(103,232),(142,210),
                     (118,190),(86,186),(27,179)]
            for s in (-1,1):
                m.panel(profile,88*s,48,h.shell,6 if d else 0)
                if d:
                    with face(m,(16,112.3*s,208),(0,s,0)):
                        for j in range(4):
                            m.plate(.38,rotate(rect(7,24,center=(s*(j*16-15),0)),s*11),TRIM)
            m.box((123,0,210),(55,176,35),h.shell,6 if d else 0)
            m.box((148,0,213),(16,118,27),TRIM,4 if d else 0)
            if d:
                with face(m,(156.5,0,213),(1,0,0)):
                    text(m,'S 07',0,1.2,12,PATINA,.7,w=.72)
                    for s in (-1,1): m.plate(.5,rect(17,5,center=(s*40,1)),h.seam)
                    wear(m,rect(109,20,3),427,n=12,x=.4,width=1.5)
            else:
                m.label(rect(74,7,center=(0,213)),157,REFLECT,face='yz')
        elif k=='arch':
            m.box((98,18,241),(39,127,41),TRIM,7 if d else 0)
            m.box((114,18,239),(22,119,32),h.shell,5 if d else 0)
            lamp(m,(129,55,239),(1.,.04,-.11),23,h)
            if d:
                with face(m,(125.6,0,238),(1,0,0)):
                    m.plate(.21,rect(44,11,1),INK)
                    tickrow(m,0,0,33,6,5,h.seam,.5)
                for side in (-1,1):
                    with m.at(scale=(1,side,1)):
                        m.pipe([(-128,-49,173),(-124,-77,212),(-73,-96,227),
                                (2,-108,231),(66,-89,225),(98,-46,231)],
                               9,TRIM,6,samples=10)
                        m.rod((-20,-106,230),(19,-104,229),11,REFLECT,6)
    if k=='lantern':
        # The lamp rides high on a retaining strip over the crown.
        with m.at((6,0,2)):
            m.panel([(-126,205),(-96,251),(-52,285),(-19,294),(37,290),(81,270),
                     (105,235),(71,237),(0,275),(-54,251),(-98,200)],
                    0,67,h.shell,4 if d else 0)
        m.box((100,0,252),(46,93,42),C19,7 if d else 0)
        lamp(m,(124,0,252),(1.,0.,-.19),29,h)
        if d:
            for s in (-1,1):
                with m.at(scale=(1,s,1)):
                    m.rod((93,-28,253),(93,-61,253),16,ANOD,9)
                    m.rod((93,-61,253),(93,-63,253),10,BLACK,9)
                    m.pipe([(-120,-62,158),(-121,-69,197),(-75,-101,228),(-16,-113,221)],
                           5.3,PATINA,6,samples=7)
    if k=='comms':
        # Flexible aerial behind the ear, kept below the ramp ceiling.
        m.rod((-79,-111,149),(-84,-123,251),15,TRIM,n,10)
        m.rod((-84,-123,241),(-94,-129,304),6,C19,n,4)
        m.rod((-94,-129,297),(-95,-129,310),5.2,h.seam,n)
        stack(m,[(205,122,116,-7,0),(218,122,117,-9,0),(232,114,106,-9,0)],
              BELT,16 if d else 8,power=.72,ends=False)
        m.box((112,0,225),(29,85,32),h.shell,5 if d else 0)
        if d:
            # Boom mic arcs along one cheek without entering the visor.
            m.pipe([(-22,142,132),(19,146,101),(67,133,81),
                    (109,104,72),(147,57,70),(155,25,69)],4.7,CARBON,6,samples=13)
            m.box((155,21,69),(21,43,22),BLACK,7)
            with face(m,(165.6,17,68),(1,0,0)):
                tickrow(m,0,0,18,6,4,STEEL,.36)
            with face(m,(126.8,0,225),(1,0,0)):
                slash(m,0,0,18,C19,.6)
                m.plate(.4,rect(14,5,center=(-24,0)),h.seam)
            for s in (-1,1):
                with m.at(scale=(1,s,1)):
                    m.pipe([(-101,-42,251),(-49,-57,279),(-8,-47,281),(44,-40,273),
                            (84,-59,238)],5.2,h.shell,6,samples=9)
                    m.rod((-44,-55,280),(-23,-53,281),6.8,TRIM,6)
    if k=='peak':
        # Sloped rain peak. The underside is dark rubber, top is sun faded.
        plan=[(-84,-118),(30,-131),(110,-117),(167,-74),(184,-31),(184,31),
              (167,74),(110,117),(30,131),(-84,118)]
        with m.at((0,0,227),rot=(0,7.6,0)):
            m.panel(plan,0,15,TRIM,3 if d else 0,face='xy')
            m.panel(np.asarray(plan)*(.987,.973),8,9,h.crown,2.3 if d else 0,face='xy')
            if d:
                with m.at((0,0,12.7),rot=face_axes('xy')):
                    wear(m,np.asarray(plan)*(.965,.943),71,n=14,width=2)
                    for y in (-37,37):
                        m.plate(.42,rotate(rect(34,8,center=(149,y)),-12,(149,y)),h.shell)
                m.box((153,0,0),(38,89,26),HARD,5)
                m.box((156,0,0),(33,73,30),h.shell,4)
        if d:
            for s in (-1,1):
                with m.at(scale=(1,s,1)):
                    m.panel([(-99,190),(-77,227),(-14,225),(12,201),(-20,188)],
                            -107,31,h.crown,5)
                    m.rod((-38,-122,207),(-38,-128,207),10.4,STEEL,8)


def build(m,k):
    h=HELMETS[k]
    shell(m,h)
    glass(m,h)
    for side in (-1,1): ear(m,h,side)
    jaw(m,h)
    crown(m,h)
