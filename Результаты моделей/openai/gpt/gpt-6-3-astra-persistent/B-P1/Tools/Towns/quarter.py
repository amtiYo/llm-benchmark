"""Old island quarter. Shared plot contracts, hand-painted wood and tableware."""
from homes import *
from deco import (annulus, cylinder, line, circular, edge, ribbon, volume, rounded,
                  rounded_outline, mirror, station)
from aerostyle import disc
from operations import trace,ring
from arcades import cloth

PLOTS={'post':[11,14,8.5],'fisher':[9,10,5.5],'bakery':[11,14,7],
       'dress_clinic':[12,16,6.5],'dress_villa':[11,14,7],'dress_cabana':[9,10,5.5]}
PARENTS={'dress_clinic':('clinic',4),'dress_villa':('villa',2),'dress_cabana':('cabana',3)}
REPLACE={'post':'casita','fisher':'cabana','bakery':'villa'}
PLAN={
    'post':((10.478,13.472,(0.,0.)),(( -1.698,-2.65,.188),(2.85,-1.993,.188),(-2.027,2.183,.188),
             (3.077,1.292,3.698),(-4.17,-3.778,3.698))),
    'fisher':((8.265,9.113,(-.094,0.)),((-1.462,-2.116,.185),(2.689,.478,.185),
               (-3.574,2.275,.185),(.604,2.437,.185))),
    'bakery':((10.21,12.88,(-.12,0.)),((-4.196,-4.795,.183),(-1.869,-3.071,.183),
               (3.064,-1.876,.183),(3.321,2.669,.183),(-.291,1.524,.183))),
}
SECTORS=('base','front','back','west','east','roof')
ROLES=('base','wall','wall','wall','wall','roof')
ARCHIVE=plaster('eee2c3')
BISQUE=plaster('d3b993')
FRECKLE=plaster('a08161')
SHELLAC=plaster('af6547')
OCHRE=plaster('ca8e47')
OYSTER=plaster('f1efdf')
MINT=plaster('86b0a3')
TURQUOISE=plaster('327173')
HONEY=timber('bc8556')
RATTAN=timber('bb945e')
BASKET=timber('976741')
COIR=timber('856145')
LAGOON=timber('27636c')
BLUEWOOD=timber('214855')
SEA_GLASS=timber('60938a')
CEDAR=timber('824535')
DUSK=timber('403531')
HARBOR=aged('285d61')
SEAFOAM=aged('699992')
CINNAMON=aged('9e3f31')
SCARLET=aged('ce493d')
GOLDEN=aged('ecac42')
ECRU=aged('e6dec3')
PATINA=aged('765536')
SHELL=aged('d4c8aa')
GUNMETAL=aged('445253')
SLATE=Mat('334445',.773,.059,.0,1,1.16)
BINDER=Mat('506d6e',.653,.019,0.,3,1.18)
CHALK=Mat('ebead6',.846,.023,0.,1,.451)
BOND=Mat('fff0d6',.766,.019,0.,1,.241)
INKPAD=Mat('2d4144',.762,.029,0.,1,.536)
LEATHER=Mat('754a33',.437,.061,0.,3,.812)
SACK=fabric('c3ad81')
MUSLIN=fabric('f1dec0')
COTTON=fabric('dfddca')
TWILL=fabric('487a79')
SUN=fabric('d8824d')
BOTTLE=Mat('3d776c',.187,.421,0.,5)
CHINA=Mat('f3e7c7',.314,.039,0.,5)
NAVY=Mat('345986',.363,.103,0.,5)
MARINA=Mat('2d7a80',.273,.041,0.,5)
TEA=Mat('75512a',.258,.077,0.,5)
COPPER=Mat('bd7248',.392,.654,0.,4,.553)
BRASS=Mat('c6954f',.414,.641,0.,4,.713)
CLOISONNE=Mat('d3aa5e',.38,.438,0.,5)
SHADE=fabric('d9af66')
REEF=lamp('ffbc6c',1.928)
FLOOR2=3.68
RISE=FLOOR2-FLOOR
MISPRINT=Mat('9f5747',.612,.019,0.,3,.849)


def lod(g,n,m,f):
    return n if g.near else m if g.mid else f


def site(g,key,kind,col,base=FRECKLE):
    spec,slots=PLAN[key]
    d,w,(cx,cy)=spec
    g.part('base','base')
    g.solid((cx,cy,-.535),(d,w,1.41))
    with g.frame((cx,cy,0)):
        g.box((0,0,-.541),(d,w,1.398),base,.023,grid=2.74,skip=(NZ,))
        if g.near and kind=='plank':
            n=round(d/.208)
            for i in range(n):
                x=((i+.5)/n-.5)*d
                off=.131*(noise(i,5)-.5)
                for s in BOTH:
                    width=w*.5-s*off*w
                    y=(w-width)*s*.5
                    floor=col.vary(i*2+s,.172)
                    g.face((x,y,FLOOR),(d/n-.006,0,0),(0,width-.004,0),floor,Z,grid=1.179)
                    for k in BOTH:
                        g.face((x+.056*k,y+s*(width*.5-.057),FLOOR+.001),(.012,0,0),(0,.012,0),DUSK,Z)
        elif g.near and kind=='tile':
            nx,ny=round(d/.793),round(w/.793)
            for i,j in product(range(nx),range(ny)):
                x,y=((i+.5)/nx-.5)*d,((j+.5)/ny-.5)*w
                tile=col.vary(i*ny+j,.073)
                g.face((x,y,FLOOR),(d/nx-.007,0,0),(0,w/ny-.007,0),tile,Z)
        else:
            g.face((0,0,FLOOR),(d,0,0),(0,w,0),col,Z,grid=1.337)
        if g.mid:
            for s in BOTH:
                g.box((s*d*.5,0,.086),(.044,w-.04,.084),base.tint(.79),.009)
                g.box((0,s*w*.5,.087),(d-.05,.044,.086),base.tint(.79),.009)
    for p in slots:g.spot(p)


def oval(g,p,rx,ry,z0,z1,m,n=10):
    with g.frame(p):
        start,end=[],[]
        for i in range(n):
            t=tau*i/n
            start.append((rx*cos(t),ry*sin(t),z0))
            end.append((rx*cos(t),ry*sin(t),z1))
        for i in range(n):
            g.poly([start[i-1],start[i],end[i],end[i-1]],m)
        g.poly(start,m,NZ)
        g.poly(end,m,Z)


def scumbled(g,x,y,z,w,h,m,seed=12,n=16):
    """Eroded areas at the foot of a wall. Local -X is the painted face."""
    if not g.near:return
    count=max(1,n)
    for i in range(count):
        q=w/count
        u=y+(i+.237+.528*noise(seed,i,31)-.5*count)*q
        high=z+h*(.194+.127*noise(seed,i,17)+.573*noise(i,seed,91)**2)
        low=z+.033*h*noise(i,seed,83)
        a=q*(.104+.131*noise(i,seed,2))
        g.ink(x,[(u-a,low),(u+a,low),(u+a*.41,high-.056*h),(u-a*.52,high)],m.vary(i+seed,.219))
        if i%3==0:
            g.ink(x-.0009,[(u+a*1.093,high),(u+.143*q,high-.054*h),(u+a*1.338,high+.034*h)],m)


def salt_line(g,x,y,z,w,col,seed=1):
    """Paintbreaks in a thin horizontal strip of coloured enamel."""
    if not g.near:return
    n=max(1,round(w/.317))
    for k in range(n):
        q=w/n
        u=y-.5*w+(k+.5)*q
        v=z+.023*(noise(k,seed,1)-.5)
        width=.044+q*.5*noise(k,seed,3)
        g.sign(x,u,v,width,.005+.022*noise(seed,k,81),col.vary(k,.201))


def timber_board(g,p,size,col,seed=1,solid=False):
    """Planed wood with an end cap and light-exposed corners."""
    g.box(p,size,col,.013,solid=solid)
    if g.near:
        x,y,z=p
        d,w,h=size
        for sign in BOTH:
            v=y+sign*(.5*w-.053)
            if w>.134 and d>.134:
                g.face((x,v,z+.5*h+.002),(d-.046,0,0),(0,.006,0),DUSK,Z)
            if h>.069:
                g.sign(x-.5*d-.002,v,z,.016,h*.478,BRASS)
        if h>.09:
            salt_line(g,x-.5*d-.001,y,z+.5*h-.021,w-.072,ECRU,seed)


def cup(g,p,yaw=0,m=CHINA,r=.051,h=.104,side=1):
    with g.frame(p,yaw=yaw):
        g.revolved(ZERO,(0,0,h),[(0,r*.771),(.086,r*.864),(.936,r),(1.,r*1.04),(.989,r*.846),(.826,r*.846)],
                   [m.tint(.75),m,m,m,m.tint(.718)],10,caps=False)
        cylinder(g,0,0,h*.776,h*.868,r*.884,TEA,10)
        g.loop((0.,side*r*1.054,.517*h),X,r*.737,r*.128,m,9,4)


def crock(g,p,m=CHINA,r=.094,h=.231,seed=1,n=10,stopper=False):
    """Speckled stoneware jar, with an unglazed foot and a rolled lip."""
    with g.frame(p,yaw=seed*31.):
        g.revolved(ZERO,(0.,0.,h),[(0.,.71*r),(.067,.839*r),(.63,r),(.817,.828*r),
                 (.864,.531*r),(.947,.518*r),(.966,.608*r),(1.,.594*r),(.996,.469*r),(.926,.46*r)],
                 [BISQUE,m,m,m,m,m.tint(.746),m,m,m.tint(.443)],n,caps=False)
        cylinder(g,0.,0.,h*.773,h*.947,r*.48,DUSK,n)
        if stopper:
            cylinder(g,0,0,h*.98,h*1.067,r*.52,HONEY,n)


def label(g,x,y,z,w,h,title,body=BOND,mark=INKPAD):
    g.sign(x,y,z,w,h,body)
    g.sign(x-.001,y,z+h*.341,w*.916,h*.046,mark)
    g.sign(x-.001,y,z-h*.341,w*.916,h*.048,mark)
    text(g,x-.002,y,z,title,min(h*.417,w*.813/max(1,len(title))),mark,1.834,3.327)


def reed_mat(g,p,w,d,seed=1,c=TWILL):
    """Striped woven rag mat with a folded selvedge and tasseled ends."""
    if not g.mid:return
    with g.frame(p):
        g.box((0.,0.,.009),(d,w,.017),c,.004)
        if not g.near:return
        for s in BOTH:
            for j,m in enumerate((SACK,COTTON,c.tint(.633),COTTON)):
                y=s*(.5*w-.072-j*.047)
                g.face((0.,y,.021),(d-.041,0,0),(0.,.026,0.),m,Z)
            for i in range(13):
                x=(i/12-.5)*(d-.141)
                y=.5*w*s
                h=.059+.039*noise(seed,i,s)
                g.face((x,y+.5*h*s,.013),(.021,0.,0.),(.027*(noise(i,7,seed)-.5),s*h,-.014),
                       SACK.vary(i),Z)


def lantern(g,x,y,z,col=HARBOR):
    """Wall lantern with a cast brow, visible bulb and fluted ceramic back."""
    with g.frame((x,y,z)):
        g.box((-.038,0,0),(.103,.194,.403),col,.024)
        g.box((-.162,0,.125),(.283,.091,.087),BRASS)
        if not g.mid:return
        if not g.near:
            g.cyl((-.248,0,.119),(-.248,0,-.196),.147,REEF,5,r2=.103)
            return
        g.cyl((-.248,0,.135),(-.248,0,.071),.093,col,12,r2=.204)
        g.cyl((-.248,0,.071),(-.248,0,-.196),.147,REEF,lod(g,10,6,5),r2=.103)
        g.cyl((-.248,0,-.171),(-.248,0,-.217),.119,col,lod(g,10,6,5))
        if g.near:
            for j in range(4):
                t=tau*j/4+.384
                g.beam((-.248+.123*cos(t),.123*sin(t),-.191),
                       (-.248+.158*cos(t),.158*sin(t),.074),.027,.023,BRASS)


def render_wall(g,width,top,holes,t,exterior,interior,base=None,ends=True,low=FLOOR,grid=1.236):
    """Continuous plaster and interior boards with exposed jambs at apertures.

    Collision is the exact wall section. Splitting the stain and base coat
    into layers only on the visible faces keeps window edges inexpensive.
    Adjacent walls meet at a mitre for the two interior shadow strips.
    """
    for j,(a,b,z0,z1) in enumerate(wall_sections(width,top,holes,low)):
        w,h=b-a,z1-z0
        y,z=(a+b)*.5,(z0+z1)*.5
        g.solid((t*.5,y,z),(t,w,h))
        g.face((t,y,z),(0,w,0),(0,0,h),interior,X,grid=grid)
        for side in BOTH:
            v=y+side*w*.5
            g.face((t*.5,v,z),(t,0,0),(0,0,h),exterior.tint(.886),mul(Y,side),grid=1.84)
        if z0>low+.001 or g.mid:
            g.face((t*.5,y,z0),(t,0,0),(0,w,0),interior.tint(.793),NZ)
        if z1<top-.001 or g.mid:
            g.face((t*.5,y,z1),(t,0,0),(0,w,0),exterior.tint(.939),Z)
        bottom=z0
        if base:
            cut=min(z1,base[0])
            if bottom<cut:
                g.face((-.012,y,(bottom+cut)*.5),(0,w,0),(0,0,cut-bottom),base[1],NX,grid=grid)
                if cut<z1 and g.mid:
                    g.face((-.006,y,cut),(.012,0,0),(0,w,0),base[1],Z)
                for side in BOTH:
                    g.face((-.006,y+side*w*.5,(bottom+cut)*.5),(.012,0,0),(0,0,cut-bottom),base[1],mul(Y,side))
                if g.near and w>.612:
                    scumbled(g,-.014,y,bottom+.021,w-.093,(cut-bottom)*.64,base[1].tint(.653),j+4,max(3,round(w*4.)))
                    if cut<z1:
                        g.box((-.021,y,cut),(.057,w-.005,.048),base[1].tint(.883),skip=(X,NY,Y))
                bottom=cut
        if z1>bottom+.001:
            g.face((0,y,(bottom+z1)*.5),(0,w,0),(0,0,z1-bottom),exterior,NX,grid=grid)
        if not g.near:continue
        shrink=0 if ends else .045
        ca=a+(shrink if abs(a+width*.5)<.001 else .0)
        cb=b-(shrink if abs(b-width*.5)<.001 else .0)
        if cb<ca+.013:continue
        if abs(z0-low)<.01:
            g.box((t+.019,(ca+cb)*.5,z0+.064),(.041,cb-ca,.13),interior.tint(.733),skip=(NX,NZ,NY,Y))
        if abs(z1-top)<.01:
            g.box((t+.013,(ca+cb)*.5,z1-.081),(.037,cb-ca,.156),interior.tint(.814),skip=(NX,Z,NY,Y))


def casing(g,hole,t,m,sill,lintel=True,sill_depth=.458):
    """Painted jambs. Keep the bevel where a hand meets a window ledge."""
    y,w,z0,z1=hole
    door=z0<=FLOOR+.01
    if not g.mid:
        g.sign(-.057,y,z1+.088,w+.342,.168,m)
        if not door:g.sign(-.069,y,z0-.081,w+.25,.153,sill)
        return
    if not g.near:
        for s in BOTH:
            v=y+s*(w/2+.065)
            g.sign(-.091,v,(z0+z1)*.5,.126,z1-z0,m)
        g.box((-.06,y,z1+.088),(.148,w+.301,.172),m,skip=(X,))
        if not door:g.box((.055,y,z0-.057),(sill_depth,w+.31,.119),sill,skip=(X,NZ))
        return
    for s in BOTH:
        v=y+s*(w/2+.065)
        g.box((-.033,v,(z0+z1)*.5),(.13,.124,z1-z0-.002),m,skip=(X,NZ,Z))
        if g.near:
            g.box((t+.032,v,(z0+z1)*.5),(.073,.126,z1-z0-.002),m.tint(.911),skip=(NX,NZ,Z))
            g.box((t*.5,v-s*.046,(z0+z1)*.5),(t+.075,.036,z1-z0-.004),m.tint(.816),skip=(mul(Y,s),Z,NZ))
            g.sign(-.1025,v+s*.04,(z0+z1)*.5,.018,z1-z0-.023,m.tint(1.206))
            if door:
                g.box((t+.04,v,z0+.137),(.087,.139,.261),m.tint(.753))
    g.box((-.045,y,z1+.065),(.151,w+.279,.146),m,skip=(X,))
    if g.near:
        g.box((t+.026,y,z1+.064),(.074,w+.263,.132),m.tint(.915),skip=(NX,))
        salt_line(g,-.123,y,z1+.034,w+.176,m.tint(.66),y)
    if lintel:
        g.box((-.081,y,z1+.167),(.264,w+.415,.064),sill,skip=(X,))
    if not door:
        g.box((.055,y,z0-.057),(sill_depth,w+.31,.119),sill,.016)
        if g.near:
            g.box((-.033,y,z0-.142),(.119,w+.195,.07),m,skip=(X,Z))
            salt_line(g,.053-sill_depth*.5,y,z0-.071,w+.271,sill.tint(.7),z1)
    elif g.near:
        g.box((.074,y,FLOOR+.011),(.461,w+.062,.024),sill,.006)


def louvres(g,hole,palette=(LAGOON,SEA_GLASS),span=.477,closed_side=0):
    """Shutters held open at uneven stops. Blades have real depth at street level."""
    y,w,z0,z1=hole
    h=z1-z0
    m,slats=palette
    for sign in BOTH:
        pivot=y+sign*(w*.5+.151)
        if not g.mid:
            g.sign(-.074,pivot+sign*(span*.5-.071),z0+h*.5,span+.142,h,m)
            continue
        angle=87.5 if sign==closed_side else 6.+9.*noise(y,w,sign)
        with g.frame((-.074,pivot,z0),yaw=sign*angle):
            off=sign*span*.5
            g.box((0,off,h*.5),(.051,span,h),m.tint(.635))
            if g.near:
                for u in (-.5,.5):
                    g.box((-.034,off+u*(span-.065),h*.5),(.071,.064,h+.018),m,skip=(X,))
                for z in (.053,h*.5,h-.053):
                    g.box((-.044,off,z),(.061,span-.074,.079),m,skip=(X,Y,NY))
                n=max(1,round((h-.18)/.127))
                for i in range(n):
                    z=.094+(i+.5)*(h-.188)/n
                    g.face((-.046,off,z),(0,span-.091,0),(.049,0,(h-.197)/n-.017),
                           slats.vary(i+sign*.025,.103),NX)
                for z in (.185,h-.185):
                    g.box((-.082,off-sign*(span*.5-.073),z),(.015,.142,.046),DARK,skip=(X,))
            else:
                g.sign(-.034,off,h/2,span-.098,h-.161,slats)


def postcard(g,p,w,h,body=DUSK):
    """A two-colour screen print of the island lighthouse, with hand-cut clouds."""
    if not g.near:return
    with g.frame(p):
        g.box((-.039,0,0),(.076,w,h),body,.019)
        g.sign(-.08,0,0,w-.084,h-.084,BOND)
        w-=.139
        h-=.148
        g.sign(-.082,0,0,w,h,plaster('deb36f'))
        disc(g,-.084,-.217*w,.127*h,.269*h,BOND,26)
        g.sign(-.086,0,-.331*h,w,.336*h,plaster('55878b'))
        for k in range(5):
            y=(k*.116-.365)*w
            g.sign(-.087,y,(-.266-.087*(k%2))*h,.142*w,.024*h,BOND)
        for k in range(6):
            def hill(index):
                return (-.194+.694*index/6)*w,(-.113+.184*sin(1.488+index*.882)+.139*noise(4,index))*h
            a,b=hill(k),hill(k+1)
            g.ink(-.089,[(a[0],-.491*h),(b[0],-.491*h),b,a],INKPAD)
        g.ink(-.091,[(.087*w,-.213*h),(.226*w,-.213*h),(.188*w,.286*h),(.136*w,.286*h)],BOND)
        for k in range(3):
            g.sign(-.093,.16*w,(.234-.123*k)*h,.037*w,.064*h,CINNAMON)
        g.sign(-.094,.157*w,.291*h,.146*w,.041*h,CINNAMON)
        g.sign(-.095,.157*w,.358*h,.081*w,.102*h,INKPAD)
        g.ink(-.097,[(.096*w,.408*h),(.22*w,.408*h),(.154*w,.469*h)],CINNAMON)
