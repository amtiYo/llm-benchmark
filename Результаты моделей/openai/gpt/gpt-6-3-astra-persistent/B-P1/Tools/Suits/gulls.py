"""Original coastal gulls, geometry in millimeters, poses in AvianPoses.h."""
import numpy as np
from markings import *

PLUME = Surface('e8e9e4',.69,.035,tex=0,scale=7.1)
WHITE_TAIL = PLUME.hue('eeefe7')
MANTLE = [PLUME.hue('85959e'),PLUME.hue('36424a')]
PINION = PLUME.hue('27303a')
WAX = Surface('ffb93d',.38,.13)
FOOT = Surface('dd8b43',.49,.07)
NOSE = Surface('d44225',.46,.11)
JET = Surface('111921',.19,.25,tex=5)
IRIS = Surface('e8ba63',.23,.29,tex=5)
LINE = Surface('3c312d',.47,.05)
ARM = (34,47,19)
TIP = (58,334,24)
LEGS = (-10,0,-52)


def ramp(a,b,t):
    y=np.clip((t-a)/(b-a),0,1)
    return y*y*(3-2*y)


def mix(a,b,x):
    return a+(b-a)*x


def color(s):
    return np.array(rgb(s.color),float)


def head(m,k,lod):
    # The upper bill traces a rounded hook above a slightly shorter mandible.
    n=[13,8,6][lod]
    m.body([(221,15,12,0,45),(239,19,14,0,45),(255,15,11,0,45),
            (274,11,9,0,43),(292,10,9,0,41),(301,8,8,0,37),
            (306,6,6,0,33),(307,2,2,0,29)],WAX,n,power=.86)
    if lod==2:
        return
    m.body([(229,12,8,0,38),(254,15,8,0,36),(278,10,7,0,34),
            (292,8,7,0,31),(301,4,3,0,32)],FOOT,n,power=.79)
    for s in (-1,1):
        with m.at(scale=(1,s,1)):
            with face(m,(210,-43.2,62),(.253,-.948,.18)):
                if lod==0:
                    m.lathe([(-2.9,9.3),(-1.1,10.5),(.7,9),(1.2,7.3)],PLUME.tint(.69),13)
                    m.lathe([(.4,8.),(1.7,7.7),(2.3,6.6)],LINE,14)
                    m.lathe([(2.,6.7),(2.8,6.2),(3.3,4.9)],IRIS,14)
                    m.lathe([(3.2,4.3),(3.8,4.1),(4.1,2.1)],JET,13)
                    m.plate(4.23,orbit(1.32,1.32,7,(-1.7,1.64)),WHITE_TAIL)
                    m.plate(4.27,orbit(.48,.48,5,(.16,2.4)),WHITE_TAIL)
                else:
                    m.plate(2.4,orbit(7.5,7.5,8),JET)
            if lod==0:
                m.pipe([(235,-17.5,40.5),(247,-18,39.6),(265,-13.6,37.9),(288,-10.3,35.6),
                        (300,-8.5,34)],.83,LINE,5,samples=8)
                m.ball((291,-7.7,30.2),(6.1,1.46,4.8),NOSE,9,5)
                m.ball((259,-14.5,47.9),(6.7,1.3,1.83),LINE,8,5)


def body(m,k,lod):
    # A continuous cross section from rump through the shoulder and throat.
    spans=np.array([
        (-233,13,9,5),(-211,24,17,6),(-189,34,23,4),(-161,43,33,1),
        (-124,55,43,-5),(-83,66,54,-8),(-44,74,63,-7),(-8,77,68,-7),
        (31,74,70,-4),(63,69,67,0),(90,59,61,6),(117,46,49,17),
        (134,39,43,28),(151,40,44,40),(164,43,47,47),(182,47,50,53),
        (197,47,49,54),(211,44,45,54),(223,38,38,53),(234,30,30,51),
        (242,22,22,47),(247,15,14,46),(249,9,9,45)],float)
    if lod==0:
        q=np.linspace(spans[0,0],spans[-1,0],40)
        spans=np.column_stack([q,PchipInterpolator(spans[:,0],spans[:,1:])(q)])
    if lod==1: spans=spans[[0,2,4,6,7,8,10,12,14,15,16,17,19,21]]
    if lod==2: spans=spans[[0,3,6,8,10,12,15,17,20]]
    n=[22,12,7][lod]
    start=len(m.v)
    m.body([(x,y,z,0,cz) for x,y,z,cz in spans],PLUME,n)
    block=m.v[start]
    x,y,z=block[:,:3].T*1000
    mantle=ramp(-10.,20.,z+.08*x)*ramp(93,39,x)*ramp(-226,-162,x)
    v=mix(color(PLUME),color(MANTLE[k]),mantle[:,None])
    v*=np.clip(.95+z[:,None]*.0014,.79,1.05)
    v-=ramp(121,155,x)[:,None]*np.exp(-.5*((z-11)/13)**2)[:,None]*np.array([18,16,12])
    block[:,12:]=v
    head(m,k,lod)
    tail(m,lod)


def tail(m,lod):
    if lod:
        m.body([(-302,86,4,0,-5),(-269,76,6,0,2),(-212,58,9,0,7),
                (-145,33,8,0,8)],WHITE_TAIL,7 if lod==2 else 11,power=.53)
        return
    for i in range(-5,6):
        a=i/5
        end=-307+20*a*a
        m.body([(end,4.8,1.03,85*a,-6-6.*a*a),(end+5,9.8,1.9,84*a,-5.-6.*a*a),
                (end+21,10.3,2.1,76*a,-2.-5.*a*a),(-228,9.,2.8,52*a,5.-3.*a*a),
                (-176,8.,3.2,37*a,10.-2.*a*a),(-121,5.,2.2,19*a,14.)],
               WHITE_TAIL.tint(1-.04*abs(a)),8,power=.74,
               shade=[.96,1,.97,.92,.89,.87])


def feet(m,lod):
    for s in (-1,1):
        with m.at(scale=(1,s,1)):
            m.pipe([(4,29,8),(-27,31,-43),(-9,33,-117),(-4,33,-127)],
                   [6.8,5.1,4.1,4.8],FOOT,7 if lod==0 else 5,up=(0,1,0))
            if lod==0:
                m.ball((-26,31,-43),(7,6,7),FOOT,7,5)
            with m.at((-1,33,-131)):
                with m.at(rot=face_axes('xy')):
                    m.slab([(-8,0),(-3,-7),(47,-21),(40,-6),(55,0),(41,8),(43,23),(0,7)],4.,FOOT)
                if lod==0:
                    for x,y in [(47,-21),(55,0),(43,23)]:
                        m.rod((-2,0,2),(x,y,0),3.7,WAX.tint(.89),6,1.7)
                        m.rod((x-1,y,0),(x+3,y,-.6),1.75,LINE,5,.64)


# Each station records span, leading edge, trailing edge, camber and thickness.
INNER = np.array([
    [24,66,-112,16,10],[44,85,-145,18,18],[76,93,-164,21,21],
    [125,89,-182,23,18],[175,75,-187,23,14],[225,60,-179,23,11],
    [263,76,-162,21,9],[301,104,-144,20,8],[327,118,-126,21,8],
    [353,113,-113,23,7],[367,81,-79,24,5],[374,44,-49,24,3]],float)
OUTER = np.array([
    [293,50,-55,19,4],[305,87,-105,19,6],[330,115,-121,21,8],
    [368,119,-114,21,7],[404,111,-112,19,6],[447,92,-119,16,5.5],
    [489,67,-130,13,5],[532,34,-143,10,4.5],[573,-2,-156,7,4.1],
    [613,-47,-165,3,3.8],[646,-93,-172,0,3.1],[673,-138,-178,-3,2.3],
    [686,-167,-178,-4,1.6],[690,-177,-180,-5,.9]],float)


def wing(m,k,lod,outer):
    profile=OUTER if outer else INNER
    y0,y1=profile[0,0],profile[-1,0]
    stations=[52 if not outer else 44,16 if not outer else 15,6 if not outer else 8][lod]
    s=np.linspace(0,1,stations+1)
    yc=mix(y0,y1,s)
    shape=PchipInterpolator(profile[:,0],profile[:,1:])
    x1,x2,center,thickness=shape(yc).T
    # Cut the trailing edge in individual fans. The outer primaries are
    # darker, with white mirrors across the tips visible from underneath.
    fade=np.minimum(ramp(0,.15,s),ramp(1.,.88,s))
    feather_id=s*(stations/4)
    groove=.5+.5*np.cos(feather_id*2*pi)
    if lod==0:
        x2+=fade*(8. if outer else 4.7)*groove**3
    u0=[[1.,.957,.924,.837,.744,.652,.57,.49,.39,.255,.142,.054,.012,0.],
        [1.,.926,.798,.62,.40,.19,.052,0.],[1.,.80,.43,.12,0.]][lod]
    u=np.array(u0+u0[-2:0:-1])
    top=np.arange(len(u))<len(u0)
    side=np.where(top,1.,-1.)
    a=s[:,None]
    u=u[None,:]
    x=mix(x1[:,None],x2[:,None],u)
    y=yc[:,None]+(u-.5)*fade[:,None]*(19. if outer else -6.)
    # Full airfoil section. The feather channel widens toward the soft edge.
    h=2.*(u**.49)*((1.-u)**.81)
    z=center[:,None]+(1-u)*.6*thickness[:,None]+side*h*thickness[:,None]
    if lod==0: z+=fade[:,None]*(1.-groove[:,None])*1.44*ramp(.31,.9,u)
    rings=np.stack((x,y,z),axis=-1)
    start=len(m.v)
    m.sweep(rings,PLUME)
    base=color(MANTLE[k])
    upper=base[None,None,:]*(1.09-.12*u[:,:,None])
    upper=upper*(1.-.078*np.cos(2*pi*u[:,:,None]))
    under=color(PLUME)*(.93+.056*u[:,:,None])
    rgb0=np.where(top[None,:,None],upper,under)
    rgb0=np.broadcast_to(rgb0,(*x.shape,3)).copy()
    if outer:
        primaries=ramp(.43,.58,a+.15*u)
        rgb0=mix(rgb0,color(PINION),primaries[:,:,None])
        if lod==0:
            patches=ramp(.79,.927,u)*ramp(.993,.92,u)*ramp(.69,.78,a)*ramp(1.,.86,a)
            patches*=ramp(.92,.13,groove)[:,None]
            rgb0=mix(rgb0,color(WHITE_TAIL),patches[:,:,None])
    # Thin white edge on secondaries and a subtle deeper band below the coverts.
    band=ramp(.90,.975,u)*(ramp(.51,.36,a) if outer else 1.)
    rgb0=mix(rgb0,color(WHITE_TAIL),band[:,:,None])
    if lod==0:
        rgb0*=1.-.17*ramp(.27,.98,u[:,:,None])*groove[:,None,None]**2
        rgb0*=1.-.16*np.exp(-((u[:,:,None]-.57)/.035)**2)
    rgb0*=.80+.20*ramp(.0,.17,a[:,:,None])
    rgb0[:,0]=rgb0[:,1]*.83
    m.v[start][:,12:]=np.concatenate((rgb0,rgb0[:,:1]),axis=1).reshape(-1,3)


def part(k,lod,outer,side):
    m=Mesh()
    pivot=TIP if outer else ARM
    with m.at(scale=(1,side,1)):
        with m.at(tuple(-x for x in pivot)):
            wing(m,k,lod,outer)
    return m


def distant(k,landed):
    m=Mesh()
    body(m,k,2)
    if landed:
        with m.at(LEGS):
            feet(m,2)
        for side in (-1,1):
            with m.at(scale=(1,side,1)):
                m.body([(-249,5,4,45,13),(-205,8,13,42,19),
                        (-117,16,29,47,22),(-13,15,45,61,18),
                        (81,14,22,43,14)],MANTLE[k],6)
    else:
        for side in (-1,1):
            with m.at(scale=(1,side,1)):
                wing(m,k,2,False)
                wing(m,k,2,True)
    return m


def export(m,name,ao):
    return m.write(name,ao=ao,reach=.048,weight=.33,prefix='avian_')


def build(samples=48):
    for lod,suffix in [(0,''),(1,'_lod1')]:
        au=min(samples,28 if lod==0 else 14)
        m=Mesh()
        feet(m,lod)
        export(m,'feet'+suffix,au)
        for k in range(2):
            m=Mesh()
            body(m,k,lod)
            export(m,'body'+str(k)+suffix,au)
            for outer,label in [(False,'arm'),(True,'tip')]:
                for side,letter in [(1,'r'),(-1,'l')]:
                    m=part(k,lod,outer,side)
                    export(m,label+'_'+letter+str(k)+suffix,au)
    for k in range(2):
        for landed,label in [(True,'roost'),(False,'glide')]:
            export(distant(k,landed),label+str(k),min(samples,12))


if __name__=='__main__':
    build()
