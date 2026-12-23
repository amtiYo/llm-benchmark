"""Layered polymer flares, formed tank cover, saddle and recessed lighting."""
from quad_core import *
def patch(path,normal,m,smooth=True,uv=None):
    # Connect two adjacent contour lines. Preserve the crisp creases
    # across ridges while following the longer curvature of the fairing.
    first,second=zip(*path)
    def nn(i):
        d=(first[min(i+1,len(path)-1)]-first[max(i-1,0)])
        n=d.cross(second[i]-first[i]).unit()
        return -n if n.dot(normal)<0. else n
    for i,((a,b),(c,d))in enumerate(pairs(path)):
        if smooth:n=(nn(i),nn(i),nn(i+1),nn(i+1))
        else:
            n=(c-b).cross(d-a).unit()
            if n.dot(normal)<0:n=-n
        if uv is not None:
            face([a,b,d,c],m.m(mapping=None),n,[uv(i,a),uv(i,b),uv(i+1,d),uv(i+1,c)])
        else:quad(a,b,d,c,m,n)
def flare(front,f):
    # Inner and outer rolled edges on each of the four corners. The inside
    # profile follows the swept tread, including full steering and bump travel.
    xz=[(28.,33.,36.,49.),(29.3,52.,55.,54.),(32.,61.,64.,57.),
        (37.,70.,74.,61.),(45.,77.,81.,64.),(56.,82.,86.,66.1),
        (67.,83.,87.,67.),(78.,82.4,86.,66.7),(87.,79.8,84.,65.4),
        (97.,74.8,79.,61.3),(104.,67.,72.,53.),(108.,61.,65.,48.)]
    if front:
        xz=[(x,z,q,min(w+extra,67.))for (x,z,q,w),extra in zip(xz,(5.,9.1,7.3,4.,1.3,.0,.0,.0,.0,.0,.0,.0))]
    else:
        xz=[(x,z,q+(1.-abs(x-69.)/45.)*2.,w)for x,z,q,w in xz]
        xz[-2:]=[(103.,66.,73.,61.),(106.,56.,63.,57.)]
    tracks=[]
    for x,z,h,w in xz:
        # Keep the vertical kickboards and tip tapers outboard of the rider.
        iy=19. if x<54. else 14.
        k=1. if x>40. else .71
        top=5.*k+(2.07 if not front else .0)
        profiles=[V(x,iy,h+top+1.),V(x,w*.51,h+top+1.1),V(x,w-.22*w,h+top*.87),
              V(x,w-7.,h+2.7),V(x,w-4.,h+.51),V(x,w-1.6,h+.81),
              V(x,w,h-.76),V(x,w,z+.8),V(x,w-1.51,z),V(x,w-7.,z+.41),
              V(x,iy,z+1.3)]
        tracks.append(profiles)
    if f:
        materials=[SHELL,SHELL,GUARD,ARMOR,HARD,FENDER,FENDER,TRIM,DIRT,TRIM,FENDER]
        normals=[Z,Z,Z,Z+Y,Z,Y,Y,Y-Z,-Z,-Z,-Y]
        arc=[.0]
        for a,b in pairs(tracks):arc.append(arc[-1]+(b[6]-a[6]).length())
        def chart(i,p):
            u=(arc[i]+7.)/(arc[-1]+14.)
            v=(p.y+tracks[i][6].z-p.z-3.)/84.
            if not front:u=1.-u
            if forge.M.mat.y.y<0.:v=1.-v
            return sat(u),sat(v)
        for j in range(len(tracks[0])):
            k=(j+1)%len(tracks[0])
            patch([(p[j],p[k])for p in tracks],normals[j],materials[j],True,chart)
        for t in (0,-1):face(tracks[t],FENDER,X if t else -X)
        # Injection-moulded fender extension and riveted rub rail.
        pipe0([p[6]+Y*.13 for p in tracks],.66,HARD,6)
        pipe0([p[3] for p in tracks],.54,PINE,5)
        for i in (0,2,4,6,8,10):
            p=tracks[i]
            q=mix(p[6],p[7],.52)
            cap(q,Y,.61,CRANK,True)
            cap(p[3]+Z*.49,Z,.57,CRANK,False)
        for i,j in ((1,4),(7,10)):
            pts=[(p[3]+Z*.27,p[2]+Z*.23)for p in tracks[i:j+1]]
            patch(pts,Z,ARMOR,False)
        # Split lips protect the rider's shins from mud kicked off the tire.
        faceplate=[V(x,52.,z)for x,z in ((25.7,34.),(29.,34.),(31.,54.),(35.,69.),
                   (29.,62.),(26.,49.))]
        shell(faceplate,Y,27.,FENDER,.61)
        for z in (38.,44.,50.,56.):
            a=V(25.71+(z-38.)*.119,27.,z)
            bar(a,a+Y*23.,1.61,1.34,HARD)
        # Replaceable ABS stone guard and contrasting upper rail.
        lip=[V(25.31,23.,36.),V(28.51,25.,60.),V(32.4,26.,68.),
             V(32.97,52.,68.),V(29.1,52.,55.),V(26.,47.,36.)]
        polygon(lip,-X,TRIM)
        m1=V(30.21,39.,65.)
        badge(m1,-X,9.17,6.11,'qpressure' if front else'qwarn',MARK,HARD,False)
        for s in S:cap(m1+Y*(s*6.67),-X,.56,ALU,False)
        # Longer, flexible rear flap with a formed lower lip.
        if not front:
            path=[V(106.31,y,z)for y,z in ((32.,66.),(57.,66.),(64.,48.),(63.,23.),
                  (59.,18.),(39.,18.),(33.,29.))]
            shell(path,X,1.47,FENDER,.61)
            for y in (38.,49.,60.):cap((106.33,y,53.),X,.67,HARDWARE)
            for z in (22.,25.,28.):
                bar((106.51,39.,z),(106.51,59.,z),1.21,.86,HARD)
            panel((106.37,48.,41.),Y*19.4,Z*6.13,MARK.uv('qangle'),X)
    else:
        simple=[[p[i]for i in (0,3,6,8,10)]for p in tracks]
        skin(simple,lambda i,j:SHELL if j<2 else FENDER,False)
        if not front:box((105.,47.,42.),(2.1,28.,47.),FENDER)
def optics(front,f,damaged):
    # The lamp pods taper toward the center grille and carry a separate
    # lamp bank, vertical edge strip, protective bezel and tinted eyebrow.
    with frame((103. if front else 106.,31. if front else 39.,79. if front else 81.),Z,-6. if front else -3.):
        profile=[(-13.,-2.),(-8.1,-5.47),(6.1,-5.61),(12.3,-1.7),(13.1,4.41),
                 (7.4,6.19),(-9.13,6.17),(-13.1,3.83)]
        pts=[V(1.11,y,z)for y,z in profile]
        shell(pts,X,9.3,DARK,1.03 if f else .0)
        inset=[V(1.51,y*.89,z*.87)for y,z in profile]
        shell(inset,X,1.63,TRIM,.49 if f else .0)
        body=BULB if front else TAIL
        if damaged:body=body.m(glow=.0)*.32
        box((1.57,.0,.0),(1.21,18.1,6.33),INK,.47 if f else .0)
        panel((2.21,.0,.0),Y*17.67,Z*5.87,body,X)
        if f:
            for y in (-8.94,-4.41,.0,4.41,8.94):
                bar((2.27,y,-3.),(2.27,y,3.),.37,.37,CRANK)
            strip((2.23,-8.7,3.17),(2.23,9.17,3.17),.51,X,STEEL)
            for y,z in ((-10.,1.76),(10.,2.11),(-7.3,-4.39),(6.7,-4.3)):
                cap((1.57,y,z),X,.37,HARDWARE,False)
            for j in (-1,1):
                m=INK if damaged else REFLECT if front else STOP
                panel((2.13,4.3*j,4.11),Y*8.27,Z*1.03,m,X)
            bar((1.63,-11.,5.46),(1.63,11.,5.46),3.41,1.34,ARMOR,.41)
            if damaged:
                ding((2.34,3.1,-.1),X,2.1,IRON)
                for k in (.0,1.64,-2.91):
                    strip((2.31,3.1,-.1),(2.31,-8.,k),.31,X,INK)
        # Outboard marker.
        lamp((-3.1,12.41,.0),Y,1.44,INK if damaged else REFLECT if front else STOP,f)
def fairing(f,damaged):
    # Ribbed bonnet follows the tank, then climbs into the support for the
    # fixed cluster. Wide haunches cover the two suspension towers.
    loft=[(-103.,27.,86.,74.),(-91.,33.,93.,73.),(-71.,33.,93.,71.),
          (-55.,26.,89.,61.),(-43.,20.,81.,57.),(-22.,16.8,76.,57.),
          (-5.,16.,78.,64.),(9.,17.,88.,63.),(21.,21.,96.,61.),
          (33.,25.,101.,62.),(44.,28.,104.,61.),(58.,27.,100.,67.),
          (73.,26.,94.,70.),(87.,24.,93.,69.),(99.,21.,89.,67.),(103.,18.,83.,74.)]
    profiles=[]
    for x,w,u,d in loft:
        q=[(0.,u),(w*.66,u-.44),(w*.92,u-3.1),(w,u-6.1),(w*.91,d+4.),(w*.61,d)]
        path=[V(x,y,z)for y,z in q]
        path+=[V(x,-y,z)for y,z in reversed(q[1:])]
        profiles.append(path)
    skin(profiles,lambda i,j: SHELL if j in (0,1,2,8,9,10)else ARMOR if j in (3,7) else FENDER,smooth=False)
    for s in S:
        with frame(axes=sym(s)):
            for t in S:
                with frame(axes=(X*t,Y,Z)):
                    flare(t>0,f)
                    optics(t>0,f,damaged and (s==t))
            if f:
                # The outer tank cover and its inner black side vent are
                # separated by a raised rib of olive polymer.
                path=[V(x,21.44,z)for x,z in ((-37.,66.),(-32.,74.),(-11.,78.),(5.,83.),
                      (21.,85.),(29.,79.),(23.,68.),(11.,59.),(-19.,58.))]
                shell(path,Y,6.11,SHELL,1.37)
                vent=[V(x,21.6,z)for x,z in ((-29.,66.),(-21.,73.),(12.,78.),(6.,69.),(-5.,63.))]
                shell(vent,Y,.77,FENDER,.31)
                for i in range(5):
                    x=-23.+6.2*i
                    bar((x,22.17,66.4+i*.44),(x+5.,22.17,72.+i*.71),1.01,1.37,IRON,.31)
                pipe0([(-39.,20.,67.),(-28.,21.69,76.),(-12.,21.69,78.),
                     (6.,21.69,84.),(21.,21.69,86.),(30.,21.69,78.)],.66,PINE,7)
                for x,z in ((-34.,69.),(-14.,75.),(1.,81.),(19.,82.),(22.,71.),(-4.,61.)):
                    cap((x,21.79,z),Y,.54,HARDWARE)
                badge((-27.,21.7,65.7),Y,9.13,5.91,'qserial',MARK,DARK,False)
                # Chamfered side cowl alongside the steering boss.
                path=[V(x,28.17,z)for x,z in ((24.,85.),(33.,97.),(43.,99.),(57.,94.),
                      (55.,86.),(41.,78.),(29.,76.))]
                shell(path,Y,7.23,SHELL,1.12)
                badge((39.,28.23,89.41),Y,14.61,9.67,'qside',MARK,PINE,True)
                for x,z in ((27.,85.),(32.,93.),(49.,91.),(41.,81.)):
                    cap((x,28.26,z),Y,.61,CRANK)
                bar((31.,22.,95.),(42.,24.,99.),.94,1.31,ARMOR)
                bar((52.,22.,97.),(65.,24.,92.),.94,1.31,ARMOR)
                # Under-seat side hoops also conceal the battery harness.
                pipe0([(-50.,19.,79.),(-39.,20.1,79.),(-12.,18.1,75.),(.0,18.,77.)],1.53,TRIM,8)
                for i in range(2):
                    pipe0([(-52.,17.3,78.-3.*i),(-39.,19.,77.-3.*i),
                          (-26.,18.6,72.-3.*i),(-18.,16.,64.-3.*i)],.64,CABLE)
                if damaged and s>0:
                    for x,z in ((32.,82.),(44.,96.),(25.,85.)):
                        ding((x,28.53,z),Y,1.66)
    if f:
        with frame((24.,.0,97.1),Y,-20.):
            box((.0,.0,-1.83),(17.3,23.1,4.16),TRIM,1.04)
            cylinder((.0,.0,-.17),(.0,.0,1.73),6.31,IRON,17)
            cylinder((.0,.0,1.61),(.0,.0,3.31),5.41,MATT,23,bv=.47)
            cylinder((.0,.0,3.31),(.0,.0,3.61),4.61,HARD,17)
            sticker((.0,.0,3.63),Z,7.1,5.41,'qfuel',MARK)
            for i in range(10):
                a=i*36.
                p=V(5.41*cosd(a),5.41*sind(a),2.3)
                cylinder(p-Z*.74,p+Z*.67,.51,TRIM,5)
            for s,t in corners:cap((s*6.7,t*9.31,.29),Z,.51,CRANK)
        # Wired ignition switch and high/low selector at the rider's knee.
        with frame((33.,-14.4,100.3),Y,-19.):
            box((.0,.0,-1.),(19.2,8.11,4.61),TRIM,1.06)
            cylinder((.0,.0,1.13),(.0,.0,2.31),2.91,STEEL,13)
            cylinder((.0,.0,2.23),(.0,.0,2.69),2.46,INK,12)
            box((.0,.0,3.64),(1.16,4.33,2.93),RUBBER,.43)
            pipe0([(-.51,-1.7,4.1),(-1.6,-2.41,4.3),(-4.3,-2.,2.61),
                 (-7.21,1.3,1.61),(-9.31,3.41,1.34)],.24,ALU,5)
            box((-7.,-1.1,1.61),(5.33,2.71,.66),RESCUE,.21)
        with frame((32.6,14.,99.4),Y,-19.):
            box((.0,.0,-.37),(18.,9.,5.16),TRIM,.91)
            panel((.0,.0,2.26),Y*7.66,X*16.1,TAR,Z)
            sticker((-4.33,.0,2.29),Z,6.51,5.11,'qrange')
            bar((2.3,.0,2.1),(.41,.0,9.33),1.47,1.63,STEEL,.39)
            box((.31,.0,9.53),(4.71,6.21,3.74),HARD,1.38)
            sticker((.31,.0,11.43),Z,4.71,2.47,'qboot')
        # High-mounted intake and paired retaining bands.
        for s in S:
            with frame(axes=sym(s)):
                bar((44.,15.,89.),(57.,18.,102.),4.3,5.7,TRIM,1.03)
                box((54.,17.,101.),(11.61,7.61,6.83),HARD,1.67)
                panel((54.,17.,104.47),X*8.67,Y*5.71,MARK.uv('qgrill'),Z)
def saddle(f):
    # A narrow, grippy saddle rises into the front cover. The rider's hip
    # pivots are above the depressed central section of the foam.
    rows=[(-54.,.0,11.,80.,86.),(-51.,.0,16.,76.,90.),(-44.,.0,18.,73.,89.7),
          (-36.,.0,17.3,73.,86.7),(-24.,.0,15.3,74.,84.61),(-11.,.0,13.7,74.,84.7),
          (-2.,.0,12.1,76.,85.71),(8.,.0,10.7,79.,90.41),(14.,.0,7.1,84.,91.61)]
    profiles=[]
    for x,y,w,b,t in rows:
        path=[V(x,y+.0,t),V(x,.66*w,t-.31),V(x,.89*w,t-1.43),
              V(x,w,t-3.1),V(x,.97*w,b+1.47),V(x,.66*w,b)]
        path+=[V(p.x,-p.y,p.z)for p in reversed(path[1:])]
        profiles.append(path)
    skin(profiles,lambda i,j:SEAT if j in (0,1,9,10)else VINYL if j in (2,3,7,8) else TRIM,smooth=True)
    if f:
        for i in (2,9):
            pipe0([p[i]for p in profiles],.31,PAD,6)
            for p,q in pairs([v[i] for v in profiles]):
                count=max(1,int((q-p).length()/1.1))
                for j in range(count):
                    a=mix(p,q,j/count);b=mix(p,q,(j+.51)/count)
                    strip(a+Z*.34,b+Z*.34,.081,Z,STITCH)
        for x in (-34.,-30.,-26.,-22.,-18.,-14.,-10.):
            q=np.interp(x,[r[0]for r in rows],[r[4]for r in rows])
            pipe0([(x,-10.51,q-.26),(x,-5.,q-.11),(x,.0,q+.04),(x,5.,q-.11),(x,10.51,q-.26)],.43,VINYL,6)
        for s in S:
            box((-39.,s*17.71,80.7),(11.3,1.36,5.8),WEB,.56)
            cap((-43.,s*18.43,80.7),s*Y,.51,BRASS)
            cap((-35.,s*18.43,80.7),s*Y,.51,BRASS)
def skin_all(f,damaged=False):
    fairing(f,damaged)
    saddle(f)
if __name__=='__main__'and STAGE:
    for f in (True,False):
        m=start('Skin'if f else'SkinLow')
        skin_all(f)
        finish(m,31 if f else 12,17.)

