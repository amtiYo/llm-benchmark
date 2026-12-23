"""Painted motor court, terrace planters, fan succulents and storm drains."""
from civic import *

def stripe(m,a,b,w,c=chalk,z=1.57):
    r=random.Random(int(13000+a[0]*137+a[1]*79))
    p,q=V(*a,z),V(*b,z)
    v=q-p
    u=unit(np.cross(Z,v))*.5*w
    n=max(1,int(np.linalg.norm(v)/24)) if m.close else (3 if m.mid else 1)
    for k in range(n):
        base=p+v*(k/n)
        tip=p+v*((k+1)/n)
        if m.close:
            if k and r.random()<.077: base+=v*r.uniform(.09,.42)/n
            col=tint(c,r.uniform(.81,1))
            cr=tint(c,r.uniform(.53,.97))
        else: col=cr=tint(c,.83)
        m.face([base-u,tip-u,tip+u,base+u],[col,col,cr,col],slab,n=Z)

def bay(m):
    # 3.5 m pitch, one wheel stop per stall. +X points into the road.
    stripe(m,(-275,-170),(289,-170),10)
    stripe(m,(-275,170),(289,170),10)
    stripe(m,(-270,-164),(-270,164),10)
    for side in (-1,1):
        stripe(m,(284,side*164),(284,side*119),10)
    # A chamfered concrete stop with two exposed anchor pins.
    m.bevel((-189,0,6),(26,153,19.5),4,(95,95,89),concrete,117)
    if m.mid:
        for i in (-1,0,1):
            m.bevel((-189,i*51,7.2),(27.5,26,18.3),4,(213,162,69),grit)
        if m.close:
            for s in (-1,1):
                m.disc((-189,53*s,16.75),3.7,1.8,alloy,metal,12)
                m.disc((-189,53*s,18.35),2.4,1.6,iron,metal,6)

def grate(m):
    m.box((0,0,-2),(72,124,7),steel,rust)
    m.box((0,0,1.52),(65,117,.75),black,metal)
    if m.mid:
        for i in range(-9,10):m.box((0,6*i,2.1),(66,2.45,.78),slate,rust)
        for i in (-1,1):
            m.box((i*15,0,2.17),(2.3,117,.83),steel,rust)
            if m.close:
                for j in (-1,1):m.disc((i*33.8,j*59,1.55),1.98,.83,iron,metal,6)

def agave(m,p,r,rng):
    # each leaf rises in an arc with a recessed central crease
    wax=mat(0,.71,0,.08)
    count=[18,11,7][m.lod]
    n=[5,3,2][m.lod]
    for k in range(count):
        A=2.4*k+rng.uniform(-.26,.26)
        D=horizontal(A)
        U=np.cross(Z,D)
        a=k/count
        span=rng.uniform(.85,1.13)*r
        rise=.47+.79*a
        bend=(1-a)*.64
        color=tint(rng.choice([(94,127,99),(113,131,107),(108,138,117),(125,146,101)]),rng.uniform(.8,1.11))
        for t in range(n+1):
            f=t/n
            center=p+span*(D*(f*(1.-a*.77)+.12)+Z*(rise*f-bend*f**3*.92))
            w=span*(.005+.105*max(.001,1-(f*.98+.02)**1.85))
            normal=unit(-D*(rise-2.76*bend*f*f)+(1.-a*.77)*Z)
            sides=2 if m.close else 1
            arc=[center+U*w*s+normal*abs(s)*w*.37 for s in np.linspace(-1,1,sides+1)]
            c=tint(color,.45+.6*f)
            if t:
                for h in range(sides):
                    pts=[last[h],arc[h],arc[h+1],last[h+1]]
                    face=unit(normal+oldnormal)
                    m.face(pts,[old,c,c,old],wax,n=face)
                    m.face(pts,[old,c,c,old],wax,n=-face)
            oldnormal=normal;last=arc;old=c

def bed(m):
    # broad, low, eight-sided wall. The stone coping doubles as a seat.
    outline=[(-290,-54),(-234,-105),(234,-105),(290,-54),(290,54),(234,105),(-234,105),(-290,54)]
    R=random.Random(9843)
    def loop(z,x,y):return [V(a*x,b*y,z) for a,b in outline]
    def band(low,high,c,f):
        for i in range(8):
            a=low[i-1];b=low[i]
            face=[a,b,high[i],high[i-1]]
            m.face(face,tint(c,R.uniform(.92,1.04)),f)
    band(loop(-22,.985,.95),loop(37,.985,.95),limestone,rock)
    if m.mid:
        for z,h in [(13,3.8),(19,10.5)]:
            band(loop(z,.987,.956),loop(z+h,.987,.956),(69,113,113),tile)
    band(loop(35,1,1),loop(47,1,1),sand,slab)
    band(loop(47,1,1),loop(47,.89,.73),chalk,slab)
    band(loop(47,.89,.73),loop(33,.89,.73),shadow,slab)
    if m.mid:
        for s in (-1,1):
            for i in range(-2,3):
                m.bevel((i*93.6,s*90.8,47),(92.9,28.6,4.2),1.35,tint(limestone,R.uniform(.86,1.08)),slab)
    m.face(loop(34,.895,.75),(97,81,62),grit,n=Z,tiling=78)
    if m.close:
        for i in range(27):
            x=R.uniform(-230,230);y=R.uniform(-69,69)
            m.disc((x,y,34.4),R.uniform(2,7),R.uniform(1,4),tint(sand,R.uniform(.49,.92)),slab,6)
    for x,y,r in [(-209,-8,53),(-156,35,31),(200,-7,57),(138,-31,39)]:
        agave(m,V(x,y,33),r,R)
    m.contact(zmin=-2,h=51,k=.53)

def walk(m):
    m.box((0,0,-10),(590,326,32),tint(sand,.89),mat(12),tiling=236)
    if m.mid:
        for y in (-1,1):
            for i in range(5):m.bevel((-236+i*118,151*y,5),(117.6,24,9),1.31,limestone,slab)
            m.box((0,y*130,5.75),(590,14,1.6),(83,137,123),tile,tiling=132)
    if m.close:
        for y in (-1,1):
            for i in range(10):
                m.bevel((-265.5+i*59,110*y,6.1),(58,17.4,2.2),.73,(162,149,139),mat(4))

for name,func in [('Bay',bay),('Bed',bed),('Storm',grate),('Lido',walk)]:
    for k in range(3):
        part=Builder(k);func(part);part.save('Road'+name,k)

