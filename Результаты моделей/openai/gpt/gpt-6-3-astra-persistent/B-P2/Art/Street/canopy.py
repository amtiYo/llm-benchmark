"""Tailored canvas, wrought hanging signs, food counters and sidewalk notices."""
from facade import *

def fabric(L,center,w,depth,bays,curved,style):
    with L.at((18.,center,246.)):
        # Five contemporary canvas cuts and a corrugated galvanized visor.
        p=L.s.primary;q=L.s.secondary
        if L.key=='Berto':
            visor(L,w,depth)
            return
        colors=([p,'e0c290'],[p,'d6ceaa',q,'d6ceaa'],[q,'e5e9d8'],
                [p,q],[p,p,'ae9367',p,p,'e8dec3'],[q,'efdfbf','d9785d','efdfbf'])[L.shop.index]
        low=-13. if curved else -22.
        L.collider((depth*.5,0,low*.5+(19 if curved else 0)),(depth,w,26. if curved else 17.),0,(low-27 if curved else low)/depth)
        L.collider((depth,0,low-10.),(6.,w,22.))
        # Bowed canopy fitted to the upper masonry on the left bay only.
        def curve(t):
            t=v(t)
            if curved:
                a=t*1.35
                return depth*np.sin(a)/sin(1.35),27.+40*(np.cos(a)-1)/(1.-cos(1.35))
            return t*depth,low*t-3.1*np.sin(t*pi)
        def line0(y,t,j):
            x,z=curve(t)
            return xyz(x,y,z)
        n=bays
        material=[awn(c) for c in colors]
        edge=awn('dad2b8')
        for j in range(n):
            col=material[j%len(material)]
            d0,d1=-w*.5+j*w/n,-w*.5+(j+1)*w/n
            count=L.pick(7 if curved else 4,3 if curved else 2,1)
            t=np.linspace(0,1,count+1)
            y=np.linspace(d0,d1,L.pick(4,2,2))
            u,t0=np.meshgrid(y,t)
            pos=line0(u,t0,j)
            if L.hi:
                pos[:,:,2]-=np.sin(pi*(u-d0)/(d1-d0))*(1.16+.11*np.sin(t0*tau*2.7))
                pos[:,:,2]+=np.sin(u*1.1+t0*.5)*.24
            L.panel(pos,col,Z,fade(col,.94) if L.mid else None)
            # Deep bound scallop and a pale stitched edge under the valance.
            x0,z0=curve(1.)
            y=np.linspace(d0,d1,L.pick(9,4,2))
            arc=np.sin(pi*(y-d0)/(d1-d0))
            top=xyz(x0,y,z0)
            h=17.+(6.11 if style else 2.71)*arc
            base=xyz(x0+arc*1.34+.42,y,z0-h)
            L.panel([top,base],fade(col,.89),X,fade(col,.89) if L.mid else None)
            if L.hi:
                L.panel([base+Z*2+X*.17,base+X*.17],edge,X)
                seam=line0(d0,t,j)
                L.panel([seam+Z*.16,seam+Z*.16+Y*.6],fade(col,1.29),Z)
            if j in (0,n-1) and L.mid:
                d=d0 if j==0 else d1
                side=line0(d,t,j)
                L.face([*side,v([0.,d,z0-1])],col,Y*np.sign(d))
        if L.mid:
            L.box((2.,0,27. if curved else 1.),(11.,w+5.,13.),STEEL,L.pick(2.44,0,0))
            L.bar((depth-1,-w*.5-5,low-2.),(depth-1,w*.5+5,low-2.),2.77,MID,True)
            for s in [-1,1]:
                y=s*(w*.5-7.)
                L.beam((0,y,-27.),(depth,y,low-1),3.7,3.8,ALLOY)
                L.box((1.,y,-9.),(9.4,8.2,54.),MID)
                if L.hi:
                    L.beam((0,y,-39),(depth*.54,y,low*.5-13.),4.7,2.1,STEEL)
                    L.pin((depth,y-6,low),3.21,11.3,STEEL,Y,8)

def visor(L,w,depth):
    z0=4.;z1=-19.
    L.collider((depth*.5,0,(z1+z0)*.5),(depth,w,13.),0,(z1-z0)/depth)
    L.collider((depth,0,z1-8),(9.,w,17.))
    m=max(1,int(round(w/11.2)))
    y=np.linspace(-w*.5,w*.5,m*4+1) if L.hi else v([-w*.5,w*.5])
    z=2.14*np.cos(2*pi*y/(w/m)) if L.hi else np.zeros(len(y))
    L.panel([xyz(0,y,z+z0),xyz(depth,y,z+z1)],TARNISH,Z,fade(TARNISH,.77))
    L.box((depth,0,-23.),(11.,w,16.),L.secondary)
    if L.mid:
        for i in range(-int(w/54.)+1,int(w/54.)):
            if i%2==0:L.box((depth+6.,27.*i,-23.),(.8,17.,16.),LEAD)
        for y in spread(-w*.5+9.,w*.5-9.,2 if w<390 else 3):
            L.beam((3,y,0),(depth,y,z1-3),7.1,8.7,LEAD)
            L.beam((4,y,-48),(depth*.84,y,z1-5),5.4,4.7,MID)
            L.box((1.,y,-23),(7.,11.,61.),MID)
            if L.hi:
                for z in [0,-19,-41]:L.pin((5.,y,z),2.3,3.1,ALLOY,X,6)

def title(g):
    L=g.piece('Marquee',material='Steel',parent='BayC',front=True)
    y=340.
    h=[63,61,66,61,57,62][g.index]
    w=[574,619,609,629,634,611][g.index]
    z=273.
    L.collider((26,y,z),(25,w+14,h+14))
    L.sign((26,y,z),w,h,'Title',X,L.primary if g.index!=3 else LEAD,18.,4.7,
           .16 if g.index==5 else .047,fasten=True)
    if L.mid:
        set0=BRASS if g.index in (0,4) else ALLOY
        for sign in (-1,1):
            L.box((26,y,z+sign*(h*.5+3.1)),(28.,w+18.,6.1),set0,L.pick(1.21,0,0))
        if L.hi:
            for yy in spread(y-w*.5+18,y+w*.5-18,5):
                L.box((19.,yy,z),(11.,11.,h+15),MID)
                if g.index in (0,2,4):
                    L.pipe([(24.,yy,z+h*.5),(39.,yy,312.),(71.,yy,310.),(73.,yy,302.)],1.67,DARK,6,samples=6)
                    L.lathe((73.,yy,297.),[(0,10.),(2.,11.),(6.,5.46),(9.,3.1)],L.primary,9)
                    L.disc((73.,yy,296.59),9.,AMBER,-Z,9)
            if g.index in (1,5):
                L.box((37.,340.,z-h*.5-2),(9.,w-6,5.),IVORY)
                L.box((40.,340.,z-h*.5-4.),(5.,w-6,3.),LIGHT)
    # Smaller identification plate on the opposite window.
    L=g.get('BayA')
    y=-510.
    if g.index in (0,4):
        L.sign((24.,y,268.),232.,27.,motto(L),fill=L.primary,edge=3)
    elif g.index in (1,3):
        L.sign((22.,y,267.),251.,32.,motto(L),fill=LEAD,edge=5)
    else:
        L.sign((24.,y,271.),231.,24.,motto(L),fill=L.secondary,edge=3)
def blade(g):
    L=g.piece('Badge',material='Steel',parent='BayA',front=True)
    p=(0.,-356.,0.)
    with L.at(p):
        z=240.
        c=(93.,0.,z)
        L.collider(c,(85.,13.,81.))
        L.collider((67.,0.,293.),(111.,7.,11.))
        if g.index in (3,4):
            L.sign(c,73.,68.,'Icon',Y,L.trim,13.,4.,.054,True,True)
        else:
            L.rod((93.,-6.,z),(93.,6.,z),41.,L.trim,L.pick(24,12,8),False)
            for s in (-1,1):
                L.disc((93.,s*6.14,z),41.,printed(g.key+'Icon',.063),Y*s,L.pick(30,14,9))
                if L.hi:L.latheRing((93.,s*6.37,z),40.1,1.79,BRASS,24,Y*s)
        L.box((71.,0.,294.),(118.,8.,8.),DARK)
        for x in [71.,113.]:
            L.box((x,0.,281.),(4.41,4.41,27.51),LEAD)
        if L.mid:
            L.box((18.,0.,265.),(11.,14.,88.),LEAD)
            L.beam((18,0,235),(58.,0.,293.),5.,6.,DARK)
            for x in [71.,113.]:
                L.box((x,0.,289.),(11.,11.,5.41),L.trim)
            if L.hi:
                L.oval((134.,0.,294.),(8.,6.41,6.41),BRASS,9,5)
                for s in (-1,1):
                    L.pin((28.,s*4.,274.),2.61,4.7,ALLOY,s*Y,6)
                if L.key in ('Forno','Levante'):
                    a=np.linspace(0,tau*1.12,18)
                    rad=14.-a*1.37
                    L.pipe(xyz(58.-rad*np.sin(a),0,279.+rad*np.cos(a)),1.71,LEAD,5)
def shapes(g):
    if g.index==0:return [(-510.,275.,127.,11,False,True),(340.,628.,161.,27,False,True)]
    if g.index==1:return [(-510.,278.,147.,13,False,False),(170.,289.,107.,13,False,True),(510.,296.,149.,13,False,True)]
    if g.index==2:return [(-510.,272.,113.,9,True,True),(340.,619.,167.,21,False,True)]
    if g.index==3:return [(340.,625.,149.,11,False,False)]
    if g.index==4:return [(-510.,276.,119.,13,False,False),(340.,642.,131.,29,False,False)]
    return [(-510.,274.,133.,13,True,True),(337.,633.,166.,23,False,True)]
def shelter(g):
    title(g)
    blade(g)
    for i,vals in enumerate(shapes(g)):
        L=g.piece('Shade'+str(i),material='Steel',parent='BayA' if vals[0]<0 else ('BayD' if vals[0]>399 else 'BayC'),front=True)
        fabric(L,*vals)

def streetboard(g):
    L=g.piece('Notice',front=True)
    a=[-17,21,31,-16,-21,14][g.index]
    y=[12,155,-35,117,11,-21][g.index]
    b=68.
    with L.at((72.,y,-13.),angles=(0.,0.,a)):
        L.collider((0.,0.,51.),(47.,67.,104.))
        for s in [1,-1]:
            with L.at((9.3*s,0.,59.),angles=(0,-12*s,0)):
                L.sign(O,52.,65.,'Board',X*s,wood(L,.71),6.,5.4)
                if L.far:
                    for side in (-1,1):
                        L.box((0.,side*29.,-42.),(7.,6.67,33.),wood(L,.77))
                if L.mid:
                    for side in (-1,1):
                        L.box((0.,side*29.,-6.),(7.,6.67,104.),wood(L,.77),L.pick(1.,0,0))
                        if L.hi:L.box((0.,side*29.,-56.),(8.7,7.77,11.),MID)
                    if L.hi:L.box((0.,0.,32.),(9.,66.,5.),BRASS)
        if L.mid:
            L.bar((0,-34.,100.),(0,34.,100.),3.8,STEEL,True)
            for s in [-1.,1.]:L.bar((-18.,31.*s,28.),(18.,31.*s,28.),1.46,LEAD)

def exterior(g):
    facade(g)
    shelter(g)
    streetboard(g)
