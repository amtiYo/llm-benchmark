"""APEX high-altitude weather station, site plan and common materials."""
from civic import *
from deco import offset
from stencil import arrow,plate

from weather_site import BUILDINGS,ACCESSORIES,PLOTS

PARTS={
    'apex':('base','lower','middle','upper','gallery','cap',
            'entry','rear','west','east','console','watch','flank'),
    'forecast':('base','deck','west','east','cap','entry','rear','archive','field',
                'plot','signals','outlook'),
    'sonde':('base','front','back','west','east','roof'),
    'gauge':('base','mast','screens','instruments','fence'),
}
TIES={'apex':{1:(2,),2:(3,),3:(4,),4:(5,10,11,12)},
      'forecast':{1:(4,9,10,11)}}
DOORS={'apex':12.35,'forecast':10.9,'sonde':7.81,'gauge':8.94}
FLOORS=(.17,4.79,9.41,14.03,18.65)
STEPS=21
TREAD=.44
STEP=.22
LENGTH=TREAD*STEPS
HALF=LENGTH*.5
LAND=6.18
LEVEL=STEPS*STEP
WING=11.74
FOOT=.017
CORNERS=((-LAND,-LAND),(LAND,-LAND),(LAND,LAND),(-LAND,LAND),(-LAND,-LAND))
APEX_PATH=[(-12.35,0.,.0),(-LAND,0.,FLOOR)]+[(*p,z) for p,z in zip(CORNERS,FLOORS)]
APEX_PATH+=[(-3.948,-6.18,18.65),(-3.948,-9.941,18.65)]
FORECAST_PATHS=[[(-10.9,0.,.0),(-LAND,0.,FLOOR),(-LAND,s*WING,FLOOR),
                 (LAND,s*WING,4.79),(LAND,0.,4.79),(3.18,0.,4.79)] for s in BOTH]
SUPPLIES={
    'apex':((-3.611,5.864,.187),(5.486,3.023,.187),(-2.038,-2.133,.187),(5.926,-5.375,.187),
            (8.248,-6.27,4.807),(6.27,8.248,9.427),(-8.248,6.27,14.047),
            (5.741,-3.757,18.667),(-1.986,5.198,18.667),(9.428,4.153,18.667)),
    'forecast':((-3.354,-5.587,.187),(5.266,-3.718,.187),(-3.836,2.638,.187),(4.979,4.352,.187),
                (-2.671,-9.673,.187),(-2.671,9.673,.187),(2.845,-7.737,4.807),(2.974,7.823,4.807),
                (-2.706,4.251,4.807),(-3.648,-3.785,4.807)),
    'sonde':((-2.972,-3.271,.187),(3.737,-2.882,.187),(5.663,3.331,.187),(-4.724,4.621,.187)),
    'gauge':((-3.872,4.867,.187),(3.19,-3.267,.187),(-3.778,-3.828,.187)),
}
CIRRUS=plaster('e4e6d9')
FAWN=plaster('c7c3ac')
CHALKSTONE=plaster('cfd1ba')
TUFF=plaster('898d81')
DUSK=plaster('747b74')
CINDERS=plaster('5a645f')
BLUFF=rock('5a5a52')
RUBBLE=rock('806f5b')
TIDEWATER=plaster('3f756f')
SOLEIL=plaster('dc9443')
SCAR=plaster('ba512e')
MONSOON=aged('2d4d52')
INKBLUE=aged('253a45')
BAY=aged('31817d')
GULF=aged('57a39b')
AERIE=aged('608585')
OBSIDIAN=aged('283236')
FOG=aged('95a49f')
RIME=aged('bfc4b1')
ALABASTER=aged('e6e5d3')
PEARL=aged('f7f3e5')
TANGERINE=aged('e5622c')
GINGER=aged('e98331')
RUSSET=aged('a64123')
SAFFRON=aged('eab747')
RUBY=aged('aa3931')
FERROUS=aged('724432')
OXIDE=aged('ad6946')
BAYOU=Mat('415b5e',.524,.227,.0,1,.538)
TESSERA=Mat('6d938c',.397,.062,.0,1,.793)
PIAZZA=Mat('a9ad9c',.723,.084,.0,1,.856)
CARPET=Mat('415b60',.873,.011,.0,3,.923)
LINER=Mat('899f9b',.481,.071,.0,1,.716)
BARK=timber('824d34')
AMARANTH=timber('9b6b45')
GLAZED=Mat('437486',.172,.637,.048,5)
LACUNA=Mat('294958',.186,.561,.028,5)
OPAL=Mat('75a8aa',.214,.532,.035,5)
MERCURY=Mat('9caaa8',.317,.821,.0,4,.536)
SILVERY=Mat('d9d8bd',.373,.673,.0,4,.588)
TITANIUM=Mat('697474',.337,.721,.0,4,.622)
CARBON=Mat('363e43',.472,.387,.0,5)
BLACK=Mat('171f27',.727,.083,.0,3,.537)
PORTHOLE=Mat('152e39',.187,.419,.146,5)
INDICATOR=lamp('98ecdb',1.277)
TELEMETRY=lamp('67bede',1.417)
GLINT=lamp('73e1aa',1.218)
ALERT=lamp('ff5626',2.338)
CLEAR=lamp('f4eed1',1.916)
STRIP=lamp('ffdb8d',1.783)
AURORA=lamp('9aeae4',2.916)
OBSTRUCTION=lamp('ff341b',7.981)
BOREAL=lamp('ff9d26',3.121)


def supplies(g,key):
    for p in SUPPLIES[key]:
        g.spot(p)


def oriented(g,p,span,angle=0.):
    """Thin local-yaw collision for apron curves, quays and glazed bays."""
    if not g.near:return
    q=g.at(p)
    d=g.vec((cos(radians(angle)),sin(radians(angle)),0.))
    if abs(d[2])>.0001 or min(span)<.00001:
        raise ValueError(f'Bad plan box {q} at {d}')
    if min(abs(d[0]),abs(d[1]))<1.e-6:
        sizes=span if abs(d[0])>.5 else (span[1],span[0],span[2])
    else:
        sizes=(*span,math.degrees(math.atan2(d[1],d[0])))
    g.current.boxes.append([round(v,4) for v in (*q,*sizes)])


def badge(g,x,y,z,h,ink=PEARL,beam=TANGERINE):
    """Three cyclone arms on a cut disc with a small open eye."""
    n=lod(g,13,7,3)
    for k in range(3):
        def at(i,s):
            t=i/n
            a=tau*k/3.+t*2.186
            r=h*(.119+.401*t+.133*s*(1.-t*.846))
            return y+r*cos(a),z+r*sin(a)
        for i in range(n):
            g.ink(x,[at(i,.0),at(i+1,.0),at(i+1,1.),at(i,1.)],ink if k else beam)
    disc(g,x-.002,y,z,.082*h,beam,lod(g,9,6,5))


def autograph(g,x,y,z,h,ink=PEARL,sign=TANGERINE):
    if not g.mid:
        g.sign(x,y,z,h*4.144,h*.436,sign)
        return
    badge(g,x,y-h*2.671,z,h*1.194,ink,sign)
    text(g,x-.003,y+h*.559,z,'APEX',h,ink,2.576,4.887,1.113,.267)


def livery(g,x,y,z,w,h,m,seed=1):
    """A sun-bleached edge and scattered flecks on old enamelled steel."""
    if not g.near:return
    salt_line(g,x,y,z+.5*h-.022,w,m,seed)
    n=max(3,round(w*2.))
    for j in range(n):
        d=(j+.272+.414*noise(seed,j))/n
        center=y+w*(d-.5)
        height=z+h*(noise(seed,j,73)-.5)*.81
        width=w*(.041+.295*noise(seed,j,17))/n
        g.sign(x-.002,center,height,width,.005+.012*noise(seed,j,19),m.tint(.821))


def fastener(g,x,y,z,r=.026,col=MERCURY):
    if g.near:
        disc(g,x,y,z,r*1.381,MONSOON,8)
        disc(g,x-.003,y,z,r,col,6)
