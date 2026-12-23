"""Small-scale urban hardware for the quay and sidestreets."""
from workshop import *

def bicycle(L):
    L.radius=6.47;L.strength=.33
    paintwork=paint('6c3832',.51,.35,.65)
    tape=paint('987153',.78,.09)
    n=L.pick(24,14,9)
    # Tilt onto a kickstand. The roll is about the line of tire contact.
    with L.at((0,4.24,-.05),angles=(4.81,0,0)):
        axles=[v((x,0,33.64)) for x in (-54.51,54.51)]
        chain=v((-11.24,0,29.24))
        cross=v((-22.51,0,80.14))
        upper=v((33.54,0,84.31));lower=v((39.41,0,68.12))
        for j,c in enumerate(axles):
            L.latheRing(c,31.43,2.18,Rubber,n,Y)
            if L.mid:
                L.latheRing(c,29.56,.84,Galv,n,Y)
                L.rod(c-5.73*Y,c+5.73*Y,2.12,Iron,7)
                for k,a in enumerate(np.linspace(0,tau,L.pick(22,8,4),endpoint=False)):
                    d=(X*cos(a)+Z*sin(a))*29.68
                    d2=(X*cos(a+.4)+Z*sin(a+.4))*1.89
                    # Flat-sided crossed lacing is visible mainly from the side.
                    start=c+Y*(1 if k%2 else -1)*3.58+d2
                    end=c+d
                    L.strip([start,end],.19 if L.hi else .36,Steel,cross=unit(np.cross(d,Y)),back=True)
                # Mudguard and thin hanger rod.
                a=np.linspace(.09 if j==0 else .38,3.54 if j==0 else 3.09,L.pick(10,6,3))
                f=c+35.99*(np.cos(a[:,None])*X+np.sin(a[:,None])*Z)
                L.strip(f,5.49,paintwork,Y,flip=True,back=True)
                if L.hi:
                    L.rod(c+Y*3.93,f[-2 if j==0 else 1]+Y*2.35,.27,Steel,4,caps=False)
                    L.rod(c-Y*3.93,f[-2 if j==0 else 1]-Y*2.35,.27,Steel,4,caps=False)
        def tube(a,b,r,coat=paintwork):
            L.rod(a,b,r,coat,L.pick(8,5,4),caps=False)
        tube(chain,cross,1.64)
        tube(cross,upper,1.76)
        tube(chain,lower,1.98)
        tube(upper+2.01*Z,lower-2.21*Z,2.17)
        if L.hi:
            t=unit(lower-chain)
            for i in [3.23,31.4,34.41,54.43]:
                p=chain+i*t
                tube(p,p+1.61*t,2.06,fade(Cream,.85))
        for s in (-1,1):
            if s==-1 and L.far:continue
            p=axles[0]+s*4.49*Y
            tube(p,cross,.993)
            tube(p,chain,.939)
            L.pipe([axles[1]+4.61*s*Y,(46.7,s*3.91,46.54),(42.35,s*3.32,61.73),lower],1.14,paintwork,L.pick(7,4,3),caps=False)
            if L.hi:
                L.rod((-45.81,s*6.37,74.55),axles[0]+Y*4*s,.49,Steel,4,caps=False)
                L.rod((-67.71,s*6.37,74.55),axles[0]+Y*4*s,.49,Steel,4,caps=False)
        # Rear rack and reflector.
        if L.mid:
            L.pipe([(-73,-6,74.74),(-34,-6,74.74),(-34,6,74.74),(-73,6,74.74)],.71,Steel,5,closed=True)
            L.box((-56,0,74.89),(30.64,8.94,.76),Iron)
            L.box((-74.18,0,72.26),(2.84,5.68,5.37),Red,L.pick(.49,0,0))
        tube(cross,(-25.73,0,93.94),1.31,Galv)
        # Taper the nose of the saddle toward the handlebar stem.
        with L.at((-24.3,0,94.37),angles=(0,90,0)):
            L.loft([(-11,1.67,4.21),(-8,3.46,7.84),(-3,3.23,7.61),(3,2.38,4.39),(12,1.68,2.26),(13,1.3,1.89)],
                   Rubber,n=L.pick(9,6,4),shape=.79)
        tube(upper,(29.78,0,99.14),1.21,Galv)
        tube((29.78,0,99.14),(39.41,0,102.49),1.34,Galv)
        L.pipe([(30.11,-25.58,106.98),(39.41,-14.91,103.11),(39.41,14.91,103.11),(30.11,25.58,106.98)],
               1.14,Galv,L.pick(7,5,4))
        for s in (-1,1):
            if L.mid:
                L.rod((37.54,s*17.07,103.81),(29.51,s*26.44,107.19),1.81,tape,6)
            if L.hi:
                L.pipe([(37.59,s*17.43,103.45),(42.97,s*18.42,103.01),(37.93,s*26.51,104.35)],.58,Iron,5)
                L.pipe([(42.71,s*18.62,102.18),(49.13,s*13.31,95.81),(48.41,s*6.43,76.62),(41.23,s*4.09,67.59)],.29,Gasket,4,samples=6,caps=False)
        if L.mid:
            L.pin((40,0,83.23),3.49,6.51,Iron,X,7)
            L.disc((46.71,0,83.23),3.12,Glass,X,8)
            tube((40.61,0,82.64),upper,.49,Steel)
            # Chain, pedal cranks and one tilted pedal.
            L.rod(chain-Y*6.8,chain+Y*6.8,2.23,Steel,8)
            p=chain+Y*6.54
            L.pin(p,8.81,1.01,Iron,Y,L.pick(15,9,6))
            L.pin(axles[0]+Y*5.87,4.78,1.26,Pewter,Y,9)
            if L.hi:
                for a in np.linspace(0,tau,5,endpoint=False):
                    q=p+1.28*Y+5.63*(cos(a)*X+sin(a)*Z)
                    L.disc(q,2.17,Gasket,Y,6)
                for s in (-1,1):
                    q=p+Z*8.81*s
                    t=axles[0]+Y*6.74+Z*4.57*s
                    tube(q,t,.47,Iron)
            for s in (-1,1):
                q=chain+Y*7.7*s
                t=q+v((9.19,0,-13.02))*s
                tube(q,t,1.11,Galv)
                L.box(t+Y*4.09*s,(7.56,9.28,1.98),Rubber,angles=(0,12*s,0))
                if L.hi:L.rect(t+Y*8.81*s,4.23,1.01,Amb,s*Y)
        L.pipe([(-35,3.7,30.71),(-36,8.72,26.31),(-40.13,18.42,-.98)],.69,Iron,5)
        if L.mid:L.box((-40.13,18.42,-.78),(2.67,2.23,1.45),Rubber)

def bin(L):
    # Molded lid with integrated ribs, tapered shell, steel swivel castors.
    L.radius=12;L.strength=.31
    shell=paint('4d7064',.71,.03,.69)
    lid=paint('365247',.69,.06,.64)
    insert=fade(lid,.81)
    sides=L.pick(20,12,8)
    if L.far:
        L.loft([(17.17,34.74,58.17),(121.24,42.4,66.63),(143.21,40.5,65)],shell,8,.27)
        L.box((0,0,13.16),(62,103,23.96),Gasket)
        return
    L.loft([(18.44,31.62,54.45),(21.89,35.87,56.78),(109.21,41.91,64.14),
            (114.87,42.62,65.11),(117.74,41.84,64.54)],shell,n=sides,shape=.27)
    for s in (-1,1):
        for t in (-1,1):
            with L.at((25.83*t,45.41*s,0),angles=(0,0,4.24*t+9.3*s)):
                L.rod(O+Z*13.11,O+Z*21.42,4.4,Pewter,L.pick(7,4,4))
                L.rod((0,-2.62,7.74),(0,2.62,7.74),7.74,Rubber,L.pick(12,7,4))
                if L.hi:
                    for side in (-1,1):
                        L.disc((0,side*2.74,7.74),5.31,Galv,Y*side,10)
                        L.bar((1.53,side*3.04,11.23),(5.4,1.23,9.14),Steel,(0,19,0))
                        L.pin((0,side*3.63,7.74),1.23,.66,Bolt,Y*side,6)
            if L.hi:
                # Broad vertical skirts locate side handles and arm pivots.
                L.beam((t*26.21,s*56.1,22.58),(t*29.31,s*64.71,114.32),5.33,4.13,lid,.57,normal=Y)
            L.beam((t*34.7,s*38.59,21.98),(t*42.13,s*45.4,117.14),3.2,3.23,lid,normal=X)
            pos=(41.7*t,s*34.31,102.1)
            L.rect(pos,8.54,20.36,'reflect',unit(t*X-.069*Z))
        L.pin((0,61.44*s,94.13),9.56,6.11,lid,s*Y,11)
        L.pin((0,66.87*s,94.13),5.34,4.21,Pewter,s*Y,9)
        if L.hi:
            L.pin((0,70.82*s,94.13),3.97,.77,Iron,s*Y,7)
            L.pipe([(-26.87,s*62.93,110.13),(-26.87,s*69.21,110.13),(-8.1,s*69.21,110.13),(-8.1,s*63.21,110.13)],1.74,lid,6)
    L.loft([(114.41,42.64,65.4),(116.74,44.44,67.4),(121.04,44.41,67.66)],insert,n=sides,shape=.24)
    L.box((0,0,121.42),(88.08,134.26,4.07),lid,L.pick(1.19,0,0))
    arc=np.linspace(-1,1,L.pick(11,7,4))
    z=127.79+15.03*(1-arc**2)
    for side in (-1,1):
        # Curved separate lids. Side profile closes against the rim.
        p0=np.c_[arc*43.28,side*np.full_like(arc,.48),z]
        p1=p0+Y*side*65.27
        L.grid([p0,p1],lid,flip=side<0)
        for pts,normal in [(p0,-side*Y),(p1,side*Y)]:
            skirt=pts.copy();skirt[:,2]=122.21
            L.grid([pts,skirt],lid,flip=normal[1]<0)
        for j,c in enumerate((-1,1)):
            k=j*(len(arc)-1)
            L.box((43.19*c,side*33.06,125.3),(1.67,65.32,6.47),lid)
        if L.hi:
            for j in (9,35,57):
                L.pipe(p0+side*j*Y,.84,shell,5,caps=False)
            L.pipe([(37.71,side*21,130.23),(42.56,side*21,134.17),(42.56,side*43,134.17),(37.71,side*43,130.23)],1.79,lid,6)
        L.rod((-42.11,side*24,123.67),(-42.11,side*44,123.67),3.78,shell,9)
    L.rect((39.48,0,71.34),36.21,36.21,'recycle',unit(X-Z*.069))
    if L.hi:
        L.rect((41.19,-18.96,96.54),16.01,6.36,'serial',unit(X-Z*.068))
        L.rect((-39.39,0,69.01),19.71,18.54,'tag',unit(-X-Z*.07))

def bag(L,p,h,w,tint,angle,seed):
    # Gather a crinkled plastic sack up into a twisted, knotted neck.
    a=1.63*seed
    with L.at(p,angles=(0,0,angle)):
        def wrinkle(x,y,z,phi):
            t=z/h
            ribs=np.cos(phi*3+a+.83*t)*np.sin(6.77*t+a)+.73*np.cos(5*phi-t*7+a)
            f=1+(.056+t*.096)*ribs+.037*np.sin(17*phi-6.47*t)
            dz=w*.087*np.sin(3*phi+4.4*t+a)*np.sin(pi*t)
            return x*f+w*.09*np.sin(5*t),y*f+w*.073*np.cos(3*t),z+dz
        k=L.pick(10,6,4)
        t=np.linspace(0,.94,k)
        d=np.interp(t,[0,.081,.27,.54,.72,.83,.94],[.62,.92,1,.95,.73,.47,.12])
        L.loft([(u*h,r*w,r*w*.91) for u,r in zip(t,d)],tint,n=L.pick(17,9,6),shape=.83,deform=wrinkle,
               shade=lambda x,y,z,p:.95+.068*np.cos(6*p-3*z/h))
        if L.hi:
            L.pipe([(-w*.1,-w*.06,h*.921),(-w*.18,w*.04,h*1.013),(-w*.09,w*.16,h*.996),(w*.08,0,h*.904)],w*.076,tint,5)
            L.pipe([(-w*.12,-w*.09,h*.89),(0,-w*.15,h*.983),(w*.1,-w*.21,h*1.02)],w*.08,tint,5)
            L.pin((-.09*w,-w*.08,h*.9),.141*w,.057*h,fade(tint,1.44),Z,7)

def trash(L):
    L.radius=11;L.strength=.37
    dark=paint('343b3c',.48,.06,.19)
    white=paint('acaa9d',.52,.02,.34)
    for i,(x,y,z,h,w,m) in enumerate([(-15.1,-28.3,.04,66.61,29.2,dark),(-19.1,32,0,53.42,27.7,dark),
         (12.27,5.5,.04,51.25,24.61,white),(17.92,-43.1,0,36.12,19.51,fade(dark,1.09)),
         (24.31,36.92,0,44.6,20.67,dark),(-11.4,8.63,38.21,44.21,23.64,fade(dark,.84))]):
        bag(L,(x,y,z),h,w,m,97*i,i+1)
    if L.mid:
        with L.at((33.01,6.03,.54),angles=(0,0,14.73)):
            tint=paint('997753',.89,.02)
            for s in (-1,1):
                L.box((s*10.36,0,10.91),(.63,25.61,21.8),tint)
                L.box((0,s*12.51,10.91),(20.59,.61,21.8),tint)
                L.bar((0,s*16.52,24.77),(20.59,.6,10.69),tint,(-s*51,0,0))
            L.box((0,0,1.01),(20.59,25.61,1.79),fade(tint,.79))
            L.rect((10.74,0,10.97),25.21,21.21,'box')
        if L.hi:
            for j in range(3):
                with L.at((44.57-j*1.91,-32+23.32*j,3.66),angles=(0,0,15+35*j)):
                    L.lathe(O,[(-5.71,3.06),(-4.81,3.58),(4.51,3.57),(5.94,3.01)],(Green,Iron,Ruddy)[j],10,Y)
                    L.disc((0,6,0),2.71,Galv,Y,9)

def bench(L):
    L.radius=12;L.strength=.37
    frame=paint('374c49',.59,.37)
    for j in range(5):
        x=-14.12+j*10.31
        if not L.far:L.box((x,0,44.59+.003*(x+3)**2),(9.46,179.58,3.36),woodcut(61+j),L.pick(.59,0,0),angles=(0,-.31*(x+3),0))
        if L.hi:
            for s in (-1,1):L.disc((x,s*67,46.38+.003*(x+3)**2),.87,Pewter,Z,6)
    if L.far:L.box((6.41,0,45.54),(51,179.58,3.91),Wood)
    for j in range(3):
        x=-20.27-2.17*j
        z=57.65+11.48*j
        L.box((x,0,z),(3.39,179.58,10.41),woodcut(1+j),L.pick(.47,0,0),angles=(0,-10.7,0))
        if L.hi:
            for s in (-1,1):L.disc((x+1.8,s*67,z),.89,Galv,unit(X+.19*Z),6)
    for s in (-1,1):
        y=s*67
        L.beam((-21,y,39.82),(30.81,y,41.63),5.08,5.41,frame,L.pick(.67,0,0))
        L.beam((-21,y,39.82),(-29.31,y,85.26),4.77,4.24,frame,L.pick(.58,0,0),normal=X)
        for t in (-1,1):
            x=3.92+t*20.8
            L.beam((x,y,1.72),(x-t*4.68,y,40.52),5.44,5.19,frame,L.pick(.74,0,0),normal=X)
            if L.mid:L.box((x,y,1.11),(11.41,8.71,2.22),Iron,L.pick(.49,0,0))
        if L.mid:
            L.pipe([(-20,y,63.14),(-12,y,64.88),(18.16,y,65.23),(24.8,y,61.62),(25.06,y,46.28)],2.31,frame,L.pick(7,4,3),caps=False)
            L.box((3.91,y,67.1),(34.12,5.91,2.41),woodcut(29),L.pick(.49,0,0))
            if L.hi:
                for t in [-1,1]:
                    L.pin((3.92+t*20.8,y+s*3.03,1.99),.86,.94,Bolt,Z,6)
    if L.mid:L.box((3.61,0,37.18),(4.44,137.18,5.36),frame)

def ac(L):
    L.radius=7.8;L.strength=.36
    shell=paint('c8c7b9',.64,.24,.63)
    L.box((.92,0,34.83),(31.58,86.51,60.87),shell,L.pick(1.1,.69,0))
    L.box((1.38,0,64.64),(32.11,87.36,2.26),fade(shell,.94),L.pick(.61,0,0))
    L.rect((16.88,12.21,34.18),54.48,54.48,'fan')
    L.rect((-14.94,0,34.48),80.41,53.84,'grate',-X)
    if L.far:return
    L.latheRing((16.84,12.21,34.18),26.21,.86,Galv,L.pick(24,12,8),X)
    L.pin((16.84,12.21,34.18),4.46,1.53,Steel,X,L.pick(14,7,5))
    L.box((16.57,-29.28,34.67),(1.72,26.91,58.27),shell,L.pick(.4,0,0))
    L.rect((17.51,-29.24,52.13),19.79,5.63,orig('brand').crop(.03,.095,.928,.52))
    L.rect((17.58,-29.31,19.26),12.71,11.81,'tag')
    L.rect((1.38,43.32,34.97),25.88,52.48,'grate',Y)
    for s in (-1,1):
        y=s*27.68
        L.box((-17.13,y,31.71),(1.76,3.62,62.01),Steel)
        L.box((.11,y,3.26),(34.88,4.49,2.61),Steel)
        L.beam((-16.14,y,24.33),(-7.12,y,3.41),3.26,1.83,Steel)
        if L.hi:
            for t in (-1,1):
                L.pin((10.13*t,y,2.07),1.37,2.22,Iron,-Z,7)
                for z in [8.36,60.51]:
                    L.pin((17.53,-29.24+t*10.7,z),.51,.31,Galv,X,7)
            L.pipe([(6.17*s,-41.41,19.37), (6.17*s,-46.41,19.37),(-12.72,-46.18,12.37+s*1.28),(-18.11,-44.71,10.41+s*1.27)],1.12,Primer,6)
        L.box((-.71,-43.13,23.31),(17.1,1.7,12.61),Steel)
    if L.hi:
        for i in range(6):
            a=pi*i/6
            d=Y*cos(a)+Z*sin(a)
            c=v((17.13,12.21,34.18))
            L.rod(c-25.46*d,c+25.46*d,.27,Bolt,4,caps=False)
        L.pipe([(9.41,-42.48,23.79),(5.83,-46.82,13.19),(0,-46.26,6.13),(-7.21,-45.42,5.61),(-18.02,-43.27,19.31)],.46,Gasket,5,samples=8)

def kiosk(L):
    L.radius=9;L.strength=.32
    shell=paint('2c6368',.48,.29)
    trim=paint('23434c',.62,.21)
    L.box((-1,0,5.13),(53.71,84.38,10.26),Gasket,L.pick(1.19,0,0))
    L.box((-1.83,0,99.39),(57.81,88.64,185.66),shell,L.pick(2.11,1.16,0))
    L.box((27.74,8.31,99.71),(4.46,70.17,182.74),trim,L.pick(.78,0,0))
    L.rect((30.14,8.31,99.71),68.36,181.85,orig('kiosk',.4,.15,.41))
    L.box((27.24,-35.23,99.78),(5.11,16.13,182.46),Gasket,L.pick(.74,0,0))
    if L.far:return
    L.box((30.31,-35.24,119.63),(2.21,13.22,46.54),Iron,L.pick(.72,0,0))
    L.box((31.51,-35.17,132.14),(.76,10.12,13.44),Black)
    L.rect((31.94,-35.17,132.14),8.43,11.01,Window)
    L.box((31.8,-35.32,104.18),(2.54,9.47,1.76),Obsidian)
    L.rect((29.88,-35.31,35.14),13.74,25.51,'grate')
    L.rect((29.87,-35.36,157.16),10.71,10.69,'tag')
    L.box((30.88,8.42,31.49),(2.29,49.12,13.77),Gasket,L.pick(.71,0,0))
    L.rect((32.06,8.42,31.46),46.33,11.79,Black)
    L.box((32.31,8.42,26.21),(2.74,48.66,1.19),Iron)
    L.rect((-30.89,0,45.31),66.71,52.63,'grate',-X)
    L.rect((-30.91,0,83.06),21.33,8.93,'serial',-X)
    for s in [-1,1]:
        L.rect((0,44.41*s,130.66),48.89,18.38,orig('kiosk').crop(.06,.027,.88,.168),Y*s)
        L.rect((1.41,44.42*s,24.81),39.83,22.47,'grate',Y*s)
        L.box((30.41,8.31+s*28.05,100.51),(1.13,1.49,97.64),Steel)
        L.box((30.41,8.31,100.51+s*48.76),(1.13,56.71,1.49),Steel)
    if L.hi:
        for i in range(3):
            for j in range(3):
                L.pin((31.43,-35.31+i*3-3,119.63-3.27*j),1.16,.71,Galv if i+j<4 else Green,X,8)
        L.pin((29.71,-35.24,90.23),1.1,1.81,Bolt,X,8)
        L.rect((31.97,-35.23,135.17),6.36,1.27,fade(Green,1.7))
        for z in (36.53,96.74,163.39):L.box((23.81,44.32,z),(7.81,1.43,9.13),Steel,.42)

MODELS=dict(Bike=bicycle,Bin=bin,Trash=trash,Bench=bench,AC=ac,Kiosk=kiosk)
if __name__=='__main__':run(MODELS)
