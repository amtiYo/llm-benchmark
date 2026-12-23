"""Power generation, light tower, mobile supplies and camouflage shade."""
from workshop import *

def tent(L):
    L.radius=12;L.strength=.22
    # Open-sided field shelter. Pitch at the center falls to the side tubes,
    # leaving a clear floor and space to move under the net.
    def roof(u,t):
        x=u*269.4;y=t*319.6
        edge=np.maximum(np.abs(u),np.abs(t))
        x+=np.sin(11.9*t+2.7)*1.9*edge**7
        y+=np.cos(8.27*u+t)*2.1*edge**7
        z=287.86-63.31*np.abs(u)-5.46*(1-t*t)
        z+=1.46*np.cos(t*18+u*5.2)+1.23*np.sin(u*19.77-t*7.9)
        z-=2.34*np.cos(u*14.37+t*27.11)*edge**5
        return np.stack((x,y,z),axis=-1)
    nx,ny=L.pick(29,15,7),L.pick(33,17,7)
    a,b=np.meshgrid(np.linspace(-1,1,nx),np.linspace(-1,1,ny))
    rng=np.random.default_rng(411)
    if L.hi:
        a[1:-1,1:-1]+=rng.uniform(-.021,.021,a[1:-1,1:-1].shape)
        b[1:-1,1:-1]+=rng.uniform(-.019,.019,b[1:-1,1:-1].shape)
        a[:,nx//2]=0
    P=roof(a,b)
    N=unit(np.cross(deriv(P,1),deriv(P,0)))
    uv=np.stack([a*.5+.5,b*.5+.5],axis=-1)
    tris=[]
    for j in range(ny-1):
        for i in range(nx-1):
            t=j*nx+i
            wear=(.014 if i not in (0,nx-2) and j not in (0,ny-2) else .079)
            for tri in ((t,t+1,t+1+nx),(t,t+nx+1,t+nx)):
                if not L.hi or rng.random()>wear:tris.append(tri)
    L.mesh(P,N,uv,tris,'net')
    L.mesh(P-N*.37,-N,uv,tris,fade('net',.76))
    if L.mid:
        for index,path in enumerate([P[0],P[-1],P[:,0],P[:,-1]]):
            q=path.copy()
            q[:,2]-=rng.uniform(4.86,17.42,len(q))
            angle=np.linspace(0,1,len(q))
            q[:,1 if index>1 else 0]+=rng.uniform(-2.87,2.77,len(q))
            uv=np.stack(np.meshgrid(angle,[.11,.16]),axis=-1)
            M=np.stack([path,q])
            n=unit(np.cross(deriv(M,1),deriv(M,0)))
            L.grid(M,'net',N=n,uv=uv)
            L.grid(M-n*.37,'net',N=-n,uv=uv)
            if L.hi:
                for j in range(2,len(q)-2,5):
                    a,b=q[j],q[j+1]
                    tip=mix(a,b,.72)-Z*rng.uniform(6,23)
                    L.face([a,b,tip],'net',n[1,j],[(.13,.37),(.19,.37),(.17,.43)])
                    L.face([a,b,tip],'net',-n[1,j],[(.13,.37),(.19,.37),(.17,.43)])
    # Longitudinal ridge and rails. The triangular braces sit against the
    # edges so a player walking or firing inside has an uninterrupted view.
    L.rod((0,-301,281.75),(0,301,281.75),3.12,Field,L.pick(8,6,4))
    for sign in (-1,1):
        y=sign*299
        L.rod((-249,y,224.36),(0,y,283.1),2.79,Field,L.pick(7,5,4))
        L.rod((0,y,283.1),(249,y,224.36),2.79,Field,L.pick(7,5,4))
        L.rod((249*sign,-299,223.49),(249*sign,299,223.49),2.81,Olive,L.pick(7,5,4))
        if L.mid:
            L.rod((-249,y,223.71),(249,y,223.71),2.11,Olive,L.pick(6,4,4))
            L.rod((0,y,224),(0,y,282),2.43,Field,L.pick(6,4,4))
        for side in (-1,1):
            x=249*side
            L.rod((x,y,0),(x,y,227.31),3.34,Field,L.pick(8,6,4))
            if L.mid:
                L.box((x,y,1.43),(16,16,2.86),Iron)
                L.rod((x,y,175.11),(x,y-sign*57.64,223.84),2.14,Olive,5)
                for z in [99,211]:
                    L.rod((x,y,z),(x,y,z+7.61),3.79,Pewter,6,caps=False)
                if L.hi:
                    L.rod((x,y,220.3),(side*269.41,sign*168.31,5.1),.59,Khaki,4)
                    L.rod((x,y,220.3),(side*131.14,sign*319.41,3.8),.54,Khaki,4)
                    for point in [(side*269.41,sign*168.31,0),(side*131.14,sign*319.41,0)]:
                        L.pin(point,1.88,11.3,Iron,Z,5)
                        L.pin(v(point)+Z*8.1,2.4,2.61,Saffron,Z,5)
                    L.rod((x,y,88),(x,y,95.74),3.56,Saffron,7,caps=False)
                    L.rod((x,y,96.32),(x,y,98.61),3.56,Black,7,caps=False)
    if L.hi:
        # A slack service cord under the ridge.
        q=np.linspace(-297,297,15)
        L.pipe(np.c_[np.full_like(q,8),q,274.39-27.31*(1-(q/297)**2)],.58,Black,4,caps=False)
        for j in [3,7,11]:
            z=274.39-27.31*(1-(q[j]/297)**2)
            L.rod((8,q[j],z-7.7),(8,q[j],z),1.81,Gasket,5)
            L.rod((8,q[j],z-14.79),(8,q[j],z-6.61),2.84,Glass,7)
            L.rod((8,q[j],z-7.31),(8,q[j],z-5.31),5.24,Field,8)

def vent(L,p,width,height,normal=X,paint=Field,horizontal=True):
    p=v(p);u,d=basis(normal)
    L.rect(p,width,height,'grate',normal)
    if L.hi:
        if horizontal:
            num=max(3,min(7,round(height/7.9)))
            for z in np.linspace(-height*.44,height*.44,num):
                q=p+normal*.57+d*z
                L.beam(q-u*(width*.47),q+u*(width*.47),2.28,1.17,paint,normal=Z)
        else:
            for x in np.linspace(-width*.45,width*.45,7):
                q=p+normal*.63+u*x
                L.beam(q+d*(height*.47),q-d*(height*.47),1.7,1.27,paint,normal=normal)

def generator(L):
    L.radius=21;L.strength=.47
    # Forklift runners, belly tank, welded louvered housing.
    for s in (-1,1):
        L.box((s*46.28,0,6.17),(21.64,206.14,12.34),Iron,L.pick(1.05,0,0))
    L.box((0,0,17.31),(136.27,209.83,20.72),Obsidian,L.pick(1.47,0,0))
    L.box((0,0,76.26),(128.81,202.49,108.81),Field,L.pick(2.42,1.76,0))
    L.box((0,0,130.81),(132.71,206.11,6.16),Olive,L.pick(.89,0,0))
    if L.far:
        L.rect((64.5,-50,83),72,56,'grate')
        L.rect((64.56,39,89),44,44,'controls')
        L.rect((0,101.31,77),84,84,'grate',Y)
        L.rect((0,-101.31,77),84,84,'grate',-Y)
        return
    for s in (-1,1):
        for k in (-1,1):
            L.box((s*60.7,k*99.27,77.24),(9.27,8.42,105.38),Olive)
            L.rect((68.21*s,45.71*k,17.71),22.31,10.38,Black,X*s)
            L.rect((68.24*s,86.84*k,17.76),27.89,6.85,'stripe',X*s)
            L.box((s*64.8,k*47.63,78.02),(1.72,89.43,91.46),Gasket)
            L.box((s*65.52,k*47.63,78.84),(2.14,86.87,88.36),Olive,L.pick(.72,0,0))
            if L.hi:
                for z in (47.41,106.13):
                    L.box((s*66.68,k*89.11,z),(2.31,6.63,9.43),Pewter)
                    L.rod((s*67.51,k*91.81,z-5.24),(s*67.51,k*91.81,z+5.23),1.26,Steel,5)
                L.box((s*66.72,k*9.42,71.9),(1.29,6.38,16.91),Gasket,.43)
                L.pipe([(s*66.99,k*9.43,66.61),(s*69.21,k*9.43,67.49),
                        (s*69.21,k*9.43,76.88),(s*66.99,k*9.43,78.11)],.73,Iron,5,caps=False)
                L.disc((s*67.44,k*9.41,65.48),1.11,Bolt,s*X,6)
        vent(L,(0,s*101.31,77.89),97.61,78.71,s*Y,paint=Field,horizontal=False)
        for k in (-1,1):
            L.box((k*48.81,s*101.61,78.06),(4.13,2.22,82.48),Olive)
            L.box((0,s*101.56,77.69+k*40.48),(101.29,2.48,3.62),Olive)
        L.rect((-44.33,s*101.57,29.52),16.7,7.37,'tag',s*Y)
        vent(L,(66.68*s,-52.48,87.82),64.13,55.69,s*X,paint=Field)
        L.rect((66.71*s,-50.13,45.61),24,9,'serial',s*X)
        if s==1:
            L.box((67.11,49.16,89.89),(2.26,55.41,56.31),Iron,L.pick(.6,0,0))
            L.rect((68.36,49.16,89.89),53.41,53.79,'controls')
            L.rect((66.87,47.26,48.88),35.81,15.46,'warning')
            if L.hi:
                L.pin((68.31,34.41,77.44),5.19,1.32,Saffron)
                L.pin((69.48,34.41,77.44),3.63,1.94,Red)
                for y in (33.36,49.57,65.86):
                    L.latheRing((68.63,y,100.16),6.55,.47,Galv,n=13,axis=X)
        else:
            L.rect((-66.71,49.43,89.71),29.07,36.16,'hazard',-X)
            L.rect((-66.71,51.61,51.82),48.62,13.71,'serial',-X)
    L.pin((0,58,133.7),15.43,3.45,Iron,Z,12)
    L.pin((0,58,136.41),10.36,7.32,Pewter,Z,10)
    L.disc((0,58,143.84),7.68,Black,Z,9)
    L.pin((32,-77,133.41),8.23,3.22,Iron,Z,8)
    if L.hi:
        for s in (-1,1):
            for k in (-1,1):
                y=s*88.46
                L.pipe([(k*48,y-5.8,133.41),(k*48,y-5.8,141.4),(k*48,y-3.85,143.82),
                        (k*48,y+4.4,143.82),(k*48,y+5.9,141.3),(k*48,y+5.9,133)],1.43,Steel,sides=5,caps=False)
        L.box((0,0,134),(67.2,68.4,1.11),Field)
        L.rect((0,0,134.61),62.14,64.22,'grate',Z)

def light(L):
    L.radius=19;L.strength=.39
    # Generator trailer, draw bar, telescopic jack legs and wheel fenders.
    L.box((-16.22,0,40.31),(138.15,112.62,13.91),Iron,L.pick(1.27,0,0))
    L.box((-12.48,0,79.18),(126.96,108.61,67.51),Saffron,L.pick(2.37,1.14,0))
    L.box((-12.48,0,113.38),(129.72,110.71,5.46),Iron,L.pick(.82,0,0))
    for side in (-1,1):
        L.tire((-14,side*64,28.38),28.36,17.98,side*Y,Steel,profile=False)
        if L.mid:
            L.box((-14,side*65,61.32),(72.08,23.41,3.12),Iron)
            for s in (-1,1):
                L.box((-14+s*31.61,side*65,54.77),(19.31,23.41,3.12),Steel,angles=(0,s*42,0))
            vent(L,(-28.63,side*54.39,88.41),66.24,32.46,side*Y,Iron)
            L.rect((28.12,side*54.49,86),25.31,33.66,'hazard',side*Y)
            L.beam((32,side*42.82,37.28),(83.31,0,37.31),5.68,6.83,Pewter)
            for x in (-65,60):
                y=side*74.81
                L.beam((x*.81,side*46,41),(x,y,41),6.71,6.14,Steel)
                L.rod((x,y,4.52),(x,y,57.63),2.57,Pewter,L.pick(6,4,4))
                L.box((x,y,2.11),(14,13.9,4.22),Iron)
                if L.hi:
                    L.rod((x,y,29),(x,y,44),3.42,Saffron,6,caps=False)
                    L.rod((x-2,y,57.61),(x+8,y,57.61),1.11,Iron,5)
    L.rect((51.16,0,84.43),43.72,39.17,'controls')
    L.rect((-76.12,0,89.46),61.61,23.83,'chevron',-X)
    if L.mid:L.box((82.43,0,36.92),(11.31,12.89,9.17),Steel)
    else:L.box((64.73,0,36.92),(45.31,12.89,9.17),Steel)
    # Raising carriage and service cable.
    for j,(z0,z1,width,m) in enumerate([(115,151,27.18,Iron),(143,258,16,Galv),(251,399,11.31,Pewter),(390,535,8.62,Steel)]):
        L.box((-38,0,(z0+z1)*.5),(width,width,z1-z0),m,L.pick(.73,0,0))
        if L.mid:
            L.box((-38,0,z1-4),(width+3.16,width+3.16,9.41),Iron)
            L.rect((-38+width*.5+1.67,0,z1-4),width+2.61,7.81,'stripe')
    if L.hi:
        L.pipe([(-24,17,115),(-21,17,141),(-31,11,166),(-34,13,258),(-37,17,331),(-36,10,398),
                (-34,14,450),(-36,8,521),(-37,7,534)],1.24,Black,sides=5,caps=False)
        L.rod((-21.43,0,130),(-3.64,0,130),11.14,Pewter,9)
        L.pin((-6.96,0,130),6.38,4.73,Iron,X,7)
        L.pipe([(-1.87,0,130),(2.43,0,130),(2.43,12.24,138),(8.64,12.24,138)],1.29,Gasket,5,caps=False)
    L.box((-37.81,0,536.12),(8.18,156.71,8.67),Iron)
    for j in range(4):
        y=(j-1.5)*39.11
        with L.at((-33.76,y,553.16),angles=(0,22,(j-1.5)*11)):
            L.box((0,0,0),(15.12,34.31,26.43),Gasket,L.pick(1.69,0,0))
            L.rect((7.74,0,0),31.64,23.45,paint('f1f0dc',.26,.31,.16,tex='cloth',glow=1.13))
            if L.mid:
                L.box((-1.14,0,-13.21),(8.61,7.89,11.11),Steel)
                L.rect((-7.66,0,0),29.92,20.74,'grate',-X)
            if L.hi:
                for sign in (-1,1):
                    L.box((8.1,0,sign*11.83),(1.29,31.12,1.19),Galv)
                    L.box((8.1,sign*15.46,0),(1.29,1.16,23.11),Galv)
                for x in (-7.68,0,7.68):L.box((8.21,x,0),(.68,.77,23.11),Pewter)

def jerry(L,x,y,z,angle=0,col=Field):
    # External fuel and water cans carried with the trailer.
    with L.at((x,y,z),angles=(0,0,angle)):
        L.box((0,0,19.41),(16.52,33.14,38.82),col,L.pick(1.91,.73,0))
        L.box((0,-4,40.17),(12.48,26.81,5.81),col,L.pick(.91,0,0),angles=(-7,0,0))
        if L.mid:
            L.pipe([(0,-13.01,40),(0,-13.71,45.31),(0,-11.63,46.6),
                    (0,5.3,46.6),(0,6.6,41.43)],1.94,col,5,caps=False)
            L.pin((0,11.77,38.43),4.29,4.62,Iron,Z,7)
        if L.hi:
            for s in (-1,1):
                L.beam((8.27,-12.48,19.47+s*13.9),(8.27,12.49,19.47-s*13.9),1.57,.96,fade(col,.94),normal=X)

def cart(L):
    L.radius=16
    for side in (-1,1):
        L.tire((side*64.21,-25.34,29.52),29.49,18.19,side*X,Iron,profile=False)
        L.beam((side*42.2,52.37,50.83),(0,104.66,45.91),7.48,6.93,Iron)
    L.box((0,-18.54,54.23),(117.81,174.21,12.81),Field,L.pick(1.44,0,0))
    L.box((0,-18.54,60.89),(112.47,170.44,3.23),Wood)
    if L.mid:
        for j in range(3):
            z=68.82+j*12.23
            for sign in (-1,1):
                L.box((sign*56.1,-18.53,z),(3.36,170,11.61),woodcut(j*391+sign),L.pick(.31,0,0))
                L.box((0,-18.53+sign*84.67,z),(112.48,3.43,11.61),woodcut(j*117+sign),L.pick(.32,0,0))
        for sign in (-1,1):
            L.box((sign*65.34,-25.34,63.72),(24.12,74.98,3.57),Iron)
            for y in (-100.04,-60.12,16.06,63.82):
                L.box((sign*58.59,y,77.66),(4.73,6.12,48.91),Field)
                if L.hi:
                    for z in (69.19,92.88):L.pin((sign*60.91,y,z),1.36,.74,Bolt,sign*X,6)
            L.box((sign*55.14,-18.54,100.44),(6.37,174.6,4.28),Field)
        L.rect((0,-105.23,81.41),36,11.98,'serial',-Y)
        L.box((0,104.41,45.88),(12.31,11,8.92),Steel)
        L.rod((0,92,3.74),(0,92,57.14),2.89,Steel,6)
        L.box((0,92,1.92),(14,14,3.84),Iron)
    else:
        L.box((0,-18.54,82),(112,170,40),Wood)
    if L.mid:
        jerry(L,42.71,40.43,62.74,4,Field)
        jerry(L,22.94,40.42,62.74,-4,Khaki)
        jerry(L,3.7,40.24,62.74,1,Saffron)
    # Secured tarpaulin over mixed equipment.
    with L.at((0,-37.4,61.8)):
        p=[(4.52,47.81,52.92),(35.41,51.37,59.72),(51.36,50.84,58.49),
           (60.24,44.82,53.71),(65.11,35.87,47.26),(66.89,31.12,42.77)]
        def fold(x,y,z,a):
            wave=.71*np.sin(13*a+.1*z)+.61*np.cos(5*a+.07*z)+.42*np.cos(21*a-.08*z)
            return x+wave*np.cos(a),y+wave*np.sin(a),z+1.24*np.sin(5*a)+.52*np.cos(13*a)
        L.loft(p,cloth('7a7760'),n=L.pick(20,12,8),shape=.42,deform=fold)
        for y in (-32.11,27.63):
            L.strip([(-54.18,y,34.46),(-50.86,y,53.22),(-45.89,y,61.17),(-34,y,67.7),
                     (34,y,67.7),(45.71,y,61.01),(51.63,y,53.41),(54.19,y,36.44)],3.91,
                    cloth('514635'),cross=Y,back=True)
    if L.hi:
        L.pipe([(-22.47,60.19,73.31),(-12.17,56.22,99.84),(-13.31,33.61,112.24),
                (-38.71,30.23,110.24),(-41.92,21.32,89.47)],2.41,Iron,sides=7)

MODELS=dict(Tent=tent,Gen=generator,Light=light,Cart=cart)
if __name__=='__main__':run(MODELS)
