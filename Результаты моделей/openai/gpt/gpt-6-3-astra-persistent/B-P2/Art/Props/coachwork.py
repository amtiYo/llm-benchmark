"""Fictional road and quarry vehicle construction in a shared +X frame."""
from ironworks import *

AutoWhite=paint('d9d7c9',.43,.31,.52)
AutoRed=paint('c5362a',.43,.27,.54)
AutoYellow=paint('db9c35',.56,.31,.75)
AutoBlue=paint('4d7379',.48,.38,.76)
Dirt=orig('dirt',.88,.03,.69)
CabGlass=fade(Window,1.04)
Seal=paint('282a29',.72,.08,.51)

def polyfit(poly):
    # Small concave side profiles, such as a curved boom or a bucket cheek,
    # need simple-polygon indices so they never span their negative space.
    pos=v(poly)
    def cross(a,b):return a[0]*b[1]-b[0]*a[1]
    sense=copysign(1,sum(cross(a,b) for a,b in zip(pos,np.roll(pos,-1,axis=0))))
    idx=list(range(len(poly)))
    tri=[]
    while len(idx)>3:
        for i,k in enumerate(idx):
            a,c=idx[i-1],idx[(i+1)%len(idx)]
            p,q,r=pos[[a,k,c]]
            if cross(q-p,r-p)*sense<=1.e-6:continue
            bad=False
            for j in idx:
                if j in [a,k,c]:continue
                t=pos[j]
                if min(cross(q-p,t-p)*sense,cross(r-q,t-q)*sense,cross(p-r,t-r)*sense)>=-1.e-6:
                    bad=True;break
            if bad:continue
            tri.append((a,k,c));idx.pop(i);break
        else:raise ValueError(('invalid side cut',poly))
    tri.append(tuple(idx))
    return np.array(tri),sense

def slab(L,path,center,width,m,inner=None,edge=None):
    """Prismatic section defined in X-Z and extruded about the Y plane."""
    data=v(path)
    tri,sense=polyfit(data)
    uv=(data-data.min(axis=0))/np.maximum(np.ptp(data,axis=0),.001)
    uv[:,1]=1-uv[:,1]
    for s in [-1,1]:
        p=pts(data[:,0],center+s*width*.5,data[:,1])
        tint=inner if inner and s*center<0 else m
        L.mesh(p,np.tile(Y*s,(len(p),1)),uv,tri,surface(tint))
    for a,b in zip(data,np.roll(data,-1,axis=0)):
        off=Y*width*.5
        p=v((a[0],center,a[1]));q=v((b[0],center,b[1]))
        normal=unit(v((b[1]-a[1],0,-(b[0]-a[0])))*sense)
        L.face([p-off,q-off,q+off,p+off],edge or m,normal,[(0,0),(1,0),(1,1),(0,1)])

def hinge(L,p,wide,r,m=Mustard):
    q=v(p)
    L.rod(q-Y*(wide*.5),q+Y*(wide*.5),r,m,L.pick(14,8,5))
    if L.mid:
        for s in [-1,1]:
            a=q+Y*(s*wide*.5)
            L.pin(a,.76*r,.14*r,Iron,Y*s,L.pick(11,7,5))
            if L.hi:
                L.pin(a+Y*(s*.08*r),.56*r,.17*r,Steel,Y*s,9)
                L.pin(a+Y*(s*.24*r),.17*r,.07*r,Zinc,Y*s,6)
def ram(L,start,end,r,tint=AutoYellow,hose=False):
    a,b=v(start),v(end)
    d=unit(b-a)
    q=blend(a,b,.61)
    n=L.pick(11,7,4)
    L.rod(a,q,r,tint,n)
    L.rod(q,b,r*.64,Bolt,n)
    if L.mid:
        L.rod(q-d*r*.64,q+d*r*.44,r*1.14,Iron,L.pick(9,6,4))
        for p in (a,b):L.rod(p-Y*r,p+Y*r,r*.94,tint,L.pick(10,6,4))
    if L.hi:
        L.rod(a+d*r*1.21,a+d*r*1.64,r*1.14,Reinforced,10,caps=False)
        if hose:
            axis=unit(np.cross(Y,d))
            u=q-r*1.36*d
            L.pipe([a+d*r*2,a+d*r*2+axis*r*1.41,u+axis*r*1.41,u],r*.14,Gasket,6,caps=False)
def wheel(L,p,r,wide,s,hub=Steel,truck=True,heavy=False,outer=True):
    """Tubeless tires with separate sidewall, rubber tread and raised bead."""
    p=v(p);axis=Y*s
    w=wide*.5
    n=L.pick(24 if heavy else 20,12,8)
    tire=orig('tread',.77,.07,.81)
    rubber=orig('truck' if truck else 'wheel',.66,.3,.44)
    profile=[(-w,r*.82),(-w*.98,r*.93),(-w*.82,r*.99),(-w*.71,r),(w*.71,r),(w*.82,r*.99),(w*.98,r*.93),(w,r*.82)]
    if not L.hi:profile=[(-w,r*.91),(-w*.71,r),(w*.71,r),(w,r*.91)] if L.mid else [(-w,r),(w,r)]
    L.lathe(p,profile,tire,n,axis=axis,caps=False)
    for sign in (-1,1):
        left=outer and sign==1
        L.disc(p+axis*sign*w,profile[0][1],rubber if left else Rubber,axis*sign,n)
    if L.hi and outer:
        h=r*(.43 if truck else .51)
        q=p+axis*w
        # Both flanges have an independent material, metal hub and lug nuts.
        L.lathe(q,[(.06,h*.89),(r*.038,h*.93),(r*.039,h*1.021),(.01,h*1.07)],hub,n,axis=axis,caps=False)
        L.pin(q,h*(.45 if truck else .21),r*.042,hub,axis,12)
        L.pin(q+axis*r*.043,h*(.34 if truck else .16),r*.039,fade(hub,.78),axis,10)
        if truck:
            for j in range(10):
                a=tau*j/10+pi*.048
                o=q+h*.49*(cos(a)*X+sin(a)*Z)
                L.pin(o,r*.021,r*.039,Steel,axis,6)
    if L.hi and heavy:
        # Projecting lugs cast their own shallow shadows on haul tires.
        for j in range(24):
            a=tau*j/24
            q=p+v((cos(a),0,sin(a)))*r*.991
            L.box(q,(r*.051,wide*.93,r*.119),Rubber,angles=(0,-degrees(a),4.61 if j%2 else -4.61))

def glasspanel(L,path,n,style=None,w=3.4,closed=True):
    n=unit(n)
    L.face(path,style or CabGlass,n,[(0,0),(1,0),(1,1),(0,1)])
    if L.mid and w>0:L.pipe(path,w,Seal,L.pick(6,4,3),closed=closed,caps=False)

def workcab(L,origin,length,width,height,tint,topcap=True):
    """Compact one-operator safety cabin. Origin at mid-floor."""
    with L.at(origin):
        x=length*.5;y=width*.5
        z0=height*.24;zh=height*.956
        L.box((0,0,z0*.5),(length,width,z0),tint,L.pick(2.94,1.36,0))
        L.box((-x*.88,0,height*.54),(x*.26,width,height*.84),tint,L.pick(2.4,0,0))
        L.box((-x*.06,0,height*.98),(length*.972,width*1.07,height*.069),Iron,L.pick(2.01,0,0))
        if topcap:L.box((-x*.07,0,height*1.016),(length*.961,width*1.07,height*.031),tint,L.pick(1.11,0,0))
        bottom=v((x,0,z0-.31))
        top=v((x*.81,0,zh+.91))
        axis=unit(top-bottom)
        normal=unit(np.cross(Y,axis))
        path=[top+y*Y,top-y*Y,bottom-y*Y,bottom+y*Y]
        glasspanel(L,path,normal,CabGlass,0)
        for s in (-1,1):
            o=Y*s*y
            pts0=[top+o,v((-x*.83,y*s,zh)),v((-x*.83,y*s,z0)),bottom+o]
            glasspanel(L,pts0,s*Y,CabGlass,0)
            L.beam(top+o,bottom+o,6.11,6.71,tint,normal=Y)
            tie(L,top+o,pts0[1],6.71,tint,True)
            tie(L,pts0[2],bottom+o,5.21,tint,True)
            if L.mid:
                tie(L,(-x*.34,y*s,z0),(-x*.34,y*s,zh),5.41,Gasket,True)
                tie(L,blend(pts0[0],pts0[3],.69),blend(pts0[1],pts0[2],.69),3.7,Iron,True)
                L.pipe([(-x*.69,y*s,z0+4.41),(-x*.71,y*s,7.36),(x*.81,y*s,7.36),(x*.81,y*s,z0)],
                        1.06,Iron,4,caps=False)
                L.box((-x*.32,s*(y+1),z0*.76),(15.11,2.41,3.41),Gasket,L.pick(.69,0,0))
                # Mirrors on swept stalks.
                L.pipe([top+o-axis*15,top+o+Y*s*14-axis*12,top+o+Y*s*16+X*11-axis*29],1.61,Iron,5)
                p=top+o+Y*s*16+X*11-axis*36
                L.box(p,(5.11,14.61,23.41),Gasket,L.pick(1.41,0,0))
                L.rect(p-X*2.67,11.31,20.11,Window,-X)
        if L.mid:
            L.pipe([bottom-Y*.39*y+normal*1.31,blend(bottom,top,.47)+Y*.11*y+normal*1.37,
                 blend(bottom,top,.83)+Y*.44*y+normal*2.29],1.06,Obsidian,5)
            L.pipe([blend(bottom,top,.19)-Y*.14*y+normal*2.36,blend(bottom,top,.87)+Y*.48*y+normal*2.47],1.52,Gasket,5)
            for s in [-1,1]:
                L.box((x*.91,y*.61*s,zh+5.4),(10.61,22.17,12.41),Gasket,L.pick(1.11,0,0))
                L.rect((x*.91+5.41,y*.61*s,zh+5.41),18.21,9.76,Head)
        if L.hi:
            L.pin((-x*.72,0,height*1.031),2.71,7.44,Iron,Z,7)
            L.rod((-x*.72,0,height*1.047),(-x*.82,0,height*1.24),.83,Reinforced,5)
            L.rect((-x*1.011,0,height*.47),width*.71,height*.14,'grate',-X)

def lowerHull(L,stations,axles,r,z0,rwell,half,recess,m,arches,top,width,hoodStart=None):
    """Continuous arches and body. Returns the sampled shoulder for a matching
    upper body or a hood that precisely closes the front corner panels.
    """
    path=list(stations)
    arc=L.pick(15,9,6)
    for axle in axles:
        path.extend([axle-rwell-1.11,axle+rwell+1.11])
        path.extend(axle+rwell*np.sin(np.linspace(-pi/2,pi/2,arc)))
    path=v(sorted(set(path)))
    # Profile steps are taken relative to the remaining wing height.
    d=np.min(np.abs(path[None]-v(axles)[:,None]),axis=0)
    active=d<=rwell+.01
    floor=np.where(active,r+np.sqrt(np.maximum(0,rwell**2-d*d)),z0)
    y0=width(path)
    f=v([0,.034,.1,.76,.93,1] if L.hi else [0,.16,.9,1] if L.mid else [0,1])[:,None]
    belt=top(path)
    outer=np.interp(f,[0,.034,.1,.76,.93,1],[-1.27,.17,.51,.51,.19,0])
    lip=np.where(active,1.94,0)*np.maximum(0,1-f*2.7)
    support=y0[None,:]+outer+lip
    upper=pts(path,y0,belt)
    for s in (-1,1):
        p=pts(path,s*support,mix(floor,belt,f))
        uv=pts(.5+s*(path-(path[-1]+path[0])*.5)/(path[-1]-path[0]),1-(p[...,2]-z0)/(belt.max()-z0),0)[...,:2]
        L.grid(p,m,uv=uv,flip=s>0,shade=.76+.24*soft(f*1.63)*np.ones_like(support))
        edge=p[0]
        inset=edge.copy();inset[:,1]=s*recess
        inside=inset.copy();inside[:,2]=belt
        L.grid([edge,inset],Seal,flip=s<0)
        L.grid([inset,inside],Obsidian,flip=s>0)
        if L.mid:
            for axle in axles:
                ids=np.where(np.abs(path-axle)<=rwell+1.13)[0]
                run=edge[ids]+Y*s*1.64
                L.pipe(run,max(1.7,r*.064),arches,L.pick(5,3,3),caps=False)
    for j in [0,-1]:
        a=path[j]
        y=2*y0[j]
        z=belt[j]-z0
        L.rect((a,0,z0+z*.5),y,z,m,X*(-1 if j==0 else 1))
    L.box(((path[0]+path[-1])*.5,0,z0+7.61),(path[-1]-path[0]-3.4,2*recess+3.46,15.21),Seal)
    if hoodStart is not None:
        p=upper[path>=hoodStart]
        q=np.linspace(-1,1,L.pick(13,7,5))[:,None]
        bump=1.41+4.41*soft((p[:,0]-hoodStart)/21.31)
        hood=pts(p[:,0],p[:,1]*q,p[:,2]+(1-q*q)*bump)
        L.grid(hood,m)
        if L.hi:
            for j in [1,-2]:L.pipe(hood[j]+Z*.31,.37,Gasket,4,caps=False)
            L.pipe(hood[:,0]+Z*.41,.47,Gasket,4,caps=False)
        front=hood[:,-1]
        lower=front.copy();lower[:,2]-=(1-q[:,0]*q[:,0])*bump[-1]
        L.grid([lower,front],m)
    return upper

def screen(L,base,top,w0,w1,bulge,tint=CabGlass,wipers=True):
    """Windscreen bounded by full-width seals and slim wiper arms."""
    d=v(top)-v(base)
    def patch(x,y):
        q=v(base)+d*y[...,None]
        q=q+Y*(x*mix(w0,w1,y))[...,None]
        return q+X*(bulge*(1-x**2))[...,None]
    x,y=np.meshgrid(np.linspace(-1,1,L.pick(11,7,4)),np.linspace(0,1,L.pick(4,3,2)))
    glass=patch(x,y)
    uv=np.stack([.5-.5*x,1-y],axis=-1)
    L.grid(glass,tint,uv=uv)
    if L.mid:
        for i in [0,-1]:
            L.pipe(glass[i],2.14,Gasket,L.pick(6,4,3),caps=False)
            L.pipe(glass[:,i],1.96,Gasket,L.pick(6,4,3),caps=False)
    if L.hi and wipers:
        n=unit(np.cross(Y,unit(d)))
        for j in range(2):
            u=-.87+.84*j
            px=v([u,u+.29,u+.56])
            py=v([.036,.14,.181])
            p=patch(px,py)+n*1.21
            L.pipe(p,.94,Seal,5)
            L.pipe(p[1:]+n*.72,1.41,Obsidian,5)

def sidemirror(L,p,s,scale=1,tint=Gasket):
    if L.far:return
    q=v(p)+Y*s*17.34*scale
    L.beam(p,q,5.21*scale,3.54*scale,Gasket,L.pick(.48,0,0))
    c=q+Z*6.53*scale
    L.box(c,v((7.71,12.41,23.61))*scale,tint,L.pick(1.43,0,0),angles=(0,0,-12*s))
    if L.hi:
        axis=rot(0,0,-12*s)@(-X)
        L.rect(c+axis*4.11*scale,10.36*scale,19.71*scale,Window,axis)
        L.rect(c+axis*4.26*scale-Z*4.71*scale,10.21*scale,1.19*scale,Gasket,axis)
