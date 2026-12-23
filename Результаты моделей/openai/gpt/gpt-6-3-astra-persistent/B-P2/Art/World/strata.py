"""Faulted limestone. Each mesh joins a row of irregular columnar blocks,
with retreating capstones, secondary bedding and weathered joint lines.
Local +Y faces out from the hillside. Coordinates are in centimetres."""
from mesh import *
TALUS=7
def distribution(index):
    rng=random.Random(6237846+index)
    R=rng.uniform
    n=rng.choice([3,3,4,4,4,5])
    widths=np.array([R(220.,619.) for _ in range(n)])
    widths*=1544./widths.sum()
    xs=np.cumsum(widths)-.5*widths-772
    rise=R(-.12,.12)
    drop=R(-.095,.071)
    offset=R(.0,tau)
    segments=[]
    for i,(width,x) in enumerate(zip(widths,xs)):
        top=206.+213.*(1.-(abs(x)/763.)**1.55)+R(-99,77)+rise*x
        broad=R(197.,380.)+82.*cos(offset+i*.72)
        depth=413.+broad
        segments.append([x,broad-depth*.5,top,width+R(10.,40.),depth,rise+R(-.08,.08),drop])
        if rng.random()<.54 or i==n//2:
            front=broad+R(66.,194.)
            depth=R(198.,365.)
            segments.append([x+R(-47,47),front-depth*.5,top-R(210.,502.),width*R(.47,1.08),depth,rise+R(-.054,.054),drop])
    return segments

def facet(m,f,p,c,soft=.51):
    faces=[]
    smooth=[O]*len(p)
    for ids in f:
        a,b,d=[p[i] for i in ids[:3]]
        n=unit(np.cross(b-a,d-a))
        for i in ids:smooth[i]=smooth[i]+n
        faces.append(n)
    smooth=[unit(q) for q in smooth]
    for ids,n in zip(f,faces):
        a,b=basis(n)
        nn=[]
        for i in ids:
            w=max(0.,smooth[i]@n)**5*soft
            nn.append(unit(n*(1.-w)+smooth[i]*w))
        m.face([p[i] for i in ids],[c[i] for i in ids],uv=[(p[i]@a/304.,-p[i]@b/304.) for i in ids],n=nn)

def bench(m,seed,q,lod):
    x,y,z,w,d,rise,drop=q
    rng=random.Random(seed)
    R=rng.uniform
    broad=w*.5
    deep=d*.5
    base=-1090.+R(-180.,77.)
    side=R(-31.,31.)
    slip=R(-37.,37.)
    forward=R(.08,.31)
    light=R(.84,1.05)
    bevel=R(.087,.245)
    fracture=R(-.2,.2)
    cut=R(.08,.4)
    phases=[R(.0,tau) for _ in range(5)]
    # Convex but irregular plan around a beveled axis-aligned joint.
    corner=R(.10,.3)
    plan=[(-1.,1.-R(.1,.41)),(-1.,-1.+corner),(-1.+corner,-1.),(1.-corner,-1.),
          (1.,-1.+corner),(1.,1.-R(.17,.58)),(1.-R(.14,.55),1.),(-1.+R(.12,.52),1.)]
    plan=np.array(plan)+np.array([[R(-.083,.073),R(-.094,.083)] for _ in range(8)])
    count=rng.randint(2,4)
    cracks=sorted([R(.13,.74) for k in range(count)])
    grooves=[]
    for t in cracks:
        if grooves and t-grooves[-1][0]<.119: continue
        grooves+=[(t-.045,1.04,.9),(t-.013,.98,.79),(t,.81,.62),(t+.011,.955,.81),(t+.037,1.02,1.04)]
    if lod==0:
        ring=[(1,1.07,.62),(.89,1.08,.78),(.816,1.1,.84)]+grooves[::-1]+[(.075,1.,1.),(.034,.99,1.),(.008,.918,.98),(.0,1.-bevel,1.08)]
        ns=3
    elif lod==1:
        ring=[(1,1.07,.62),(.71,1.09,.86),(.36,1.,.98),(.073,1.,1.),(.0,1.-bevel,1.05)]
        ns=1
    else:
        if lod==2:
            plan=plan[[0,1,4,5,6,7]]
            ring=[(1,1.06,.62),(.092,1.02,.92),(.0,1.-bevel,1.06)]
        else:
            plan=np.array([[-.95,-.91],[.95,-.86],[.92,.94],[-.88,.97]])
            ring=[(1,1.09,.63),(.004,.91,1.)]
        ns=1
    rim=[]
    for i,e in enumerate(plan):
        for j in range(ns):
            rim.append((e*(ns-j)+plan[(i+1)%len(plan)]*j)/ns)
    p=[];c=[];f=[]
    for k,(t,a,b) in enumerate(ring):
        for j,(u,v) in enumerate(rim):
            D=min(1.,t*4.)*(1.-t)
            scarp=1.-min(1.,abs(.5+.5*sin(u*7.+t*.88+phases[1]))*11.)
            karst=.085*sin(u*3.1+v*5.2+t*18.+phases[0])+.053*sin(t*47.+v*6.+8.2*u+phases[2])
            a1=a+karst*.66-scarp*.101*max(.0,v)
            h=(1.-t)*z+base*t
            x0=u*broad*a1+side*t+.039*w*sin(v*4.+phases[0]+t)
            y0=v*deep*(a1+fracture*u*.4)+slip*t+.11*broad*sin(3.*u+t*.5+phases[1])
            y0+=forward*deep*t
            h+=x0*rise+y0*drop+17.*sin(.018*x0+phases[3])+9.*cos(y0*.041+.01*x0)
            h+=D*(35.*cos(v*4.-u*5.+phases[1])+23.*sin(v*4.-u*3.+t*7.+phases[2]))
            if lod==0:
                x0+=5.*sin(v*11.+t*91.+phases[0])
                y0+=4.*sin(18.*u-6.*v+t*73.+phases[2])
                h+=5.*sin(u*8.-v*15.+phases[2])
            p.append(V(x0+x,y0+y,h))
            ao=1.-.19*scarp-.15*abs(u)**3
            col=tint((230,237,240),light*b*ao*(1.+karst))
            c.append(col)
    size=len(rim)
    # Triangle strips follow the deformation of the joint. Ground seals the base.
    for k in range(len(ring)-1):
        for j in range(size):
            a=k*size+j
            b=k*size+(j+1)%size
            h,d1=a+size,b+size
            if np.linalg.norm(p[b]-p[h])<np.linalg.norm(p[a]-p[d1]):
                f.extend([(a,b,h),(h,b,d1)])
            else:f.extend([(a,b,d1),(a,d1,h)])
    if lod<2:
        pivot=len(p)
        p.append(V(x,y,z+6))
        c.append(tint((232,235,240),light*1.04))
        for j in range(size):
            f.append((pivot,pivot-size+j,pivot-size+(j+1)%size))
    else:
        for i in range(1,size-1):
            f.append((len(p)-size,len(p)-size+i,len(p)-size+i+1))
    facet(m,f,p,c,.74 if lod==0 else .44)

info=['''// Generated by Art/World/strata.py. Origin is the median ground level.
namespace BWStrata
{
struct FLedge {float X,Y,Top,HalfX,HalfY,Rise;};
static constexpr FLedge Steps[] = {''']
end=[0]
for k in range(TALUS):
    slabs=distribution(k)
    for x,y,z,w,d,rise,drop in slabs:
        info.append('    {'+', '.join('%.4ff'%n for n in (x,y,z-15,w*.453,d*.451,rise))+'},')
    end.append(end[-1]+len(slabs))
    for lod in range(4):
        m=Mesh()
        for i,q in enumerate(slabs):
            bench(m,317283+k*101+i,q,lod)
        m.save('Strata%d'%k,lod)
info.append('};\nstatic constexpr int Bounds[] = {'+', '.join(map(str,end))+'};\nstatic constexpr int Count = '+str(TALUS)+';\n}\n')
(art/'Strata.inl').write_text('\n'.join(info))

