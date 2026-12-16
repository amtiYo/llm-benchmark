"""Botanical mesh and volcanic rock generator. Dimensions are meters."""
from pathlib import Path
import math,sys,random
import numpy as np
from scipy.spatial import ConvexHull
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ripmesh import write
from math import sin,cos,pi,sqrt,tau
rng=random.Random(9003)
r=rng.uniform
def p(x=0,y=0,z=0):return np.array([x,y,z],float)
up=p(0,0,1)
def color(hex):return np.array([(hex>>16)&255,(hex>>8)&255,hex&255],float)
def d(a):return p(cos(a),sin(a),0)
def norm(a):return a/max(.000001,np.linalg.norm(a))
def side(a):return p(-a[1],a[0],0)
def cross(a,b):return np.cross(a,b)
class Model:
    def __init__(self):self.v=[];self.t=[]
    def add(self,P,N,uv,tint,layer,wind=0.,rough=.78,metal=0.):
        self.v.append((*P,*norm(N),*uv,rough,metal,wind,layer,*np.clip(tint,0,255).astype(int).tolist(),255))
        return len(self.v)-1
    def tri(self,i,j,k):
        a,b,c=[np.array(self.v[id][:3]) for id in (i,j,k)]
        self.t.append((i,j,k) if (cross(b-a,c-a)@self.v[i][3:6])>0 else (i,k,j))
    def quad(self,i,j,k,l):
        self.tri(i,j,k);self.tri(i,k,l)
    def tube(self,centers,rad,n,c,tex=-1,ring=False):
        start=len(self.v);h=0.
        for j,q in enumerate(centers):
            t=j/(len(rad)-1.)
            direction=norm(centers[min(j+1,len(rad)-1)]-centers[max(0,j-1)])
            a=norm(cross(direction,p(0,1,0) if abs(direction[1])<.88 else up))
            b=cross(direction,a)
            if j:h+=np.linalg.norm(q-centers[j-1])
            for i in range(n+1):
                u=i/n;N=a*cos(u*tau)+b*sin(u*tau)
                pos=q+N*rad[j]*(1.+.035*cos(5.0*u*tau))
                shade=(.58+.35*t+.27*sin(u*3*tau)**2)
                if ring and j%2==1:shade*=.66
                id=self.add(pos,N,(u,h*.52),c*shade,tex,0.)
                if i*j:self.quad(id-n-2,id-n-1,id,id-1)
    def stem(self,a,b,ra,rb,n,c):
        self.tube([a,b],[ra,rb],n,c)
    def card(self,q,U,V,c,texture,weight=.68,tilt=.34,low=.55):
        # q is bottom-center, U is full width and V is height/direction.
        N=norm(cross(U,V));N=-N if N[2]<0 else N;N=norm(N+up*tilt)
        for t in (0,1):
            for i in (0.,1.):
                k=self.add(q+U*(i-.5)+V*t,N,(i,t),c*(1.0 if t else low),texture,t*weight)
        self.quad(k-3,k-2,k,k-1)
    def leaf(self,base,theta,reach,zstart,zend,curve,width,c,steps,uv=0,stiff=.72,fold=.31):
        a=d(theta);b=side(a)
        def mid(t):return base+a*(reach*t)+up*(zstart*(1.-t)+zend*t+4*t*(1.-t)*curve)
        for j in range(steps+1):
            t=j/steps
            along=norm(mid(t+.01)-mid(t-.01))
            for i in range(3):
                q=mid(t)+b*(i-1)*width*.5-up*abs(i-1)*width*fold*(.4+.6*sin(t*pi))
                n=norm(cross(along,b)+b*(i-1)*fold*.75)
                k=self.add(q,n,(i*.5,t),c*(.5+.43*t+.08*(i==1)),uv,(.06+.94*t)*stiff)
                if j*i:self.quad(k-4,k-3,k,k-1)
    def save(self,name,lod=0):
        name=name+(f'_lod{lod}' if lod else '')
        write(name,self.v,self.t);print(f'{name:27s} {len(self.t):5d}')
def palm(seed,kind,lod):
    rng.seed(seed);o=Model()
    size=11.4 if kind==0 else 8.6
    lean=r(.9,2.4) if not kind else r(2.8,4.2)
    def path(t):return p(lean*(t*t*1.9-t*t*t*.9),-.4*sin(t*4.),size*t-.58)
    count=[56,15,5][lod];ts=np.linspace(0,1,count+1)
    radii=[(.176+.225*math.exp(-t*18)+.048*math.cos(t*7)+t*.048)*(1 if j%2==0 else .927) for j,t in enumerate(ts)]
    o.tube([path(t) for t in ts],radii,[12,6,4][lod],color(0x95836b),-1,lod==0)
    head=path(1)
    if lod==0:
        for j in range(10):
            a=d(tau*j/10.)
            o.tube([path(.085),a*.29+up*.085,a*(.48+.025*j)-up*.14],[.099,.096,.042],5,color(0x735637))
    if lod==0:
        for i in range(10):
            a=d(tau*i/10)
            o.stem(head+a*.09,head-up*r(.43,.62)+a*.36,.11,.08,6,color(0x937137))
    leaves=[]
    for i in range(24):
        t=i/23.;angle=i*2.399963+r(-.16,.16)
        reach=r(3.55,5.25)*(.63+.4*sin(t*pi))
        height=(t-.56)*5.8+r(-.64,.42)
        curve=r(.74,1.42)*(.39+.61*sin(t*pi))
        width=r(1.34,2.16)
        c=(color(0xb49857) if i<3 else color(rng.choice([0x648933,0x829e37,0x507831,0x619137,0x5c8e45,0x9ea232])))*(.7+.42*t)
        leaves.append((angle,reach,-.44+t*.62,height,curve,width,c))
    if lod<2:
        for i,(a,x,b,h,y,w,c) in enumerate(leaves):
            if lod==1 and i%3==0:continue
            if lod==1:w*=1.23
            o.leaf(head,a,x,b,h,y,w,c,[7,3][lod],0,1.32)
            if lod==0 and i>1:
                spine=[head+d(a)*x*t+up*(b*(1-t)+h*t+4*t*(1.-t)*y) for t in np.linspace(0,.82,6)]
                o.tube(spine,np.linspace(.06,.018,len(spine)),4,color(0x837b37))
    else:
        for i in range(7):
            a=i*tau/7
            o.card(head-up*.13,side(d(a))*2.4,d(a)*4.48+up*r(-1.3,1.35),color(0x78a342),0)
        o.card(head-p(0,4.6,-.6),p(9.2,0),p(0,9.2),color(0x719038),7,low=.94)
        for a in [0,pi*.5]:
            o.card(head-up*2.3,d(a)*8.55,up*4.85,color(0x6a8c34),7,low=.61)
    if lod<2:
        for j in range(6):
            a=j*2.39
            o.leaf(head,a,r(.51,1.52),-.31,r(-3.16,-1.62),r(.21,.41),r(.48,.97),color(0xac8452)*r(.61,1.03),4 if lod==0 else 2,0,.81,.26)
    o.save(f'leaf_palm{kind}',lod)

def ironwood(seed,kind,lod):
    rng.seed(seed);o=Model()
    height=[11.,8.35,6.6][kind]
    base=color([0x68884a,0x92a448,0x4c825b][kind])
    wood=color(0x7f6d54)
    stems=[p(0,0,-.8),p(.03,.16,1.4),p(.34,-.1,height*.36),p(.13,.25,height*.6),p(-.57,.14,height*.83)]
    o.tube(stems,[.68,.37,.31,.25,.11],[10,6,4][lod],wood)
    # Roots with irregular spreads and stout, flared junctions.
    if lod<2:
        for j in range(7):
            theta=j*2.4+.271
            a=d(theta);b=side(a)
            out=.98+.62*sin(j*3.48+seed)**2
            o.tube([stems[1]*.71,a*.416+up*.25,a*out+b*.22-up*.02,a*(out+.59)+b*.41-up*.33],
                [.243,.227,.139,.028],7 if lod==0 else 4,wood*.75)
    # First-order limbs with umbrella-shaped clumps
    branches=[]
    for i in range(12):
        t=i/11.;a=d(i*2.4+r(-.45,.45));spread=r(2.9,5.8)*(1.-.55*t)*height/10.
        h=height*(.35+.40*t+.059*sin(seed*i*.77))
        def axis(k):return np.interp(h,[x[2] for x in stems],[x[k] for x in stems])
        start=p(axis(0),axis(1),h)
        spread*=1.33 if i in (0,4,5) else .97
        q=a*spread+up*(height*(.73+.27*t)+r(-.6,.6))
        joint=start*.49+q*.51+side(a)*(.091*spread*sin(i*1.6))+up*height*r(-.085,.065)
        branches.append((start,joint,q))
    for j,(a,b,q) in enumerate(branches):
        if lod==2 and j%2:continue
        if lod<2:
            branch=norm(b-a)
            mid=a+(b-a)*.181+up*.061
            if lod==0:
                u=side(branch)*sin(j*3.1+seed)*.115
                centers=[a,mid,a*.51+b*.49+u,a*.22+b*.78+up*.071,b,b*.64+q*.36-u,b*.24+q*.76+up*.058,q]
                o.tube(centers,[.224,.156,.132,.11,.102,.069,.048,.029],8,wood)
                # Fork around the crown rather than ending abruptly below it.
                twig=b*.57+q*.43
                for slant in (-1,1):
                    reach=q+side(branch)*slant*.92+up*.41
                    o.tube([twig,twig*.47+reach*.53+up*.14,reach],[.068,.037,.017],5,wood*.91)
            else:
                o.tube([a,mid,b,q],[.216,.164,.094,.035],5,wood)
        else:
            o.stem(a,q,.177,.065,3,wood*.86)
        size=r(2.1,3.55)*(.84+.021*height)*(1.36 if lod==2 else 1.)
        c=base*r(.83,1.15)*(.78+.36*j/len(branches))
        for k in range([5,3,2][lod]):
            D=d((k+j*.23)*pi/2.5)
            if k==1:
                o.card(q-side(D)*size*.62+up*.35,D*size*1.44,side(D)*size*1.24,c,3,.6,low=.94)
            else:
                tilt=r(-.83,1.11)
                o.card(q-up*(size*.49)+side(D)*.2,D*size*1.22,up*size*.97+side(D)*tilt,c*(.78 if k==0 else 1.),3,.58)
        if lod==0:
            for k in range(15):
                D=d((k+j)*2.39997)
                tip=q+D*size*r(.29,.64)+up*r(-.83,.72)
                o.card(tip-up*.32,side(D)*r(1.31,2.25),D*r(.64,1.44)+up*r(.43,1.71),c*r(.91,1.35),2,1.02,low=.54)
                if k%4==0:
                    o.stem(q,tip,.043,.017,4,wood*.84)
                elif k%4==2:
                    o.stem(q,tip,.028,.012,3,wood*.86)
            o.stem(b,(q+b)*.5+p(.32,.23,.39),.057,.027,4,wood)
    o.save(f'leaf_crown{kind}',lod)
def under(seed,kind,lod):
    rng.seed(seed);o=Model()
    if kind==0 or kind==1:
        for j in range([14,9,5][lod]):
            a=j*2.4
            if kind==0:
                o.leaf(p(0,0,-.09),a,r(.87,2.1),0.,r(.4,2.4),r(.35,.68),r(.44,1),color(0x76a043)*r(.76,1.13),[5,3,1][lod],1,.64,.19)
            else:o.leaf(p(0,0,-.08),a,r(.3,1.04),0.,r(.14,.66),r(.04,.34),r(.23,.66),color(0x759c45)*r(.73,1.22),[3,2,1][lod],5,.36,.15)
    else:
        for j in range([17,7,3][lod]):
            a=d(j*2.39996)
            o.card(a*.15-up*.07,side(a)*r(1.2,2.4),a*r(.2,.8)+up*r(.65,1.62),color(0x6c973c)*r(.7,1.18),2 if lod<2 else 3,.55)
    o.save(f'leaf_shrub{kind}',lod)
def grass(seed,kind,lod):
    # Wild low pasture. Distant sprays and the nearest tapered ribbons share
    # their planting points so they barely change silhouette on an LOD swap.
    rng.seed(seed);o=Model()
    col=color([0x92ad50,0xb7b65f,0x77a34c,0x95ac58][kind])
    tufts=[]
    for j in range(13):
        axis=d(j*2.399+r(-.48,.48))
        center=axis*sqrt(r(.002,1.))*1.36-up*r(.015,.039)
        height=r(.15,.329)*[.89,1.17,.73,.96][kind]
        y=col*r(.83,1.13)
        if j==3:y=.74*y+.26*color(0xcbb669)
        tufts.append((center,height,r(.13,.33),y,r(0,tau)))
    for j,(center,h0,spread,tint,angle) in enumerate(tufts):
        if lod==0:
            # Individual blades curve in loose fans. A small twist turns them
            # away from the prevailing wind and softens the bright top edge.
            for i in range(24):
                theta=r(0,tau);axis=d(theta);right=side(axis)
                t=sqrt(r(.006,1.))
                h=h0*r(.64,1.47)*(1.23-.67*t)
                start=center+axis*spread*t
                bend=axis*(t*r(.52,1.31)*h)+p(.054,-.032,0.)
                width=r(.006,.016)*(1.07 if kind==2 else 1.)
                twist=r(-.85,.85)
                blade=tint*r(.82,1.11)
                if i%7==3:blade=.71*blade+.29*color(0xc5c486)
                normal=norm(axis*r(.26,.67)+up*r(.92,1.21))
                for k,u in enumerate((0.,.44,.78,1.)):
                    w=.23+.47*t
                    q=start+up*(h*((1.+w)*u-w*u*u))+bend*u**2.21
                    half=(right+axis*twist*u)*width*(.58-.52*u)
                    if k==3:
                        n=o.add(q,norm(normal+up*u),(.5,u),blade*1.03,8,.35)
                        o.tri(n-2,n-1,n)
                    else:
                        for sign in (-1,1):
                            v=o.add(q+half*sign,norm(normal+right*(sign*.18)+up*u),(.5+sign*.5,u),
                                blade*(.54+.53*u+sign*.024),8,u*.32)
                        if k:o.quad(v-3,v-2,v,v-1)
            if (j*17+kind)%7<2:
                for k in range(3):
                    q=center+d(r(0,tau))*r(.021,.20)
                    tilt=d(r(-1.,1.))*r(.04,.18);h=r(1.37,1.66)*h0
                    end=q+tilt+up*h
                    normal=norm(tilt+up*.61)
                    for lo,hi,w0,w1,C in ((q,end,.0029,.0019,tint*.91),
                         (end,end+tilt*.23+up*.051,.0024,.0061,color(0xcfc992)),
                         (end+tilt*.23+up*.051,end+tilt*.41+up*.106,.0061,.0005,color(0xdcd3a2))):
                        for pos,u,w in ((lo,0.,w0),(hi,1.,w1)):
                            for s in (-1,1):v=o.add(pos+side(norm(tilt))*w*s,normal,(.5+.5*s,u),C,8,.26+u*.05)
                        o.quad(v-3,v-2,v,v-1)
        if lod<2 or j%2==0:
            count=3 if lod<2 else 2
            for k in range(count):
                az=d(k*pi/count+angle)
                w=(.59 if lod<2 else .81)*r(.89,1.23)
                lean=az*(.043+r(-.097,.12))
                start=center-lean*.53-up*.021+side(az)*r(-.047,.063)
                u=side(az)*w
                v=up*h0*r(.82,1.27)+lean
                for i in range(3):
                    a=start+u*(i*.5-.5)+az*(.118 if i==1 else -.012)-up*(.031 if i!=1 else .0)
                    for t in (0.,1.):
                        pos=a+t*v
                        q=o.add(pos,norm(az*.32+up*1.01+side(az)*(i-1)*.52),(i*.5,t),
                            tint*(.85+.36*t),4,t*.39)
                    if i:o.quad(q-3,q-1,q,q-2)
        if kind==3 and j%2==0:
            for k in range(2 if lod==0 else 1):
                a=d((k+j*.58)*1.57)
                o.card(center,side(a)*.37,a*.12+up*.346,color(0xf9bd43 if j%3 else 0xfffcd3),6,.46)
    o.save(f'leaf_grass{kind}',lod)
def rock(seed,kind,lod):
    rng.seed(seed);o=Model()
    count=[132,48,18][lod]
    shade=color([0x64645f,0x736c60,0x4e5053,0x525354][kind])
    pts=[]
    for i in range(count):
        z=r(-1,1);a=r(0,tau)
        vec=d(a)*sqrt(1-z*z)+up*z
        u=r(.88,1.06)*vec
        for j in range(3):u[j]=math.copysign(abs(u[j])**.57,u[j])
        u[0]+=.22*u[2];u[1]+=.15*u[2]
        u[2]=min(u[2],.79+.18*u[0]+.13*u[1]+r(-.06,.105))
        pts.append(u)
    h=ConvexHull(pts)
    for tri,plane in zip(h.simplices,h.equations):
        I=len(o.v);n=plane[:3];x=norm(cross(n,p(0,1) if abs(n[1])<.9 else up));y=cross(n,x)
        albedo=shade*r(.89,1.11)
        for a in tri:
            q=pts[a]
            col=albedo*(.51+.43*(q[2]+1.)*.65+.12*n[2])
            if q[2]>.53 and n[2]>.4:col=col+color(0x0b0e02)
            o.add(q,n,((q@x)*.91,(q@y)*.91),col,6,0.,.87)
        o.tri(I,I+1,I+2)
    o.save(f'wild_rock{kind}',lod)
if __name__=='__main__':
    for lod in range(3):
        for i in range(2):palm(601+i,i,lod)
        for i in range(3):ironwood(308+i,i,lod);under(1+i,i,lod)
        for i in range(4):rock(119+i,i,lod);grass(810+i,i,lod)
