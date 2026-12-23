"""Formed plate and structural steel shared by all dockside and airfield props."""
from workshop import *
import dockatlas
dockatlas.activate()
def atlasBuild():dockatlas.build()
def dockrun(models,cli=None):run(models,cli,'Dock')

Yellow=paint('d49b3b',.62,.29,.88,'beam')
Safety=paint('dfb041',.57,.33,.79)
Mustard=paint('b77c35',.66,.25,.85)
Painted=paint('d8d1b8',.59,.41,.81,'beam')
SteelBlue=paint('5d747b',.6,.37,.79,'beam')
Rusty=paint('815444',.71,.31,.89,'beam')
DeckSteel=orig('steel',.58,.51,.58)
WireRope=paint('4d504d',.56,.54,.48,'cable')
Reinforced=paint('555a5a',.59,.54,.71,'beam')
Offwhite=paint('ebe5d6',.59,.4,.7,'clad')
Sheet=paint('8a978f',.57,.41,.74,'clad')
Sea=paint('38606d',.59,.31,.69)
Zinc=paint('a2a496',.46,.65,.56)
Rot=paint('873f32',.61,.33,.73)
AirRed=paint('c14135',.53,.39,.69)
Lime=paint('cacf67',.51,.21,.56)
Hot=paint('f45439',.34,.27,.11,glow=5.1)
GoldGlow=paint('f6ae45',.33,.21,.13,glow=1.34)
CoolBlue=paint('487dba',.21,.31,.17,glow=.52)
Head=orig('headlight',.27,.39,.43)
Tail=orig('taillight',.31,.29,.45)
Radiator=orig('grill',.64,.44,.77)

def pts(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def bolt(L,p,axis,r,paint=Galv):
    if L.hi:
        L.pin(p,r*1.41,r*.34,Iron,axis,8)
        L.pin(p,r,r*1.09,paint,axis,6)
def tie(L,a,b,diam,paint,box=False):
    if L.hi and box:L.beam(a,b,diam,diam,paint)
    else:L.rod(a,b,diam*L.pick(.51,.61,.79),paint,L.pick(5 if not box else 4,4,3),caps=False)
def girder(L,a,b,w,h,m,n=Z):
    """I-section with a central web, or an efficient box proxy."""
    a=v(a);b=v(b)
    if not L.hi:
        L.beam(a,b,w,h,m,normal=n)
        return
    along=unit(b-a)
    side=unit(np.cross(n,along))
    if np.linalg.norm(side)<.001:side=unit(np.cross(Y,along))
    up=np.cross(along,side)
    plate=max(1.41,.088*h)
    L.beam(a,b,max(1.54,w*.131),h-.91*plate,m,normal=up)
    for s in (-1,1):
        q=up*s*(h*.5-plate*.5)
        L.beam(a+q,b+q,w,plate,m,normal=up)
def deck(L,p,sx,sy,d,side=Iron):
    L.box(p,(sx,sy,d),side,top=DeckSteel)
    if L.hi:
        for i in (-1,1):
            L.box(v(p)+Y*i*(sy*.5-1.11)+Z*(d*.5+4.62),(sx+1.01,2.38,11.86),fade(side,.92))

def ring(L,p,r0,r1,depth,m,material=DeckSteel,n=16,begin=0,end=tau):
    a=np.linspace(begin,end,n+1)
    q=pts(np.cos(a),np.sin(a),0)
    inside=v(p)+r0*q;outside=v(p)+r1*q
    L.grid([inside,outside],material,N=np.broadcast_to(Z,(2,n+1,3)))
    L.grid([inside-Z*depth,outside-Z*depth],m,N=np.broadcast_to(-Z,(2,n+1,3)))
    L.grid([outside-Z*depth,outside],m,N=np.stack((q,q)))
    L.grid([inside-Z*depth,inside],m,N=-np.stack((q,q)))
    if end-begin<tau-.01:
        for i in [0,-1]:
            side=unit(np.cross(q[i],Z))*(1 if i==0 else -1)
            L.face([inside[i],outside[i],outside[i]-Z*depth,inside[i]-Z*depth],m,side)
    return outside
def railing(L,path,color=Safety,height=104,step=142,skip=False,diam=4.8):
    if L.far or (skip and not L.hi):return
    p=v(path)
    if len(p)<2:return
    q=p+height*Z
    closed=np.linalg.norm(p[-1]-p[0])<.1
    # Round off the guard rail's corners where a post closes the miter.
    L.pipe(q,diam*L.pick(.54,.79,1),color,L.pick(5,3,3),closed=closed,caps=False)
    if L.hi:L.pipe(p+Z*(height*.49),diam*.43,color,4,closed=closed,caps=False)
    for i,(a,b) in enumerate(zip(p[:-1],p[1:])):
        span=np.linalg.norm(b-a)
        n=max(1,ceil(span/step)) if L.hi else 1
        for j in range(n):
            pos=blend(a,b,j/n)
            tie(L,pos,pos+Z*height,diam,color,box=True)
        if i==len(p)-2 and not closed:tie(L,b,b+Z*height,diam,color,box=True)

def wraprail(L,p,dx,dy,m=Safety,h=104,step=142,skip=False):
    path=[v(p)+v((x*dx*.5,y*dy*.5,0)) for x,y in [(1,1),(-1,1),(-1,-1),(1,-1),(1,1)]]
    railing(L,path,m,h,step,skip)

def ladder(L,p,h,yaw=0,cage=True,m=Zinc,wide=47,brackets=19,mid=False):
    if L.far or (not L.hi and not mid):return
    with L.at(p,angles=(0,0,yaw)):
        for s in (-1,1):
            y=s*wide*.5
            tie(L,(0,y,0),(0,y,h+86),5.41,m,box=True)
            if L.hi and brackets>0:
                for z in np.linspace(13,h-8,max(2,round(h/270)+1)):
                    tie(L,(-brackets,y,z),(0,y,z),4.61,m,box=True)
        for z in np.arange(22,h+4,L.pick(30,61,97)):
            tie(L,(0,-wide*.5,z),(0,wide*.5,z),3.29,m)
        if not cage or h<290 or not L.hi:return
        a=np.linspace(-pi/2,pi/2,8)
        q=pts(43*np.cos(a),39*np.sin(a),0)
        q=np.concatenate([v([(0,-wide*.5,0)]),q,v([(0,wide*.5,0)])])
        z0=239 if h>570 else 104
        for z in np.linspace(z0,h+79,max(2,round((h-z0)/143)+2)):
            L.pipe(q+Z*z,2.27,Safety,4,caps=False)
        for point in q[[1,3,5,7]]:
            tie(L,point+Z*z0,point+Z*(h+79),2.71,Zinc,True)

def door(L,p,width=92,height=204,m=SteelBlue,n=X,glass=False):
    """p is the center of the threshold. Body sits 1..8 cm outside."""
    x,y=basis(n)
    q=v(p)+Z*(height*.5)
    L.rect(q+1.41*n,width+9,height+4,Gasket,n)
    L.rect(q+2.06*n,width-1.43,height-3.68,m,n)
    if not L.mid:return
    for s in [-1,1]:
        a=v(p)+x*s*width*.5+1.47*n
        tie(L,a,a+height*Z,5.63,Pewter,True)
    tie(L,v(p)-x*(width*.52)+height*Z+1.4*n,v(p)+x*(width*.52)+height*Z+1.4*n,6.21,Pewter,True)
    if glass:
        L.rect(q+Z*(height*.214)+n*2.7,width*.79,height*.39,Obsidian,n)
        L.rect(q+Z*(height*.214)+n*3.1,width*.72,height*.34,Window,n)
    else:L.rect(q+Z*36+2.71*n,41,41,'service',n)
    if L.hi:
        a=q+x*width*.37+n*2.26-Z*2.13
        L.pin(a,3.43,6.11,Galv,n,8)
        L.rod(a+n*6.11,a+n*6.11-x*12.23,1.51,Bolt,6)
        for z in (29,168):tie(L,v(p)-x*width*.48+Z*z+2.76*n,v(p)-x*width*.48+Z*(z+13)+2.76*n,5.31,Iron)
        L.rect(q-51*Z+2.77*n,width*.56,height*.13,'grate',n)

def grille(L,p,w,h,n=X,m=Iron,style='grate'):
    L.rect(p,w,h,m,n)
    L.rect(v(p)+n*.53,w*.938,h*.914,style,n)
    if L.hi:
        u,_=basis(n)
        for s in (-1,1):
            a=p+u*s*(w*.486)
            tie(L,a-Z*(h*.5),a+Z*(h*.5),min(4.3,w*.031),m,True)
def lamp(L,p,r=7,tint=Hot):
    p=v(p)
    if L.hi:
        L.pin(p,r*1.19,r*.71,Iron,Z,8)
        L.lathe(p,[(r*.69,r*.91),(r*1.91,r*.84),(r*2.13,r*.68)],tint,8)
    else:L.pin(p,r*1.07,r*2.03,tint,Z,5)
def flange(L,p,axis,r,m=Zinc):
    if L.far:return
    a=v(p)-v(axis)*r*.18
    L.rod(a,v(p)+v(axis)*r*.18,1.29*r,m,L.pick(12,6,5))
    if L.hi:
        L.rod(a,v(p)-v(axis)*r*.12,1.34*r,Iron,12,caps=False)
        if r>=18:
            u,w=frame(axis)[:,:2].T
            for ang in np.linspace(0,tau,6,endpoint=False):
                q=a+(u*cos(ang)+w*sin(ang))*r*1.14
                L.pin(q,.096*r,.11*r,Zinc,-v(axis),6)
def conduit(L,path,r,m,skirt=True):
    # Trim each bend into an elbow, retaining the supplied straight runs.
    P=v(path)
    if L.mid:
        smooth=[P[0]]
        for a,b,c in zip(P[:-2],P[1:-1],P[2:]):
            u,w=unit(a-b),unit(c-b)
            if u@w<-.95:
                smooth.append(b);continue
            k=min(1.84*r,.37*np.linalg.norm(a-b),.37*np.linalg.norm(c-b))
            for t in np.linspace(0,1,L.pick(4,2,2)):
                smooth.append(b+k*((1-t)**2*u+t*t*w))
        P=v(smooth+[P[-1]])
    L.pipe(P,r,m,L.pick(11 if r>15 else 8,6,4))
    if skirt and L.hi:
        diffs=np.diff(v(path),axis=0)
        extended=sorted([(np.linalg.norm(d),i,d) for i,d in enumerate(diffs)],key=lambda p:-p[0])
        for length,i,d in extended[:2]:
            if length<r*3:continue
            flange(L,v(path[i])+d*.28,unit(d),r)

def valve(L,p,axis,r):
    p=v(p);axis=unit(axis)
    L.pin(p,r*.23,r*1.71,Iron,axis,7)
    if not L.hi:return
    q=p+axis*r*1.74
    L.latheRing(q,r,r*.084,Red,n=14,axis=axis)
    u,w=frame(axis)[:,:2].T
    for i in range(3):
        a=tau*i/3
        tie(L,q,q+r*(u*cos(a)+w*sin(a)),r*.14,Oxide)

def blocks(L,p,sx,sy,h,tint=Offwhite):
    """Small machinery/service house clad in riveted pressed panel."""
    with L.at(p):
        L.box((0,0,h*.5),(sx,sy,h),tint,L.pick(2.91,0,0))
        L.box((0,0,h+5.73),(sx+14.9,sy+14.9,13.1),Reinforced)
        L.box((0,0,7.11),(sx+7.61,sy+7.61,15.11),Pewter)
        if L.hi:
            for x in (-1,1):
                for y in (-1,1):
                    L.box((x*(sx*.5-1.79),y*(sy*.5-1.79),h*.5),(8.64,8.64,h),SteelBlue)

def braces(L,P,Q,paint,diam,step=1,crossed=False,offset=0):
    """Connect two parallel stringers with alternating diagonal bracing."""
    for i in range(0,len(P)-1,step):
        j=min(i+step,len(P)-1)
        if (i//step+offset)%2==0:
            tie(L,P[i],Q[j],diam,paint)
            if crossed:tie(L,Q[i],P[j],diam,paint)
        else:
            tie(L,Q[i],P[j],diam,paint)
            if crossed:tie(L,P[i],Q[j],diam,paint)
def mount(L,p,diam=36,m=Zinc):
    L.pin(p,diam*.5,diam*.23,m,Z,L.pick(12,7,5))
    if L.mid:L.pin(v(p)+Z*diam*.2,diam*.36,diam*.14,Iron,Z,L.pick(9,6,4))
