"""Detachable slab edges for damaged highway spans.

The chipped steel and concrete are drawn over the intact side of a slab.
Every cap is centered on the edge at road level, with the missing bay +X.
"""
from foundry import *

CRETE=paint('ada99a',.91,.01,.0,1.,'cGrit')
LIME=paint('d9d4c3',.93,.01,.0,1.,'cGrit')
FRESH=paint('726e62',.89,.01,.0,.98,'cGrit')
REB=paint('654e43',.64,.41,.0,1.,'cPipe')
OXIDE=paint('814e39',.68,.22,.0,.95,'cPipe')
GRAVEL=paint('5a5751',.88,.0,.0,1.,'cGrit')
SMUT=paint('393736',.92,.0,.0,.99,'cGrit')

def shard(a,b,c,material,direction):
    # Irregularly fractured rough concrete catches low sunlight and leaves
    # a chipped silhouette in front of the straight prefab deck section.
    n=(b-a).cross(c-a).unit()
    if n.dot(direction)<0:n=-n
    if material.tex=='cRoad':
        uv=[(.5+q.y/1200.,.24-q.x/700.)for q in (a,b,c)]
        face([a,b,c],material,n,uv)
        return
    d=Z if abs(n.z)<.71 else X
    u=n.cross(d).unit()
    v=u.cross(n)
    uv=[(.5+q.dot(u)*.021,.5-q.dot(v)*.021)for q in (O,b-a,c-a)]
    if not all(.0<=v<=1. for pair in uv for v in pair):uv=(UV[1],UV[2],UV[0])
    face([a,b,c],material*rnd(.81,1.08),n,uv)

def rock(c,sz,m):
    c=V(c);w,h,d=sz
    def p(ix,iy,iz):
        return c+V((ix+rnd(-.19,.19))*w,(iy+rnd(-.19,.19))*h,(iz+rnd(-.13,.13))*d)
    lower=(p(-.64,-.91,-.76),p(.81,-.74,-.77),p(.67,.89,-.88),p(-.94,.83,-.69))
    top=p(.1,.0,1.)
    for a,b in run(lower):shard(a,b,top,m,(a+b)*.5-c+Z*d*.81)
    shard(lower[0],lower[1],lower[2],m,-Z)
    shard(lower[2],lower[3],lower[0],m,-Z)

def wall(half,f):
    n=int(round(half*2./(12. if f else 34.)))
    traces=[]
    for i in range(n+1):
        t=i/n
        y=(t-.5)*2.*(half-.5)
        if i not in (0,n):y+=rnd(-2.31,2.31)
        scatter=.5+.5*cos(t*tau*2.7+.66)+.2*sin(t*tau*6.4)
        width=2.+(21.3*scatter+7.)*rnd(.26,1.)
        width*=min(1.,i*.66+.1,(n-i)*.51+.1)
        if f:
            p=[V(-rnd(6.,20.),y,rnd(.16,.57)),V(width*.66,y,rnd(-1.3,1.83)),
               V(width*.71,y,rnd(-9.1,-4.7)),V(width*rnd(.65,1.13),y,rnd(-16.,-11.)),
               V(width*rnd(.71,1.1),y,rnd(-31.,-23.)),V(width*.57,y,rnd(-41.,-36.)),
               V(width*.27,y,rnd(-44.,-40.)),V(-2.,y,-40.)]
        else:
            p=[V(-6.1,y,.37),V(width*.59,y,.11),V(width*.81,y,-7.),
               V(width,y,-23.),V(width*.43,y,-41.),V(-2.,y,-41.)]
        traces.append(p)
    for i,(a,b) in enumerate(rows(traces)):
        for j in range(len(a)-1):
            m=ROADWAY*.95 if j==0 else (SMUT if j==1 else CRETE)
            if j>1 and f:m=random.choice((CRETE,CRETE,LIME,CRETE,FRESH))
            d=Z if j==0 else -Z if j==len(a)-2 else X
            if (i+j)%2:
                shard(a[j],a[j+1],b[j],m,d)
                shard(b[j],a[j+1],b[j+1],m,d)
            else:
                shard(a[j],a[j+1],b[j+1],m,d)
                shard(b[j],a[j],b[j+1],m,d)
    for p,s in ((traces[0],-1),(traces[-1],1)):face(p,FRESH,Y*s)
    if f:
        # Loose concrete aggregations and curls of broken bitumen.
        for _ in range(round(half*.29)):
            w=rnd(.89,4.21);x=-rnd(5.,68.)
            y=rnd(-half+13.,half-13.)
            rock((x,y,.17),(w*.81,w*1.41,w*.73),random.choice((GRAVEL,ASPHALT,FRESH,CRETE)))
        for p in traces[1:-1]:
            if rnd()<.5:continue
            u=p[random.choice((3,4))]
            rock(u,(rnd(2.,6.),rnd(2.,8.),rnd(2.,7.)),random.choice((CRETE,FRESH,LIME)))
        # Thin black radial cracks across the surviving slab.
        for i in range(round(half*.047)):
            a=V(-9.,rnd(-half+33.,half-33.),.28)
            for _ in range(random.randint(2,5)):
                b=V(a.x-rnd(6.,16.),a.y+rnd(-5.,5.),.28)
                n=Y*rnd(.23,.67)
                quad(a-n,b-n,b+n,a+n,SMUT,Z)
                if rnd()<.41:
                    c=b+V(-rnd(6.,13.),rnd(-7.,7.),.0)
                    face((b-n,c,b+n),SMUT,Z)
                a=b

def rebars(half,f):
    n=int(round((half*2.-48.)/(24. if f else 41.)))+1
    for j in range(n):
        y=(j/(n-1)-.5)*(2.*half-48.)+rnd(-2.,2.)
        for k in ((0,1) if f else (0,)):
            if k and rnd()<.32:continue
            z= -15.-k*17.+rnd(-2.1,2.1)
            p=V(-1.51,y,z)
            amp=rnd(13.,35.)
            a=p+V(amp,.0,.0)
            b=a+V(rnd(8.,25.),rnd(-6.,6.),rnd(-17.,4.))
            c=b+V(rnd(6.,26.),rnd(-11.,11.),rnd(-38.,7.))
            if j%5==1 and k==0:c=V(c.x,c.y,rnd(4.,13.))
            rr=random.choice((1.37,1.59,1.61))
            mat=random.choice((REB,REB,OXIDE,IRON))
            edge([p,a,b,c] if f else [p,a,c],rr,mat,6 if f else 3)
            if f:
                # Broad dents catch the light without modelling individual
                # ridges along the entire length of each reinforcing rod.
                if (b-a).length()>11.:
                    for m in ((.1,.68) if k==0 else (.23,)):
                        q=mix(a,b,m)
                        cylinder(q,q+(b-a).unit()*1.41,rr*1.17,OXIDE if rnd()<.51 else IRON,6,cap=False)
                d=(c-b).unit()
                stamp(c+d*.15,d,rr*.76,ZINC,6)
    if f:
        # Torn binding wire and an exposed conduit with a frayed termination.
        start=V(3.,half*.21,-24.)
        b=start+V(34.,-4.,-7.)
        end=b+V(7.,-17.,-49.)
        edge([start,b,b+V(9.,-6.,-9.),end],2.54,RUB,7)
        for t in S:
            edge([end+Z*6.,end+X*t,end+V(4.*t,rnd(-3.,3.),-8.)],.66,COPPER if t==1 else INK,5)
        p=V(9.,-half*.68,-18.)
        edge([p,p+V(21.,-4.,-9.),p+V(34.,3.,-37.),p+V(31.,18.,-59.),
              p+V(18.,43.,-61.),p+V(7.,56.,-21.),p+V(8.,69.,-7.)],.81,RUB,5)

def build():
    for name,half in (('Fracture',175.),('Split',300.)):
        for f in (True,False):
            tag=name if f else name+'Low'
            m=create(tag)
            wall(half,f)
            rebars(half,f)
            bake([m],tag,False,23 if f else 10,58.)
if __name__=='__main__':build()

