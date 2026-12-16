"""Folded two-sided foliage, tiny stones and flowering succulents."""
from forge import *

def blade(g,p,theta,h,r,width,m,n=7,droop=.756):
    """A creased two-sided leaf with soft normals along its curved midrib."""
    d=(cos(theta),sin(theta),0)
    side=(-d[1],d[0],0)
    ring=[]
    for k in range(n+1):
        t=k/n
        c=add(p,add(mul(d,r*t*t**.384),mul(Z,h*(droop*t+.433*sin(pi*t)))))
        c=add(c,mul(side,width*.177*sin(3.2*t+theta)))
        w=width*(.033+.963*max(0,sin(pi*t))**.739)
        rim=add(c,mul(Z,-w*.269))
        a=add(rim,mul(side,w*(.854+.186*noise(k,theta))))
        b=add(rim,mul(side,-w*(.829+.173*noise(theta,k))))
        ring.append((a,c,b))
    normals=[]
    for k in range(n+1):
        tangent=unit(sub(ring[min(n,k+1)][1],ring[max(0,k-1)][1]))
        normal=unit(cross(tangent,side))
        normals.append([unit(add(normal,mul(side,t))) for t in (.271,0,-.271)])
    for k in range(n):
        for j in range(2):
            pts=[ring[k][j],ring[k+1][j],ring[k+1][j+1],ring[k][j+1]]
            ns=[normals[k][j],normals[k+1][j],normals[k+1][j+1],normals[k][j+1]]
            chart=[(h*k/n,width*j),(h*(k+1)/n,width*j),(h*(k+1)/n,width*(j+1)),(h*k/n,width*(j+1))]
            col=m.tint((.836+.257*k/n)*(.973 if j else 1.031))
            for ix in ((0,1,2),(0,2,3)):
                tri=[pts[l] for l in ix]
                norms=[ns[l] for l in ix]
                tex=[chart[l] for l in ix]
                main=unit(add(add(norms[0],norms[1]),norms[2]))
                actual=unit(cross(sub(tri[1],tri[0]),sub(tri[2],tri[0])))
                if dot(actual,main)<0:
                    actual=mul(actual,-1)
                if dot(actual,main)<.58:
                    norms=[unit(add(actual,norm)) for norm in norms]
                g.poly(tri,col,main,tex,norms)
                rear=[sub(v,mul(q,.001)) for v,q in zip(tri,norms)]
                g.poly(rear,col.tint(.961),mul(main,-1),tex,[mul(q,-1) for q in norms])
        if g.near and k>0 and k<n-1 and h>.62:
            a=add(ring[k][1],mul(normals[k][1],.004))
            b=add(ring[k+1][1],mul(normals[k+1][1],.004))
            g.face(lerp(a,b,.5),sub(a,b),mul(side,.009),m.tint(1.33),normals[k][1])

def pebble(g,p,r,h,seed):
    sides=6
    top=[]
    skirt=[]
    m=rock(['635c4b','817560','695b4d','4b4741'][seed%4])
    for i in range(sides):
        a=tau*(i+.248*noise(seed,i))/sides
        v=(r*cos(a)*(.885+.111*noise(seed,i,7)),r*sin(a)*.783,0)
        skirt.append(add(p,v))
        top.append(add(p,add(mul(v,.64),mul(Z,h*(.546+.264*noise(seed,i,2))))))
    for i in range(sides):
        j=(i+1)%sides
        g.poly((skirt[i],skirt[j],top[j],top[i]),m.tint(.816))
        g.poly((top[i],top[j],add(p,mul(Z,h))),m,Z)

def greenery(g,p,seed,h,r,count=8,flowering=True):
    colors=('476b36','6e8f41','638444','466431','829939','416e36')
    leaves=count if g.near else max(3,round(count*.44))
    for i in range(leaves):
        direction=2.39996323*i+seed
        height=h*(.373+.627*(i+1)/leaves)
        reach=r*(1-.616*(i/leaves)**2)
        breadth=.084+.071*noise(i,seed)
        m=Mat(colors[(i+int(seed))%len(colors)],.484,.025,tex=2,scale=.76)
        origin=add(p,(.062*cos(direction*2.7),.125*sin(direction),0))
        blade(g,origin,direction,height,reach,breadth,m,8 if g.near else 3,.676+.336*noise(i,seed,2))
    if g.near and flowering:
        for t in (seed,seed+2.17):
            x=cos(t)*.18
            y=sin(t)*.18
            point=add(p,(x,y,.599*h))
            g.cyl(p,point,.011,paint('667739'),5)
            for k in range(3):
                blade(g,point,t+.461*k,.177+.059*k,.172-.02*k,.048,(ORANGE,YELLOW,RED)[k],2,.87)

