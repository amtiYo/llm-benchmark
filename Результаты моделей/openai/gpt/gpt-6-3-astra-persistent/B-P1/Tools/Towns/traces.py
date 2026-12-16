"""Small near-camera dressing sets in original host coordinates.

Each kit is a single visual mesh parented to one existing destruction section.
The two lower LODs are a single hidden backing inside the matching wall. The
import pipeline can keep its three-level contract without any distant clutter.
"""
from quarter import *
from operations import paperwork

GLYPH=Mat('4f6c68',.632,.022,0.,1,.419)
FILE=Mat('c5a17b',.763,.017,0.,3,.635)
RULER=Mat('c09142',.601,.113,0.,2,.363)
JADE=aged('256169')
TEAL=Mat('397f86',.471,.071,0.,1,.661)
RECOVERY=fabric('286b76')
TERRAIN=plaster('87a86c')
WIRE=aged('70452d')
CHAR=aged('364849')
PLATE=Mat('76979d',.341,.124,0.,5)
SAGE_LEAF=Mat('688947',.691,.038,0.,2,.679)
LIQUID=Mat('5a8993',.439,.067,0.,1,.4)
PRIMER=Mat('ece4d5',.844,.027,0.,3,.414)
ENAMEL=Mat('267577',.329,.219,0.,4,.521)
GLASSLIGHT=lamp('ffca7e',1.431)


def inset(g,p):
    """Two tiny triangles strictly inside the body of the supporting wall."""
    g.sign(*p,.118,.074,GLYPH)


def forms(g,p,w,h,seed):
    """Appointment slips clipped to the foot of a visiting bay."""
    with g.frame(p):
        g.box((0,0,0),(.027,w,h),LEATHER,.006)
        g.sign(-.015,0,0,w-.036,h-.039,PRIMER)
        g.box((-.019,0,.5*h-.036),(.031,w*.52,.044),STEEL,.006)
        for i in range(7):
            y=(w-.08)*(.236+.746*noise(seed,i))
            g.sign(-.017,y*.5-w*.5+.036,h*(.226-.083*i),y,.011,GLYPH if i%3 else CINNAMON)


def files(g,p):
    """Tinted tab folders in an open desk organiser."""
    with g.frame(p):
        g.box((0,0,.042),(.402,.477,.079),JADE,.009)
        for s in BOTH:
            g.box((0,s*.227,.121),(.387,.034,.183),TEAL)
            g.box((s*.19,0,.127),(.033,.454,.191),JADE)
        for i in range(7):
            y=(i-3)*.056
            h=.294+.097*noise(i,5)
            tone=(BISQUE,TEAL,SHELLAC,FRECKLE)[i%4]
            g.box((0,y,.07+.5*h),(.31,.041,h),tone)
            g.box((0,y,.066+h),(.287,.031,.028),BOND)
            g.box((.083*(-1)**i,y-.017,.088+h),(.119,.013,.067),tone)
            g.sign(-.158,y,h-.024,.029,.094,PRIMER)
        g.sign(-.211,0,.142,.286,.091,ARCHIVE)
        text(g,-.213,0,.137,'VISITS',.033,INKPAD,1.41,3.911)


def desk_lamp(g,p):
    """Jointed reading lamp angled to rake light across the register."""
    with g.frame(p,yaw=17):
        cylinder(g,0,0,0,.034,.137,JADE,11)
        cylinder(g,0,0,.031,.071,.091,DARK,9)
        a,b,c=(0,0,.061),(.04,.081,.29),(-.113,-.077,.559)
        for s in BOTH:
            v=(.029*s,0.,0.)
            g.cyl(add(a,v),add(b,v),.014,BRASS,6)
            g.cyl(add(b,v),add(c,v),.015,CHAR,6)
        g.cyl(add(b,(-.047,0,0)),add(b,(.047,0,0)),.033,JADE,8)
        end=add(c,(-.074,-.068,-.113))
        g.cyl(add(c,(.017,.013,.018)),end,.064,JADE,12,.128)
        g.cyl(end,add(end,(-.02,-.018,-.024)),.098,REEF,11,.077)


def ward(g,p,k):
    with g.frame(p):
        g.box((-.065,0,1.529),(.126,1.716,.653),TEAL,.026)
        g.box((-.101,0,1.564),(.11,1.599,.479),PRIMER,.019)
        g.sign(-.159,.398,1.576,.601,.371,JADE)
        text(g,-.162,.395,1.574,'A'+str(k),.198,BOND,1.756,4.163)
        g.sign(-.159,-.339,1.642,.681,.101,PLATE)
        for i in range(3):
            y=-.591+.248*i
            g.box((-.166,y,1.471),(.061,.144,.143),SHELL)
            disc(g,-.199,y,1.477,.051,GUNMETAL,9)
            disc(g,-.201,y,1.477,.028,BRASS,7)
        g.box((-.164,0,1.858),(.211,1.746,.11),CHAR,.014)
        g.face((-.184,0,1.797),(.147,0,0),(0,1.583,0),GLASSLIGHT,NZ)
        # Shared folded blanket, left slightly askew beside a visitor's book.
        with g.frame((-1.942,.009,.818),yaw=4 if k==1 else -5):
            g.box((0,0,.052),(.333,.781,.109),RECOVERY,.028)
            g.box((-.021,.011,.133),(.302,.743,.076),MUSLIN,.024)
            for s in BOTH:
                g.face((-.021,.27*s,.173),(.256,0,0),(0,.037,0),TWILL,Z)
        with g.frame((-1.708,-.139,.877),yaw=-8):
            g.box((.124,.0,-.035),(.224,.164,.039),LEATHER,.006)
            g.box((.119,.0,-.046),(.247,.178,.026),PRIMER)
            g.face((.115,0,-.012),(.053,0,0),(0,.116,0),CINNAMON,Z)
        forms(g,(-2.342,.105,.858),.309,.364,3+k)
        g.box((-2.308,.106,1.029),(.111,.071,.036),CHAR)


def dress_clinic(g):
    g.part()
    # Host clinic east, in the same frame used by cot() and counter().
    with g.frame((.312,7.0995,FLOOR),yaw=90):
        if not g.near:
            inset(g,(.099,2.186,1.495))
            return
        for sign in BOTH:
            ward(g,(0,sign*2.186,0),1 if sign<0 else 2)
        with g.frame((-.014,1.007,1.596)):
            g.box(ZERO,(.091,.413,.556),INDIGO_FILE,.011)
            g.sign(-.048,0,0,.339,.461,CHALK)
            for i in range(5):
                g.sign(-.051,-.041,.124-.061*i,.184,.023,JADE)
                g.sign(-.051,.109,.124-.061*i,.044,.024,CINNAMON)
    # The central desk belongs to the same part despite being in the middle
    # of the room. Keep every accessory on its actual 1.234 m work surface.
    with g.frame((.724,1.7775,1.235),yaw=270):
        with g.frame((.394,0,-.483),yaw=180):
            g.box(ZERO,(.061,1.927,.439),INKPAD,.019)
            g.sign(-.033,0,0,1.848,.376,GLYPH)
            text(g,-.036,.189,0,'CHECK IN',.163,CHALK,1.613,4.282)
            g.sign(-.037,-.734,0,.227,.072,CHALK)
            for s in BOTH:
                g.sign(-.037,-.734,s*.081,.072,.077,CHALK)
            g.bolts(-.039,0,0,1.739,.311,.012)
        files(g,(.084,1.179,.0))
        desk_lamp(g,(-.072,-1.176,.0))
        paperwork(g,(.078,-.69,0.),17,8)
        cup(g,(-.174,-.424,0.),27,CHINA)
        for i in range(3):
            with g.frame((.033,.749,.018+.032*i),yaw=-7+5*i):
                g.box(ZERO,(.413,.246,.033),[CINNAMON,SACK,TEAL][i])
                g.sign(-.209,0,0,.156,.019,PRIMER)
                g.face((0,0,.018),(.189,0,0),(0,.159,0),PRIMER,Z)


INDIGO_FILE=aged('275370')


def kettle(g,p):
    """A low enamel kettle, riveted handle, looped bakelite grip and copper lip."""
    with g.frame(p,yaw=-4):
        g.revolved(ZERO,(0,0,.319),[(0,.102),(.071,.143),(.223,.169),(.578,.172),
                    (.833,.131),(.861,.139),(.928,.137),(1.,.049)],
                   [DUSK,ENAMEL,ENAMEL,ENAMEL,BRASS,ECRU,ECRU],13)
        cylinder(g,0,0,.302,.366,.029,DUSK,9)
        g.cyl((0,-.133,.118),(0,-.244,.207),.061,ENAMEL,9,.044)
        g.cyl((0,-.241,.204),(0,-.293,.318),.044,ENAMEL,9,.034)
        g.cyl((0,-.288,.314),(0,-.299,.333),.039,BRASS,9)
        points=[(-.166,0,.176),(-.183,0,.367),(-.124,0,.444),(.114,0,.444),(.183,0,.369),(.166,0,.178)]
        for a,b in zip(points,points[1:]):g.cyl(a,b,.014,COPPER,5)
        g.cyl((-.129,0,.444),(.123,0,.444),.031,DUSK,8)
        g.cyl((-.178,0,.178),(-.154,0,.178),.028,BRASS,9)


def thyme(g,p):
    with g.frame(p):
        g.revolved(ZERO,(0,0,.243),[(0,.084),(.179,.107),(.829,.127),(.876,.148),
                   (.97,.146),(1.,.133)],[FRECKLE,SHELLAC,FRECKLE,SHELLAC,DUSK],11)
        for k in range(5):
            a=2.39*k
            q=(.058*cos(a),.058*sin(a),.217)
            z=.234+.18*noise(k,5)
            end=add(q,(.137*cos(a),.137*sin(a),z))
            g.cyl(q,end,.006,SAGE_LEAF,4,.003,caps=False)
            for t in range(6):
                v=.166*t
                angle=a+t*2.471
                blade(g,lerp(q,end,v),angle,.09-.043*v,.087-.041*v,.052,
                      (SAGE_LEAF,FOLIAGE)[t%2],3,.717)


FOLIAGE=Mat('34754d',.512,.017,0.,2)


def pots(g):
    """Two rain-dark copper pans under a reclaimed timber drying rail."""
    g.box((-.121,-5.157,2.736),(.247,.971,.133),HONEY,.011)
    for i,(y,r,top) in enumerate(((-5.327,.171,2.618),(-4.907,.205,2.568))):
        x=-.137
        g.cyl((x+.036,y,2.637),(x-.039,y,2.637),.031,CHAR,7)
        g.box((x-.023,y,top-.18),(.043,.061,.477),DUSK,.009)
        g.box((x-.026,y,top-.396),(.047,.046,.179),COPPER)
        g.revolved((-.017,y,top-.553),(-.188,y,top-.553),
                   [(0.,r),(.111,1.047*r),(.82,.921*r),(1.,.761*r)],
                   [BRASS,COPPER,COPPER],13)
        disc(g,-.19,y,top-.553,r*.626,BRASS,11)
        ring(g,-.193,y,top-.553,r*.459,.009,COPPER,11)


def tea_towel(g):
    with g.frame((-.767,-3.608,1.151)):
        def corner(i,j):
            y=.043*(i-4.5)
            if j==0:return (.093,y,-.009)
            if j==1:return (.006,y,-.002)
            t=(j-1)/5.
            return (-.018+.016*sin(1.71*i+2*t),y+.029*t,-(.481+.023*sin(i*1.103))*t)
        for i,j in product(range(9),range(6)):
            col=MUSLIN if i in (0,2,6,8) else TWILL
            cloth(g,[corner(i+u,j+v) for u,v in ((0,0),(1,0),(1,1),(0,1))],col,NX if j else Z)


def dress_villa(g):
    g.part()
    # 4.836 outer, 0.242 reveal. The host counter surface is exactly 1.142 m.
    with g.frame((4.594,0,0)):
        if not g.near:
            inset(g,(.128,-5.219,2.363))
            return
        pots(g)
        kettle(g,(-.406,-3.978,1.143))
        thyme(g,(-.394,-5.163,1.143))
        tea_towel(g)
        g.box((-.158,-2.14,1.916),(.33,.887,.061),HONEY,.011)
        for side in BOTH:
            y=-2.14+side*.328
            g.beam((-.019,y,1.653),(-.287,y,1.896),.036,.04,BRASS)
        for i in range(3):
            crock(g,(-.166,-2.4+i*.267,1.949),[CHINA,MARINA,CHINA][i],.091,
                  .216+.038*noise(i),i,8,True)
        for j in range(6):
            y=-5.407+j*.144
            for k in range(4):
                z=1.241+k*.147
                g.sign(-.011,y,z,.139,.14,PLATE if (j+k)%2 else MARINA)
                with g.frame((-.013,y,z),roll=45):
                    g.sign(-.001,0,0,.043,.043,CHINA)


def chart(g,p):
    """Waxed paper tide chart with folded corners, island contours and soundings."""
    with g.frame(p,yaw=-3,pitch=-90):
        g.sign(0,0,0,.654,.557,FILE)
        g.sign(-.002,0,0,.621,.533,PRIMER)
        g.sign(-.004,0,.0,.578,.453,LIQUID)
        for i in range(4):
            g.sign(-.005,.124*(i-1.5),0,.003,.441,PLATE)
        for i in range(5):
            g.sign(-.006,0,.094*(i-2),.569,.002,PLATE)
        for k in range(3):
            x=-.007-k*.001
            for j in range(15):
                def shore(i):
                    a=tau*(i%15)/15
                    r=.199*(.694+.473*noise(i%15))*(1.-.159*k)
                    return (.046+r*cos(a),-.021+.756*r*sin(a))
                g.ink(x,[(.046,-.021),shore(j),shore(j+1)],(CHALK,TERRAIN,FENLAND)[k])
        for i in range(8):
            g.sign(-.01,-.189,-.009-.021*i,.062+.049*noise(i,2),.007,GLYPH)
            disc(g,-.011,.233,.15-.037*i,.006,CHALK,6)
        ring(g,-.012,-.182,.101,.064,.006,CHALK,13)
        for k in range(4):
            with g.frame((-.013,-.182,.101),roll=90*k):
                g.ink(0,[(0,.057),(.011,.013),(-.011,.013)],GOLDEN if k else CINNAMON)


FENLAND=plaster('4f7b50')


def reading_light(g,p):
    with g.frame(p):
        g.revolved(ZERO,(0,0,.326),[(0.,.098),(.109,.13),(.214,.121),(.307,.084),
                   (.631,.091),(.877,.103),(.917,.077),(1.,.091)],[JADE,JADE,BRASS,GLASSLIGHT,
                   GLASSLIGHT,BRASS,JADE],11)
        g.cyl((0,0,.316),(0,0,.368),.141,JADE,12,.064)
        for s in BOTH:
            g.cable([(0,.097*s,.07),(0,.128*s,.127),(0,.131*s,.269),(0,.091*s,.322)],.013,BRASS,5)
        points=[(.0,.121*cos(i*pi/11),.328+.173*sin(i*pi/11)) for i in range(12)]
        g.cable(points,.009,DUSK,4)


def dress_cabana(g):
    g.part()
    # The original table is below the seaward window, with cloth bundles on
    # the left, baskets on the right, and an open chart width between them.
    with g.frame((.614,-4.0765,FLOOR),yaw=270):
        if not g.near:
            inset(g,(.113,1.907,1.903))
            return
        chart(g,(-.504,-.068,.968))
        reading_light(g,(-.397,-1.341,.966))
        cup(g,(-.764,-1.257,.967),33,CHINA)
        g.cyl((-.788,-.247,.988),(-.689,.035,.988),.011,RULER,6)
        g.cyl((-.689,.035,.988),(-.681,.057,.988),.011,DUSK,6,.002)
        g.box((-.144,1.931,2.019),(.319,.861,.063),DRIFTWOOD,.009)
        for side in BOTH:
            y=1.931+side*.315
            g.beam((-.039,y,1.793),(-.271,y,1.993),.043,.044,CHAR)
        crock(g,(-.171,1.724,2.052),MARINA,.093,.233,6)
        crock(g,(-.137,2.036,2.052),CHINA,.102,.346,1,8)
        g.box((-.036,1.982,1.641),(.087,.874,.136),RATTAN,.011)
        for i in range(2):
            y=1.823+i*.356
            g.cyl((-.058,y,1.627),(-.176,y,1.686),.027,DRIFTWOOD,7)
            for k in range(3):
                radius=.127+.019*k
                points=[(-.122-.017*k,y+radius*cos(tau*j/17),
                         1.213-.018*k+.43*sin(tau*j/17)) for j in range(18)]
                g.cable(points,.019,FILE if i else COIR,4)


DRIFTWOOD=timber('836651')
