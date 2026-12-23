"""Fixtures and millwork used across different family businesses."""
from shop import *
def wiring(g):
    L=g.piece('Power',material='Equipment',parent='BayB')
    with L.at((-23.,-41.,145.),angles=(0,0,180)):
        L.fixed(O,(19.,42.,58.),STEEL,2.)
        L.box((9.6,0,0),(5.,37.,54.),fade(IVORY,.83),L.pick(1.47,0,0))
        L.skin((12.3,0,7.),31.,31.,'power')
        if L.mid:
            L.box((5.,0.,-48.),(16.,33.,24.),LEAD)
            L.box((12.,0.,-48.),(6.,31.,17.),IVORY)
            for s in (-1,1):
                L.bar((0.,11*s,-48.),(0.,11*s,-107.),2.67,DARK)
                L.bar((0.,8*s,17.),(0.,8*s,147.),1.81,BLACK)
            if L.hi:
                for i in range(-2,3):
                    L.box((13.,5.6*i,-15.),(3.,4.7,7.51),RED if i==2 else DARK,.29)
                    L.box((15.,5.6*i,-14.),(2.,2.71,2.4),IVORY)
                for i in (-1,1):
                    L.box((15.,7.*i,-47.),(2.4,8.,9.1),fade(IVORY,.87),.59,angles=(0,9.,0))
                L.pin((12.1,14,21.),1.2,.92,SCREEN,X,6)
                L.box((-4.,0.,-106.),(17.,31.,13.),STEEL,.71)
                for i in (-1,1):
                    L.disc((4.8,7.*i,-106.),4.17,IVORY,X,8)
                    for d in (-1,1):L.disc((4.97,7.*i+d*1.41,-106.),.56,DARK,X,5)
    L=g.piece('Lights',material='Steel',parent='BayB')
    warm=g.key not in ('Cala','Berto')
    for j,(x,y) in enumerate([(-171.,-448.),(-206.,57.),(-168.,415.)]):
        with L.at((x,y,297.)):
            if warm and g.key in ('Forno','Levante','Sole'):
                length=59 if g.key=='Forno' else 51
                L.collider((0.,0.,-length*.59),(44.,44.,length*1.17))
                if L.mid:L.bar(O,Z*(4.-length),1.27,DARK)
                L.cap(Z*-4.,6.,4.,BLACK)
                shade=L.primary if g.key=='Forno' else L.secondary if g.key=='Sole' else COPPER
                profile=[(-3.1,21.),(0.,21.41),(6.,14.),(11.,6.47),(17.,4.1)] if L.hi else [(0.,21.),(11.,6.)]
                L.lathe(Z*(-length+2.),profile,shade,L.pick(17,9,5),caps=False)
                L.disc(Z*(-length-.31),21.1,LIGHT,-Z,L.pick(17,9,5))
                if L.hi:
                    L.latheRing(Z*(-length),21.3,.77,BRASS,16)
                    L.oval(Z*(-length-1.),(6.7,6.7,6.76),AMBER,8,4)
            else:
                L.fixed((0,0,-12.),(31.,139.,17.),IVORY,2.54)
                L.box((0.,0.,-19.),(26.,127.,7.14),ICELED if not warm else LIGHT,L.pick(1.79,0,0))
                if L.mid:
                    for m in (-1,1):L.bar((m*13.9,-71.,-21.),(m*13.9,71.,-21.),1.67,MID)
                    if L.hi:
                        for yy in spread(-63.,63.,8):L.box((0,yy,-22.),(31.,2.16,4.71),STEEL)
            if L.mid:
                L.box(((-16-x)*.5,0,-1.7),(-16-x,4.67,3.8),MID)
        g.light('Lights',(x,y,204 if warm else 224),422 if j==1 else 381,warm)
    if L.mid:L.box((-20.,0.,291.),(7.,912.,6.),DARK)
    L=g.get('BayB')
    if L.hi:
        with L.at((-15.5,-300.,145.),angles=(0,0,180)):
            L.box(O,(5.,61.,79.),wood(L,.67),1.3)
            L.skin(X*2.7,57.,74.,'cork')
            L.leaflet((2.94,-11.,17.),21.,33.,cut('flyers',.7,1.,126.,249.),-5,pins=True)
            L.leaflet((3.21,11.,7.),20.,37.,cut('flyers',129.,1.,125.,249.),5,pins=True)
            L.leaflet((3.34,-13.,-18.),17.,28.,'mail',1,pins=True)
            L.leaflet((3.22,7.,-21.),24.,17.,'receipt',-7,pins=True)

def drawer(L,x,y,z,w,h,m):
    L.box((x,y,z),(4.1,w,h),m,L.pick(.84,0,0))
    if L.hi:
        h0=z+.21*h
        L.pipe([(x+1.91,y-7,h0),(x+5.,y-7,h0),(x+5.,y+7,h0),(x+1.91,y+7,h0)],
               1.14,ALLOY,5)
    elif L.mid:L.box((x+3.1,y,z+.21*h),(4.,14.,2.71),STEEL)

def cabinet(L,p,w,d,h,yaw,finish,worktop=STONE,special=None,inside=True):
    # Work surfaces are measured to the top of the cap in centimetres.
    with L.at(p,angles=(0,0,yaw)):
        L.collider((0.,0.,h*.5),(d,w,h))
        L.box(Z*(h*.5-2),(d-4.,w-4.,h-6),finish,L.pick(1.6,0,0))
        L.box(Z*(h-2.),(d+1.47,w+2.7,4.01),worktop,L.pick(1.37,0,0))
        if not L.mid:return
        L.box(Z*6.,(d-1.,w,11.),LEAD)
        L.box(Z*(h-7.),(d+.3,w+.46,6.1),L.trim)
        if special=='slats':
            for j in spread(-w*.5+7,w*.5-7,max(2,int(w/L.pick(8,21,71)))):
                L.box((d*.5-1.,j,h*.51),(4.,6.71,h-26.),wood(L,.89))
        if special=='tile':
            L.skin((d*.5,-.4,h*.51),w-6.1,h-22.,LIME.tint(.97))
        if special=='rails':
            for z in [11.,h*.47,h-11.]:L.box((d*.5-1.,0,z),(6.,w,5.91),ALLOY)
        if special=='planks':
            for j in range(5):L.box((d*.5-1.,0,16.+j*(h-31.)*.25),(4.,w-7,(h-31.)*.219),wood(L))
        if special=='drawers':
            for j in spread(-w*.5+36,w*.5-36,max(1,int(round(w/66)))):
                for z in (22.,44.,66.):drawer(L,d*.5,j,z,57.,19.,finish)
        elif special not in (None,'plain','rails'):
            L.sign((d*.5+3,0,h*.53),min(186.,w*.81),min(18.6,w*.08),motto(L),fill=L.primary,edge=2.4)
        if inside:
            n=max(1,int(round((w-10)/61)))
            for j in range(n):
                y=-(w-6)*.5+(j+.5)*(w-6)/n
                with L.at(O,angles=(0,0,180)):
                    drawer(L,d*.5,y,h*.47,(w-6)/n-1,h*.68,fade(finish,.87))
        if L.hi:
            for j in (-1,1):L.box((d*.5-.3,j*(w*.5-2.7),h*.49),(6.,7.,h-14.),fade(finish,.83))
def shelf(L,p,w,d,h,yaw,n,post,panels,stock=False,billboard=False,wall=False):
    with L.at(p,angles=(0,0,yaw)):
        L.collider((0,0,h*.5),(d,w,h))
        if L.far:
            L.box(Z*h*.5,(d,w,h),post)
            if stock:L.skin((d*.5+.15,0,.5*h),w-2,h-9,L.key+'Goods')
            return
        if stock or wall:
            L.box((-d*.5+1,0,h*.5),(3.,w-2.,h-6),panels)
            if stock:L.skin((-d*.5+2.77,0,h*.5),w-5.,h-14.,L.key+'Goods')
        rows=spread(9.,h-4,n+1)
        for z in rows:L.box(Z*z,(d,w,3.76),panels)
        for y in [-w*.5+2,w*.5-2]:
            if wall:
                L.box((0,y,h*.5),(d,5.,h),post)
            else:
                for x in [-d*.5+2,d*.5-2]:L.box((x,y,h*.5),(5.,5.,h),post)
        if L.hi:
            for z in rows:
                L.box((d*.5,0,z),(2.3,w,4.47),post)
                if stock:
                    for q in range(3):L.skin((d*.5+1.31,w*(q-1)*.31,z),14.,4.3,price(L,q))
        if billboard:
            L.sign((d*.5,0,h-4.),w-2,14.,motto(L),fill=L.primary,edge=1.6)
def lamprail(L,p,width,yaw=0):
    with L.at(p,angles=(0,0,yaw)):
        L.box(O,(13.,width,11.),LEAD,L.pick(1.,0,0))
        if L.mid:
            for y in spread(-width*.45,width*.45,max(2,int(width/51))):
                L.box((0,y,-5.7),(8.4,39.,5.4),LIGHT,L.pick(1.3,0,0))

def terminal(L,p,yaw=0):
    with L.at(p,angles=(0,0,yaw)):
        L.collider(Z*14.,(45.,43.,28.))
        L.box(Z*5.,(46.,43.,10.),MID,L.pick(1.46,0,0))
        L.box((-5.,0.,13.),(36.,39.,12.),fade(IVORY,.81),L.pick(2.13,0,0))
        if L.far:return
        L.box((-23.,0.,5.),(2.17,41.,8.),DARK)
        L.pin((-24.4,0.,5.),1.41,1.9,ALLOY,-X,6)
        with L.at((-4.,0.,19.),angles=(0,-16,0)):
            L.box(O,(31.,37.,8.),STEEL,L.pick(1.41,0,0))
            L.skin(Z*4.29,33.,27.,printed('register',.091),Z,X)
        L.box((15.,0.,22.),(12.,37.,17.),LEAD,L.pick(1.14,0,0))
        L.skin((21.24,0.,22.),29.,9.,cut(printed('register',.43),13,11,230,63))
        if L.hi:
            L.box((16.,-11.,26.),(12.,12.,16.),MID,1.11)
            L.box((15.,-11.,34.),(2.7,9.,1.4),RUBBER)
            L.panel([[(15.,-15.,34.),(15.,-7.,34.)],[(14.,-15.,44.),(14.,-7.,44.)],
                     [(9.,-15.,48.),(9.,-7.,48.)],[(3.,-15.,47.),(3.,-7.,47.)]],'receipt',X,PAPER)
            for row in range(4):
                for i in range(6):
                    x=-15.+row*4.11;y=-13+i*5.
                    L.box((x,y,24.4+.298*x),(3.,4.2,2.),RED if row==1 and i==5 else DARK,.26,angles=(0,-16,0))
            L.pipe([(21.,11.,4.),(24.,20.,2.1),(8.,32.,1.47),(-11.,31.,1.41),(-15.,34.,.79)],.68,BLACK,5,samples=10)

def card(L,p,i,yaw=0):
    if not L.hi:return
    with L.at(p,angles=(0,0,yaw)):
        L.box(Z*3.1,(4.,.71,6.2),STEEL)
        with L.at(Z*9.,angles=(0,-14,0)):L.sign(O,16.,8.,price(L,i),X,MID,.51,.5)
def parcel(L,p,dims=(34.,46.,31.),n=0,yaw=0):
    w,d,h=dims
    with L.at(p,angles=(0,0,yaw)):
        L.box(Z*h*.5,dims,fade(CARDBOARD,.86+.084*(n%3)),L.pick(1.33,0,0))
        if L.mid:
            L.skin((w*.5+.17,0.,h*.57),d*.51,h*.64,label(L,n))
            if L.hi:
                L.box((0.,0.,h+.17),(w,6.67,.43),fade(SAND,.94),.09)
                L.box((-w*.5-.1,0.,h-4.1),(.4,6.71,8.19),SAND)
def crate(L,p,w,d,h,yaw=0,style=None,block=False,name=None):
    with L.at(p,angles=(0,0,yaw)):
        if block:L.collider(Z*h*.5,(d,w,h))
        timber=style or wood(L)
        L.box(Z*h*.37,(d-2,w-2,h*.67),fade(timber,.61))
        if L.far:return
        for sign in (-1,1):
            L.box((sign*d*.5,0,h*.5),(1.77,w,h),timber)
            L.box((0,sign*w*.5,h*.5),(d,1.77,h),timber)
            if name:
                L.skin((sign*(d*.5+1.),0,h*.51),w*.68,h*.73,name,X*sign)
            if L.hi:
                for j in (-1,1):
                    L.box((sign*(d*.5-2),j*(w*.5-2),h*.5),(5.,5.31,h+2.),timber)
                for z in [h*.22,h*.79]:
                    L.box((sign*(d*.5+.44),0,z),(2.11,w,3.14),fade(timber,.8))
                L.box((0.,sign*(w*.5+.4),h*.79),(d*.45,1.17,3.71),BLACK)
def bottlelabel(L,r,z,h,key,halfangle=.71,shape=1.):
    a=np.linspace(halfangle,-halfangle,7)
    radii=np.asarray(r,float).reshape(-1)
    if len(radii)<2:radii=np.repeat(radii,2)
    z=np.linspace(z+h*.5,z-h*.5,len(radii))[:,None]
    P=xyz((radii[:,None]+.17)*curve(np.cos(a),shape),
          (radii[:,None]+.17)*curve(np.sin(a),shape),z)
    L.panel(P,key,X)
def jar(L,p,h=22,r=6.7,style=None,n=0,heading=0):
    if L.far:return
    with L.at(p,angles=(0,0,heading)):
        mat=style or L.primary
        if L.hi:
            profile=[(.1,.83*r),(.94,r),(h*.77,r),(h*.86,.81*r),(h*.91,.72*r),(h-.1,.77*r)]
            L.lathe(O,profile,mat,9)
            L.rod(Z*(h-1.),Z*(h+.71),r*.81,L.trim,n=9)
            bottlelabel(L,r,h*.48,h*.56,label(L,n))
        else:L.pin(O,r,h,mat,Z,5)
def stockline(L,p,count,span,h=23,depth=19,choice=0,yaw=0):
    if L.far:return
    with L.at(p,angles=(0,0,yaw)):
        if L.low:
            L.box(Z*.49*h,(depth,span,h*.91),fade(CARDBOARD,.84))
            L.skin((depth*.5+.14,0,h*.49),span,h*.91,cut(L.key+'Goods',0,(choice%3)*169,996,154))
            return
        pitch=span/count
        for j in range(count):
            if count>=6 and (j+2*choice)%11==1:continue
            k=(j//3+choice)%4
            d=depth*L.r.uniform(.91,1.01)
            hi=h*(1+.133*(k%2))*L.r.uniform(.94,1.02)
            y=(j-(count-1)*.5)*pitch
            jacket=[L.primary,L.trim,IVORY,L.secondary][k]
            with L.at((L.r.uniform(-2,1.1),y,0),angles=(0,0,L.r.uniform(-7.,6.))):
                L.box(Z*hi*.5,(d,pitch*.92,hi),jacket)
                L.skin((d*.5+.11,0,hi*.51),pitch*.91,hi*.89,label(L,k))
                if count<11 and k%2==1:L.box(Z*(hi+1.),(d*.67,pitch*.84,2.4),IVORY)

def rack(L,p,w,d,h,yaw=0,n=4):
    shelf(L,p,w,d,h,yaw,n,L.secondary,wood(L),stock=True,billboard=True,wall=True)
    with L.at(p,angles=(0,0,yaw)):
        rows=spread(9.,h-4.,n+1)
        for i,z in enumerate(rows[:-1]):
            stockline(L,(d*.5-11,0,z+2),max(4,int(w/18.)),w-18,(rows[i+1]-z)*.67,17,i)

def tap(L,p,w,d,h,yaw=0):
    cabinet(L,p,w,d,h,yaw,STEEL,STEEL,'drawers',False)
    with L.at(p,angles=(0,0,yaw)):
        if L.mid:
            L.box(Z*(h+.49),(d*.71,w*.64,2.13),LEAD,L.pick(1.04,0,0))
            L.box(Z*(h+1.41),(d*.51,w*.54,1.1),MID)
            L.pipe([(-d*.41,0,h),(-d*.41,0,h+28),(-d*.32,0,h+34),(-d*.12,0,h+34),(-d*.09,0,h+27)],
                   1.91,ALLOY,L.pick(8,5,4),samples=L.pick(11,5,4))
        if L.hi:
            L.disc(Z*(h+2.07),4.4,BLACK,Z,9)
            for j in (-1,1):
                L.cap((-d*.42,9*j,h),3.7,6.,STEEL)
                L.box((-d*.42,9*j,h+6.),(3.41,7.1,3.47),RED if j==1 else CYAN,.94)
