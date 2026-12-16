"""Original Riptide atmospheric helmets, buoyancy vests, boots and armor layers.
The near and mid-distance meshes share all articulation pivots and silhouette dimensions.
"""
from markings import *
from athletes import WEAVE,NEOPRENE,CLOTH,ARMOR,CERAMIC,VISOR,RUBBER,TEAM,UP

HARD = Surface('3c484b',.39,.31)
BELT = Surface('252f32',.61,.11,tex=3,scale=1.6)
RIB = Surface('364445',.54,.12,tex=3,scale=1.7)
THREAD = Surface('9c9b82',.57,.14,tex=3)
RUST = Surface('995239',.43,.31)
REFLECT = Surface('dce7dc',.34,.26,.14,5)
AQUA = Surface('4cfff6',.21,.17,3.8,5)
ORANGE = Surface('ff641c',.21,.17,3.8,5)
TIDE = Surface('217e85',.4,.23)
CLAY = Surface('cb4723',.44,.15)
DUNE = Surface('dd9e23',.41,.2)
ASH = Surface('545466',.35,.27)
SHALE = Surface('222d37',.39,.38)
OAT = Surface('aeafa0',.46,.21)
TRIM = Surface('242932',.39,.21)
SAFETY = Surface('ebe03e',.43,.12)
MESH = Surface('465458',.61,.13,tex=3,scale=2)
# shell, dark complementary plates, illuminated seam, visor palette
PALETTES = [
    (CLAY,CERAMIC,AQUA,['74331d','de7434','f9ba52','824327','45232a','431d1c','201c24']),
    (TIDE,OAT,ORANGE,['1b454e','5994a4','87e6ef','286470','244152','193744','16212b']),
    (DUNE,HARD,AQUA,['55412a','9a7951','ffdc8c','be7b35','9d5a28','583727','312622']),
    (ASH,CERAMIC,ORANGE,['372443','8d628a','d59cbd','765379','442f4e','332941','1d2332']),
]


def stack(m,rings,mat,n=14,power=.82,ends=True,shade=None):
    """Vertical revolved anatomical cross-sections, including offset muscle masses."""
    with m.at(rot=UP):
        m.body(rings,mat,n,power=power,ends=ends,shade=shade)


def visor(m,k):
    from helmets import glass, HELMETS
    glass(m,HELMETS[k])


def helmet(m,k):
    from helmets import build
    build(m,k)


def harness(m,k,*,kit=None):
    shell,contrast,hot,palette=kit or PALETTES[k]
    d=m.detail
    # Buoyant textile underlayer and seam-folds.
    stack(m,[(-92,74,119),(-51,106,146),(12,118,164),(108,111,146),
             (211,110,137),(302,116,157),(399,132,165),(497,122,183),(545,98,165),
             (574,82,134),(590,63,73)],WEAVE,16 if d else 9,power=.75)
    stack(m,[(88,119,148),(170,116,142),(284,115,143),(359,124,159)],
          MESH,14 if d else 8,power=.73)
    stack(m,[(233,132,161),(279,151,179),(399,157,191),(513,141,205),(555,127,172)],
          shell,14 if d else 9,power=.68)
    stack(m,[(224,132,161),(237,144,177),(252,147,180),(265,137,173)],
          TRIM,14 if d else 8,power=.68)
    stack(m,[(500,128,142),(531,136,157),(577,111,107),(603,78,89)],
          RUBBER,14 if d else 8,power=.79)
    stack(m,[(547,146,141),(557,142,147),(590,122,125),(595,110,109)],
          HARD,14 if d else 8,power=.86)
    if d:
        stack(m,[(573,132,132),(580,128,130),(584,126,126)],contrast,14,power=.82,ends=False)
        stack(m,[(592,87,82),(612,90,81),(635,83,78)],BELT,14)
        for i in range(4):
            z=121+i*34
            r=145+i*3
            stack(m,[(z,113+i*4,r-5),(z+8,124+i*4,r+12),(z+34,128+i*4,r+9)],
                  HARD if i%2 else TRIM,12,power=.74,ends=False)
        m.panel([(-62,121),(-42,236),(48,236),(61,118),(0,95)],126,24,SHALE,4,face='yz')
        for i in range(4):
            m.box((137+2*i,0,128+i*28),(23,94+4*i,17),ARMOR,4)
        # Pelvis seal.
        m.panel([(-99,57),(92,57),(65,-9),(30,-73),(-30,-73),(-58,-26)],88,48,HARD,6,face='yz')
    stack(m,[(25,121,160),(37,133,173),(99,136,164),(111,126,160)],
          BELT,14 if d else 8,power=.71)
    m.box((140,0,73),(37,94,58),ANOD,6 if d else 0)
    if d:
        m.box((153,0,74),(18,71,41),C19,4)
        with face(m,(162,0,74),(1,0,0)):
            slash(m,0,0,25,contrast,.5)
        m.box((111,0,72),(52,246,52),BLACK,5)
    # Protective chest plate and signed race bib.
    m.panel([(-149,446),(-103,525),(-36,534),(0,521),(36,534),(103,525),
             (149,446),(139,330),(91,269),(0,237),(-91,269),(-139,330)],
            138,64,HARD,12 if d else 0,face='yz')
    m.panel([(-118,428),(-84,493),(0,510),(84,493),(118,428),(101,334),
             (63,291),(0,277),(-63,291),(-101,334)],
            164,28,shell,8 if d else 0,face='yz')
    m.box((179,0,397),(12,124,111),TRIM,5 if d else 0)
    with face(m,(185,0,397),(1,0,0)):
        m.plate(.4,rect(109,89,6),C19)
        if d:
            text(m,'RIPTIDE',0,-32,10.5,contrast,1.1,w=.65)
            m.plate(.64,rect(32,4,center=(0,36)),hot)
            for side in (-1,1): screw(m,side*49.7,0,4.2,ANOD,.55,8,False)
            wear(m,[(-53,38),(-47,43),(48,43),(53,36)],821+k,x=.91,width=1.84)
        else:
            slash(m,0,0,56,REFLECT,1.)
    for s in (-1,1):
        with m.at(scale=(1,s,1)):
            # Shoulder harness passes over the top of the flotation vest.
            m.panel([(-144,494),(-96,569),(-22,590),(85,578),(136,536),(176,452),
                     (161,402),(137,420),(103,500),(44,534),(-105,491)],
                    -123,56,BELT,8 if d else 0)
            m.panel([(19,542),(35,586),(99,576),(149,522),(139,495),(101,528)],
                    -125,63,contrast,8 if d else 0)
            m.panel([(-75,321),(-48,391),(109,412),(155,370),(129,301),(45,288)],
                    -157,53,shell,6 if d else 0)
            if d:
                m.panel([(-23,438),(95,460),(146,414),(143,397),(-25,420)],-166,40,ARMOR,4)
                m.box((163,-125,451),(38,62,80),BLACK,8)
                m.box((181,-125,454),(23,52,48),ANOD,4)
                m.box((193,-125,454),(9,31,16),C19,3)
                m.box((198,-125,454),(3,20,7),hot)
                m.box((175,-126,412),(22,49,11),STEEL,3)
                for i in range(3):
                    m.box((178,-92,373-i*14),(6,43,9),C19,2)
                with face(m,(97,-183.7,355),(0,-1,0)):
                    slash(m,0,0,47,contrast,.6)
                m.box((117,-106,78),(82,79,103),RIB,9)
                m.box((157,-106,98),(14,74,42),BELT,4)
                m.box((166,-106,81),(8,27,28),HARD,3)
                m.box((168,-106,82),(8,21,9),STEEL,2)
                m.box((9,-161,66),(109,65,101),BELT,8)
                m.box((7,-189,79),(88,24,42),RIB,6)
                m.box((12,-203,79),(21,9,38),HARD,3)
    if d and kit is None:
        m.pipe([(-67,119,508),(-49,142,578),(54,158,590),(159,164,535),
                (178,161,449),(164,147,373),(145,131,316)],9,CARBON,8,samples=17)
        m.pipe([(69,156,576),(107,168,561),(139,171,540)],11.9,REFLECT,8,samples=6)
        m.pipe([(122,-169,331),(182,-121,317),(146,-97,247),(153,-87,160)],8,BLACK,8,samples=10)
        m.box((157,-83,214),(34,48,74),ANOD,6)
        m.box((171,-83,219),(18,36,51),C19,4)
        m.box((181,-82,232),(6,23,12),hot)
    backpack(m,k,kit=kit)


def backpack(m,k,*,kit=None):
    shell,contrast,hot,_=kit or PALETTES[k]
    d=m.detail
    m.box((-164,0,364),(144,272,403),C19,22 if d else 0)
    m.panel([(-149,501),(-117,562),(117,562),(149,501),(129,262),(82,221),
             (-82,221),(-129,262)],-211,91,shell,16 if d else 0,face='yz')
    m.panel([(-98,469),(-72,503),(72,503),(98,469),(82,255),(0,222),(-82,255)],
            -253,35,HARD,7 if d else 0,face='yz')
    m.box((-269,0,403),(13,132,112),BLACK,5 if d else 0)
    with face(m,(-276,0,402)):
        if d:
            text(m,'RIPTIDE',0,-36,10.8,contrast,.4,w=.66)
            tickrow(m,0,43,89,7,9,ANOD,.4)
        else:
            slash(m,0,0,63,REFLECT,.4)
    for s in (-1,1):
        with m.at(scale=(1,s,1)):
            m.rod((-184,-132,215),(-181,-127,498),36,ARMOR,10 if d else 6)
            m.box((-254,-113,404),(16,19,136),TRIM,3 if d else 0)
            m.box((-262,-113,441),(9,13,51),hot)
            if d:
                m.rod((-184,-135,331),(-184,-128,449),38,contrast,10)
                m.rod((-184,-132,271),(-184,-135,316),39,BELT,10)
                m.rod((-184,-132,453),(-185,-132,472),39,BELT,10)
                m.rod((-189,-125,499),(-189,-125,539),21,HARD,9)
                m.pipe([(-196,-124,535),(-189,-143,566),(-114,-139,537),(-73,-115,536)],
                       9,BELT,8,samples=10)
                m.panel([(-193,204),(-152,204),(-136,117),(-177,95),(-214,110),(-226,158)],
                        -101,76,RIB,7)
    if d:
        m.box((-216,0,545),(79,161,38),ANOD,8)
        m.box((-255,0,543),(15,113,22),C19,4)
        m.box((-264,0,543),(4,84,10),ORANGE)
        for i in range(4):
            m.box((-273,0,326-i*19),(16,122-i*12,12),TRIM,3)
        m.box((-224,0,182),(78,154,112),BELT,9)
        m.box((-263,0,197),(16,143,48),RIB,4)
        m.box((-275,0,181),(12,47,39),BLACK,4)
        m.box((-282,0,185),(6,36,10),STEEL,2)


def upper(m):
    """Upper arm, origin at the shoulder and elbow 308 mm along -Z."""
    d=m.detail
    stack(m,[(-347,38,38),(-322,61,57),(-298,62,58),(-265,62,54),(-229,71,63),
             (-181,75,66,8,0),(-129,80,73,3,0),(-81,87,76),(-27,83,85),(33,69,71),(68,47,45)],
          WEAVE,14 if d else 8)
    stack(m,[(-112,83,82),(-74,93,95),(-6,91,92),(35,80,82),(61,63,69),(72,32,31),(74,18,19)],
          HARD,14 if d else 8,power=.79)
    stack(m,[(-74,96,99),(-52,99,102),(12,98,103),(44,88,92),(68,69,72),(81,39,42),(82,17,20)],
          CERAMIC,16 if d else 8,power=.75)
    stack(m,[(-253,64,61),(-243,72,65),(-215,76,68),(-209,72,62)],
          BELT,12 if d else 8,power=.73,ends=False)
    if d:
        for i in range(3):
            z=-294+i*16
            stack(m,[(z,62,58),(z+6,66,61),(z+12,63,59)],NEOPRENE,10,ends=False)
        stack(m,[(-88,94,97),(-80,99,102),(-73,98,99)],CLAY,14,power=.76,ends=False)
        stack(m,[(-187,73,69),(-181,78,73),(-160,79,72),(-152,75,70)],TRIM,12,power=.75,ends=False)
        stack(m,[(-154,81,73),(-147,81,74),(-142,74,68)],OAT,12,ends=False)
        for s in (-1,1):
            with m.at(scale=(1,s,1)):
                m.panel([(-57,0),(-45,29),(5,47),(53,35),(65,0),(39,-48),(-36,-44)],
                        -96,22,TRIM,5)
                m.panel([(-45,4),(-16,29),(30,24),(49,0),(27,-32),(-28,-33)],
                        -106,12,TIDE,3)
                with face(m,(0,-112,0),(0,-1,0)):
                    slash(m,0,-4,36,WHITE,.6)
                m.box((7,-67,-183),(81,21,59),ARMOR,5)
                m.box((8,-76,-182),(64,15,34),TRIM,3)
                m.box((5,-85,-181),(37,4,10),REFLECT)
                m.rod((-14,-51,-232),(-12,-74,-234),15,ANOD,9)
        m.panel([(-49,-116),(-3,-96),(43,-102),(48,-147),(14,-156),(-45,-140)],
                73,24,BELT,4,face='yz')
        m.box((85,0,-128),(8,76,19),RIB,3)
        m.box((-52,0,-292),(41,86,80),TRIM,12)


def arm(m,fist=True):
    """Forearm. The optional fixed fist is centered at -343 mm."""
    d=m.detail
    stack(m,[(-321,43,41),(-302,46,44),(-271,41,38),(-219,44,41),(-155,50,47),
             (-112,60,55,-5,0),(-61,62,54,-8,0),(-20,60,54,-7,0),(23,53,49),(46,33,34)],
          CUFF_FABRIC,14 if d else 8,power=.81)
    stack(m,[(-221,48,44),(-199,54,51),(-152,61,52),(-88,69,61),(-51,69,60),(-32,62,55)],
          TIDE,12 if d else 8,power=.65)
    stack(m,[(-280,45,43),(-269,49,47),(-228,54,50),(-215,48,45)],
          BELT,12 if d else 7,power=.66)
    stack(m,[(-281,44,44),(-276,49,47),(-263,51,48),(-261,46,44)],
          CLAY,12 if d else 7,power=.67,ends=False)
    if d:
        m.panel([(-43,-58),(-33,-39),(29,-42),(43,-61),(37,-131),(21,-195),
                 (-21,-195),(-40,-113)],61,30,HARD,6,face='yz')
        m.panel([(-32,-64),(30,-64),(28,-117),(16,-174),(-20,-164)],76,12,TRIM,3,face='yz')
        with face(m,(82,0,-109),(1,0,0)):
            slash(m,0,13,22,REFLECT,.5)
            for i in range(3):
                m.plate(.33,rect(31-i*4,4,center=(0,-16-i*9)),RIB)
        m.box((51,0,-238),(34,80,61),ANOD,6)
        m.box((68,0,-238),(11,69,55),BLACK,4)
        m.box((73,0,-238),(6,51,39),LCD,2)
        with face(m,(76,0,-238),(1,0,0)):
            slash(m,0,5,14,TRACE,.4)
            m.plate(.4,rect(29,3,center=(0,-10)),ORANGE)
        for s in (-1,1):
            with m.at(scale=(1,s,1)):
                m.panel([(-47,-51),(-12,-38),(34,-71),(16,-173),(-12,-210),(-33,-151)],
                        -52,19,ARMOR,5)
                m.panel([(-39,-69),(15,-83),(12,-121),(-19,-157)],-63,12,TRIM,3)
                m.box((0,-69,-93),(25,4,20),TIDE)
                m.rod((-15,-47,-243),(-15,-58,-240),18,ARMOR,8)
                m.rod((-15,-49,-243),(-15,-62,-240),11,CLAY,8)
    if not fist: return
    m.ball((0,0,-344),(57,48,74),NEOPRENE,12 if d else 7,7 if d else 4,.74)
    if d:
        m.ball((-20,-3,-369),(43,46,52),HARD,10,6,.71)
        for i in range(4):
            q=-334-i*20
            m.ball((21,4,q),(39,47,13),WEAVE,7,4,.79)
            m.ball((38,8,q+1),(24,38,12),TRIM,7,4,.71)
        m.pipe([(-28,0,-308),(0,32,-318),(33,39,-337),(49,29,-359)],[25,23,20,16],
               WEAVE,7,samples=6)


CUFF_FABRIC = Surface('344145',.65,.10,tex=3,scale=1.6)


def thigh(m):
    d=m.detail
    stack(m,[(-492,45,43),(-473,68,64),(-427,76,68),(-386,73,64),(-285,81,77),
             (-190,96,84,5,0),(-101,107,93),(-54,112,95,-7,0),(9,102,94,-8,0),(48,72,75,-3,0)],
          CLOTH,14 if d else 8)
    stack(m,[(-297,77,79),(-284,87,84),(-253,89,85),(-235,85,80)],
          BELT,14 if d else 8,power=.78)
    if d:
        for z,r in [(-390,74),(-366,74),(-346,76),(-316,79)]:
            stack(m,[(z,r,r-9),(z+11,r+6,r-3),(z+20,r,r-8)],WEAVE,12,ends=False)
        stack(m,[(-198,101,85),(-188,104,89),(-149,110,93),(-143,101,87)],
              TRIM,14,power=.81,ends=False)
        stack(m,[(-126,103,91),(-111,112,97),(-97,109,97),(-83,104,89)],
              BELT,14,power=.81,ends=False)
        m.panel([(-53,-92),(34,-75),(63,-157),(52,-247),(18,-281),(-34,-259),(-65,-132)],
                83,46,C19,9,face='yz')
        m.panel([(-45,-112),(25,-99),(48,-164),(34,-222),(8,-258),(-24,-236)],
                107,21,HARD,5,face='yz')
        with face(m,(118,0,-175),(1,0,0)):
            for i in range(3):
                m.plate(.6,rotate(rect(49-i*6,7,center=(0,12-i*21)),10,(0,12-i*21)),TRIM)
        for s in (-1,1):
            with m.at(scale=(1,s,1)):
                m.panel([(-67,-102),(-35,-62),(45,-80),(69,-152),(61,-243),(17,-300),
                         (-40,-274)],-77,41,BELT,8)
                m.panel([(-50,-116),(1,-96),(39,-115),(46,-207),(5,-261),(-31,-251)],
                        -95,31,RIB,7)
                m.panel([(-48,-98),(27,-102),(38,-153),(14,-164),(-42,-152)],
                        -112,14,HARD,4)
                m.box((0,-121,-156),(34,14,28),BLACK,4)
                m.box((0,-128,-156),(23,4,12),OAT)
    m.panel([(-66,-460),(-47,-397),(-13,-365),(45,-375),(70,-421),(52,-472),
             (20,-505),(-35,-498)],61,62,TRIM,14 if d else 0,face='yz')
    if d:
        m.panel([(-50,-452),(-32,-409),(-8,-391),(32,-397),(51,-424),(39,-465),
                 (11,-487),(-31,-483)],90,31,ARMOR,7,face='yz')
        with face(m,(106,0,-433),(1,0,0)):
            for i in range(3):
                m.plate(.6,rect(49,4,center=(0,18-i*12)),C19)
            m.plate(.4,rect(29,4,center=(0,-28)),OAT)


def shin(m):
    d=m.detail
    stack(m,[(-421,41,42),(-390,47,45),(-311,48,49),(-245,58,53,-9,0),
             (-151,74,61,-16,0),(-103,78,63,-13,0),(-62,73,61,-6,0),(-21,68,59),(26,60,54)],
          WEAVE,14 if d else 8)
    stack(m,[(-306,49,52),(-258,57,54),(-135,81,67,-11,0),(-87,82,69,-8,0)],
          CLOTH,12 if d else 7,power=.82)
    m.panel([(-44,-83),(-24,-63),(30,-67),(55,-112),(38,-258),(21,-310),
             (-22,-310),(-47,-192)],49,47,HARD,10 if d else 0,face='yz')
    if d:
        stack(m,[(-321,51,52),(-303,56,56),(-277,58,57),(-265,53,53)],
              BELT,12,power=.78,ends=False)
        stack(m,[(-120,77,66,-10,0),(-107,85,72,-7,0),(-84,87,70,-7,0),(-69,73,62,-7,0)],
              BELT,12,power=.77,ends=False)
        stack(m,[(-363,50,49),(-355,53,51),(-348,49,48)],
              NEOPRENE,12,ends=False)
        m.panel([(-27,-103),(24,-102),(36,-139),(17,-273),(-23,-262)],69,24,TRIM,5,face='yz')
        with face(m,(81,0,-188),(1,0,0)):
            slash(m,1,39,28,ANOD,.3)
            for i in range(3):
                m.plate(.6,rect(35-5*i,7,center=(0,-3-17*i)),ARMOR)
        for s in (-1,1):
            with m.at(scale=(1,s,1)):
                m.panel([(-75,-117),(-45,-75),(25,-114),(35,-226),(-12,-298),(-40,-252)],
                        -48,31,TRIM,6)
                m.panel([(-49,-127),(-13,-113),(21,-138),(11,-178),(-35,-214)],-63,15,ARMOR,4)
                m.rod((-16,-66,-144),(-16,-76,-144),11,C19,9)
                m.rod((-16,-70,-144),(-16,-78,-144),6,STEEL,8)
    stack(m,[(-342,52,48),(-331,56,53),(-316,56,55),(-308,49,49)],OAT,12 if d else 7,ends=False)


def boot(m):
    d=m.detail
    # The origin sits at the ankle. Heel clears at -82 mm.
    m.body([(-91,37,48,0,-11),(-78,56,63,0,-2),(-51,63,66,0,-4),(-8,66,60,0,-8),
            (42,62,49,0,-16),(97,66,37,0,-27),(157,62,30,0,-31),(182,48,26,0,-36),
            (192,25,15,0,-42)],NEOPRENE,12 if d else 7,power=.64)
    stack(m,[(-27,68,65,-13,0),(47,71,66,-12,0),(72,66,65,-8,0),(93,58,59,-5,0)],
          BELT,14 if d else 8,power=.76)
    outline=[(-92,-36),(-75,-59),(-11,-67),(53,-58),(113,-69),(167,-65),
             (191,-44),(194,34),(161,62),(100,70),(29,60),(-64,67),(-94,42)]
    m.panel(outline,-65,30,RUBBER,5 if d else 0,face='xy')
    if d:
        m.panel(outline,-52,11,ARMOR,3,face='xy')
        m.body([(120,66,21,0,-33),(138,68,32,0,-33),(179,61,30,0,-37),(192,41,27,0,-41),
                (198,19,13,0,-44)],TRIM,12,power=.54)
        for i in range(8):
            x=-72+35*i
            m.box((x,0,-77),(24,109,10),BLACK,3)
        for i in range(4):
            x=30+i*18
            with m.at((x,0,52-13*i),(0,29,0)):
                m.box((0,0,0),(17,104,12),RIB,3)
                m.box((0,0,6),(12,67,6),HARD,2)
        for s in (-1,1):
            with m.at(scale=(1,s,1)):
                m.panel([(-59,36),(-17,68),(21,54),(35,-16),(4,-43),(-54,-33)],
                        -55,26,HARD,6)
                m.rod((-17,-62,21),(-17,-72,21),23,BLACK,10)
                m.rod((-17,-67,21),(-17,-75,21),14,ARMOR,10)
                m.box((88,-63,-29),(88,14,19),RUBBER,4)
        stack(m,[(56,63,64,-6,0),(63,69,67,-6,0),(74,69,66,-6,0),(84,60,61,-5,0)],
              TRIM,16,power=.78,ends=False)


def make_parts(samples=48):
    # One shared numeral set, instanced at both chest and pack mounts.
    for i in range(10):
        m=Mesh()
        with face(m,(0,0,0),(1,0,0)):
            text(m,str(i),0,0,47,REFLECT,0.,w=.69,bold=.165,slant=.12)
        m.write('bib'+str(i))
    parts=[('upper',upper),('boot',boot)]
    for detail,suffix in [(0,'_mid'),(1,'')]:
        for name,create in parts:
            m=Mesh(detail)
            create(m)
            m.write('runner_'+name+suffix,ao=samples,reach=.092,weight=.46)
    # Stage and validate all helmet, vest, arm and leg variants before
    # promoting the corresponding near, mid and moving distance meshes.
    from field import build as build_field
    build_field(samples=samples,publish=True)


if __name__=='__main__':
    import sys
    make_parts(int(sys.argv[1]) if len(sys.argv)>1 else 48)
