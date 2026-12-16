"""Articulated competitors, salt-water pressure suits with rescue harnesses."""
from model import *

WEAVE = Surface('293239', .68, .01, tex=3, scale=1.9)
NEOPRENE = Surface('181f24', .66, .05, tex=3)
CLOTH = Surface('3a4950', .71, .06, tex=3, scale=2)
ARMOR = Surface('48555b', .36, .34)
CERAMIC = Surface('dae0dc', .42, .16)
VISOR = Surface('c18135', .17, .67, .03, 5)
RUBBER = Surface('1a1e21', .61, .09, tex=3)
TEAM = [Surface('cb4723',.44,.15),Surface('217e85',.4,.23),
        Surface('dd9e23',.41,.2),Surface('545466',.35,.27)]
UP = face_axes('xy')
HIP = 936
THIGH = 440
CALF = 414
ANKLE = 82
SHOULDER = 519
NECK = 595
NAMES = ['torso','helmet','upper','lower','thigh','shin']


def standing(m,k=0,flight='',samples=36):
    """The distant silhouettes keep team colors and the jump pose at low cost."""
    dive=flight=='dive'
    glide=flight=='glide'
    visor=VISOR.hue(['c18135','5994a4','dcab59','8d628a'][k])
    with m.at((0,0,HIP),UP):
        m.body([(-80,95,124),(37,110,164),(255,107,148),(417,147,204),(530,118,194),(594,79,106)],ARMOR,7,power=.8)
        m.body([(197,110,166),(327,145,188),(501,157,200),(574,120,139)],TEAM[k],7,power=.72)
        m.body([(479,144,210),(545,121,197),(575,115,148)],ICE,7,power=.78)
        m.body([(586,78,78),(606,127,116),(762,135,124),(853,105,107),(902,67,65)],C19,8)
        m.body([(659,119,108,33,0),(702,144,128,22,0),(794,137,121,26,0),(812,120,112,23,0)],visor,8)
    m.box((128,0,1322),(85,205,202),TEAM[k])
    m.box((169,0,1322),(23,106,124),C19)
    m.box((182,0,1322),(7,75,67),ICE)
    m.box((-156,0,1316),(165,286,404),BLACK)
    m.box((-232,0,1331),(43,241,302),TEAM[k])
    m.box((-253,0,1331),(18,123,122),C19)
    m.box((0,0,1007),(231,347,118),RUBBER)
    for s in (-1,1):
        hip=(0,87*s,950)
        knee,ankle=(45*s,122*s,518),(-124*s,155*s,98)
        if glide:
            knee,ankle=(352,201*s,642),(315+93*s,208*s,279+44*s)
        elif dive:
            knee,ankle=(51,185*s,554),(92+55*s,271*s,173)
        mid=tuple(.48*np.array(hip)+.52*np.array(knee))
        calf=tuple(.61*np.array(knee)+.39*np.array(ankle))
        m.pipe([hip,mid,knee,calf,ankle],[105,96,69,77,51],WEAVE,7,up=(1,0,0))
        m.box(np.array(ankle)+(42,0,-29),(249,121,128),RUBBER)
        m.box(np.array(knee)+(42,0,0),(83,123,136),ANOD)
        with m.at((0,211*s,1408),UP):
            m.body([(-86,76,71),(22,100,92),(93,79,75),(123,50,45)],ICE,6)
    if glide:
        arms=[(s,(207,373*s,1867),(21,467*s,1612)) for s in (-1,1)]
    elif dive:
        arms=[(s,(-176,782*s,1317),(-53,494*s,1357)) for s in (-1,1)]
    else:
        arms=[(-1,(447,46,1431),(168,-177,1245)),(1,(226,121,1422),(75,309,1222))]
        m.box((339,74,1488),(601,95,89),BLACK)
        m.box((436,74,1498),(213,115,86),ICE)
        m.rod((617,74,1490),(746,74,1490),37,ANOD,6)
    for s,end,elbow in arms:
        m.pipe([(0,204*s,1449),elbow,end],[77,65,41],WEAVE,6,up=(1,0,0))
        m.box(end,(103,93,106),RUBBER)
    name='far'+('_'+flight if flight else str(k) if k else '')
    m.write(name,ao=min(36,samples),reach=.22,weight=.42)


def build(samples=36):
    for k in range(4):
        standing(Mesh(0),k,samples=samples)
    for state in ('glide','dive'):
        standing(Mesh(0),flight=state,samples=samples)


if __name__ == '__main__':
    build()
