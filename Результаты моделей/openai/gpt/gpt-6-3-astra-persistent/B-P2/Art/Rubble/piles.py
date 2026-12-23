"""Compose layered debris on a centimeter-scale vertical support map.
The same transforms place both LODs, even when small chips are dropped.
"""
from fracture import *

class Bed:
    """Rasterize each successive object into floor and ceiling spans. A short
    interlock seats fractured edges into the smaller rubble below them.
    """
    def __init__(self):
        self.h=np.zeros((512,512))
    def ranges(self,r,f):
        p=r['pos'].astype(float)
        p[:,:2]+=256
        xy0=np.floor(p[:,:2].min(0)).astype(int)
        xy1=np.ceil(p[:,:2].max(0)).astype(int)
        assert np.all(xy0>=0) and np.all(xy1<512),(xy0,xy1)
        p[:,:2]-=xy0
        x,y=xy0
        X,Y=xy1
        window=self.h[y:Y+1,x:X+1]
        lower=np.full_like(window,np.inf)
        upper=np.full_like(window,-np.inf)
        for q in p[f]:
            a,b,c=q
            u=b-a;v=c-a
            det=u[0]*v[1]-u[1]*v[0]
            if abs(det)<.00001:continue
            i,j=np.ceil(q[:,:2].min(0)).astype(int)
            I,J=np.floor(q[:,:2].max(0)).astype(int)
            if I<i or J<j:continue
            xx=np.arange(i,I+1)[None,:]-a[0]
            yy=np.arange(j,J+1)[:,None]-a[1]
            k=(xx*v[1]-yy*v[0])/det
            l=(yy*u[0]-xx*u[1])/det
            mask=(k>=0)&(l>=0)&(k+l<=1)
            lo=lower[j:J+1,i:I+1]
            hi=upper[j:J+1,i:I+1]
            z=a[2]+k*u[2]+l*v[2]
            np.minimum(lo,z,out=lo,where=mask)
            np.maximum(hi,z,out=hi,where=mask)
        return window,lower,upper

class Pile:
    def __init__(self,name,seed,dims,material=Grit):
        self.levels=[Broken(name,0),Broken(name,1)]
        self.seed=seed
        self.r=random.Random(seed*637+347)
        self.bed=Bed()
        self.a,self.b,self.height=dims
        def base(L):
            r=np.random.default_rng(seed)
            n=32 if L.hi else 16
            u=np.linspace(0,tau,n,endpoint=False)
            m=n//2
            rings=[0.0,.22,.47,.73,.89,1] if L.hi else [0.0,.47,.73,1]
            mask=1+.1*np.sin(3*u+seed)+.057*np.sin(5*u+.61*seed)+.041*np.cos(9*u+1.4*seed)
            points=[(self.a*.06,-self.b*.08,self.height)]
            faces=[]
            for j,s in enumerate(rings[1:]):
                wobble=mask*(1+.042*r.standard_normal(n))
                angle=u+.047*j+.04*r.standard_normal(n)
                X=.78*self.a*s*wobble*np.cos(angle)
                Y=.81*self.b*s*wobble*np.sin(angle)
                H=(1-s*s)**1.17
                Z=np.maximum(.02,self.height*H*(.85+.22*r.standard_normal(n)+.16*np.sin(3*u)))
                start=len(points)
                points.extend(zip(X,Y,Z))
                for i in range(n):
                    a=start+i;b=start+(i+1)%n
                    if j==0:faces.append((0,a,b))
                    else:faces.extend([(a-n,a,b),(b,b-n,a-n)])
            p=v(points);f=np.array(faces)
            tri=p[f]
            N=unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
            normals=np.zeros_like(p)
            np.add.at(normals,f.ravel(),np.repeat(N,3,axis=0))
            shade=np.clip(.76+.23*p[:,2]/self.height+.09*r.standard_normal(len(p)),.54,1.08)
            uv=texcoord(p[:,:2],255,seed)
            L.mesh(p,unit(normals),uv,f,material,shade)
        self.place(base,(0,0),load=0)
        self.fill=self.bed.h.copy()
        self.mainTop=0
    def place(self,fn,xy,angles=(0,0,0),sink=1.7,low=True,load=1,cap=63,raiseBy=0):
        """load 0 is the floor, 1 is all supported debris, 2 is the dust bed."""
        R=rot(*angles)
        parts=[]
        for j,L in enumerate(self.levels):
            if j and not low:continue
            piece=Broken('Piece',j)
            fn(piece)
            if not piece.records:continue
            r,f=piece.finish()
            r['pos']=r['pos']@R.T
            r['normal']=r['normal']@R.T
            r['pos'][:,:2]+=v(xy).astype(np.float32)
            parts.append((r,f))
        r,f=parts[0]
        scene=self.bed
        width=float(np.ptp(r['pos'][:,:2],axis=0).max())
        # Fit the bottom of the piece to the support beneath it. Suppress
        # isolated high contacts so a single pebble cannot prop up a wall.
        for stage in range(2):
            current=scene.h
            if load==2:scene.h=self.fill
            support,lower,upper=scene.ranges(r,f)
            scene.h=current
            valid=np.isfinite(lower)
            contact=support[valid]-lower[valid]
            if load==0 or len(contact)<9 or stage==1:break
            y,x=np.nonzero(valid)
            q=np.stack([x-x.mean(),y-y.mean()],axis=-1)
            lo,hi=np.percentile(contact,[10,90])
            if hi-lo<.44:break
            rhs=np.clip(contact,lo,hi)
            slope=np.linalg.solve(q.T@q+np.eye(2),(q.T@(rhs-rhs.mean())))
            angle=min(27 if width<49 else 12, degrees(atan(np.linalg.norm(slope)))*.84)
            if angle<1:break
            axis=unit(v([slope[1],-slope[0],0]))
            T=Rotation.from_rotvec(axis*radians(angle)).as_matrix()
            for rr,ff in parts:
                rr['pos'][:,:2]-=v(xy).astype(np.float32)
                rr['pos']=rr['pos']@T.T
                rr['normal']=rr['normal']@T.T
                rr['pos'][:,:2]+=v(xy).astype(np.float32)
        if load==2:
            x,y=np.floor(r['pos'][:,:2].min(0)).astype(int)+256
            view=scene.h[y:y+len(support),x:x+support.shape[1]]
        else:view=support
        minimum=-float(np.min(r['pos'][:,2]))
        if not load:
            offset=minimum
        else:
            z=minimum
            if len(contact):
                q=np.percentile(contact,[47,94,99])
                z=min(q[0]+width*.119+2.1,q[1]*.67+q[2]*.33)
            offset=max(minimum+.01,min(cap-float(r['pos'][:,2].max()),z-sink+raiseBy))
        self.mainTop=max(getattr(self,'mainTop',0),float(r['pos'][:,2].max()+offset))
        np.maximum(view,upper+offset,out=view)
        for L,(r,f) in zip(self.levels,parts):
            r['pos'][:,2]+=offset
            if len(parts)>1 and r['pos'][:,2].min()<0:
                r['pos'][:,2]-=r['pos'][:,2].min()
            L.add(r,f)
    def locate(self,minimum=.5,maximum=1.2):
        a=self.r.uniform(0,tau)
        radius=self.r.uniform(minimum,maximum)
        return self.a*radius*cos(a),self.b*radius*sin(a)
    def scatter(self,palette,counts=(12,20,47),stoneSize=1,clump=0):
        r=self.r
        for group,count in enumerate(counts):
            if group>0:self.fill=self.bed.h.copy()
            if group==2:count+=57
            for j in range(count):
                seed=35+self.seed*437+group*83+j
                size=r.uniform(*[(21,41),(11,24),(2.2,12.4)][group])*stoneSize
                dims=(size,size*r.uniform(.51,.91),size*r.uniform(.31,.67))
                angle=(r.uniform(-23,23),r.uniform(-22,22),r.uniform(-179,179))
                xy=self.locate(*[(.33,.89),(.53,1.03),(.41,1.32)][group])
                if group==2 and j>=count-48:
                    xy=self.locate(.72,.93)
                    dims=(size,size*r.uniform(.67,1.3),size*r.uniform(.16,.42))
                m=r.choice(palette)
                skin=fade(m,r.uniform(.79,1.07))
                cap=r.choice(palette) if r.random()<.32 else None
                if group==0 and j<clump:
                    self.place(lambda L:cracked(L,dims,seed,skin,Core,n=7,thin=True),
                               xy,angle,sink=2.1,load=2)
                else:
                    self.place(lambda L:gravel(L,dims,seed,skin,cap),xy,angle,
                               low=group==0 or (group==1 and j<13) or (group==2 and j<9),sink=min(4,.092*size),
                               load=2)
    def edge(self):
        # The edge of the gravel bed breaks up into small, partly buried
        # spalls. Their undersides follow the final support heights.
        L=self.levels[0]
        rng=np.random.default_rng(self.seed*31+141)
        q0,q1,size=L.extent()
        palette=[Core,Mortar,Grit,Stone]
        if L.name.endswith(('Tile','Brick','Wood')):palette+=[Brick,Cotta]
        if L.name.endswith(('Spar','Sheet','Beam')):palette+=[Char,Cinder]
        height=self.bed.h
        laid=0
        for i in range(2500):
            if laid>=89:break
            a=rng.uniform(0,tau)
            s=rng.uniform(.65,.97)
            start=v((self.a*cos(a),self.b*sin(a)))*s
            x,y=np.round(start).astype(int)+256
            if height[y,x]>3.6:continue
            radius=rng.uniform(1.7,6.1)
            angles=rng.uniform(0,tau)+tau*np.arange(3)/3+rng.normal(0,.27,3)
            q=start+np.stack([np.cos(angles),np.sin(angles)],axis=1)*rng.uniform(.61,1.31,(3,1))*radius
            if (q<q0[:2]+.3).any() or (q>q1[:2]-.3).any():continue
            I=np.round(q).astype(int)+256
            z=height[I[:,1],I[:,0]]
            if z.max()>5.7 or np.ptp(z)>4.2:continue
            p=np.c_[q,z+rng.uniform(.052,.15,3)]
            center=p.mean(0)+Z*radius*rng.uniform(.13,.57)
            m=palette[rng.integers(len(palette))]
            for k in range(3):
                pts=[p[k],p[(k+1)%3],center]
                L.faceuv(pts,m,seed=k+laid,shade=rng.uniform(.64,1.04))
            laid+=1
    def done(self):
        self.edge()
        # Both levels retain one pivot and one physical footprint.
        q0,q1,size=self.levels[0].extent()
        mid=(q0+q1)*.5
        for L in self.levels:
            for r in L.records:
                r['pos'][:,:2]-=mid[:2]
                z=np.clip(r['pos'][:,2],0,18)
                t=.79+.21*np.sqrt(z/18)
                r['rgba'][:,:3]=np.clip(r['rgba'][:,:3]*t[:,None],0,255).astype(np.uint8)
        return self.levels

def steelpad(L):
    p=[(-67,-19),(-56,-39),(-8,-43),(19,-33),(43,-38),(64,-17),(50,-4),(57,13),
       (35,31),(6,34),(-29,46),(-54,24),(-48,12),(-63,6)]
    hull(L,p,16,Cast,Core,44)
    for i,y in enumerate((-28,-8,12,32)):
        if L.low and i==0:continue
        d=1 if i<2 else -1
        x=[63,72,86,52][i]
        endz=[-3,8,19,6][i]
        path=[(21,y,-1),(46,y,-1),(x,y+d*4,-3),(x+18,y+d*2,endz)]
        if i==2:path.append((x+22,y+7,27))
        L.pipe(path,1.08,Rib,5 if L.hi else 3,caps=L.hi)
    if L.hi:
        L.pipe([(62,-33,.21),(62,-7,-.83),(62,15,-.98),(56,36,6.1)],.84,Rib,5)
        for x,y in [(-40,16),(-40,-17),(6,-13)]:
            L.disc((x,y,8.52),2.21,fade(Core,.61),Z,7)
            L.disc((x,y,8.59),1.01,Char,Z,6)

def beam(L):
    p=[(-79,-18),(-43,-16),(-29,-18),(39,-18),(50,-15),(59,-15),
       (49,-3),(59,6),(44,13),(36,17),(-69,17),(-83,12),(-71,2),(-83,-11)]
    hull(L,p,29,fade(Cast,.91),Core,53,bevel=.083)
    for i,(y,z) in enumerate([(-10,-9),(10,-9),(10,9),(-10,9)]):
        x=[89,71,81,73][i]
        path=[(31,y,z),(56,y,z),(x,y+i-1,z+2),(x+12,y+4.1,z+(11 if i>=2 else 1))]
        L.pipe(path,1.21,Rib,5 if L.hi else 3,caps=L.hi)
    for j in range(2 if L.hi else 1):
        x=63+j*15
        L.pipe([(x,-11.4,-9),(x,11.4,-9),(x,11.4,10.4),(x,-11.4,10.4)],.92,Rib,4,closed=True)
    if L.hi:
        L.pipe([(-51,8,8),(-79,8,8),(-87,6,9),(-98,9,13)],1.2,Rib,5)
        L.pipe([(-67,5,-8),(-79,5,-8),(-85,8,-9)],1.2,Rib,5)

def slab():
    p=Pile('Slab',25,(116,87,18))
    p.place(lambda L:cracked(L,(91,57,14),34),(-23,54),(1,8,14),sink=8,load=2)
    p.place(lambda L:cracked(L,(43,67,16),124),(-68,-34),(-14,4,14),sink=9,load=2)
    p.place(lambda L:cracked(L,(71,41,12),33),(79,-53),(-4,-6,38),sink=7,load=2)
    p.place(steelpad,(-11,-1),(-7,-12,7),sink=5.3)
    p.place(lambda L:cracked(L,(41,24,17),21),(7,51),(-4,8,-32),sink=5)
    p.place(lambda L:cracked(L,(52,44,19),413),(-62,-21),(11,9,27),sink=7)
    p.scatter([Core,Cast,Mortar,Stone,Core,Core],(17,26,56),clump=6)
    return p.done()

def lintel():
    p=Pile('Beam',51,(127,73,16),Dust)
    p.place(lambda L:cracked(L,(67,32,14),23),(-52,42),(7,12,49),sink=9,load=2)
    p.place(lambda L:cracked(L,(74,49,19),13),(27,27),(2,-9,-41),sink=9,load=2)
    p.place(beam,(-3,-8),(8,-4,14),sink=7)
    p.place(lambda L:cracked(L,(74,38,19),711),(37,-43),(14,-13,-22),sink=7)
    p.place(lambda L:cracked(L,(58,41,16),612),(-81,-38),(-8,24,71),sink=9,load=2)
    def bar(L):
        L.pipe([(-43,2,0),(-19,0,-2),(24,0,-2),(46,2,0),(57,12,6)],1.13,Rib,5 if L.hi else 3)
    p.place(bar,(50,68),(-15,4,-21),sink=1)
    p.scatter([Core,Cast,Mortar,Cast,Core,Char],(13,25,48),clump=5)
    return p.done()

def brickwall(L):
    # Remains of three bonded courses under the last patch of cream render.
    p=[(-57,-18),(-41,-25),(39,-21),(47,-11),(53,8),(33,22),(-24,17),(-41,13)]
    hull(L,p,9,Chalk,Mortar,112,thin=True)
    for j,(count,x0) in enumerate([(4,-46),(4,-36),(3,-24)]):
        for i in range(count):
            if i==3 and j==1:
                d=(15,13,9)
            else:d=(23.7,13,9)
            with L.at((x0+i*24.7,(j-1)*14.1,7.3),angles=((i-2)*.74,j*.91,1.1*(i-j))):
                brick(L,d,seed=i*31+j,tone=1-.08*((3*i+j)%3))
    with L.at((-12,-4,13.3)):
        hull(L,[(-36,-12),(6,-16),(23,-11),(21,4),(27,9),(3,14),(-10,8),(-35,11)],
             3.8,Wash,Chalk,73,thin=True)

def masonry():
    p=Pile('Brick',79,(119,86,19))
    p.place(brickwall,(18,15),(-11,5,21),sink=6)
    p.place(lambda L:cracked(L,(61,34,11),712,Wash,Core),(-43,-43),(11,7,-24),sink=4,load=2)
    p.place(lambda L:cracked(L,(54,47,9),151,Wash,Core),(-58,33),(-6,11,45),sink=3)
    for i in range(19):
        x,y=p.locate(.5,1.08)
        a=p.r.uniform(-170,170)
        t=p.r.uniform(.78,1.11)
        roll=p.r.uniform(-22,21);tilt=p.r.uniform(-14,10)
        hollow=i in (0,5,8,17,18)
        dims=(28,18,13) if hollow else (24,12,8)
        if i in (0,5,8,17,18):
            a,x,y=[(47,64,5),(21,84,38),(-32,21,-53),(53,-46,48),(67,32,49)][(0,5,8,17,18).index(i)]
        def loose(L):
            if hollow or i%3==0:brick(L,dims,i,holes=hollow,tone=t)
            else:cracked(L,(19,13,9),i+78,fade(Brick,t),Brick,.26,n=7,thin=True)
        p.place(loose,(x,y),(roll,tilt,a),sink=1.6,
                load=2 if i<4 else 1,low=i<12)
    p.scatter([Core,Brick,Brick,Wash,Stone,Brick],(9,24,46),.83,clump=5)
    return p.done()

def cornice(L):
    profile=[(-11,-9),(11,-9),(13,-7),(13,-3.1),(8,-1),(7,3),(10,4),(10,8.1),
             (6.1,11.4),(-4,12.1),(-10,8)]
    if not L.hi:profile=[profile[i] for i in [0,1,3,4,7,9,10]]
    groups=[]
    for s in (-1,1):
        ring=v([(s*(41+4*sin(3.1*y+z*2+s)+y*.28),y,z) for y,z in profile])
        groups.append(ring)
        pts=np.vstack([ring.mean(0),ring])
        ids=np.arange(1,len(pts))
        L.mesh(pts,np.tile(s*X,(len(pts),1)),texcoord(pts[:,1:],61,41),
               np.stack([ids*0,ids,np.roll(ids,-1)],axis=1),Stone)
    for i in range(len(profile)):
        j=(i+1)%len(profile)
        q=v([groups[0][i],groups[0][j],groups[1][j],groups[1][i]])
        L.faceuv(q,fade(Wash,.86 if i%4==0 else .97),length=114,seed=91+i)

def ashlar():
    p=Pile('Stone',116,(123,93,15),fade(Grit,.98))
    for j,(x,y,deg) in enumerate([(1,5,20),(-51,-12,75),(37,-42,7),(39,34,29),(-63,44,2),(-12,63,-7)]):
        size=p.r.uniform(45,76)
        t=p.r.uniform(.87,1.09)
        p.place(lambda L:cracked(L,(size,36,22),13+35*j,fade(Stone,t),Chalk,.127,n=10),
                (x,y),(p.r.uniform(-9,9),p.r.uniform(-13,15),deg),sink=7,load=2)
    p.place(cornice,(-18,-31),(21,7,12),sink=4)
    p.place(lambda L:cracked(L,(46,38,13),311,Wash,Stone),(-22,41),(18,-6,32),sink=4)
    p.place(lambda L:cracked(L,(32,37,23),413,Wash,Stone),(62,-7),(11,17,45),sink=4)
    p.scatter([Stone,Wash,Chalk,Stone,Core,Stone],(12,21,49),1.06,clump=6)
    return p.done()

def tilebed(L):
    # Remains of two channels of interlocking pantiles on a roof batten.
    for i in range(4):
        for j in range(2):
            pos=(j*31-15.5,(i-1.5)*16.84,1.9*j+.5*sin(i*3+j))
            with L.at(pos,angles=(4.1*sin(i*6+j),-4.1,2.1*sin(i*3+j))):
                pane(L,(35,19.41,6.41),47+i*9+j,old=.79+.057*i)
    with L.at((-9,0,-5.27),angles=(0,0,90)):
        wood(L,(83,6.6,4.6),seed=47)

def sherds(p,num,low=4):
    for i in range(num):
        x,y=p.locate(.41,1.01)
        a=p.r.uniform(-179,179)
        length=p.r.uniform(13,36)
        w=p.r.uniform(12,21)
        roll=p.r.uniform(-41,32)+180*(i%3==0)
        tilt=p.r.uniform(-31,18)
        t=p.r.uniform(.78,1.05)
        p.place(lambda L:pane(L,(length,w,w*.36),seed=71+i*4,old=t),(x,y),
                (roll,tilt,a),sink=1.1,low=i<low)

def roof():
    p=Pile('Tile',44,(122,91,16),Dust)
    p.place(lambda L:wood(L,(177,14,10),11),(-11,-15),(15,-6,9),sink=3)
    p.place(lambda L:wood(L,(117,12,11),79),(-21,32),(-21,9,-21),sink=5)
    p.place(lambda L:cracked(L,(69,46,16),88,Wash,Chalk),(-53,-33),(7,8,19),sink=4,load=2)
    p.place(lambda L:cracked(L,(58,41,12),11,Brick,Stone),(51,33),(-7,13,51),sink=6,load=2)
    p.place(tilebed,(3,6),(-16,7,23),sink=4.1)
    sherds(p,12,4)
    p.scatter([Cotta,Brick,Cotta,Core,Wash,Cotta,Brick],(7,15,32),.73,clump=2)
    return p.done()

def strapped(L):
    wood(L,(139,15.2,12.41),seed=79,tone=.92)
    for i,x in enumerate([-13,26]):
        with L.at((x,0,0),angles=((i-.5)*8,0,1.6)):
            L.box((0,0,6.44),(9.41,15.63,1.2),Iron)
            for s in (-1,1):
                L.box((0,s*7.7,.74),(9.41,.7,12.71),Iron)
                if L.hi:
                    L.pin((0,s*4.77,6.91),1.04,1.22,Zinc,Z,6)
    if L.hi:
        L.pipe([(24.51,0,6.4),(24.51,1.14,9.3),(25.41,2.7,11.3),(27.74,7.11,14.4)],.39,Iron,4)
        L.pin((27.74,7.11,14.4),.84,.49,Zinc,unit(v((2.3,4.4,3.1))),5)

def shutter(L):
    turquoise=paint('617f78',.82,.05,.79,'metal')
    for s in [-1,1]:
        with L.at((0,s*22.3,-1.7)):
            wood(L,(75,6.9,5.1),seed=81+s,m=turquoise,split=.07)
    for j in range(7):
        a,b=((j-3)*9,0 if j>1 else (1-j*2)*4)
        with L.at((a,b,1.3),angles=(0,26+(j%3)*3,90+(j<2)*4)):
            wood(L,(43-j%3*3,9.6,2.7),seed=31+j,m=turquoise,tone=.88+j*.017,split=.12)

def rafters():
    p=Pile('Wood',119,(127,76,13),fade(Grit,.87))
    p.place(lambda L:wood(L,(147,17,14),19),(-14,-31),(3,-6,21),sink=5)
    p.place(lambda L:wood(L,(128,12,9),91),(-24,17),(-21,12,-23),sink=3)
    p.place(lambda L:cracked(L,(53,34,13),318,Wash,Stone),(41,42),(-21,17,-31),sink=4,load=2)
    p.place(lambda L:cracked(L,(41,34,16),111,Brick,Stone),(-61,24),(12,-4,13),sink=4,load=2)
    p.place(shutter,(38,12),(21,-4,23),sink=2.2)
    p.place(strapped,(-16,4),(-5,12,9),sink=3.1)
    for i in range(6):
        x,y=p.locate(.55,1.03)
        dims=(p.r.uniform(42,91),p.r.uniform(4.1,8.1),p.r.uniform(3.1,6.3))
        pitch=p.r.uniform(-16,17);yaw=p.r.uniform(-44,44)
        t=p.r.uniform(.67,1.04)
        p.place(lambda L:wood(L,dims,seed=i+22,m=Timber if i%2 else Heart,tone=t,split=.19),
                (x,y),(13,pitch,yaw),sink=1.3,low=i<3)
    sherds(p,5,1)
    p.scatter([Cotta,Brick,Wash,Heart,Timber,Cast],(6,15,29),.72,clump=2)
    return p.done()

def sheet():
    p=Pile('Sheet',162,(131,84,12),fade(Grit,.79))
    p.place(lambda L:cracked(L,(53,36,16),121,Cast,Core),(24,38),(-13,6,21),sink=3.2,load=2)
    p.place(lambda L:cracked(L,(63,38,12),15,Cast,Core),(-54,-15),(17,-8,47),sink=4.3,load=2)
    p.place(lambda L:girder(L,(159,8,14),31,style=fade(Steel,.61),sag=11),
            (-11,-12),(13,-7,11),sink=5.1)
    p.place(lambda L:tin(L,(111,69,21),21,1,Sheet,4),(-25,22),(-11,11,-14),sink=4)
    p.place(lambda L:tin(L,(88,72,29),31,1,fade(Sheet,.81),4),(52,8),(-17,9,24),sink=5)
    p.place(lambda L:tin(L,(88,41,17),77,.95,Sheet,2),(-61,-39),(-8,7,-24),sink=1.2)
    p.place(lambda L:tin(L,(71,51,13),23,-1,fade(Steel,.89),3),(31,-33),(4,-11,-6),sink=1.1)
    p.place(lambda L:girder(L,(106,5,7),7,style=fade(Steel,.71),sag=13),(-24,-8),(23,-11,32),sink=2.3)
    def cable(L):
        L.pipe([(-51,0,-3),(-31,4,0),(-19,16,6),(10,22,6),(29,19,3),
                (34,11,0),(44,-7,-4),(52,1,0)],1.26,Char,4,caps=L.hi)
    p.place(cable,(24,-36),(3,7,-12),sink=1.4)
    p.scatter([Cinder,Core,Cast,Mortar,Sheet,Core],(10,17,37),.87,clump=4)
    return p.done()

def marked(L):
    # Retain a length of worn industrial diagonal paint on the buckled sill.
    girder(L,(179,15,19),11,style=fade(Steel,.74),sag=10)
    path=[(-75,.81,11.96),(-25,1.43,13.87),(37.59,4.3,20.52),(67,2.55,16.98)]
    path=v(path)
    path[:,2]=[11.51,13.8,20.48,16.67]
    edge=v([0,5.8,0])
    P=np.stack([path-edge,path+edge])
    L.grid(P,Stripe,uv=np.array([[[0,0],[.35,0],[.79,0],[1,0]],[[0,1],[.35,1],[.79,1],[1,1]]]))
    if L.hi:
        for i in [-1,1]:
            for x,z in [(-66,12.4),(29,19.74)]:
                L.pin((x,5.7*i+(3.8 if x>0 else 1.41),z),1.07,1.47,Iron,Z,6)

def anchor(L):
    cracked(L,(63,48,18),547,Cast,Core)
    L.box((0,0,9.61),(31,28,2.14),Zinc)
    for x in [-12,12]:
        for y in [-9.1,9.1]:
            L.pin((x,y,10.41),1.67,3.4,Iron,Z,6 if L.hi else 4)
    with L.at((0,0,19),angles=(0,86,12)):
        girder(L,(17,14,17),12,style=fade(Steel,.77),sag=4)

def spar():
    p=Pile('Spar',1197,(127,71,13),Cinder)
    p.place(lambda L:girder(L,(124,9,15),31,style=fade(Steel,.49),sag=17),
            (17,16),(15,6,-21),sink=5,load=2)
    p.place(lambda L:cracked(L,(62,34,21),11,Cast,Core),(-45,-21),(7,-11,37),sink=5,load=2)
    p.place(lambda L:tin(L,(91,47,19),28,1,fade(Sheet,.77),3),(-57,23),(-18,4,11),sink=1.7)
    p.place(lambda L:tin(L,(76,53,24),65,.9,fade(Steel,.83),3),(21,-34),(13,15,-26),sink=2)
    p.place(anchor,(66,14),(-6,21,18),sink=5)
    p.place(marked,(-16,-1),(7,6,13),sink=4)
    p.place(lambda L:girder(L,(79,9,13),11,style=fade(Steel,.68),sag=6),(-3,48),(-11,-11,8),sink=3.7)
    p.scatter([Cinder,Core,Cast,Char,Core],(9,17,41),.97,clump=4)
    return p.done()

PILES=[
    ('Slab','Concrete',slab),('Beam','Concrete',lintel),('Brick','Plaster',masonry),('Stone','Stone',ashlar),
    ('Tile','Roof',roof),('Wood','Timber',rafters),('Sheet','Metal',sheet),('Spar','Metal',spar)
]
