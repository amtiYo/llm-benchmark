"""Original coastal compact hatch and stripped, fire-damaged shell.
Shoulder line, windshield, wheel arches and cabin all share the same profiles
so the body remains watertight when the front panel is crumpled.
"""
from workshop import *
from scipy.interpolate import PchipInterpolator

def spline(data):
    a=v(data)
    return PchipInterpolator(a[:,0],a[:,1],extrapolate=True)
WIDTH=spline([(-208,67),(-204,77.04),(-191,84.36),(-169,86.74),(-125,88.43),
              (-66,87.71),(0,87.12),(61,87.37),(130,89.07),(169,87.78),(188,84.61),(202,77.52),(208,67.21)])
BELT=spline([(-208,83),(-193,89.46),(-163,91.73),(-83,91.63),(-11,88.39),
             (73,86.61),(118,85.44),(150,82.48),(177,79.18),(198,74.53),(208,69.31)])
SILL=spline([(-208,22.64),(-180,18.13),(-103,16.36),(70,16.71),(162,17.42),(208,21.98)])
ROOF_X0=-128.82;ROOF_X1=42.61
BASE_X0=-190.11;BASE_X1=100.34
WHEELS=[-127.61,130.56]
def bounds(x):return WIDTH(x)-5.67
def railheight(x):return BELT(x)+3.14

def side(x,vv,sign=1,flare=0):
    """The side skin, from wheel opening up to the shoulder crease."""
    x=np.array(x);vv=np.array(vv)
    arc=np.minimum(np.abs(x-WHEELS[0]),np.abs(x-WHEELS[1]))
    z0=SILL(x)
    wheel=arc<36.33
    start=np.where(wheel,32.17+np.sqrt(np.maximum(0,36.31**2-arc**2)),z0)
    lip=np.where(wheel,1,0)
    spread=np.interp(vv,[0,.06,.22,.71,.88,.935,1],[-3.72,-.63,.18,.45,0,-1.34,-5.67])
    offset=np.interp(vv,[0,.06,.28,1],[2.26,2.38,.83,0])
    y=WIDTH(x)+spread+lip*offset+flare
    z=mix(start,BELT(x)+3.14,vv)
    return np.stack(np.broadcast_arrays(x,y*sign,z),axis=-1)

def sideAt(x,z,sign,more=0):
    a=side(x,0,sign);b=side(x,1,sign)
    u=cl((z-a[...,2])/(b[...,2]-a[...,2]))
    return side(x,u,sign,more)

def end(x,lat,t):
    edge=side(x,t,1)
    ext=1-lat**2
    sign=1 if x>0 else -1
    front=x+sign*ext*(3.92-.21*np.cos(5.1*t))
    return np.stack(np.broadcast_arrays(front,lat*edge[...,1],edge[...,2]+3.11*ext*t**4),axis=-1)
def endAt(sign,y,z,offset=0):
    x=208*sign
    q=sideAt(x,z,1)
    lat=y/q[...,1]
    t=(z-SILL(x))/(railheight(x)-SILL(x))
    return np.stack(np.broadcast_arrays(x+sign*((1-lat**2)*(3.92-.21*np.cos(5.1*t))+offset),y,z),axis=-1)

def roof(x,t):
    phase=(x-ROOF_X0)/(ROOF_X1-ROOF_X0)
    swell=np.sin(phase*pi)
    xc=x+(13.84*phase-6.92)*(1-t**2)
    y=(64.93+2.49*swell)*t
    z=136.68+3.21*swell+5.06*(1-t*t)
    return np.stack(np.broadcast_arrays(xc,y,z),axis=-1)
def dash(x,t):
    sign=1 if firstval(x)>0 else -1
    extra=sign*(1-t*t)*(9.16 if sign>0 else 4.68)
    return np.stack(np.broadcast_arrays(x+extra,t*bounds(x),railheight(x)+3.36*(1-t*t)),axis=-1)
def firstval(x):return float(np.asarray(x).reshape(-1)[0])
def window(x0,x1,u,t,sign):
    base=mix(x0[0],x0[1],u)
    top=mix(x1[0],x1[1],u)
    rail=np.stack(np.broadcast_arrays(base,bounds(base)*sign,railheight(base)),axis=-1)
    ridge=roof(top,sign)
    return rail+(ridge-rail)*v(t)[...,None]+(np.sin(pi*t)*1.69)[...,None]*Y*sign
def glazing(sign,u,t):
    x1=ROOF_X1 if sign>0 else ROOF_X0
    x0=BASE_X1 if sign>0 else BASE_X0
    corners=dash(x0,u)
    ridge=roof(x1,u)
    return corners+(ridge-corners)*v(t)[...,None]+np.sin(pi*t)[...,None]*(1.69*Y*u[...,None]+2.46*X*sign+1.42*Z)
def lid(sign,t,u):
    x1=BASE_X1 if sign==1 else BASE_X0
    start=dash(x1,u)
    stop=end(208*sign,u,np.ones_like(u))
    x0=mix(x1,208*sign,t)
    contour=mix(start[...,0],stop[...,0],t)
    y=bounds(x0)*u
    z=railheight(x0)+(1-u*u)*mix(3.36,3.11,t)
    if sign>0:
        z+=np.sin(t*pi)*(.4*np.cos(5*u)+1.31+2.18*np.exp(-((np.abs(u)-.74)/.11)**2))*(1-u*u)
    return np.stack([contour,y,z],axis=-1)

class Auto:
    def __init__(self,L):
        self.L=L
        self.wreck=L.name=='KitWreck'
        self.skin=Burn if self.wreck else paint('73898d',.36,.41,.42)
        self.trim=Burn if self.wreck else Gasket
        self.shade=Burn if self.wreck else paint('798683',.51,.35,.67)
        self.dark=paint('31332e',.86,.23) if self.wreck else Iron
        self.glass=fade(Window,.9)
        self.n=L.pick(15,7,5)
        self.path=[]
    def sides(self):
        L=self.L
        # The arch cut follows both tires, with a returned lip into each well.
        path=[-208,-204,-192]
        for j,cx in enumerate(WHEELS):
            if L.hi:path.append(cx-38.76)
            path.append(cx-36.68)
            path.extend(cx+36.31*np.sin(np.linspace(-pi/2,pi/2,L.pick(13,8,6))))
            path.append(cx+36.68)
            if L.hi:path.append(cx+38.76)
            if j==0:path.extend([-72,-34,0,42,76] if L.hi else [-14])
        path.extend([191,202,208])
        if L.far:path=[-208,*[x for x in path if any(abs(x-c)<36.89 for c in WHEELS)],195,208]
        path=self.path=v(sorted(set(path+[BASE_X0,BASE_X1])))
        q=v([0,.06,.22,.71,.88,.935,1] if L.hi else [0,.73,.92,1] if L.mid else [0,.74,1])
        x,t=np.meshgrid(path,q)
        for sign in (-1,1):
            P=side(x,t,sign)
            uv=np.stack([.5+sign*x/420,1-P[...,2]/104],axis=-1)
            L.grid(P,self.skin,uv=uv,flip=sign>0,shade=.71+.29*soft(t*1.6))
            inset=P[0]*v((1,0,1))+Y*sign*63
            L.grid(np.stack([P[0],inset]),Obsidian,flip=sign<0)
            wall=inset.copy();wall[:,2]=75
            L.grid(np.stack([inset,wall]),Obsidian,flip=sign>0)
            for cx in WHEELS:
                arcpath=np.linspace(-pi/2,pi/2,L.pick(13,8,6))
                profile=side(cx+36.31*np.sin(arcpath),.023,sign,.31)
                if L.hi:L.pipe(profile,.73,self.trim,5,caps=False)
            if L.mid:
                # Rear quarter, B-pillar and front door panel gaps.
                for path2 in [[(85,89),(86,72),(86,61),(84.6,41),(80,20)],
                              [(-13,91),(-15,73),(-16,52),(-15.1,24)],
                              [(-117.4,95),(-110,78),(-97.9,69.71),(-86.41,47.26),(-82.2,21)]]:
                    q0=sideAt(*v(path2).T,sign,.13)
                    if L.hi:L.pipe(q0,.39,Gasket,sides=3,caps=False)
                # Lower rub strip and the small radius at the sill.
                a=np.linspace(-87.46,89.41,L.pick(7,4,3))
                q0=sideAt(a,np.full_like(a,35.88),sign,.34)
                L.strip(q0,3.07,self.trim,cross=Z,flip=sign>0)
                q1=sideAt(a,np.full_like(a,21.53),sign,.55)
                L.strip(q1,3.73,self.shade,cross=Z,flip=sign>0)
            if L.hi:
                for x0 in (-89.4,-1.31):
                    center=sideAt(x0,float(BELT(x0)-11.73),sign,.32)
                    L.disc(center,8.35,fade(self.dark,.81),sign*Y,sides=12,ry=2.7)
                    L.box(center+sign*Y*.71+Z*.46,(14.82,2.66,2.81),self.trim if self.wreck else self.shade,.72)
                    if not self.wreck:L.disc(center+sign*Y*2.08-X*5.7,.67,Pewter,sign*Y,7)
                if not self.wreck:
                    # Side mirrors, including mirror backs on the driver side.
                    pos=sideAt(78,87,sign)
                    L.beam(pos+Z*2,pos+Y*sign*8+Z*7,4.32,6.51,Gasket)
                    m=pos+Y*sign*11.44+Z*8.34
                    L.oval(m,(4.95,9.42,5.73),self.skin,n=10,k=6,shape=.7,R=rot(0,0,-sign*12))
                    L.disc(m-X*4.48,7.36,Window,-X,11,ry=4.2)
                if sign==1:
                    q2=np.linspace(0,tau,13)
                    ring=sideAt(-164+6.46*np.cos(q2),76.13+6.42*np.sin(q2),sign,.51)
                    L.pipe(ring,.39,self.trim,3,caps=False)
        L.box((0,0,27.54),(391,121,19.96),Obsidian)
    def ends(self):
        L=self.L
        for sign in (-1,1):
            lat,t=np.meshgrid(np.linspace(-1,1,self.n),v([0,.06,.22,.71,.88,.935,1] if L.hi else [0,.73,.92,1] if L.mid else [0,.74,1]))
            p=end(sign*208,lat,t)
            uv=np.stack([.5-.5*lat*sign,1-t],axis=-1)
            L.grid(p,self.skin,uv=uv,flip=sign<0,shade=.72+.28*soft(t*2.1))
            # Use identical stations along both boundaries of each panel,
            # including the fender lip. Imperceptible gaps otherwise appear
            # after crumpling or when viewing from low grazing angles.
            origin=BASE_X1 if sign>0 else BASE_X0
            tx=(self.path-origin)/(208*sign-origin)
            tx=np.sort(tx[tx>=0])
            tc,uc=np.meshgrid(tx,np.linspace(-1,1,self.n))
            P=lid(sign,tc,uc)
            L.grid(P,self.skin,flip=sign<0)
            if L.hi:
                for v0 in (-.79,.79):
                    pt=lid(sign,tx,np.full_like(tx,v0))+Z*.16
                    L.pipe(pt,.32,self.trim,3,caps=False)
                L.pipe(P[:,0]+Z*.19,.39,self.trim,4,caps=False)
            # Wraparound front and rear bumpers follow the end curvature.
            for lo,hi,c in ([(21,26,self.dark),(39,45,self.shade)] if L.mid else [(21,26,self.dark)]):
                y,z=np.meshgrid(np.linspace(-64,64,self.n),[lo,hi])
                if sign==-1:z+=3
                pts=endAt(sign,y,z,.91)
                L.grid(pts,c,flip=sign<0)
            if not self.wreck:
                pz=47.54 if sign==1 else 58.74
                if L.mid:L.box((sign*212.53,0,pz),(1.88,52.3,13.43),Gasket,L.pick(.46,0,0))
                L.rect((sign*213.53,0,pz),50.86,12.41,'license',X*sign)
            else:
                L.rect((sign*212.51,0,51.58),44.71,12.21,fade(Burn,.74),X*sign)
            if sign==1:
                for y0,z0,w,h,c in [(0,62,55.48,15.77,'grille'),(0,32.64,76.4,9.91,'grate')]:
                    y,z=np.meshgrid(np.linspace(y0+w*.5,y0-w*.5,self.n),[z0+h*.5,z0-h*.5])
                    P=endAt(1,y,z,.67)
                    L.grid(P,Obsidian if self.wreck else c)
                    if L.hi:
                        L.pipe(P[0],.47,self.trim,4,caps=False)
                        L.pipe(P[1],.71,self.trim,4,caps=False)
            for s in (-1,1):
                # Blended angular headlamp apertures run into the front wing.
                if sign==1:
                    q0=[(29.33,68.52),(38.11,69.76),(53.72,70.44),(62.79,70.02),(68.81,68.44)]
                    q1=[(33.59,54.64),(38.26,53.01),(53.16,52.23),(64.32,53.36),(68.73,57.82)]
                else:
                    q0=[(34.15,81.89),(39.11,83.37),(56.4,83.37),(64.1,81.26),(69.61,76.13)]
                    q1=[(38.1,57.73),(46.84,56.21),(57.35,57.41),(65.55,59.42),(68.4,62.76)]
                pts=np.stack([v(q0),v(q1)])
                if L.far:pts=pts[:,::2]
                P=endAt(sign,pts[...,0]*s,pts[...,1],.71)
                P[:,-1,0]-=sign*3.1
                lens=orig('headlight' if sign==1 else 'taillight',.3,.28,.21)
                L.grid(P,Obsidian if self.wreck else lens,flip=sign==s)
                if L.hi:
                    edge=np.concatenate([P[0],P[-1,::-1]])
                    L.pipe(edge,.71,self.trim,sides=L.pick(5,3,3),closed=True)
                    if sign==1:
                        L.disc(endAt(1,51*s,33.11,.86),5.41,self.trim,X,8,ry=4.7)
                        L.disc(endAt(1,51*s,33.11,1.04),3.29,Burn if self.wreck else Glass,X,8)
                if L.hi:
                    # The indicator lens rolls continuously into the wing.
                    x0=186*sign;z0=60.11 if sign==1 else 68.71
                    for j,mat in enumerate((self.trim,Burn if self.wreck else (Amb if sign==1 else Red))):
                        x,z=np.meshgrid(x0+v([-6+j,0,6-j]),z0+v([-3.37+j,3.37-j]))
                        pts=sideAt(x,z,s,.81+j*.24)
                        L.grid(pts,mat,flip=s>0)
            if sign<0 and L.hi:
                L.rod((-181,51,19.47),(-213,51,19.47),4.06,Iron,9)
                L.disc((-213.07,51,19.47),3.39,Black,-X,8)
                L.box((-212.1,0,74.16),(3.22,33.27,4.31),self.trim,L.pick(.7,0,0))
                for s in (-1,1):
                    pts=endAt(-1,v([34.39,33.7,31.89,32.31,33.71])*s,v([84.11,77.57,62.4,53.01,47.13]),.71)
                    L.pipe(pts,.47,Gasket,4,caps=False)
                L.pipe(endAt(-1,np.linspace(-34,34,11),47.14,.66),.51,Gasket,4,caps=False)
                if not self.wreck:
                    L.disc((-212.43,0,81.29),3.72,Iron,-X,10)
                    L.latheRing((-212.69,0,81.29),3.41,.42,Bolt,10,-X)
                    L.box((-135.49,0,140.58),(2.75,43.56,2.38),Red,.32)
    def cabin(self):
        L=self.L
        x,t=np.meshgrid(np.linspace(ROOF_X0,ROOF_X1,L.pick(11,6,3)),np.linspace(-1,1,self.n))
        P=roof(x,t)
        L.grid(P,self.skin)
        if self.wreck and L.mid:
            L.grid(P-Z*2.21,self.dark,flip=True)
        for sign in (-1,1):
            # Windscreen and tailgate window with separate ceramic border.
            q=np.linspace(-1,1,self.n)
            r=np.linspace(0,1,L.pick(7,3,2))
            u,t=np.meshgrid(q,r)
            panel=glazing(sign,u,t)
            if not self.wreck or not L.mid:
                texture=fade(self.glass,.52) if self.wreck else self.glass
                uv=np.stack([.5-u*sign*.5,1-t],axis=-1)
                L.grid(panel,texture,uv=uv,flip=sign<0)
            if L.hi or self.wreck and L.mid:
                for i,path in enumerate((panel[0],panel[-1])):
                    L.pipe(path,2.04 if i==0 else 1.78,self.trim,L.pick(5,3,3),caps=False)
            if L.hi and not self.wreck:
                count=2 if sign>0 else 1
                for j in range(count):
                    k=j-.68 if sign>0 else -.26
                    u1=np.array([k,k+.28,k+.57])
                    pts=glazing(sign,u1,np.array([.036,.1,.132]))+X*.41*sign+Z*.49
                    L.pipe(pts,.74,Obsidian,5,caps=False)
                    L.pipe(pts[1:]+Z*.64,.91,Gasket,5,caps=False)
                if sign<0:
                    u1=np.linspace(-.88,.88,7)
                    for i in range(5):
                        pts=glazing(sign,u1,np.full_like(u1,.23+i*.11))-X*.43
                        L.pipe(pts,.085,Primer,3,caps=False)
        # Side windows bounded by A/B/C pillars.
        stations=[(BASE_X0,ROOF_X0),(-126,-111.1),(-14.11,-19.2),(BASE_X1,ROOF_X1)]
        for sign in (-1,1):
            for j in range(3):
                x0=stations[j][0],stations[j+1][0]
                x1=stations[j][1],stations[j+1][1]
                width=L.pick(7,3,2)
                u,t=np.meshgrid(np.linspace(0,1,width),np.linspace(0,1,L.pick(6,3,2)))
                P=window(x0,x1,u,t,sign)
                if not self.wreck or not L.mid:
                    uv=np.stack([.5+sign*(P[...,0]+30)/302,1-t],axis=-1)
                    L.grid(P,Obsidian if self.wreck else fade(self.glass,.92),uv=uv,flip=sign>0)
                if L.hi:L.pipe(P[0],1.14,self.trim,5,caps=False)
                if L.hi and not self.wreck:
                    l,r=[(.13,.96),(.04,.96),(.04,.963)][j]
                    for p0,p1 in [(0,l),(r,1)]:
                        ui,ti=np.meshgrid([p0,p1],np.linspace(0,1,5))
                        band=window(x0,x1,ui,ti,sign)+Y*sign*.23
                        L.grid(band,Gasket,flip=sign>0)
            for j,(x0,x1) in enumerate(stations):
                bottom=v([x0,sign*bounds(x0),railheight(x0)])
                top=roof(x1,sign)
                q=np.linspace(0,1,L.pick(6,3,2))
                pts=bottom+(top-bottom)*q[:,None]+(1.69*np.sin(q*pi))[:,None]*sign*Y
                if j==0 or j==3:
                    # Metal A and C posts remain visible after glazing burns away.
                    L.pipe(pts,4.58 if j==0 else 3.66,self.skin,sides=L.pick(8,5,4),caps=L.hi)
                elif L.mid:
                    L.pipe(pts,2.41 if j==2 else 1.89,self.trim,sides=L.pick(6,4,3),caps=False)
                else:L.strip(pts+Y*sign*.77,4.81,self.trim,X,flip=sign<0)
            # Roof gutter and door strip.
            q=np.linspace(ROOF_X0,ROOF_X1,L.pick(10,6,3))
            if L.mid:L.pipe(roof(q,sign),2.21,self.skin,L.pick(5,3,3),caps=False)
        if self.wreck and L.mid:self.inside()
        if L.hi and not self.wreck:
            L.pin((-104,0,142.8),3.14,3.62,Gasket,Z,8)
            L.rod((-104,0,146.16),(-120,0,159.11),.47,Iron,5)
    def inside(self):
        L=self.L
        L.box((0,0,41.46),(311,147,10.26),Obsidian)
        if not L.hi:
            L.box((84,0,76.41),(44.26,152,21.41),fade(Burn,.49))
            L.box((-122,0,76.89),(62.72,147,15.19),self.dark)
            for sign in (-1,1):
                L.box((0,sign*79,58.4),(302,8.74,58.5),Obsidian)
                for row in (0,-72):
                    L.box((-12+row,sign*36,81),(13,42,59),fade(Burn,.71),angles=(0,-12,0))
            return
        L.box((84,0,76.41),(44.26,152,21.41),fade(Burn,.49),2.3)
        L.box((-122,0,76.89),(62.72,147,15.19),self.dark,3.86)
        for sign in (-1,1):
            L.box((0,sign*79,58.4),(302,8.74,58.5),Obsidian)
            for row in (0,-72):
                L.box((12+row,sign*36,55.18),(49,49,14.53),Gasket,4.61)
                L.box((-12+row,sign*36,77.68),(11.91,46.19,54.21),fade(Burn,.79),3.94,angles=(0,-12,0))
                L.box((-19+row,sign*36,110.17),(11.49,26.38,15.71),self.dark,2.41,angles=(0,-12,0))
        L.rod((83,-38,76.1),(50,-38,93.43),3.1,Gasket,7)
        L.latheRing((52,-38,92.01),17.64,1.66,Iron,n=L.pick(16,8,6),axis=unit([1,0,-.52]))
        L.rod((52,-55.4,92.1),(52,-20.4,92.1),1.36,Gasket,5)
    def wheels(self):
        L=self.L
        for cx in WHEELS:
            for sign in (-1,1):
                if not self.wreck:
                    L.tire((cx,75.61*sign,31.76),31.74,19.84,Y*sign,Steel,profile=L.hi)
                else:
                    p=v((cx,sign*74.81,31.91))
                    P=[(-8.9,21.87),(-6.31,23.72),(6.31,23.72),(8.91,21.87)] if L.hi else [(-8.9,22.5),(8.9,22.5)]
                    L.lathe(p,P,Burn,n=L.pick(16,10,7),axis=sign*Y)
                    outer=p+sign*Y*9
                    L.disc(outer,18.24,Iron,Y*sign,L.pick(14,9,7))
                    if L.hi:
                        L.pin(outer,6.72,1.31,Pewter,Y*sign,8)
                        for a in np.linspace(0,tau,L.pick(8,5,4),endpoint=False):
                            d=X*cos(a)+Z*sin(a)
                            L.disc(outer+d*12.7+sign*Y*.13,3.2,Black,Y*sign,6)
    def damage(self):
        if not self.wreck:return
        # A continuous displacement field deforms all adjacent panels, trim
        # and lamp bezels together. Transport normals by the local Jacobian.
        def crush(P):
            x,y,z=P.T
            w=soft((x-136)/83)
            high=soft((z-46)/22)
            crumple=soft((x-108)/70)*high
            lateral=np.sin(y*.066+x*.052)
            z0=z-8.5
            z0+=crumple*(8.1*lateral+7.61*np.cos(x*.17+y*.022)-5.4)
            z0-=soft((z-108)/25)*np.exp(-((x+87)/54)**2-((y-28)/71)**2)*17.26
            z0-=w*(1-high)*soft((y+61)/94)*11
            x0=x-w*(14.2+5.8*np.cos(y*.11+z*.06))
            y0=y+3.39*w*np.sin(x*.17+z*.08)
            y0+=2.63*np.exp(-((x-12)/32)**2)*soft((y-62)/18)*np.sin(z*.11)
            return np.c_[x0,y0,z0]
        for rec in self.L.records:
            p=rec['pos'].astype(np.float64)
            q=crush(p)
            a,b,c=[(crush(p+axis*.02)-q)/.02 for axis in (X,Y,Z)]
            n=rec['normal']
            rec['normal']=unit(np.cross(b,c)*n[:,0:1]+np.cross(c,a)*n[:,1:2]+np.cross(a,b)*n[:,2:3])
            rec['pos']=q
    def build(self):
        self.L.radius=21;self.L.strength=.35
        self.sides();self.ends();self.cabin();self.wheels();self.damage()

def car(L):Auto(L).build()
MODELS={'Car':car,'Wreck':car}
if __name__=='__main__':run(MODELS)
