"""Refinery vessels, their outboard maintenance structures and service cargo."""
from ironworks import *

def tankstairs(L):
    n=L.pick(59,29,14)
    theta=np.linspace(-1.49,.914,n+1)
    z=np.linspace(17.64,1089.26,n+1)
    e=pts(np.cos(theta),np.sin(theta),0)
    inside=e*701.56+z[:,None]*Z
    outside=e*814.43+z[:,None]*Z
    # Stringers and steel mesh steps hug the tank wall.
    if L.hi:
        for i in range(n):
            t=(theta[i]+theta[i+1])*.5
            size=2*827*tan((theta[i+1]-theta[i])*.5)+1.11
            L.box(az(t)*758+Z*(z[i]+2.31),(111.91,size,5.21),Iron,angles=(0,0,degrees(t)),top=DeckSteel)
    else:
        L.grid([inside,outside],DeckSteel,flip=True)
        L.grid([inside-Z*7,outside-Z*7],Iron)
    for path in [inside,outside]:
        L.grid([path-Z*17.64,path+Z*5.31],Reinforced,flip=path is inside)
    if L.mid:
        a=np.concatenate((outside[::L.pick(4,4,3)],outside[-1:]))
        if np.linalg.norm(a[-1]-a[-2])<1.1:a=a[:-1]
        railing(L,a,Safety,98,184)
        for k,pos in enumerate(a):
            ang=atan2(pos[1],pos[0])
            if pos[2]>100:
                tie(L,pos-11*Z,pos-az(ang)*127-Z*93,8.39,Iron,True)
                tie(L,pos-11*Z,pos-az(ang)*127-11*Z,7.36,Pewter,True)
        landing=ring(L,(0,0,1089.26),646,814.43,14.61,Iron,n=L.pick(5,3,2),begin=theta[-1],end=theta[-1]+.31)
        railing(L,landing,Safety,99)
        railing(L,[landing[-1],landing[-1]-az(theta[-1]+.31)*123],Safety,99)

def tank(L):
    L.radius=83;L.strength=.29
    base=fade(Concrete,.85)
    siding=orig('tank',.63,.37,.81)
    n=L.pick(66,39,23)
    L.lathe(O,[(0,741.77),(32.11,741.77),(37.74,735.13)],base,n,flat=True)
    L.lathe(O,[(37.41,702.23),(50.73,702.21)],Iron,n)
    # Continuous welded shell. The map wraps around once per half-circle.
    for j in [0,1]:
        a=np.linspace(pi*j,pi*(1+j),n//2+1)
        zt=np.array([49.12,1084.74])
        p=pts(687.12*np.cos(a),687.12*np.sin(a),zt[:,None])
        L.grid(p,siding,N=np.broadcast_to(pts(np.cos(a),np.sin(a),0),p.shape),
               uv=np.stack(np.meshgrid(np.linspace(0,1,len(a)),[1,0]),-1))
    L.lathe(O,[(1080.47,696.83),(1092.11,696.83),(1127.74,84.31)],Zinc,n,flat=True)
    L.lathe(O,[(49.01,688.01),(114.17,688.01)],fade(Ruddy,.79),n,caps=False)
    if L.mid:
        for z in [111.44,1034.27]:
            L.lathe(O,[(z,688.21),(z+10.11,688.21)],Red,n,caps=False)
        # Roof vents, central pressure hatch and perimeter handrails.
        L.pin((0,0,1125.41),63.13,42.71,Iron,Z,L.pick(18,9,6))
        L.pin((0,0,1164.17),68.11,8.84,Pewter,Z,L.pick(18,9,6))
        for i in range(4):
            q=az(.6+i*pi/2)*489+Z*1098.51
            L.pin(q,23.71,50.31,Zinc,Z,L.pick(12,7,5))
            L.lathe(q,[(44.72,31.11),(54.31,32.46),(61.71,12.41)],Steel,n=L.pick(12,7,5),flat=True)
        a=np.linspace(1.233,tau+.916,L.pick(31,18,8))
        points=pts(676*np.cos(a),676*np.sin(a),1094.11)
        railing(L,points,Safety,99,157)
        if L.hi:
            for i in range(12):
                d=az(i*pi/6)
                L.beam(d*87+1127.3*Z,d*681+1094.4*Z,4.71,3.8,Galv)
            L.pin((-301,-402,1095),9.47,119.18,Pewter,Z,9)
            lamp(L,(-301,-402,1214),9.41)
    tankstairs(L)
    # Two fuel placards and paired ground-level feed lines.
    for a in [2.023,-2.16,-.28]:
        d=az(a)
        q=d*689+Z*(637 if a!=-.28 else 839)
        if L.hi:
            L.box(q-d*7.9,(15,166,166),Iron,1.43,angles=(0,0,degrees(a)))
        L.rect(q,163,163,'fuel',d)
        if L.mid:
            L.rect(d*689+Z*(525 if a!=-.28 else 721),126,47,'warning',d)
    if not L.far:
        for s in [-1,1]:
            pos=v((-671.31,s*164.7,167.14))
            a0=v((-646.41,s*163,164.31))
            path=[a0,(-752,s*163,164.31),(-783,s*163,148),(-796,s*163,122),(-796,s*163,13.43)]
            conduit(L,path,21.14,Sea if s>0 else Ruddy)
            flange(L,(-719.63,s*163,164.31),-X,21.14)
            if L.hi:
                valve(L,(-753,s*163,171.31),Z,23.76)
                L.pin((-794.17,s*163,1.3),30.71,21.34,Concrete,Z,10)
        # Tank access hatch and small weather shield.
        L.pin((-681.12,0,182.73),61.41,21.18,Pewter,-X,L.pick(18,9,6))
        L.pin((-702.28,0,182.73),55.71,7.12,Zinc,-X,L.pick(18,9,6))
        if L.hi:
            for j in range(12):
                a=tau*j/12
                L.pin((-709.21,43.9*cos(a),182.73+43.9*sin(a)),3.16,4.11,Iron,-X,6)
            L.pipe([(-709,-15,182.76),(-719,-15,182.76),(-719,15,182.76),(-709,15,182.76)],2.61,Galv,6,caps=False)

def process(L):
    L.radius=84;L.strength=.32
    # Main column and its rounded ends, four pairs of legs to the base.
    L.box((0,0,17.41),(847.72,758.24,34.82),Concrete,L.pick(4.21,0,0))
    n=L.pick(26,16,10)
    cladding=paint('e1ded1',.58,.44,.84,'tank')
    L.lathe(O,[(148,48),(167,110),(198,141),(247,156),(2665,156),(2717,151),(2757,117),
               (2781,64),(2786,34)],cladding,n)
    L.lathe(O,[(2779,41),(2916,41)],Steel,n=L.pick(17,10,6))
    L.lathe(O,[(2912,53.41),(2927,53.41),(2941,41.28)],Pewter,L.pick(18,9,6),flat=True)
    for j in range(4):
        d=az(j*pi/2+pi/4)
        L.beam(d*123+Z*34.8,d*129+Z*367,44,55,Iron,normal=az(j*pi/2))
        if L.hi:
            L.box(d*123+41.61*Z,(71.4,71.4,18.64),Pewter)
    # External steel frame. Cantilevered decks hold the operation handrails.
    path=[]
    for j in range(4):
        signx,signy=[(1,1),(-1,1),(-1,-1),(1,-1)][j]
        foot=v((signx*244,signy*236,34))
        top=foot+Z*2297
        girder(L,foot,top,29.3,36.4,SteelBlue,X)
        L.box(foot+Z*32,(79,76,67),Concrete)
        if L.hi:
            L.box(foot+Z*69,(54,54,9),Pewter)
            for s in [-1,1]:
                for t in [-1,1]:bolt(L,foot+v((21*s,21*t,73)),Z,3.56)
        path.append(foot+np.linspace(0,2297,6)[:,None]*Z)
    for k in range(4):
        a,b=path[k-1],path[k]
        braces(L,a,b,SteelBlue,L.pick(17,17,14),step=1,crossed=k in (1,3) and L.hi,offset=k)
        for p,q in zip(a[1:],b[1:]):tie(L,p,q,22.64,Reinforced,True)
    # Circular walkways around the column, extending outside the support frame.
    for j,z in enumerate([478,938,1397,1856,2316,2737]):
        r=293.4 if j<5 else 235.47
        nwalk=L.pick(18,12,8)
        out=ring(L,(0,0,z),151 if j<5 else 123,r,14.77,SteelBlue,n=nwalk)
        if L.mid:
            railing(L,out,Safety,101,175)
            if L.hi:
                for i in range(5):
                    d=az(i*tau/5+.613*j)
                    q=d*260+Z*(z-7)
                    tie(L,d*151+Z*(z-106),q,11.41,Zinc,True)
                L.lathe(O,[(z-136,158.64),(z-128,158.64)],Pewter,n,caps=False)
        if j<5:
            L.box((309,0,z-8.74),(91,117,17.48),SteelBlue,top=DeckSteel)
    if L.mid:
        ladder(L,(369,0,36),2374,yaw=0,cage=True,m=Zinc,brackets=0,mid=False)
        ladder(L,(201,-172,2314),421,yaw=-41,cage=True,m=Zinc,brackets=0)
        if L.hi:
            for z in [478,938,1397,1856,2316]:
                for s in (-1,1):
                    tie(L,(353,s*23.5,z-5),(369,s*23.5,z-5),8.61,Pewter,True)
            for s in [-1,1]:
                tie(L,(369,s*23.5,211),(244,s*236,218),6.31,Zinc,True)
                off=az(.856)*s*23.51
                tie(L,v((201,-172,2737))+off,v((175,-149,2737))+off,7.46,Pewter)
        for z in [300,780,1638,2192,2604]:
            # Cylindrical reinforcing welds and flanged valves.
            L.lathe(O,[(z,157.41),(z+8.77,157.41)],Pewter,n,caps=False)
            d=az(z*.0017)
            L.pin(d*148+Z*z,28.81,31.84,Steel,d,10)
            L.pin(d*175+Z*z,36.63,9.41,Galv,d,10)
    # A shorter wash column and its return line.
    q=v((-321.71,-6.51,0))
    L.lathe(q,[(34,78),(117,76),(181,67),(1848,67),(1896,54),(1914,21)],Offwhite,L.pick(18,11,7))
    conduit(L,[q+Z*1902,q+Z*1994,q+Z*2026+X*31,(-266,-6,2037),(-118,-6,2037)],22.46,Sea)
    for s in (-1,1):
        a=(s*99,s*297)
        feed=[(s*246,s*321,32),(s*246,s*321,221),(s*221,s*321,263),(s*168,s*321,281),
              (s*106,s*321,281),(a[0],s*316,341),(a[0],s*316,2431),(s*99,s*280,2484),
              (s*99,s*217,2498),(s*99,s*83,2498)]
        conduit(L,feed,22.46,Sea if s>0 else Rot)
        if L.mid:
            for z in [484,965,1507,2049,2291]:
                if L.hi:flange(L,(s*99,s*316,z),Z,22.46)
                tie(L,(s*99,s*316,z-27),(s*99,s*227,z-27),6.77,Pewter,True)
            valve(L,(s*193,s*332,270),s*Y,17.73)
        if L.hi:
            path=[(s*132,s*346,32),(s*132,s*346,598),(s*131,s*306,647),(s*124,s*109,647)]
            conduit(L,path,11.29,Zinc)
            # Ground markers and local service panels.
            L.box((s*318,s*243,113),(85,69,154),Sheet,1.36)
            L.rect((s*361,s*243,142),52,52,'controls',X*s)
            L.rect((s*361,s*243,79),50,24,'warning',X*s)
            for t in [-1,1]:tie(L,(s*318,s*243+t*27,185),(s*283,s*243+t*27,226),7.43,Iron)
    if L.mid:
        # Ring return line from the crown and signal rod.
        conduit(L,[(0,0,2934),(0,0,3004),(-24,0,3034),(-116,0,3034),
                   (-163,0,2991),(-163,0,2813),(-168,0,2714)],18.43,Zinc)
        tie(L,(135,101,2731),(135,101,3127),6.71,AirRed)
        lamp(L,(135,101,3125),10.23)
        for z,r,key in [(1163,108,'numeral'),(321,82,'hazard')]:
            L.box((153,0,z),(12.41,r+3,r+3),Iron)
            L.rect((160,0,z),r,r,key)
        if L.hi:
            # Maintenance drains run below the body and return outboard.
            conduit(L,[(0,0,173),(0,0,106),(-26,12,83),(-143,14,83),(-167,29,100),(-167,104,101),
                       (-167,147,84),(-165,172,32)],21.44,Iron)
            conduit(L,[(-254,182,32),(-254,182,117),(-271,161,142),(-312,51,142)],17.91,Rot)
            for s in (-1,1):
                p=v((219,s*132,34.21))
                L.box(p+Z*8.46,(63.14,43.72,17.92),Concrete)
                L.box(p+Z*22.31,(56.14,38.67,12.84),Iron)
                L.pin(p+Z*27.73,15.46,65.71,Sea,Z,10)
                flange(L,p+Z*46.81,Z,15.46)
                L.pin(p+Z*88.77,17.31,9.43,Zinc,Z,9)
                valve(L,p+Z*95.74,Z,16.31)
                conduit(L,[p+Z*73.32,p-X*51+Z*73.32,(135,104*s,133),(85,75*s,164),(32,s*31,198)],11.06,Zinc)

def flare(L):
    L.radius=72;L.strength=.35
    L.box((0,0,15.46),(579.61,579.61,30.92),Concrete,L.pick(4.23,0,0))
    n=L.pick(18,11,7)
    levels=[(26,97),(179,93),(417,74),(875,68),(2863,56),(3677,48),(4097,47)]
    L.lathe(O,levels,Steel,n)
    L.lathe(O,[(4088,56),(4128,56),(4154,51),(4284,58),(4319,54)],Burn,n)
    L.lathe(O,[(4317,59),(4336,59),(4336,42),(4273,39)],Iron,n,flat=True)
    L.disc((0,0,4318),43,Obsidian,Z,n)
    for i,z in enumerate(np.linspace(2678,4078,8)):
        r0=56.41+.0049*(2863-z)
        L.lathe(O,[(z,r0+2.67),(z+193.1,r0+1.79)],AirRed if i%2 else Painted,n,caps=False)
    # Four corner legs and diagonal lattice, tapering to the upper deck.
    stations=L.pick(16,12,9)
    z=np.linspace(34,3653,stations+1)
    t=(z-34)/3619
    radius=234*(1-t)+91*t
    corners=[]
    for j in range(4):
        d=az(pi/4+pi*j/2)*sqrt(2)
        line=d*radius[:,None]+Z*z[:,None]
        corners.append(line)
        if L.far:tie(L,line[0],line[-1],22,SteelBlue)
        else:
            L.pipe(line,[14.1-6.64*x for x in t],SteelBlue,L.pick(8,5,4))
        L.box(line[0]+Z*27.3,(77.36,77.36,64.16),Concrete,L.pick(2.17,0,0))
        if L.hi:
            L.box(line[0]+Z*63,(62,62,7.61),Iron)
            for dx in [-1,1]:
                for dy in [-1,1]:bolt(L,line[0]+v((23*dx,23*dy,67)),Z,3.71)
    for k in range(4):
        a,b=corners[k],corners[k-1]
        braces(L,a,b,SteelBlue,L.pick(10.27,11.46,11.97),crossed=L.hi,offset=k)
        for i in range(1,len(a)):
            if not L.far or i%2==0:tie(L,a[i],b[i],12.31,Reinforced,True)
    for j,z in enumerate([997,1893,2767,3638]):
        w=469-j*67
        L.box((0,0,z),(w,w,13.67),Reinforced,top=DeckSteel)
        if L.mid:
            wraprail(L,(0,0,z+7),w-9,w-9,Safety)
            if L.hi:
                x=w*.5+16
                ladder(L,(x,0,37 if j==0 else z-890),z-38 if j==0 else 890,cage=j==0 or j==3,brackets=0)
                for s in [-1,1]:
                    tie(L,(x,s*23.5,z+4),(x-25,s*23.5,z+4),6.37,Pewter,True)
                    za=z-383
                    r=234-(za-34)*143/3619
                    tie(L,(x,s*23.5,za),(r,r*s,za),5.81,Pewter,True)
    for j,z in enumerate([779,1421,3021]):
        L.lathe(O,[(z,86-j*11),(z+13,86-j*11)],Pewter,n,caps=False)
    if L.mid:
        out=ring(L,(0,0,4076),45.71,128.61,13.11,Iron,n=L.pick(18,9,6))
        railing(L,out,Painted)
        for i in range(4):
            d=az(i*pi/2)
            tie(L,d*122+4071*Z,d*47+3948*Z,7.74,Zinc)
            if i%2==0:lamp(L,d*124+4177*Z,9.41)
        ladder(L,(95,0,3639),438,brackets=47,cage=True)
        for s in (-1,1):
            q=az(pi*.5*s)
            conduit(L,[q*147+Z*31,q*147+Z*356,q*119+Z*401,q*93+Z*439,
                       q*85+Z*2442,q*67+Z*2711,q*62+Z*4112],11.46,Ruddy if s>0 else Zinc)
            if L.hi:
                feed=[(203,s*81,29),(203,s*81,167),(184,s*66,193),(154,s*54,209),(41,s*44,209)]
                conduit(L,feed,24.41,Rusty)
                valve(L,(167,s*53,222),Z,24.11)
        L.rect((98.11,0,133.7),74,74,'service')

def pipes(L):
    L.radius=33;L.strength=.41
    n=L.pick(15,9,6)
    r=26.23
    for s in [-1,1]:
        L.box((218*s,0,7.33),(23.73,228.46,14.66),woodcut(12+s),L.pick(.61,0,0))
        for j in [-1,1]:
            L.box((218*s,j*109.77,20.84),(25.23,10.64,24.79),woodcut(j*12+s),L.pick(.56,0,0),angles=(17*j,0,0))
    for j in range(3):
        for i in range(4-j):
            y=(i-(3-j)*.5)*53.21
            z=40.37+46.31*j
            with L.at((L.r.uniform(-11.41,11.41),y,z)):
                coat=fade(Rusty,L.r.uniform(.78,1.11))
                half=L.r.uniform(288.73,299.24)
                # Returned cut edges reveal the pipe's dark inner wall.
                L.lathe(O,[(-half,r),(half,r)],coat,n,axis=X,caps=False)
                if L.hi:L.lathe(O,[(half,r-2.67),(-half,r-2.67)],fade(Iron,.67),n,axis=X,caps=False)
                for s in [-1,1]:
                    if L.hi:
                        L.lathe(O,[(half*s,r-2.67),(half*s,r)],Pewter,n,axis=X,caps=False)
                        L.lathe(O,[((half-6.33)*s,r+.19),((half-3.51)*s,r+.19)],Iron,n,axis=X,caps=False)
                    else:L.disc(((half-.31)*s,0,0),r-2.57,Obsidian,X*s,n)
    for x in [-129.61,152.26]:
        if L.mid:
            p=[(x,-104.91,22),(x,-107.7,39),(x,-104.11,54.72),(x,-51.33,147.81),
               (x,-41.41,157.46),(x,-29.42,160.41),(x,28.51,160.41),(x,41.41,157.46),
               (x,51.61,147.81),(x,104.11,54.72),(x,107.71,39),(x,104.91,22),
               (x,94.31,13.43),(x,-94.31,13.43),(x,-104.91,22)]
            L.strip(p,7.61,Iron,X,back=True)
            L.box((x,0,161.23),(9.46,18.14,3.64),Galv,L.pick(.81,0,0))

def reel(L):
    L.radius=19;L.strength=.41
    n=L.pick(22,14,9)
    L.lathe((0,0,91),[(-62,73.41),(62,73.41)],orig('cable',.58,.23,.41),n,axis=X)
    for s in [-1,1]:
        paint=fade(Wood,.92)
        p=v((62*s,0,91))
        L.pin(p,90.89,8.67,paint,s*X,n)
        outer=p+X*s*8.83
        L.disc(outer,89.81,Wood,X*s,n)
        L.disc(outer+X*.21*s,18.41,Iron,s*X,L.pick(13,9,6))
        L.disc(outer+X*.31*s,11.61,Obsidian,s*X,L.pick(11,7,5))
        if L.mid:
            for i in range(6):
                a=tau*i/6
                q=outer+(Y*cos(a)+Z*sin(a))*36.44
                L.pin(q,4.16,1.61,Steel,X*s,7)
                if L.hi:L.pin(q,2.41,3.43,Iron,X*s,6)
            L.rect(outer+X*.49*s+Z*58.11,53.17,14.54,'pelago',X*s)
            L.rect(outer+X*.45*s-Z*54.71,19.37,19.41,'tag',X*s)
            L.lathe(O+Z*91,[(63,91.32),(69.61,91.32)],fade(Iron,.81),n,axis=s*X,caps=False)
        if L.hi:
            for i in [-1,1]:
                L.box((s*64.71,44.01*i,5.51),(19.24,14.42,11.02),woodcut(11+s+i),.47)
    if L.hi:
        a=np.linspace(0,pi*3.1,40)
        p=pts(44-a*.93,74.77*np.cos(a),91+74.77*np.sin(a))
        L.pipe(p,1.84,Gasket,5,caps=True)
        L.pipe([p[-1],(32,-71.61,40.31),(21,-76.61,9.41),(-7.74,-81.41,2.61),(-37.41,-69.54,2.54)],2.04,Gasket,6)

MODELS=dict(Tank=tank,Tower=process,Flare=flare,Pipes=pipes,Reel=reel)
if __name__=='__main__':dockrun(MODELS)
