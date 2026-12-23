"""Common geometry helpers and the original high-altitude cargo rig."""
from pathlib import Path
import sys
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART.parent/'Props'))
from workshop import *
import parafabric
parafabric.activate()

def grid(x,y):return np.meshgrid(np.array(x,float),np.array(y,float))
def coords(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def vv(x,y):return np.stack(np.broadcast_arrays(x,y),axis=-1)
def seq(n):return np.linspace(0,1,n)
def silk(color,grain=.49):return paint(color,.68,.01,grain,'ripstop')
Web=orig('web',.78,.01,.51)
Tie=orig('tie',.83,.01,.6)
Tarp=orig('tarp',.81,.02,.69)
Signal=orig('orange',.7,.01,.56)
Moss=paint('74755c',.67,.17,.59)
Slate=paint('4e594d',.54,.21)
Jet=paint('363b36',.61,.12)
Bronze=paint('a7875d',.53,.61)
Alloy=paint('b9b8ad',.43,.67)
Line=paint('d5c7a2',.78,.01,.26,'web')
LineDusk=paint('b9ae87',.73,.02,.27,'web')
Lashing=paint('77795c',.8,.01,.59,'web')
Reef=paint('7c6f4f',.73,.03,.44,'tie')
Gold=paint('d48844',.58,.11,.44)
Linen=silk('d7d1b6')
LightFly=silk('bab48c')
OliveFly=silk('919577')
MossFly=silk('7f876b')
ShadeFly=silk('69735c')
CopperFly=silk('d87c45')
MarkerFly=silk('cc6535')
Paper=paint('eae3c8',.73,.01,.31)
Panel=paint('515b49',.58,.17,.59)
Pads=paint('ae9b72',.83,.02,.51,'web')
class Relief(Kit):
    def __init__(self,name,low):
        super().__init__(name+('Low' if low else ''),2 if low else 0,'Relief')
    def sheet(self,P,top,aim=None,back=None,uv=None,shade=1,thickness=.19,inside=.86):
        p=v(P)
        n=unit(np.cross(deriv(p,1),deriv(p,0)))
        if aim is not None and np.mean(n.reshape(-1,3),axis=0)@v(aim)<0:n=-n
        self.grid(p,surface(top),N=n,uv=uv,shade=shade)
        if back:
            self.grid(p-thickness*n,surface(back),N=-n,uv=uv,shade=shade*inside)
    def tape(self,path,w,m=Web,cross=Y,aim=None,thickness=.17,back=False,rim=False):
        p=v(path)
        q=v(cross)
        if np.ndim(q)<2:q=np.tile(q,(len(p),1))
        t=deriv(p,0)
        across=unit(q-np.sum(t*q,axis=1,keepdims=True)*t)
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=-1))]
        u=s/max(.01,s[-1])
        edge=across*v(w).reshape(-1,1)*.5
        a=p-edge;b=p+edge
        uv=vv(u,[[0],[1]])
        self.sheet([a,b],m,aim=aim,back=m if back else None,uv=uv,thickness=thickness)
        if rim and self.hi:
            for path0 in [a,b]:self.pipe(path0,.27,fade(m,.82),3,caps=False)
    def ring(self,p,rx,ry,r,axis=Z,along=X,m=Iron,count=None):
        d=unit(np.cross(axis,along))
        n=count or self.lod(14,7)
        a=np.linspace(0,2*pi,n,endpoint=False)
        path=v(p)+curve(np.cos(a),1 if rx==ry else .73,rx)[:,None]*along+curve(np.sin(a),1 if rx==ry else .73,ry)[:,None]*d
        self.pipe(path,r,m,self.lod(6,4),closed=True)
    def fastener(self,p,n=Z,r=.81):
        self.pin(p,r,.48,Bolt,n,6)
    def face(self,points,m,N=None,uv=None,shade=1):
        m=surface(m)
        if m.tex in ('ripstop','metal') and uv is not None and len(points)==4:
            if tuple(uv[0])==(0,0) and tuple(uv[2])==(1,1):
                p=v(points)
                size=np.linalg.norm(p[[1,3]]-p[0],axis=1)
                span=np.maximum(.043,size/max(2,np.max(size),28 if m.tex=='ripstop' else 17))
                uv=(v(uv)-.5)*span+.5
        super().face(points,m,N,uv,shade)

def bridle(low):
    # The span resolver scales local Z=0..100 to the two animated mounts.
    L=Relief('Bridle',low)
    if low:
        L.rod(O,100*Z,1.87,Lashing,4,caps=False)
        return L
    q=v([(0,0,0),(.71,0,3.8),(.23,0,11.3),(0,0,47),(-.28,0,89),(-.73,0,97),(0,0,100)])
    L.tape(q,6.51,Tie,Y,X,thickness=.54,back=True,rim=True)
    for h in (0,100):
        s=1 if h==0 else -1
        L.ring(Z*h,4.1,1.83,.89,axis=X,along=Y,m=Bronze,count=9)
        L.box(Z*(h+4.4*s),(2.31,7.7,3.3),Jet,.36)
        L.box(Z*(h+8.1*s),(1.71,7.57,1.3),Steel)
        L.box(Z*(h+3.9*s),(2.61,4.37,1.34),Bronze)
    return L

def roundWing(low,small=False):
    L=Relief('Drogue' if small else 'Main',low)
    count=12 if small else 32
    radius=87.1 if small else 535.
    lower=215 if small else 785.
    top=278 if small else 1170.
    hole=9.7 if small else 43.1
    scale=.217 if small else 1.
    # Gores are sewn with a convex edge. Pressure lifts the fabric away from
    # every radial seam and pulls a shallow scallop into the skirt.
    stop=1.371
    start=asin(hole/radius)
    def panel(i,t,h):
        phi=tau*(i+t)/count
        a=start+h*(stop-start)
        t0=np.maximum(0,np.sin(t*pi))
        cell=t0**.76
        billow=(.41+.59*h)*cell*(5.2 if small else 14.7)
        r=radius*np.sin(a)+billow*np.sin(a)
        z=lower+(top-lower)*(np.cos(a)-cos(stop))/(cos(start)-cos(stop))
        z+=billow*np.cos(a)-scale*18.3*cell*h**7
        r+=.77*scale*np.sin(3*phi+4*h)*np.sin(pi*h)
        z+=.73*scale*np.sin(11*phi+.8*h)*np.sin(pi*h)
        return coords(r*np.cos(phi),r*np.sin(phi),z)
    cloth=[MossFly,OliveFly,OliveFly,MossFly,LightFly,MossFly,ShadeFly,OliveFly]
    for i in range(count):
        d=tau*(i+.5)/count
        direction=az(d)
        style=cloth[i%8]
        if small:style=CopperFly if i%3 else Linen
        elif i%16 in (0,1,2):style=[CopperFly,MarkerFly,CopperFly][i%16]
        elif i%16 in (3,15):style=Linen
        # The vent panel has a narrow band of a darker cloth. The mirrored
        # panel map prevents identical crease orientation all round the dome.
        if low:
            a,b=grid(seq(3 if not small else 2),seq(5 if not small else 4))
        else:
            a,b=grid(seq(5 if small else 6),np.r_[0,.059,seq(9)[1:-1],.951,1])
        p=panel(i,a,b)
        uv=vv(a if i%2 else 1-a,b)
        shade=(.73+.27*np.maximum(0,np.sin(a*pi))**.35)*(.89+.11*np.sin(b*pi))
        if low:
            shade=np.ones_like(a)*(.92 if not small else .97)
            L.sheet(p,style,Z+direction,back=style,uv=uv,shade=shade,thickness=.21,inside=.76)
        else:
            for rows,m in [(slice(None,2),fade(style,.86)),(slice(1,-1),style),(slice(-2,None),fade(style,.78))]:
                L.sheet(p[rows],m,Z+direction,back=m,uv=uv[rows],shade=shade[rows],thickness=.26,inside=.82)
            path=p[:,0]
            rad=az(tau*i/count)
            upward=unit(np.cross(deriv(path,0),np.tile(np.cross(Z,rad),(len(path),1))))
            path=path+upward*.37
            L.tape(path,2.4*scale+.54,fade(Web,.7),np.cross(Z,rad),rad+Z)
            L.tape(path+.19*upward,1.73*scale+.36,Reef,np.cross(Z,rad),rad+Z)
            L.tape(p[-1]-.71*Z,4.1*scale+.31,fade(Lashing,.88),Z,rad,back=True)
        a0=az(tau*i/count)
        group=(i*4//count)%4
        lug=az((group+.5)*pi*.5)*(9.16 if not small else 2.77)+Z*(2.11 if not small else 0)
        rim=panel(i,0.,1.)
        if low:
            if not (i%2):
                L.rod(lug,rim,1.42 if not small else .88,LineDusk,3,caps=False)
        else:
            # Even spacing at the crown transitions to four grouped risers.
            # Slight catenary bows leave the hierarchy of ropes visible.
            t=seq(5)[:,None]
            upper=lug*(1-t)+rim*t+np.sin(t*pi)*(-.4*a0-Z)*(1.61 if small else 5.42)
            L.pipe(upper,.43 if small else .59,Line if i%2 else LineDusk,4,caps=False)
            k=blend(upper[-1],upper[-2],.24 if not small else .19)
            L.tape([k,rim,p[-2,0]],scale*3.1+.61,Lashing,cross=np.cross(Z,a0),aim=a0,back=True)
            L.pipe([k,rim,p[-2,0]],.54 if small else 1.1,Reef,4,caps=False)
    if not low:
        L.ring(Z*top,hole,hole,1.49*scale+.49,m=Lashing,count=count)
        for t in (0,pi*.25,pi*.5,pi*.75):
            L.rod(Z*top+az(t)*hole,Z*top-az(t)*hole,.41*scale+.39,Web,4,caps=False)
        L.rod(Z*(top-.83),Z*(top+1.6),2.74*scale+1.44,Iron,7)
        for k in range(4):
            q=az((k+.5)*pi*.5)*(9.16 if not small else 2.77)+Z*(2.11 if not small else 0)
            L.ring(q,2.3*scale+.61,2.6*scale+.31,.89*scale+.23,axis=X,along=Y,m=Bronze,count=8)
        L.ring(O,9.3 if not small else 3.2,9.3 if not small else 3.2,1.31 if not small else .71,m=Iron,count=12)
    return L


def spilling(low):
    # Reuse the sewn pattern with a buckled skirt. All seams, split ends and
    # radial lines follow the same deformation. The inverse Jacobian carries
    # their original shading normals through the folds.
    L=roundWing(low)
    L.name='ReliefSpill'+('Low' if low else '')
    r=np.concatenate(L.records)
    p=r['pos'].astype(float)
    def spill(x):
        a,b,z=x.T
        t=np.arctan2(b,a)
        radius=np.hypot(a,b)/535.
        inflation=np.minimum(1.,radius*1.14)**1.37
        w=np.cos(4*t+.009*z)+.61*np.sin(7*t-.013*z)+.37*np.cos(11*t+.017*z)
        d=1+.101*inflation*w
        x=a*d-31*inflation+4.4*np.sin(.018*z)*inflation
        y=b*d+34.2*inflation*np.sin(5*t-.014*z)
        h=z-inflation*(94.+79.3*np.sin(3*t+.013*z)+43*np.cos(9*t-.01*z)+52*np.sin(2*t))
        return coords(x,y,h)
    r['pos']=spill(p)
    dx,dy,dz=[(spill(p+.017*e)-spill(p-.017*e))/.034 for e in [X,Y,Z]]
    cof=np.stack((np.cross(dy,dz),np.cross(dz,dx),np.cross(dx,dy)),axis=-1)
    r['normal']=unit(np.einsum('ijk,ik->ij',cof,r['normal']))
    L.records=[r]
    return L
