"""Original harbor instrumentation, coastal transmitters and tracking aerials."""
from ironworks import *
from scipy.spatial import ConvexHull

def cliptriangle(t,uv,minz):
    pts=[];coords=[]
    for i in range(3):
        a,b=t[i-1],t[i]
        p,q=uv[i-1],uv[i]
        if (a[2]<minz)!=(b[2]<minz):
            f=(minz-a[2])/(b[2]-a[2])
            pts.append(blend(a,b,f));coords.append(blend(p,q,f))
        if b[2]>=minz:pts.append(b);coords.append(q)
    return v(pts),v(coords)

def fiberglass(L,center,r,cut):
    # Generate the icosahedron, tessellate barycentrically and normalize the
    # grid onto a sphere. Clip its lower course to the circular seating ring.
    phi=(1+sqrt(5))*.5
    poly=[]
    for sx in (-1,1):
        for sy in (-1,1):
            for k in range(3):
                poly.append(np.roll((sx,sy*phi,0),k))
    poly=unit(poly)
    poly=poly@rot(31.717474,0,18).T
    hull=ConvexHull(poly)
    n=L.pick(9,6,4)
    tex=orig('radome',.65,.21,.33)
    uv=v([(.01,.985),(.5,.015),(.99,.985)])
    rgen=random.Random(741)
    for a,b,c in poly[hull.simplices]:
        def interp(i,j):
            return unit(a*(1-i/n-j/n)+b*i/n+c*j/n)
        for i in range(n):
            for j in range(n-i):
                p=interp(i,j);q=interp(i+1,j);t=interp(i,j+1)
                triangles=[[p,q,t]]
                if i+j<n-1:triangles.append([q,interp(i+1,j+1),t])
                for tri in triangles:
                    normal=unit(np.cross(tri[1]-tri[0],tri[2]-tri[0]))
                    if tri[0]@normal<0:normal=-normal
                    points,coords=cliptriangle(center+r*v(tri),uv,cut)
                    if len(points)<3:continue
                    N=unit(.53*unit(points-center)+.47*normal)
                    value=rgen.uniform(.929,1.023)
                    base=max(0,normal[2]+.61)
                    tint=value*(.843+.157*min(1,2.77*base))
                    L.face(points,tex,N,coords,tint)

def radar(L):
    L.strength=.29;L.radius=123
    n=L.pick(32,20,12)
    masonry=paint('c8c8bd',.81,.03,.81,'concrete')
    upper=paint('c3c4b8',.59,.41,.69,'tank')
    fiberglass(L,v((0,0,1129)),587.31,736.71)
    # Ring footing and blue-gray control plinth.
    L.lathe(O,[(0,499.61),(38,499.61),(49,484.71)],Concrete,n,flat=True)
    L.lathe(O,[(46.71,374.21),(94,363.44),(479,324.11),(597,324.1),(657,396.81)],masonry,n)
    L.lathe(O,[(487,341.43),(534,347.11),(626,374.01)],upper,n,flat=True)
    L.lathe(O,[(651,428.11),(693,441.31),(734,445.51),(748,451.41)],SteelBlue,n)
    L.lathe(O,[(713,452.31),(727,453.87)],Zinc,n,caps=False)
    ring(L,(0,0,688),423,565,18.1,SteelBlue,n=n)
    for j in range(8):
        d=az((j+.5)*pi/4)
        L.beam(d*419+Z*45,d*377+Z*658,62,54,SteelBlue,L.pick(3.21,0,0),normal=d)
        if L.mid:
            L.box(d*416+Z*70,(98,88,52),Concrete,L.pick(2.61,0,0),angles=(0,0,degrees((j+.5)*pi/4)))
            tie(L,d*386+Z*503,d*537+Z*677,26.63,Reinforced,True)
            if L.hi:
                for z in [151,460,614]:
                    tie(L,d*(416-42*z/650)+Z*z,d*(317+27*(1-z/650))+Z*z,14.67,Mustard,True)
    if L.mid:
        a=np.linspace(0,tau,L.pick(31,17,9))
        boundary=pts(554*np.cos(a),554*np.sin(a),688)
        railing(L,boundary,Safety,97)
        for i in (0,1.5,3.1416,4.7):
            p=az(i)*554+Z*788
            lamp(L,p,9.43)
        for a in [-pi/2,pi/2,pi]:
            with L.at(O,angles=(0,0,degrees(a))):
                L.box((335,0,294),(41,149,164),SteelBlue,L.pick(3.31,0,0))
                grille(L,(356.11,0,304),126,109,X,Iron)
                L.rect((357,0,237),84,30,'warning')
                L.box((351,0,378),(66,182,12),Zinc)
        ladder(L,(-443,0,45),643,180,True,Zinc,51,112)
        if L.hi:
            L.pipe([(-426,0,683),(-527,0,683),(-527,-54,683)],8.41,Iron,7)
            for s in (-1,1):
                conduit(L,[(-325,s*224,49),(-318,s*219,439),(-365,s*209,604),(-381,s*209,662)],10.17,Zinc)
                L.pin((282,302*s,39),43.41,7.63,Iron,Z,12)
    # Low access porch with a ribbed ventilation grille and hooded door.
    L.box((393,0,184),(178,214,278),SteelBlue,L.pick(5.43,0,0))
    L.box((396,0,323),(206,251,13.43),Zinc,L.pick(1.47,0,0))
    door(L,(482.61,0,50),99,212,Offwhite,X)
    L.box((491,0,24.61),(92,164,49),Concrete,L.pick(2.23,0,0))
    L.box((536,0,12.41),(58,166,24.82),Concrete,L.pick(1.38,0,0))
    if L.mid:
        L.rect((483.41,-77,212),32.21,40.31,'hazard')
        L.rect((483.41,72.11,192),44,23,'warning')
        for s in (-1,1):
            grille(L,(416,107.57*s,214),86,64,Y*s)
            L.pipe([(551,s*77,27),(551,s*77,102),(503,s*77,131),(476,s*77,131)],2.61,Safety,L.pick(6,4,3))
        if L.hi:
            L.box((493,0,284),(37.13,77.46,12.1),Iron,1.74)
            L.rect((493,0,277.71),62,22,Glass,-Z,X)
            tie(L,(416,103,333),(415,103,507),5.41,Iron)
            lamp(L,(415,103,507),7.51)
            L.box((333.01,0,462),(27.41,112.3,112.3),Iron,1.31)
            L.rect((347.37,0,462),109.31,109.31,'numeral')

def dish(L):
    L.strength=.29;L.radius=74
    # Azimuth bearing, paired trunnions and hydraulic ram.
    L.lathe(O,[(0,223.16),(34.11,223.16),(49.13,212.78)],Concrete,L.pick(20,12,8),flat=True)
    L.lathe(O,[(49.11,168),(91,158),(104,131),(218,111),(247,111)],SteelBlue,L.pick(14,9,7),flat=True)
    L.lathe(O,[(244,149),(261,149),(267,137),(283,137),(294,148),(317,148)],Pewter,L.pick(20,13,7),flat=True)
    L.box((-48,0,361),(192,231,94),Slate,L.pick(6.41,0,0))
    for s in [-1,1]:
        a=v((-79,111*s,338))
        b=v((-178,111*s,521))
        L.beam(a,b,39.27,111.13,SteelBlue,L.pick(4.41,0,0),normal=X)
        L.beam(b,(-13,111*s,398),32.31,38.17,Pewter)
        L.pin(b-Y*s*11,51.61,49.34,Reinforced,Y*s,L.pick(13,8,6))
        if L.mid:
            L.pin(b+Y*s*37,35.86,16.79,Steel,Y*s,10)
            L.pin(b+Y*s*52,19.41,9.36,Iron,Y*s,9)
            # Tie the two rams to actual nodes on the backs of the ribs.
            a=v((26,99*s,314))
            b=v((114.47,99*s,407.64))
            L.rod(a,blend(a,b,.61),16.36,SteelBlue,L.pick(10,6,5))
            L.rod(blend(a,b,.57),b,9.34,Zinc,L.pick(8,5,4))
            L.rod(b-Y*14,b+Y*14,12.86,Iron,L.pick(9,6,4))
    L.box((53,0,354),(48,172,73),Reinforced,L.pick(2.4,0,0))
    if L.mid:
        L.rect((78,0,354),102,48,'warning')
        for s in [-1,1]:
            L.box((48,s*154,119),(88,67,143),Offwhite,L.pick(2.34,0,0))
            L.rect((92.71,s*154,139),39,41,'controls')
            L.rect((92.81,s*154,81),54,25,'warning')
            if L.hi:
                L.pipe([(43,s*167,188),(44,s*111,236),(54,s*94,254),(67,s*77,316)],6.41,Gasket,6,samples=6)
        for i in range(8):
            p=az(tau*i/8)*185+Z*48.41
            L.pin(p,7.14,9.24,Iron,Z,6)
    # Parabolic reflector in its own local basis, aperture facing +X.
    # Radial panels use separate front and rear finishes and a rolled rim.
    radius=359.71
    f=284.31
    pitch=37.11
    center=v((-61.13,0,573.14))
    with L.at(center,angles=(0,-pitch,0)):
        a=np.linspace(0,tau,L.pick(41,25,13))
        r=np.linspace(13.71,radius,L.pick(10,6,4))[:,None]
        depth=r*r/(4*f)
        pan=pts(depth,r*np.cos(a),r*np.sin(a))
        normal=unit(pts(1,-r*np.cos(a)/(2*f),-r*np.sin(a)/(2*f)))
        uv=pan[...,1:]/(2*radius)+.5
        front=paint('fbf9e9',.48,.41,.5)
        back=paint('abb3a8',.66,.35,.74)
        L.grid(pan,front,normal,uv=uv,wrap=True)
        L.grid(pan-X*5.81,back,-normal,uv=uv,wrap=True)
        L.grid([pan[-1]-5.81*X,pan[-1]],Zinc,N=np.broadcast_to(pts(0,np.cos(a),np.sin(a)),(2,len(a),3)))
        L.pin((-36,0,0),51.63,42.71,Iron,X,L.pick(17,9,6))
        L.pin((-132,0,0),97.61,111.41,SteelBlue,X,L.pick(18,11,7))
        for s in [-1,1]:
            L.rod((-121,103*s,4),(-121,0,4),34.11,Iron,L.pick(10,6,4))
        for i in range(L.pick(16,12,6)):
            angle=i*tau/L.pick(16,12,6)
            d=v((0,cos(angle),sin(angle)))
            edge=d*radius+X*(radius**2/(4*f)-5)
            root=d*79-X*82
            tie(L,root,edge,9.81,SteelBlue,True)
            if L.hi:
                path=depth*X+r*d
                L.pipe(path+X*1.07,1.18,Steel,4,caps=False)
                for k,v0 in [(3,.16),(6,.51)]:
                    a0=path[k]-X*5.81
                    a1=blend(root,edge,v0)
                    tie(L,a0,a1,6.11,Galv)
                L.pipe(path-X*9.17,4.79,Steel,5,caps=False)
        if L.hi:
            for j in [3,6,9]:
                L.pipe(pan[j]+X*1.26,1.23,Pewter,4,closed=True)
        if L.mid:
            L.pipe(pan[-1]-X*3.06,5.91,Zinc,6,closed=True)
            L.latheRing((-65,0,0),111.41,7.01,Reinforced,L.pick(19,12,7),X)
        # Feed horn and secondary tripod struts.
        for j in range(4):
            a=pi*.25+.5*pi*j
            d=v((0,cos(a),sin(a)))
            p=d*316+X*(316**2/(4*f))
            q=d*29+X*(f+29.31)
            tie(L,p,q,8.36,Steel,True)
            if L.mid:
                L.pin(p,14.61,12.74,Pewter,X,8)
                tie(L,q-X*19,d*289+X*(289**2/(4*f)),4.36,Zinc)
        L.lathe(O,[(f-31,39.71),(f-24,42.76),(f+21,22.11),(f+36,25.89)],Reinforced,
                L.pick(15,9,6),axis=X,flat=True)
        L.pin((f+32,0,0),38.46,24.46,Offwhite,X,L.pick(14,8,6))
        L.pin((f+54,0,0),29.17,17.35,SteelBlue,X,L.pick(12,7,5))
        if L.hi:L.pin((f+71,0,0),16.6,13.41,Zinc,X,9)

def microwave(L,p,size,yaw):
    """Weather-sealed point-link housing and rear bracket."""
    with L.at(p,angles=(0,0,yaw)):
        L.lathe(O,[(-size*.34,size*.44),(-size*.27,size*.89),(-size*.11,size),(size*.28,size),(size*.36,size*.91)],
                Painted,L.pick(14,9,6),X,flat=True)
        L.disc(X*size*.367,size*.89,Offwhite,X,L.pick(14,9,6))
        if L.mid:
            L.lathe(O,[(size*.19,size*1.01),(size*.28,size*1.01)],Pewter,L.pick(14,9,6),X,caps=False)
            L.pin(X*(-size*.34),size*.27,size*.77,Iron,-X,7)
            if L.hi:
                L.rect(X*(size*.37),size*.51,size*.21,'tag',X)
                L.box((-size*.71,0,-size*.33),(size*.5,size*.66,size*.33),Sheet,2.1)

def mast(L):
    L.strength=.31;L.radius=84
    # Square tower with widths chosen at the splice elevations.
    # A narrow, alternating red and white aerial continues above the frame.
    L.box((0,0,12.61),(581.26,581.26,25.22),Concrete,L.pick(5.3,0,0))
    count=L.pick(35,29,23)
    z=np.linspace(27,11941,count+1)
    w=np.interp(z,[27,4300,8400,11941],[232,174,113,68])
    radius=np.interp(z,[27,4300,8400,11941],[15.41,11.02,8.67,7.71])*L.pick(1.11,1.39,1.84)
    def paintAt(z):
        if z<5610:return SteelBlue
        return Painted if floor((z-5610)/948)%2==0 else AirRed
    corners=[]
    for i in range(4):
        d=az((i+.5)*pi/2)*sqrt(2)
        stations=z[:,None]*Z+w[:,None]*d
        corners.append(stations)
        p0=d*232
        L.box(p0+Z*77,(106,106,108),Concrete,L.pick(4.11,0,0))
        L.box(p0+Z*133,(89.41,89.41,13.84),Iron)
        if L.hi:
            for s in [-1,1]:
                for t in [-1,1]:bolt(L,p0+v((32*s,32*t,139)),Z,5.37)
        for j in range(count):
            L.pipe(stations[j:j+2],radius[j:j+2],paintAt(z[j]),L.pick(7,4,3),caps=False)
            if L.hi and (j%3==0 or j<3):
                p=stations[j]
                L.rod(p-Z*14,p+Z*14,radius[j]*1.23,Reinforced,7,caps=False)
    for i in range(4):
        a,b=corners[i],corners[i-1]
        for j in range(count):
            paint=paintAt(z[j])
            tube=np.interp(z[j],[27,11941],[12.63,7.11])*L.pick(1.08,1.36,1.71)
            if j==0 and i==0:
                # The ground service area is accessed through this opening.
                for src in [a,b]:
                    tie(L,src[0]+Z*215,blend(a[1],b[1],.5),tube,paint)
                continue
            s=(i+j)%2
            tie(L,a[j+s],b[j+1-s],tube,paint)
            if L.hi or L.mid and j<6:tie(L,b[j+s],a[j+1-s],tube,paint)
            if L.mid or j%2==0:tie(L,a[j+1],b[j+1],tube*.91,paint,True)
    for k,z0 in enumerate([3681,7002,10141,11939]):
        w0=np.interp(z0,z,w)
        dx=w0*2+112
        L.box((0,0,z0),(dx,dx,15.41),Reinforced,top=DeckSteel)
        if L.mid:
            wraprail(L,(0,0,z0+8),dx-13,dx-13,AirRed if k%2 else Painted,98)
            for j in range(4):
                d=az((j+.5)*pi/2)*sqrt(2)
                tie(L,d*w0+(z0-117)*Z,d*(w0+41)+Z*(z0-5),8.36,SteelBlue)
                if j%2==0:lamp(L,d*(w0+49)+Z*(z0+106),10.71)
    # Twin feeder trunks and high level service ladder.
    if L.mid:
        L.pipe([(0,87,42),(0,82,5061),(0,47,9012),(0,33,11971)],8.71,Gasket,L.pick(6,4,3))
        tie(L,(-47,41,61),(-37,31,11500),7.13,Zinc)
        if L.hi:
            ladder(L,(67,0,26),3722,0,True,Zinc,54,0)
            for z0 in np.arange(221,3551,447):
                w0=np.interp(z0,z,w)
                for s in [-1,1]:tie(L,(67,s*27,z0),(w0,s*w0,z0),6.39,Iron,True)
    for i,(z0,yaw,size) in enumerate([(6334,92,87),(8467,-11,94),(9231,178,81),(10734,-84,115),(11121,13,73)]):
        w0=np.interp(z0,z,w)
        d=az(radians(yaw))
        p=d*(w0+43)+z0*Z
        microwave(L,p,size,yaw)
        if L.mid:tie(L,p,d*33+z0*Z,27.41,Iron,True)
    # Antenna sectors mounted in matched groups on spreaders.
    for j,z0 in enumerate([9971,11511]):
        for i in range(4):
            d=az(i*pi/2);u=az(i*pi/2+pi/2)
            center=Z*z0+d*154
            L.box(center,(21.74,67.43,254),Offwhite,L.pick(5.71,0,0),angles=(0,4.41,i*90))
            if L.mid:
                for s in (-1,1):
                    q=center+s*Z*83
                    tie(L,q,q-d*113,12.41,SteelBlue,True)
                    if L.hi:
                        L.box(q-d*23,(34.41,48.74,29.71),Zinc,angles=(0,0,i*90))
                        L.pipe([q-d*27,q-d*62-Z*61,q-d*95-Z*111],4.24,Gasket,5)
    L.lathe((0,0,11936),[(0,58),(196,47),(287,37)],Painted,L.pick(11,7,5))
    for i in range(5):
        h=12201+i*232
        L.lathe(O,[(h,31.61-i*3.71),(h+233,27.91-i*3.71)],AirRed if i%2==0 else Painted,L.pick(9,6,4))
    lamp(L,(0,0,13361),18.1)
    if L.mid:
        # Weatherproof power hut and conduit at the bottom of the structure.
        L.box((-54,28,149),(218,271,251),Offwhite,L.pick(3.17,0,0))
        L.box((-54,28,277),(243,301,17),SteelBlue)
        door(L,(55.61,80,28),91,212,SteelBlue,X)
        grille(L,(55.71,-49,151),89,111,X,Iron)
        L.rect((55.61,-49,73),64,33,'warning')
        if L.hi:
            for s in [-1,1]:
                p=v((-48,92*s+14,280))
                conduit(L,[p,p+Z*43,(0,88*s,358),(0,53,437)],7.41,Pewter,False)
            L.box((69,29,36),(42,241,24),Concrete)
            for i in [-1,1]:
                L.box((-54,27+136*i,153),(83,27,84),Sheet,2.81)
                grille(L,(-54,27+150*i,153),68,63,Y*i)

MODELS=dict(Radar=radar,Dish=dish,Mast=mast)
if __name__=='__main__':dockrun(MODELS)
