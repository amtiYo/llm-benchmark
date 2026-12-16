"""Close views of the pressure suit from the wearer's perspective.

The harness starts at the hips. Both leg segments follow local negative Z.
The tread contact plane is 82 mm below each ankle joint.
"""
from markings import *
from pressure import stack, ARMOR, RUBBER, NEOPRENE, WEAVE, TRIM, RIB, BELT
from gloves import PACIFIC, PIPING, THREAD, FLEX, CUFF, PAD, PLATE, SALT, HARD, DIODE

ASH = Surface('46555b',.64,.055,tex=3,scale=1.86)
TAPE = Surface('313f42',.65,.048,tex=3,scale=2.3)
SEAM = Surface('65716d',.56,.06,tex=3,scale=2.8)
PANEL = Surface('506167',.33,.29)
SCUFF = Surface('898e82',.48,.21,tex=4)
MICA = Surface('192124',.34,.32)
EMBER = Surface('dc5829',.44,.19)
BRASS = Surface('be854a',.28,.72)
LEATHER = Surface('313b3d',.54,.12,tex=3,scale=1.3)
SHELL = Surface('c3cabe',.34,.31)
SOLE = Surface('283237',.63,.045,tex=3)
LACE = Surface('89958c',.66,.018,tex=3,scale=1.9)


def drape(m, stations, mat, seed, n=28, samples=37, spread=3.0):
    """Cut bias and compression creases into elliptical fabric sections."""
    sections = np.asarray(stations,float)
    key = np.linspace(sections[0,0], sections[-1,0], samples)
    curve = PchipInterpolator(sections[:,0],sections[:,1:],axis=0)(key)
    theta = 2*pi*np.arange(n)/n
    rings = []
    rng = np.random.default_rng(seed)
    phase = rng.uniform(0,2*pi)
    seam = rng.uniform(-.6,.6)
    for i,(z,(rx,ry,cx,cy)) in enumerate(zip(key,curve)):
        t = i/(samples-1.)
        contour = orbit(rx,ry,n,power=.88)
        a = theta + phase
        bias = z*.069 + 2.71*np.sin(a*2.0+z*.008) + seam*np.cos(a*4.05)
        fold = np.sin(bias)+.37*np.sin(z*.091 + np.cos(a*3+z*.011)*3.1)
        pinch = np.maximum(0.,np.cos(bias*1.54+phase))**3
        offset = spread*(fold-.32*pinch)*(.66+.34*np.sin(t*pi))
        xy = contour+unit(contour)*offset[:,None] + [cx,cy]
        height = z+np.sin(t*pi)*(3.1*np.cos(a*2)+1.4*np.sin(a*3+.049*z))
        rings.append(np.column_stack((xy,height)))
    m.sweep(rings,mat,True,True)


def binding(m,z,rx,ry,width,mat,thread=SEAM,n=22,x=0):
    """Double-stitched elastic tape wrapped around a leg or the waist."""
    h = width*.5
    stack(m,[(z-h-3,rx-4,ry-4,x,0),(z-h,rx,ry,x,0),
             (z+h,rx,ry,x,0),(z+h+3,rx-4,ry-4,x,0)],
          mat,n,power=.77,ends=False)
    for sign in (-1,1):
        p = z+sign*(h-3.1)
        stack(m,[(p-.9,rx+.48,ry+.48,x,0),(p+.9,rx+.48,ry+.48,x,0)],
              thread,n,power=.77,ends=False)


def buckle(m,width=43):
    m.box((0,0,0),(11,width,26),TRIM,3.8)
    m.box((6,0,0),(6,width-4,16),PLATE,2.2)
    for s in (-1,1):
        m.box((6,s*(width*.5-5),0),(4,7,23),STEEL,1.3)
    with face(m,(9.13,0,0),(1,0,0)):
        slash(m,0,0,10.5,SHELL,.14,w=.22)


def belt(m):
    # The upper drape turns away behind the eye, continuously covering
    # the junction between the belt and the underside of the vest.
    stack(m,[(-104,58,102,-7,0),(-75,97,145,-7,0),(-22,115,171,-1,0),
             (44,119,164,-6,0),(92,125,155,-14,0),(145,122,162,-42,0),
             (224,122,175,-105,0),(331,133,204,-191,0),(480,135,238,-357,0)],
          CUFF,24,.81)
    binding(m,62,136,177,73,TAPE,FLEX,28,-6)
    for i in range(4):
        z=119+i*29
        x=-17-i*18
        stack(m,[(z-11,126,161+i*3,x,0),(z,139,177+i*3,x-6,0),
                 (z+19,131,171+i*3,x-23,0)],RIB if i%2 else PLATE,24,.73,False)
        stack(m,[(z-1,139,178+i*3,x-6,0),(z+2,138,178+i*3,x-8,0)],
              TAPE,24,.73,False)
        # A partial welt follows the bend of the abdominal padding.
        perimeter = orbit(140,179+i*3,40,power=.73)
        points = np.column_stack((perimeter,np.full(40,z))) + (x-6,0,0)
        m.pipe(np.vstack((points[-6:],points[:7])),1.55,
               SEAM if i%2 else BELT,5)
    stack(m,[(214,134,193,-101,0),(231,153,213,-119,0),(277,144,224,-152,0),
             (298,139,208,-179,0)],TRIM,24,.76)
    stack(m,[(238,159,216,-122,0),(251,153,218,-132,0),(270,147,218,-147,0)],
          ASH,24,.76,False)

    # Recessed lock with a readable upward-facing operating surface.
    m.panel([(-66,87),(-65,31),(-40,10),(40,10),(65,31),(65,87),
             (29,111),(-29,111)],134,35,TRIM,6,face='yz')
    m.box((155,0,66),(23,97,74),PANEL,8)
    m.box((167,0,67),(8,86,59),PACIFIC,3)
    with m.at((146,0,109),(0,17,0)):
        m.box((0,0,0),(42,102,19),TRIM,4)
        m.box((0,0,10),(37,93,7),MICA,2)
        with face(m,(0,0,13.6),(0,0,1),(1,0,0)):
            m.plate(0.,rect(84,26,4),PANEL)
            m.plate(.2,rect(52,21,3),TRIM)
            slash(m,0,0,13,PIPING,.4)
            wear(m,rect(84,26,4),791,n=12,x=.23,width=1.5)
            for s in (-1,1):
                m.plate(.33,rect(7,15,2,center=(s*31,0)),HARD)
                screw(m,s*40,0,2.81,STEEL,.34,8,False)
    for s in (-1,1):
        with m.at(scale=(1,s,1)):
            # The hose and articulated strap converge toward the belt lock.
            m.pipe([(18,138,229),(49,122,214),(85,112,159),(106,92,129),
                    (125,71,114),(125,60,98)],4.64,TRIM,7,samples=12)
            m.pipe([(17,145,225),(54,129,213),(88,119,162),(109,99,129),
                    (129,78,115),(125,65,98)],2.52,SEAM,6,samples=12)
            with m.at((79,116,181),(0,-35,31)):
                m.box((0,0,0),(24,38,53),BELT,4)
                m.box((14,0,0),(12,44,19),ANOD,3)
                m.box((20,0,0),(5,30,9),C19,2)
                m.box((23,0,0),(2,19,3),PIPING)
            m.box((145,55,72),(20,18,58),STEEL,4)
            m.box((148,60,74),(21,13,44),EMBER,3)
            m.box((120,89,61),(27,19,84),TAPE,5)
            m.box((126,89,100),(24,17,12),ANOD,3)
            with m.at((89,151,56),(0,0,24)):
                m.box((0,0,0),(73,84,108),FLEX,15)
                m.box((25,0,-6),(37,76,88),CUFF,10)
                m.box((14,0,44),(68,86,31),WEAVE,7)
                m.box((23,0,54),(53,76,21),SALT,6)
                m.box((27,0,65),(49,31,6),BELT,2)
                m.box((46,0,39),(12,30,56),BELT,3)
                with m.at((28,0,67),(0,-90,0)):
                    buckle(m,39)
                m.box((49,0,7),(9,22,18),PLATE,2)
            with m.at((-6,188,57),(0,0,63)):
                m.box((0,0,0),(50,75,97),WEAVE,10)
                m.box((19,0,3),(29,65,84),RIB,6)
                m.box((14,0,39),(53,69,32),LEATHER,7)
                m.box((18,0,56),(38,32,8),SHELL,2)
            with m.at((28,136,149),(0,36,21)):
                m.box((0,0,0),(39,45,103),FLEX,4)
                m.box((11,0,0),(28,35,104),TAPE,3)
                m.box((27,0,2),(5,30,53),ANOD,1.5)
                for j in range(4):
                    m.box((29,0,-13+j*9),(2,19,4),TAPE)
            m.pipe([(55,162,100),(56,163,116),(89,132,142),(97,117,127),
                    (109,111,113)],5,BRASS,8,samples=12)
    with face(m,(171.2,0,69),(1,0,0)):
        slash(m,0,0,23,WHITE,.14)
    # A shallow front shield secures the abdomen above the flexible bellows.
    with m.at((18,0,254),(0,-45,0)):
        m.panel([(-73,-24),(-48,-34),(49,-34),(74,-24),(66,28),(-65,28)],
                1,29,PLATE,5,face='yz')
        m.box((14,0,-2),(14,112,42),PACIFIC,5)
        with face(m,(21.31,0,0),(1,0,0),(0,0,-1)):
            text(m,'TIDE',0,0,16,SHELL,w=.7,tracking=.43,bold=.18,slant=.12)
            for s in (-1,1):
                m.plate(.2,rect(4,19,1,center=(43*s,0)),PIPING)
    with m.at((109,-149,71),(0,7,-9)):
        m.pipe([(8,-7,0),(13,-21,23),(14,-30,37),(6,-13,49),(-7,12,43),
                (-4,34,36),(5,29,22),(8,21,13)],4.2,STEEL,8,samples=13)
        m.rod((8,21,13),(8,-7,0),5.68,EMBER,10,bevel=.8)


def thigh(m,right):
    # Inside and outside thigh profiles differ. The high-rise bands carry
    # a buoyancy cell on one side and the folded tow strap on the other.
    s = 1 if right else -1
    drape(m,[(-479,38,36,0,0),(-454,61,60,-4,0),(-423,71,64,-4,0),
             (-382,76,68,-7,0),(-301,78,72,-2,0),(-235,87,77,2,0),
             (-181,96,81,5,0),(-111,106,88,4,0),(-44,110,92,-8,0),
             (19,97,91,-12,0),(61,56,59,-11,0)],ASH,371+int(right),30,44,3.8)
    for height,radius in [(-383,76),(-365,77),(-344,78),(-321,77)]:
        stack(m,[(height,radius-3,radius-10,-5,0),(height+6,radius+4,radius-4,-3,0),
                 (height+16,radius-3,radius-11,-3,0)],RIB,20,.82,False)
    binding(m,-301,85,78,26,BELT,SALT)
    binding(m,-132,110,94,34,TAPE,THREAD)
    binding(m,-59,108,94,22,WEAVE,SEAM)
    # The upper seam and a second welt follow the quad muscle.
    for sign in (-1,1):
        with m.at(scale=(1,sign,1)):
            rail=[(83,65,-68),(92,58,-128),(85,55,-181),(76,51,-233),
                  (69,46,-288),(67,38,-328),(59,34,-370)]
            m.pipe(rail,2.9,SALT,6,samples=12)
            m.pipe(np.array(rail)+(4,-4,0),1.26,THREAD,5,samples=12)
    with m.at(scale=(1,s,1)):
        m.panel([(-73,-91),(-39,-58),(34,-66),(63,-94),(55,-239),
                 (24,-279),(-39,-266),(-61,-193)],82,38,BELT,9)
        m.panel([(-59,-103),(-17,-86),(34,-87),(47,-112),
                 (43,-233),(5,-261),(-44,-248)],103,32,CUFF,6)
        for k in range(3):
            m.box((2,113,-228+40*k),(91,17,21),RIB,3)
            m.box((2,123,-228+40*k),(67,5,11),TAPE,2)
        m.box((5,105,-99),(115,49,56),TAPE,11)
        m.box((18,110,-75),(84,38,27),PLATE,4)
        m.box((27,110,-61),(55,29,8),PANEL,2)
        with m.at((33,107,-56),(0,-90,0)):
            buckle(m,34)
        m.box((81,71,-208),(35,34,111),FLEX,5)
        m.box((97,72,-202),(11,20,76),EMBER if right else PACIFIC,4)
        with m.at((79,70,-135),(0,-21,38)):
            buckle(m,36)

    # Bias-cut carbon shell, raised perimeter and cloth guard below it.
    with m.at((88,0,-215),(0,-8,0)):
        path=[(-47,68),(26,74),(53,39),(41,-52),(12,-79),(-26,-74),(-48,-35)]
        m.panel(path,0,27,TRIM,6,face='yz')
        m.panel([(v*.88,w*.91) for v,w in path],13,15,PANEL,4,face='yz')
        m.panel([(-42,39),(-37,60),(20,63),(42,37),(26,-31),(-24,-26)],
                20,8,PACIFIC if not right else PLATE,2,face='yz')
        with face(m,(24.3,0,0),(1,0,0)):
            slash(m,0,30,21,WHITE if not right else PIPING,.4)
            m.plate(.37,rect(55,4,center=(0,5)),EMBER if not right else ASH)
            wear(m,path,861+int(right),n=9,x=-2)
            wear(m,[(-42,39),(-37,60),(20,63),(42,37),(26,-31),(-24,-26)],
                 454+int(right),n=15,x=.42,width=1.7)
            for j in range(4):
                m.plate(.48,rect(32-j*4.2,2.3,center=(0,-6-j*5.2)),TAPE)
        for sign in (-1,1):
            m.box((21,sign*27,-47),(9,12,22),TRIM,2)

    # The padded patella remains on the lower end of the upper segment.
    m.ball((57,0,-428),(51,77,78),TRIM,16,10,.79)
    with m.at((93,0,-433),(0,10,0)):
        knee=[(-64,-14),(-56,35),(-26,61),(24,61),(56,35),
              (64,-14),(41,-60),(15,-72),(-35,-62)]
        m.panel(knee,0,39,PLATE,9,face='yz')
        m.panel([(x*.89,y*.9) for x,y in knee],18,19,PANEL,6,face='yz')
        with face(m,(27.7,0,0),(1,0,0)):
            m.plate(0,rect(65,49,8),MICA)
            for i in range(4):
                m.plate(.24,rect(40+4*i,5.6,1.5,center=(0,13-i*9)),ARMOR)
            m.plate(.14,rect(34,5,1.5,center=(0,31)),SHELL)
            wear(m,np.asarray(knee)*(.78,.78),533+int(right),n=14,x=.26,width=1.8)
            for sign in (-1,1):
                screw(m,44*sign,5,4.2,STEEL,.17,8,False)
    for sign in (-1,1):
        with m.at(scale=(1,sign,1)):
            m.rod((28,56,-433),(28,73,-433),29,TRIM,12,bevel=2)
            m.rod((28,72,-433),(28,79,-433),18,ARMOR,12,bevel=2)
            m.rod((28,77,-433),(28,82,-433),8,STEEL,8)


def shin(m):
    drape(m,[(-419,40,44,0,0),(-370,48,48,-3,0),(-302,51,53,-3,0),
             (-211,61,57,-10,0),(-163,73,63,-13,0),(-102,81,65,-13,0),
             (-56,72,61,-8,0),(-15,64,59,0,0),(32,46,54,4,0)],WEAVE,713,22,28,2.5)
    binding(m,-295,58,57,38,TAPE,SEAM,x=-4)
    binding(m,-101,84,68,31,TRIM,SALT,x=-9)
    binding(m,-353,53,51,27,CUFF,BELT)
    stack(m,[(-335,51,51),(-329,56,54),(-319,56,54),(-314,49,49)],SHELL,16,.75,False)
    plate=[(-44,-94),(-24,-68),(21,-69),(56,-111),(31,-242),
           (13,-302),(-23,-289),(-36,-206),(-49,-138)]
    with m.at((48,0,0),(0,-3,0)):
        m.panel(plate,0,43,TRIM,7,face='yz')
        m.panel([(x*.89,-181+(z+181)*.93) for x,z in plate],20,22,PANEL,5,face='yz')
        m.panel([(-27,-103),(22,-104),(38,-138),(15,-243),(-14,-239)],
                31,8,PLATE,3,face='yz')
        with face(m,(35.23,0,-176),(1,0,0)):
            slash(m,0,39,25,HARD,.4)
            for i in range(4):
                m.plate(.35,rect(40-5*i,7,1.7,center=(0,9-i*14)),TRIM)
            m.plate(.46,rect(26,3.4,1.5,center=(0,18)),PIPING)
    for sign in (-1,1):
        with m.at(scale=(1,sign,1)):
            m.panel([(-79,-114),(-45,-70),(9,-92),(34,-145),(17,-244),(-26,-249)],
                    57,28,TRIM,6)
            m.panel([(-48,-114),(-15,-97),(21,-135),(9,-179),(-16,-219)],
                    71,11,ARMOR,3)
            m.rod((-28,69,-149),(-28,83,-149),16,PANEL,9,bevel=2)
            m.rod((-28,82,-149),(-28,85,-149),8,NICKEL,8)
            m.pipe([(-14,62,-104),(4,63,-142),(8,59,-187),(12,53,-268),
                    (19,47,-316)],2.14,SEAM,6,samples=10)


def boot(m,right):
    # The sole tapers toward the little toe, mirrored by the caller.
    with m.at(scale=(1,1 if right else -1,1)):
        sole=[(-97,-38),(-73,-62),(-16,-64),(52,-58),(102,-66),
              (162,-62),(189,-49),(201,-33),(201,9),(185,36),(151,64),
              (86,69),(17,58),(-72,62),(-96,41)]
        m.panel(sole,-63,27,SOLE,6,face='xy')
        m.panel([(x*.981,y*.97) for x,y in sole],-51,11,SCUFF,3,face='xy')
        m.panel([(x*.987,y*.976) for x,y in sole],-48,9,TRIM,2,face='xy')
        m.body([(-91,37,43,0,-12),(-82,51,59,0,-3),(-53,62,67,0,-4),(-4,62,61,0,-5),
                (36,57,50,0,-12),(68,60,43,-1,-18),(102,64,36,-2,-23),(156,60,30,-3,-28),
                (184,46,24,-8,-31),(197,18,17,-16,-36)],LEATHER,18,power=.67)
        for i in range(8):
            x=-72+34*i
            for sign in (-1,1):
                with m.at((x,sign*29,-76),(0,0,sign*16)):
                    m.box((0,0,0),(23,48,12),RUBBER,3)
        # Molded toe with ribbed strips, scuffed top and a line of piping.
        tip=[(113,64,20,-2,-32),(119,68,27,-2,-29),(136,68,30,-3,-28),
             (167,61,28,-6,-30),(188,45,24,-9,-34),(202,22,14,-16,-43)]
        m.body(tip,TRIM,20,power=.67)
        m.body([(112,66,23,-2,-28),(116,69,26,-2,-27),(124,68,28,-2,-27)],
               SHELL,20,power=.68,ends=False)
        for i in range(4):
            x=136+i*12
            radius=55-i*3
            z=3.-i*1.34
            m.pipe([(x,-radius,z-12),(x+2,-radius*.56,z-3),
                    (x+3,0,z),(x+2,radius*.57,z-4),(x,radius,z-17)],2.52,
                   PANEL if i==0 else SOLE,5,samples=7)
        with face(m,(145,0,3),(0,0,1),(1,0,0)):
            slash(m,2,-1,16,SCUFF,.35,count=3)
        stack(m,[(-18,65,64,-14,0),(40,71,68,-12,0),(75,64,63,-12,0),
                 (102,61,60,-7,0),(118,49,51,-6,0)],WEAVE,18,.73)
        # A gusset rises and turns over on itself at the cuff.
        m.body([(9,42,19,0,63),(23,47,19,0,68),(42,44,18,0,50),
                (71,41,14,0,21),(95,40,14,0,4),(118,33,8,0,-4)],RIB,16,power=.67)
        binding(m,84,70,68,26,TRIM,SEAM,20,-8)
        m.box((38,0,94),(24,62,14),PACIFIC,4)
        m.box((38,0,101),(20,41,7),PLATE,3)
        with face(m,(38,0,104.7),(0,0,1),(1,0,0)):
            slash(m,0,0,11.3,HARD,.24)
        for sign in (-1,1):
            with m.at(scale=(1,sign,1)):
                m.panel([(-78,42),(-34,67),(17,49),(39,8),(74,-11),
                        (110,-24),(111,-46),(-48,-45),(-88,-28)],54,19,PANEL,4)
                m.panel([(-58,38),(-22,57),(8,45),(21,1),(-7,-27),(-63,-35)],
                        64,17,TRIM,4)
                m.rod((-18,65,19),(-18,73,19),24,STEEL,14,bevel=3)
                m.rod((-18,73,19),(-18,76,19),18,MICA,14)
                m.rod((-18,76,19),(-18,78,19),12,PANEL,10)
                m.box((75,62,-30),(67,12,19),BELT,3)
                m.box((73,69,-30),(39,5,7),SHELL,2)
                # Cross-laced webbing with independent eyelets.
                for i,(x,z) in enumerate(((39,62),(54,46),(71,31),(88,19),(104,10))):
                    with m.at((x,44,z),(0,36,0)):
                        m.box((0,0,0),(14,17,10),BELT,2)
                        m.rod((0,0,-1),(0,0,6),5.2,STEEL,8)
                        m.rod((0,0,5),(0,0,7),2.8,TRIM,7)
                    if i<4:
                        m.pipe([(x+3,44,z+5),(x+7,27,z+4),(x+11,0,z+.8+sign*2.1),
                                (x+15,-24,z-6),(x+19,-42,z-8)],3.4,
                               LACE if i<3 else PIPING,6,samples=7)
        m.pipe([(-62,-19,76),(-85,-18,100),(-91,0,119),
                (-84,18,97),(-66,19,70)],5.4,PIPING,7,samples=10)


def build(samples=64, target=OUT):
    pieces = [('fp_belt',belt),('fp_shin',shin)]
    for right in (False,True):
        side = 'r' if right else 'l'
        pieces.extend([('fp_thigh_'+side, lambda m,right=right: thigh(m,right)),
                       ('fp_boot_'+side, lambda m,right=right: boot(m,right))])
    for name,make in pieces:
        m=Mesh()
        make(m)
        m.write(name,ao=samples,reach=.113,weight=.52,close=True,target=target)


if __name__=='__main__':
    build()
