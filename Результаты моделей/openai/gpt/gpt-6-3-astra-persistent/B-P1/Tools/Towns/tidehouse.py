"""Maré. A fisherman's timber house with a split zinc roof and an open truss.

All surfaces are in metres. The porch sits inside the cabana footprint.
There is no decorative equipment on the floor between the supply caches.
"""
from quarter import *

X0,X1=-2.534,3.647
DEPTH,WIDTH,THICK,CX=X1-X0,8.404,.209,(X1+X0)*.5
FRONT,BACK=-2.891,4.049
EAVE=3.547
HIGH=3.411
RIDGE=-.818
RISE=1.644
OCEAN=aged('37666d')
FOIL=aged('83a29c')
HULL=timber('244657')
BOTTOM=timber('325467')
CEDARWOOD=timber('8c4f39')
PAPAYA=timber('be5e38')
RIND=timber('c59756')
SUNWASH=timber('dabd83')
LIMED=timber('e6dabd')
BAMBOO=timber('b79057')
DRIFT=timber('83644b')
TOWEL=fabric('cc6840')
CORD=fabric('c2a16b')
SEINE=fabric('908d5b')
GOURD=aged('e98136')
FEN=Mat('8d9f51',.667,.0,0.,2,.811)
HERB=Mat('3d603c',.614,.04,0.,2,.645)
FOAM=Mat('f6e8cd',.737,.024,.069,1,.511)
POCKETS=(-4.073,-1.331,1.202,4.073)

# World centres, clear widths and absolute sill heights
GAPS={
  'front': [(0.,2.167,FLOOR,2.712),(-2.861,1.442,1.286,2.643),(2.692,1.967,1.169,2.649)],
  'back': [(0.,2.826,FLOOR,2.828),(-2.813,1.492,1.263,2.653),(2.864,1.752,1.043,2.668)],
  'west': [(-1.166,1.767,1.414,2.641),(1.541,1.846,FLOOR,2.688)],
  'east': [(-1.136,1.692,1.229,2.622),(2.117,1.657,1.269,2.686)],
}


def openings(side):
    sign=1 if side in ('front','east') else -1
    center=0. if side in ('front','back') else CX
    return [((y-center)*sign,w,a,b) for y,w,a,b in GAPS[side]]


def weatherboarding(g,width,holes,side):
    """Sun-bleached clapboard. Each overlap casts a line across the next board."""
    render_wall(g,width,HIGH,holes,THICK,RIND.tint(.64) if g.mid else RIND,
                timber('d7ba88'),ends=side in ('front','back'))
    if not g.mid:return
    # Keep horizontal courses continuous through doors, sills and transoms.
    n=round((HIGH-FLOOR)/.179)
    step=(HIGH-FLOOR)/n
    for j,(a,b,lo,hi) in enumerate(wall_sections(width,HIGH,holes)):
        for i in range(n if g.near else 0):
            z0=FLOOR+step*i
            low=max(z0,lo)
            top=min(hi,z0+step)
            if top<low+.011:continue
            base=HULL if i<2 else LIMED if i==2 else SUNWASH if side=='front' else RIND
            x0=-.032+.023*((low-z0)/step)
            x1=-.032+.023*((top-z0)/step)
            material=base.vary(4*i+j,.133)
            g.face(((x0+x1)*.5,(a+b)*.5,(low+top)*.5),(0,b-a,0),(x1-x0,0,top-low-.006),
                   material,NX,grid=2.517)
            if abs(low-z0)<.002:
                g.sign(-.032,(a+b)*.5,low+.004,b-a-.003,.009,material.tint(.553))
            if b-a>.393 and top-low>.091 and i%3!=1:
                for s in BOTH:
                    y=a+.077 if s<0 else b-.077
                    g.sign(-.028,y,low+.053,.012,.014,DUSK)
                    if noise(i,j,s,32)>.76:
                        trace(g,-.031,(y,low+.051),(y+.013*s,low+.011),.008,PATINA)
                if noise(i,j,7)>.762:
                    salt_line(g,-.034,(a+b)*.5,low+.021,b-a-.188,material.tint(.814),i)
        if not g.near:
            for z0,z1,tone in [(FLOOR,FLOOR+step*2,HULL),(FLOOR+step*2,FLOOR+step*3,LIMED),
                               (FLOOR+step*3,HIGH,SUNWASH if side=='front' else RIND)]:
                u,v=max(lo,z0),min(hi,z1)
                if v-u>.013:g.sign(-.021,(a+b)*.5,(u+v)*.5,b-a,v-u,tone)
    for s in BOTH:
        y=s*(width*.5-.057)
        g.box((-.038,y,(HIGH+FLOOR)*.5),(.114,.162,HIGH-FLOOR+.017),HULL,.009)
        if g.near:
            g.sign(-.097,y,(HIGH+FLOOR)*.5,.075,HIGH-FLOOR-.019,BOTTOM)
            salt_line(g,-.098,y,.493,.139,RIND,s)


def shoal(g,p,h,m=FOAM,eye=HULL):
    """Carved fish with polished scale planes and a silver lateral stripe."""
    with g.frame(p):
        contour=[(-.71,-.046),(-.309,-.403),(.278,-.381),(.717,-.213),
                 (.943,.022),(.633,.249),(.248,.362),(-.259,.284)]
        g.ink(-.006,[(y*h,z*h) for y,z in contour],m)
        g.ink(-.008,[(-.591*h,.041*h),(-1.082*h,.359*h),(-1.016*h,.034*h),(-.727*h,-.099*h)],m)
        g.ink(-.009,[(-.548*h,-.056*h),(-1.016*h,.029*h),(-1.091*h,-.388*h)],m)
        if g.near:
            g.ink(-.011,[(-.077*h,.274*h),(.314*h,.266*h),(-.307*h,.609*h)],m.tint(.84))
            g.ink(-.012,[(-.288*h,-.323*h),(.128*h,-.312*h),(-.322*h,-.574*h)],m.tint(.83))
            g.ink(-.014,[(-.588*h,-.077*h),(.274*h,-.311*h),(.653*h,-.141*h)],m.tint(.731))
            trace(g,-.016,(-.668*h,-.016*h),(.319*h,.043*h),.039*h,eye)
            trace(g,-.016,(.462*h,-.207*h),(.413*h,.186*h),.042*h,eye)
            disc(g,-.016,.624*h,.093*h,.061*h,eye,9)


def boards(g,p):
    """A salvaged rail with the family's carved shoal mark."""
    with g.frame(p,roll=-4):
        g.box(ZERO,(.124,1.603,.49),HULL,.023)
        shoal(g,(-.063,.233,.016),.382)
        if g.near:
            text(g,-.068,-.499,.024,'17',.203,CHALK,1.644,3.081,1.186)
            g.bolts(-.066,.0,.0,1.463,.371,.021)
            salt_line(g,-.064,.0,-.191,1.296,RATTAN,6)


def floater(g,p,m,h=.279,r=.088):
    with g.frame(p):
        if g.near:
            g.revolved((0,0,-h*.5),(0,0,h*.5),
                  [(0.,.39*r),(.052,.821*r),(.304,r),(.552,.988*r),(.827,.833*r),(.957,.447*r),(1.,.232*r)],
                  [m,m,ECRU,m,m,DUSK],7)
        elif g.mid:
            g.cyl((0,0,-h*.5),(0,0,h*.5),.833*r,m,5,r*.679)


def net(g,p,w,h,seed=1):
    """A knotted drape with actual diamond openings and a heavy cork selvage."""
    with g.frame(p):
        n,m=(16,8) if g.near else (6,3)
        def point(u,v):
            sway=.057*sin(u*9.163+v*1.67+seed)+.033*sin(u*22.71-v*1.42)
            drop=4*u*(1-u)*(.249+.071*sin(tau*u))
            spread=1.-.048*sin(pi*v)+.031*v
            return (-.057-.121*v+sway,v*.068+w*(u-.5)*spread,-drop-h*v*(.74+.321*sin(4.127*u+seed)))
        if not g.mid:return
        g.cable([point(i/n,0.) for i in range(n+1)],.014,COIR,5 if g.near else 3)
        if g.near:g.cable([point(i/n,1.) for i in range(n+1)],.012,SEINE,4)
        # One strip per strand, double-faced. Dark and light yarns help the
        # openings remain legible against either a window or a shaded gallery.
        for i in range(n):
            for j in range(m):
                for edge in (0,1):
                    a=point(i/n,(j+edge)/m)
                    b=point((i+1)/n,(j+1-edge)/m)
                    width=(.011 if g.near else .017)*(1. if edge else .781)
                    direction=sub(b,a)
                    normal=unit(cross(direction,X))
                    shade=CORD if edge else SEINE
                    if edge:
                        a,b=add(a,(-.003,0,0)),add(b,(-.003,0,0))
                    g.face(lerp(a,b,.5),direction,mul(normal,width),shade,NX)
                    if g.near:
                        g.face(add(lerp(a,b,.5),(.001,0,0)),direction,mul(normal,width),shade.tint(.79),X)
        for i in range(7 if g.near else 4):
            t=(i+.5)/(7 if g.near else 4)
            a=point(t,.01)
            with g.frame(a,roll=21*sin(7.*t)):
                g.cyl(ZERO,(0,0,-.101),.012,COIR,4)
                floater(g,(0,0,-.134),(GOURD,SEAFOAM,ECRU)[i%3],.179,.053)


def hammock(g,p):
    """An old sail recut into a hanging cot, tied back to two porch posts."""
    with g.frame(p):
        g.solid((0,0,.739),(.822,1.929,.481))
        if not g.mid:return
        n,m=(17,9) if g.near else (7,4)
        def sample(i,j):
            u,v=i/n,j/m-.5
            w=(.757+.166*sin(pi*u))*(1.-.034*cos(12*u+2.6*v))
            z=1.184-.663*sin(u*pi)**.886+.697*v*v
            z+=.033*sin(6.6*pi*u+7*v)
            return v*w,1.934*(u-.5),z
        for i,j in product(range(n),range(m)):
            col=MUSLIN if j in (0,m-1) else TOWEL if j not in (2,6) else TWILL
            cloth(g,[sample(i+a,j+b) for a,b in ((0,0),(1,0),(1,1),(0,1))],col,Z)
        for i in (0,n):
            sign=-1 if i==0 else 1
            q=(0,1.299*sign,1.684)
            knot=(0,1.398*sign,1.879)
            g.beam(sample(i,0),sample(i,m),.052,.049,HONEY)
            if g.near:
                g.cable([sample(i,k) for k in range(m+1)],.019,TWILL,4)
                for k in range(0,m+1):
                    g.cyl(sample(i,k),q,.008,COIR,4,caps=False)
                g.cyl(q,knot,.031,COIR,5)
            else:
                g.cyl(sample(i,m//2),knot,.024,COIR,4,caps=False)


def veranda(g):
    x=-4.096
    for i,y in enumerate(POCKETS):
        g.box((x,y,1.56),(.189,.191,2.819),HULL,.013,solid=True)
        if g.mid:
            g.box((x,y,.357),(.222,.234,.385),RIND,.013)
            g.box((x,y,2.809),(.226,.242,.196),PAPAYA,.011)
            if g.near:
                g.box((x,y,.583),(.247,.246,.071),LIMED,.007)
                g.beam((x+.036,y,2.273),(x+.688,y,3.058),.101,.086,DRIFT)
                g.sign(x-.096,y,1.598,.078,1.676,BOTTOM)
                scumbled(g,x-.099,y,.819,.13,.176,LIMED,5+i,4)
            for s in BOTH:
                if i+s<0 or i+s>=len(POCKETS):continue
                g.beam((x,y+s*.067,2.361),(x,y+s*.565,2.905),.086,.072,DRIFT)
    g.box((x,-.01,2.907),(.213,8.492,.217),HULL,.013)
    # The swing hangs behind the net, safely outside the central through route.
    a,b=POCKETS[:2]
    y=(a+b)*.5
    hammock(g,(-3.611,y,FLOOR))
    net(g,(-4.106,y,2.742),b-a-.142,.93,6)
    for v in (a,b):
        g.box((-3.592,v,1.958),(1.139,.116,.111),DRIFT,.011)
        if g.mid:
            g.beam((-4.08,v,1.377),(-3.479,v,1.968),.072,.083,HULL)
            if g.near:
                for side in BOTH:
                    g.cyl((-3.591,v+side*.073,2.063),(-3.591,v+side*.073,1.939),.022,GUNMETAL,6)
    if g.mid:
        with g.frame((x,POCKETS[0],0),yaw=81):lantern(g,-.077,0,2.132,HULL)
        with g.frame((x,POCKETS[-1],0),yaw=-81):lantern(g,-.077,0,2.133,HULL)
        boards(g,(x-.131,-.027,2.634))
        # A painted bench supporting spare corks and half a coil of mooring line.
        with g.frame((-3.398,3.789,FLOOR+.002),yaw=90):
            table(g,ZERO,1.075,.427,.617,HONEY)
            if g.near:
                for i in range(3):
                    g.loop((-.014,-.221,.632+.031*i),Z,.161-.014*i,.019,COIR,15,4)
                g.cable([(-.016,-.104,.707),(-.199,-.141,.674),(-.244,-.073,.608),(-.242,-.053,.397),
                         (-.232,.008,.319)],.016,COIR,4)
                with g.frame((0,.237,.702),pitch=71,yaw=-6):
                    floater(g,ZERO,GOURD,.286,.087)
                with g.frame((.113,.354,.692),pitch=84,yaw=-34):
                    floater(g,ZERO,SEAFOAM,.232,.078)


def corrugation(g,run,width,seed,tone):
    """Trapezoid crimp rolled into individual sheets along the drainage slope."""
    if not g.mid:
        g.face((.5*run,0,0),(run,0,0),(0,width,0),tone,Z)
        return
    g.face((.5*run,0,-.045),(run,0,0),(0,width,0),tone.tint(.774),NZ,grid=1.673)
    n=round(width/.932)
    step=width/n
    for j in range(n):
        low=(j-.5*n)*step
        shade=(aged('b46946') if (seed+j)%13==2 else tone).vary(seed+j,.169)
        if g.near:
            g.sign(-.0001,low+.5*step,-.012,step,.066,shade.tint(.642))
            for i in range(6):
                pitch=step/6
                y0=low+i*pitch
                salt=shade.vary(i+j+seed,.052)
                profile=((.0,.021),(.412,.021),(.577,.054),(.771,.054),(1.,.021))
                for k,((u,z0),(v,z1)) in enumerate(zip(profile,profile[1:])):
                    a,b=y0+u*pitch,y0+v*pitch
                    g.face((.5*run,(a+b)*.5,(z0+z1)*.5),(run,0,0),(0,b-a,z1-z0),salt,Z)
                g.ink(-.0001,[(y0+.412*pitch,.021),(y0+pitch,.021),
                               (y0+.771*pitch,.054),(y0+.577*pitch,.054)],salt.tint(.649))
                if (i+j*3)%4==2:
                    extent=.154+.483*noise(i,j,seed,4)
                    x=.037+extent*.5
                    y=y0+.016
                    g.face((x,y,.023),(extent,0,0),(0,.021,0),RUST,Z)
                    g.face((x+extent+.033,y,.023),(extent*.163,0,0),(0,.014,0),FRECKLE,Z)
                if i%2==0:
                    g.face((.19,y0+.674*pitch,.056),(.024,0,0),(0,.024,0),BRASS,Z)
        else:
            g.face((.5*run,low+.5*step,.026),(run,0,0),(0,step,0),shade,Z)
    for s in BOTH:
        y=s*width*.5
        g.box((.5*run,y,-.021),(run+.021,.067+.003*s,.137),tone.tint(.769),.009)
    if g.near:
        # Loose, painted end-batten and a rusty drip channel across the eave.
        g.box((.084,0,-.076),(.109,width+.012,.103),HULL)
        g.cyl((-.067,-.5*width,-.071),(-.067,.5*width,-.071),.069,OCEAN,8)
        for k in range(n):
            g.box((-.061,(k+.51-.5*n)*step,-.117),(.163,.051,.056),DUSK)


def ridge_height(y):
    start=-4.716 if y<RIDGE else 4.716
    return EAVE+(y-start)*RISE/(RIDGE-start)


def gable_end(g,x,back=False):
    """Vent slots on either side of a painted valance and a deep timber truss."""
    sign=1 if back else -1
    half=WIDTH*.5
    with g.frame((x,0,HIGH),yaw=180 if back else 0):
        edge=RIDGE*(-sign)
        a,b=-half,half
        def z(t):
            return ridge_height(t*(-sign))-HIGH-.077
        for u,v in ((a,edge),(edge,b)):
            g.ink(-.003,[(u,-.021),(v,-.021),(v,z(v)),(u,z(u))],RIND if back else SUNWASH)
            if g.mid:
                g.poly([(.089,u,-.021),(.089,v,-.021),(.089,v,z(v)),(.089,u,z(u))],DRIFT,X)
                g.beam((-.317,u,z(u)-.053),(-.317,v,z(v)-.053),.142+.005*(u>edge-.01),.177,HULL)
                if g.near:
                    n=round((v-u)/.211)
                    for i in range(n):
                        y=u+(i+.5)*(v-u)/n
                        g.sign(-.009,y,.5*z(y),(v-u)/n-.017,z(y)-.034,
                               (RIND if back else SUNWASH).vary(18+i,.179))
                        g.sign(-.011,y,z(y)-.111,.019,.016,IRON)
        g.box((-.043,0,-.003),(.146,WIDTH+.075,.157),HULL,.011)
        if not g.mid and not back:
            g.sign(-.021,edge,.829,2.177,.963,HULL)
            shoal(g,(-.025,edge,.774),.897)
        if g.mid:
            g.box((-.047,edge,.862),(.123,.143,1.596),HULL)
            if back:
                slatted_vent(g,edge,.654,2.067,.834,BOTTOM,BLUEWOOD)
            else:
                g.box((-.106,edge,.829),(.098,2.173,.969),BOTTOM,.031)
                shoal(g,(-.157,edge,.774),.897)
                if g.near:
                    for side in BOTH:
                        u=edge+1.764*side
                        g.box((-.062,u,.411),(.094,.867,.564),HULL)
                        for j in range(5):
                            g.face((-.121,u,.212+j*.101),(0,.728,0),(.056,0,.068),LIMED,NX)


def roof(g):
    g.part('roof','roof')
    half=4.716
    d=BACK-FRONT
    x=.5*(FRONT+BACK)
    for side in BOTH:
        y0=half*side
        run=abs(RIDGE-y0)
        with g.frame((x,y0,EAVE),yaw=-90*side,pitch=degrees(atan2(RISE,run))):
            corrugation(g,hypot(run,RISE),d,19+side,FOIL)
        # Collision follows the roof without filling the volume beneath it.
        n=5
        for k in range(n):
            y=y0+(k+.5)*(RIDGE-y0)/n
            g.solid((x,y,ridge_height(y)-.162),(d,run/n,.367))
        wall_y=side*(WIDTH*.5-.061)
        z=ridge_height(wall_y)-.084
        g.box((x,wall_y,(HIGH+z)*.5),(d-.646,.166,z-HIGH+.01),DRIFT)
        if g.mid:
            g.box((x,y0,EAVE-.071),(d+.016,.109,.137),HULL)
            g.box((x,wall_y,HIGH-.076),(d-.713,.253,.194),HULL,.009)
            if g.near:
                for k in range(7):
                    xp=FRONT+.463+.992*k
                    g.box((xp,wall_y,HIGH+.106),(.073,.231,.234),HULL)
    g.cyl((FRONT-.057,RIDGE,EAVE+RISE+.028),(BACK+.051,RIDGE,EAVE+RISE+.028),.123,OCEAN,
          lod(g,10,7,5))
    gable_end(g,X0)
    gable_end(g,X1,True)
    # Pitched rain shade over the veranda.
    front=-4.339
    run=X0-front+.014
    width=8.78
    with g.frame((front,0,3.012),pitch=degrees(atan2(.512,run))):
        corrugation(g,hypot(run,.512),width,9,aged('a8aca0'))
    for i in range(2):
        g.solid((front+.5*run*(i+.5),0,3.065+.256*i),(run*.5,width,.207))
    if g.mid:
        for i in range(4 if g.near else 2):
            x=-1.944+i*(1.558 if g.near else 4.674)
            g.box((x,0,3.244),(.159,8.281,.166),DRIFT,.007)
            g.box((x,RIDGE,4.104),(.127,.151,1.706),HULL)
            for s in BOTH:
                y=4.653*s
                g.beam((x,y,ridge_height(y)-.13),(x,RIDGE,EAVE+RISE-.146),.139+.003*s,.166,HULL,.006)
                if g.near:
                    a=RIDGE+2.449*s
                    g.beam((x,RIDGE,3.284),(x,a,ridge_height(a)-.136),.098+.003*s,.124,RIND)
                    g.box((x,a,1.556+ridge_height(a)*.5),(.114,.129,ridge_height(a)-3.328),DRIFT)
            if g.near:
                g.box((x-.086,RIDGE,3.289),(.019,.362,.261),IRON)
                for u in (-.117,0,.117):
                    g.sign(x-.097,RIDGE+u,3.293,.021,.022,BRASS)
        if g.near:
            for s in BOTH:
                for j in range(3):
                    y=RIDGE+(s*half-RIDGE)*(.238+j*.274)
                    g.box((.572,y,ridge_height(y)-.097),(6.691,.089,.092),DRIFT)
            for i in range(-4,5):
                y=i*.979
                g.beam((-4.217,y,2.951),(-2.51,y,3.415),.093,.116,HULL)
            g.box((.571,RIDGE,4.982),(6.48,.174,.198),HULL)
        for y in (-2.016,1.419):
            wicker(g,(-.386,y,3.277),.441 if y<0 else .569)
        pendant(g,(2.726,2.135,3.269),.445,HULL)


def wicker(g,p,drop):
    """A woven lamp perforated by real light between the vertical reeds."""
    with g.frame(p):
        g.cyl(ZERO,(0,0,-drop),.019,HULL,5)
        g.cyl((0,0,-drop+.027),(0,0,-drop-.107),.074,LOCAL_LIGHT,lod(g,9,6,4),.084)
        if g.near:
            z=-drop+.115
            for i in range(13):
                a=tau*i/13
                pts=[(.062*cos(a),.062*sin(a),z),(.191*cos(a),.191*sin(a),z-.122),
                     (.24*cos(a),.24*sin(a),z-.283),(.214*cos(a),.214*sin(a),z-.38)]
                g.cable(pts,.012,BAMBOO,3)
            for d,r in ((.122,.191),(.283,.24),(.378,.214)):
                g.loop((0,0,z-d),Z,r,.013,BAMBOO,13,3)
        else:
            g.cyl((0,0,-drop+.106),(0,0,-drop-.15),.087,BAMBOO,6,.22)


def galley(g):
    """Oilcloth, enamel dishes, stacked earthen jars and a tin wash basin."""
    with g.frame((0,WIDTH*.5-THICK,FLOOR),yaw=90):
        counter(g,(-.409,.424,0),3.256,.774,.922,SEA_GLASS,RATTAN)
        if not g.near:return
        g.box((-.36,1.103,.929),(.554,.761,.033),ECRU,.011)
        g.box((-.36,1.103,.947),(.491,.684,.021),GUNMETAL,.007)
        g.cable([(-.106,1.103,.933),(-.106,1.103,1.196),(-.136,1.103,1.255),
                 (-.272,1.103,1.254),(-.316,1.103,1.17)],.024,COPPER,7)
        g.box((-.521,.1,.943),(.389,.518,.037),HONEY,.011)
        crock(g,(-.237,-.916,.923),MARINA,.111,.313,5,10,True)
        crock(g,(-.253,-.533,.923),CHINA,.094,.224,8,9)
        with g.frame((-.393,1.748,.923)):
            # An ungathered herb plant, charred terracotta pot and matching saucer.
            g.revolved(ZERO,(0,0,.261),[(0,.124),(.071,.187),(.154,.187),(.176,.138),
                        (.796,.168),(.837,.191),(.964,.191),(1.,.168)],
                       [CEDARWOOD,SHELLAC,SHELLAC,SHELLAC,FRECKLE,SHELLAC,DUSK],12)
            for k in range(13):
                angle=2.39*k
                blade(g,(.063*cos(angle),.063*sin(angle),.244),angle,.096+.154*noise(k,5),
                      .157+.137*noise(k,9),.076,(HERB,FEN,HERB)[k%3],4,.628)

        cup(g,(-.683,-.939,.925),146,CHINA)
        for i in range(2):
            z=1.637+i*.469
            g.box((-.161,-.502,z),(.341,1.263,.059),RATTAN,.011)
            for s in BOTH:
                g.beam((-.026,-.463+.443*s,z-.247),(-.261,-.463+.443*s,z-.022),.041,.039,HULL)
            for k in range(4):
                y=-.901+k*.261
                if i==0 and k==3:
                    for m in range(3):
                        cylinder(g,-.163,y,z+.031+m*.042,z+.074+m*.042,.104+.007*m,(CHINA,NAVY)[m%2],9)
                elif i==0:
                    cup(g,(-.193,y,z+.032),-11-40*k,(CHINA,TEA,MARINA)[k])
                else:
                    crock(g,(-.176,y,z+.032),[TEA,CHINA,NAVY,CHINA][k],.072,
                          .166+.137*noise(k,32),k,8,k%2)
        # The folds of the towel part and gather below the edge of the counter.
        with g.frame((-.814,.138,.94)):
            def drape(i,k):
                y=(i-5)*.043
                z=.523+.023*sin(i*1.117)
                if k==0:return (.073,y,.002)
                if k==1:return (.006,y,.0)
                t=(k-1)/5.
                sag=.018*sin(i*1.119+1.23*t)
                return (-.019-.022*t+sag,y*(1.+.115*t)+.024*t,-t*z)
            for i,k in product(range(10),range(6)):
                m=(MUSLIN if i in (1,8) else TOWEL).vary(k+i*.21,.074)
                cloth(g,[drape(i+a,k+b) for a,b in ((0,0),(1,0),(1,1),(0,1))],m,NX if k else Z)


def bench(g):
    """Low captain's berth, picture books and sash cushions."""
    with g.frame((-1.064,-WIDTH*.5+THICK,FLOOR),yaw=270):
        g.solid((-.601,0,.389),(1.051,2.228,.768))
        if not g.mid:return
        g.box((-.571,0,.289),(1.004,2.146,.514),HULL,.036)
        g.box((-.583,0,.553),(1.026,2.189,.23),MUSLIN,.059)
        g.box((-.613,.369,.674),(1.061,1.322,.121),TOWEL,.046)
        if not g.near:return
        for s in BOTH:
            y=s*.53
            g.box((-1.076,y,.274),(.043,1.027,.357),BOTTOM,.017)
            g.box((-1.123,y,.312),(.074,.247,.067),GUNMETAL,.014)
            for i in range(3):
                g.face((-.617,.369+s*(.416+i*.059),.737),(.979,0,0),(0,.019,0),
                       (MUSLIN,TWILL,MUSLIN)[i],Z)
        with g.frame((-.574,-.691,.713),roll=-11,yaw=6):
            g.box(ZERO,(.829,.59,.264),COTTON,.091)
        with g.frame((-.264,-.372,.82),roll=-9,yaw=17,pitch=-17):
            g.box(ZERO,(.241,.662,.553),TWILL,.086)
        g.box((-.087,0,.834),(.109,2.186,.614),DRIFT,.017)
        for i in range(9):
            g.sign(-.144,(i-4)*.222,.896,.183,.406,HONEY.vary(i,.144))


def chart_table(g):
    """A chart pinned under a cup and a pencil at the foot of the bunk."""
    with g.frame((.253,-1.691,FLOOR+.024),yaw=12):
        table(g,ZERO,1.194,.823,.609,DRIFT)
        if not g.near:return
        g.box((0,-.061,.618),(.542,.727,.018),KRAFT_MAP,.006)
        g.face((0,-.078,.631),(.483,0,0),(0,.632,0),MINT,Z)
        for i in range(4):
            x=-.14+.089*i
            y=-.127+.093*sin(i*1.637)
            g.face((x,y,.632+i*.001),(.132,0,0),(0,.149,0),BISQUE,Z)
            g.face((x-.013,y+.04,.637),(.009,0,0),(0,.042,0),INKPAD,Z)
        g.cyl((-.204,-.362,.657),(-.103,-.126,.657),.009,GOLDEN,5)
        cup(g,(.113,.219,.633),19,MARINA)
        g.box((.037,.453,.643),(.325,.156,.064),CEDARWOOD,.011)
        g.sign(-.127,.453,.639,.13,.048,POSTAGE_MAP)


KRAFT_MAP=Mat('d6cdb1',.782,.011,0.,3,.861)
POSTAGE_MAP=Mat('f2e8c1',.713,.034,0.,3,.441)


def breakfast(g):
    with g.frame((2.519,2.972,FLOOR+.002),yaw=90):
        table(g,ZERO,1.476,.798,.818,HULL)
        if not g.mid:return
        for s in BOTH:
            y=s*.456
            g.box((-.732,y,.412),(.431,.48,.106),HONEY,.027,solid=True)
            g.box((-.732,y,.181),(.327,.349,.378),RATTAN,.027)
            if g.near:
                for i in range(3):
                    g.face((-.732+.122*(i-1),y,.466),(.101,0,0),(0,.442,0),RIND.vary(i,.19),Z)
        if g.near:
            for i in range(11):
                y=(i-5)*.043
                m=TWILL if i in (0,1,7,9) else MUSLIN
                g.face((0,y,.827),(.892,0,0),(0,.043,0),m,Z)
                for s in BOTH:
                    points=[]
                    for k,v in ((i,0),(i+1,0),(i+1,1),(i,1)):
                        depth=.139+.038*sin(k*1.221+s)
                        points.append((s*(.446-.017*v),(k-5.5)*.043,.827-v*depth))
                    cloth(g,points,m,mul(X,s))
            basket(g,(-.047,.023,.829),.871)
            crock(g,(.122,.49,.819),CHINA,.098,.253,3)
            cup(g,(-.104,-.481,.821),8,MARINA)


def blind(g,p,w,h):
    """Split reed porch blind, loosely rolled at the bottom."""
    if not g.near:return
    with g.frame(p):
        n=round(h/.048)
        for i in range(n):
            g.face((-.084,0,-.048*i),(0,w,0),(.009,0,.043),BAMBOO.vary(i,.167),NX)
        z=-.048*n
        g.cyl((-.096,-w*.5,z),(-.096,w*.5,z),.053,DRIFT,7)
        for side in BOTH:
            y=w*.361*side
            g.box((-.037,y,0),(.147,.044,.058),HULL)
            segments=[(-.093,y,.012),(-.105,y,z+.042),(-.149,y,z),(-.122,y,z-.058),
                      (-.041,y,z-.044),(-.039,y,0)]
            for a,b in zip(segments,segments[1:]):
                g.cyl(a,b,.008,TWILL,4,caps=False)
        g.cable([(-.067,w*.431,0.),(-.123,w*.442,-.318),(-.147,w*.428,z-.421)],.009,COIR,4)
        g.cyl((-.147,w*.428,z-.462),(-.147,w*.428,z-.413),.024,HONEY,6)


def wall_gear(g):
    with g.frame((X1-THICK,0,FLOOR)):
        if not g.mid:return
        blind(g,(-.039,2.877,2.508),1.713,.518)
        blind(g,(-.039,-2.813,2.479),1.433,.413)
        with g.frame((0,-1.756,0)):
            g.box((-.046,0,1.978),(.106,.48,.311),DRIFT,.017)
            if g.near:
                for s in BOTH:
                    v=s*.13
                    g.cyl((-.062,v,1.954),(-.166,v,1.997),.031,BAMBOO,6)
                    for i in range(2):
                        r=.116+i*.017
                        pts=[(-.153-i*.019,v+r*cos(tau*j/15),1.638+.351*sin(tau*j/15)) for j in range(16)]
                        g.cable(pts,.021,COIR,4)
        g.box((-.316,-2.913,.391),(.531,1.73,.776),HULL,.024,solid=True)
        timber_board(g,(-.326,-2.913,.807),(.573,1.786,.091),HONEY)
        if g.near:
            # Small enamelware and books, with an old glass float in a loop of line.
            for i in range(5):
                y=-3.522+.073*i
                h=.254+.092*noise(i,5)
                m=(HULL,CEDARWOOD,MUSLIN)[i%3]
                g.box((-.228,y,.855+h*.5),(.238,.063,h),m)
                g.sign(-.349,y,.978,.047,.027,BOND)
            with g.frame((-.317,-2.767,.859)):
                g.revolved(ZERO,(0,0,.349),[(0.,.036),(.139,.121),(.491,.169),(.806,.129),(.966,.064),
                            (1.,.049)],BOTTLE,11)
                for i in range(2):
                    g.loop((0,0,.042+i*.038),Z,.131+i*.012,.021,COIR,13,4)
                cylinder(g,0,0,.349,.412,.048,HONEY,8)
            crock(g,(-.319,-2.311,.858),NAVY,.104,.284,8,9)
            g.box((-.595,-2.911,.413),(.043,1.594,.621),SEA_GLASS,.013)
            for s in BOTH:
                y=-2.911+.417*s
                g.sign(-.62,y,.411,.667,.536,LAGOON)
                g.box((-.639,y-.208*s,.476),(.041,.114,.044),BRASS)


def rain_tank(g):
    """A squat ribbed cistern, overflow line and zinc catchment."""
    with g.frame((3.074,-4.569,0),yaw=90):
        g.solid((0,0,.639),(.739,.756,2.297))
        g.box((0,0,-.086),(.801,.851,.938),FRECKLE,.039)
        if g.near:
            g.revolved((0,0,.381),(0,0,1.791),[(0.,.291),(.057,.348),(.884,.346),(.975,.28),(1.,.169)],
                       [OCEAN,SEAFOAM,SEAFOAM,HULL],16)
            for z in (.529,.812,1.119,1.483,1.631):
                g.cyl((0,0,z-.023),(0,0,z+.023),.363,OCEAN,16)
            cylinder(g,0,0,1.783,1.852,.177,HULL,12)
            g.cable([(0.,0.,1.766),(.191,0.,1.927),(.191,0.,3.058),(-.19,0.,3.412)],.059,GUNMETAL,7)
            g.cyl((-.212,0,.635),(-.384,0,.635),.047,COPPER,7)
            g.box((-.359,0,.702),(.038,.157,.034),CORAL_TAP)
        elif g.mid:
            cylinder(g,0,0,.383,1.786,.349,SEAFOAM,8)
            g.cyl((.147,0,1.715),(.147,0,3.456),.063,GUNMETAL,5)
        else:
            cylinder(g,0,0,.383,1.786,.349,SEAFOAM,6)


CORAL_TAP=aged('bf5843')


def fisher(g):
    site(g,'fisher','plank',timber('b58558'),DRIFT)
    reed_mat(g,(.197,-1.683,FLOOR+.002),1.738,1.612,43,TWILL)
    reed_mat(g,(-1.938,0,FLOOR+.001),1.79,1.297,17,SACK)
    for side,p,yaw,width in elevations(DEPTH,WIDTH,THICK,CX):
        g.part(side,'wall')
        holes=openings(side)
        with g.frame(p,yaw):
            weatherboarding(g,width,holes,side)
            for hole in holes:
                casing(g,hole,THICK,HULL,LIMED,lintel=side!='front',sill_depth=.467)
                if hole[2]>.5 and side in ('front','east'):
                    louvres(g,hole,(CEDARWOOD,PAPAYA),.324 if side=='front' else .271)
        if side=='front':
            veranda(g)
            if g.near:
                with g.frame((X0+THICK,0,FLOOR),yaw=180):
                    wall_clock(g,1.669,1.987,.216)
                    g.box((-.054,-1.389,1.741),(.096,.329,.973),HULL,.017)
                    for i in range(3):
                        shoal(g,(-.104,-1.389,1.422+.308*i),.137,(COTTON,GOLDEN,PAPAYA)[i])
        elif side=='back':
            wall_gear(g)
            breakfast(g)
            with g.frame((X1,0,0),yaw=180):
                lantern(g,-.036,1.739,2.174,HULL)
                if g.near:meter(g,-1.706,1.353)
        elif side=='west':
            bench(g)
            chart_table(g)
            rain_tank(g)
            with g.frame((0,-WIDTH*.5,0),yaw=90):
                lantern(g,-.038,-.153,2.21,HULL)
        else:
            galley(g)
            with g.frame((0,WIDTH*.5,0),yaw=270):
                if g.mid:
                    if g.near:life_ring(g,(-.172,.457,1.774),.432)
                    downpipe(g,3.153,HIGH+.031,OCEAN)
    roof(g)
