"""Portable, pitched canvas wards and the lighter open-sided triage canopy.
Open windows and tied doors are actual apertures in lined cloth. Rigid frame
members, sewn cuffs, straps, eyelets and lamp leads share the parent panels."""
from gear import *
Bay=(-1440,-925,-410,-70,445,960)
Apex=444.;Eave=270.;Depth=570.;Foot=575.
Aisle=159.

def roll(L,p,width,r,phase=0):
    # Tied, slightly bowed roll of heavy duck with pinched strap seats.
    bands=[.124,.502,.872] if width>174 else [.22,.77]
    u=seq(L.pick(11,4,3))
    if L.hi:u=np.unique(np.r_[u,*[v([b-.021,b+.021]) for b in bands]])
    rr=np.ones_like(u)*(1+.043*np.sin(23*u+phase)+.055*np.sin(8*u+.3))
    for b in bands:rr-=.156*np.exp(-((u-b)/.024)**2)
    def center(u):
        z=-1.24*np.abs(np.sin(u*pi*len(bands)))+.59*np.cos(6.6*u+phase)
        return p+coords((u-.5)*width,.93*np.sin(u*pi*3.47+phase),z)
    L.pipe(center(u),r*rr,Flap,L.pick(8,6,4))
    if not L.far:
        for i,b in enumerate(bands):
            q=center(b)
            L.rod(q-X*2.7,q+X*2.7,r*1.065,Corner,L.pick(8,5,4),caps=L.hi)
            if L.hi:
                L.box(q+Y*r,(5.8,1.71,5.1),Iron,.39)
                L.beam(q+Y*r,q+Y*(r+.3)-Z*(8+5*(i%2)),3.6,.41,SlateCloth,normal=Y)
    if L.hi:
        for s in (-1,1):
            t=center(.5+.5*s)+X*s*.18
            for j in range(2):
                L.disc(t+X*s*(j*.17),r*(.73-j*.42),[SlateCloth,Corner][j],X*s,10)

def guy(L,p,anchor,bright=True):
    if L.far:return
    q=v(anchor)
    L.pipe([q-6*Z,q+15*Z-X*3,q+17*Z-X*5,q+14*Z-X*6],1.29,Iron,5)
    L.box(q-zoffset,(16,16,2.1),Steel)
    a=v(p);b=q+11*Z-X*2
    L.rope(a,b,1.19,Twine,3.8)
    if L.hi:
        n=unit(a-b)
        up=b+n*61-1.6*Z
        L.beam(up-7*n,up+7*n,3.89,2.6,Brass,.42,X)
        L.rod(b+1.91*X,up+1.73*X,1.08,Twine,4)
        L.pin(b-Z,1.97,2.6,Iron,Z,7)
        if bright:
            t=blend(a,b,.72)-Z*2.21
            L.canvas([t+v([[0,0,9],[7,2,7],[20,-1,5],[29,-2,7]]),
                      t+v([[0,0,-6],[7,4,-5],[20,1,-1],[29,-2,6]])],Honey,Ruddy)
zoffset=Z*.81

def panel(L,w,variant=0,mode='open'):
    # Local +Y outer surface, Z from -12cm at the skirt to the beam.
    a=w*.5
    k=variant*.93
    hasWindow=mode!='plain'
    left=-w*.264;right=w*.264
    sill,head=117.,213.
    x=seq(L.pick(15,6,2))*w-a;z=-11+seq(L.pick(10,6,2))[::-1]*281
    if hasWindow:
        x=np.unique(np.r_[x,left,right])
        z=np.unique(np.r_[z,head,sill])[::-1]
    def shell(x,z):
        x,z=np.broadcast_arrays(x,z)
        t=(x+a)/w;s=(z+11)/281
        pull=np.maximum(0,np.sin(t*pi))
        mid=np.sin(s*pi)
        dent=np.sin(t*23+1.3*s+k)*1.32+np.cos(t*37-4*s+k)*.93
        wrinkle=np.sin(t*56-16*s+1.9*k)*2.1*np.cos(t*6+5*s)
        y=5.1*(1-s)+pull*(mid*(5.64+dent)+wrinkle*.68+1.78*np.sin(t*10+s*4+k))
        y+=pull*np.exp(-((s-.05)/.12)**2)*(4.1+3.1*np.sin(t*18+k))
        y-=pull*np.exp(-((s-.83)/.1)**2)
        return coords(x,y,z)
    x1,z1=grid(x,z);P=shell(x1,z1)
    uv=vv(.5+x1/w,(270-z1)/281)
    def patch(a,b):
        L.canvas(P[a,b],Wall,Liner,Y,uv=uv[a,b],inside=.98)
    if not hasWindow:
        patch(slice(None),slice(None))
        L.hit(-a,a,-9,15,-9,270)
        if L.mid and variant!=3:
            L.rect((0,13,150),119,119,Mark,Y)
            for s in (-1,1):
                L.rect((s*115,12.5,118),67,8,Tape,Y)
    else:
        i,j=np.where(x==left)[0][0],np.where(x==right)[0][0]
        u,b=np.where(z==head)[0][0],np.where(z==sill)[0][0]
        patch(slice(None,u+1),slice(None))
        patch(slice(b,None),slice(None))
        patch(slice(u,b+1),slice(None,i+1))
        patch(slice(u,b+1),slice(j,None))
        L.hit(-a,a,-8,14,-11,sill+1)
        L.hit(-a,left,-7,14,sill,head)
        L.hit(right,a,-7,14,sill,head)
        L.hit(-a,a,-7,12,head-.7,270)
        if mode=='screen':
            L.canvas(P[u:b+1,i:j+1],Mesh,Mesh,Y,inside=.91)
            L.hit(left,right,-2,7,sill,head)
        if L.mid:
            for t in (left,right):
                path=shell(t,z[u:b+1])
                L.canvas([path-X*4.6+Y,path+X*4.6+Y],Trim,None,Y)
                L.canvas([path-X*4.1-Y,path+X*4.1-Y],Tape,None,-Y)
                L.tubeRail((t,-3,sill),(t,-3,head),1.43,Iron)
            for h in (head,sill):
                path=shell(x[i:j+1],h)
                L.canvas([path+Y+Z*5,path+Y-Z*5],Trim,None,Y)
                L.canvas([path-Y+Z*5,path-Y-Z*5],Tape,None,-Y)
                L.tubeRail((left-2,-3,h),(right+2,-3,h),1.43,Bar)
            for f in (.333,.667):
                t=left+(right-left)*f
                path=shell(t,z[u:b+1])
                L.canvas([path-X*2.47+Y,path+X*2.47+Y],Corner,Corner,Y)
            roll(L,v([0,8.75,head+6.84]),right-left+24,8.15,k)
            if L.hi:
                for t in (-1,1):
                    L.rect((t*(right+19),11,160),4.3,112,Zip,Y,up=Z)
                    L.box((t*(right+19),11.31,211),(4.9,1.7,5.4),Steel)
                for t in (-1,1):
                    p0=v([right*t,6,sill+1])
                    L.canvas([p0+v([[0,0,0],[12*t,2,0]]),p0+v([[0,0,-12],[2*t,1,-11]])],SlateCloth,None,Y)
    if L.mid:
        skirt=shell(x,12.)
        L.canvas([skirt+Y,skirt+3.47*Y-17*Z],Hem,Trim,Y)
        lap=shell(x,251.)
        L.canvas([lap+Y+Z*4,lap+4.23*Y-15*Z],Trim,Trim,Y)
        for t in (-1,1):
            path=shell((a-5.8)*t,z)
            L.canvas([path-5.3*X+Y*1.4,path+5.3*X+Y*1.4],Trim,None,Y)
            if L.hi:
                for h in [49.,134.,207.]:
                    L.box(((a-6)*t,6,h),(9,2.8,4.2),Iron)
                    L.box(((a-6)*t,7.99,h),(7,1.74,2.4),Brass)
    return L

def jamb(L,p,high=263,head=True):
    p=v(p)
    L.tubeRail(p+2*Z,p+high*Z,4.68,Aluminium)
    if L.mid:
        L.box(p+2*Z,(21,19,4.4),Steel)
        for z,r,h in [(11,5.57,17),(143,5.59,8),(high-9,6.64,13)]:
            if z>=high:continue
            L.rod(p+z*Z,p+(z+h)*Z,r,Iron,L.pick(8,5,4))
        L.box(p+140*Z,(11.43,11.56,6.71),Honey)
    if L.hi and head:
        L.pin(p+v([0,0,high-4]),3.55,7,Bolt,X,7)
        for z in [11,33,145,high-9]:
            L.pin(p+Z*z-Y*4,1.61,4,Bolt,-Y,6)
    return L

def tied(L,p,high=255,hand=1,width=81):
    # Gathered door curtains flare above and below their securing loop.
    u,t=grid(seq(L.pick(12,6,3)),seq(L.pick(10,4,3))[::-1])
    q=t-.46
    gain=.24+1.15*abs(q)**1.11
    x=hand*((u-.11)*width*gain+2.17*np.sin(q*7.7+u))
    y=4.2*np.sin(t*pi)+np.sin(u*19+.27*t)*gain*11+np.sin(u*37-2.9*t)*gain*3.1
    z=t*high+8.23*(1-t)*u**2+3.1*(1-t)*np.sin(u*4*pi)
    P=coords(x,y,z)+v(p)
    L.canvas(P,Wall,Sail,Y)
    if L.mid:
        boundary=P[:,-1]+Y*1.43
        L.canvas([boundary,boundary-4.77*hand*X],Zip,Corner,Y)
        h=high*.46
        x0=width*.22*hand
        with L.at(v(p)+v((x0*.5,4.1,h))):
            L.rod(-X*13,X*13,8.73,SlateCloth,L.pick(9,6,4))
            L.box((hand*1.1,8.13,0),(12,2.41,7.47),Bar)
            L.box((hand*1.1,9.33,0),(8.2,1.41,3.88),Belt)
            if L.hi:L.beam((hand*1.1,8.13,0),(hand*-8,11.7,-23),4.1,.42,Belt,normal=Y)

def pendant(L,p,w=122,low=292,warm=False):
    p=v(p);q=v([p[0],p[1],low]);half=w*.5
    L.box(q,(w,16.3,5.7),Pine,L.pick(1.46,0,0))
    if L.mid:
        for i in [-1,1]:
            a=q+v([half*i*.67,0,2])
            b=p+v([half*i*.16,0,0])
            L.tubeRail(a,b,.71,Iron)
            L.box(q+X*(half-2.37)*i-Z*3,(5.6,17.1,10.43),Iron)
            L.box(q+Y*4.11*i-Z*4.38,(w-8,5.41,3.8),CreamLamp if warm else WhiteLamp,L.pick(1.29,0,0))
        if L.hi:
            L.pipe([p-9*Z,p-57*Z-7*X,p-91*Z-19*X,q-46*X+Z*17,q-41*X+4*Z],1.22,Gasket,5,samples=10)
            for x in np.linspace(-half+13,half-13,6):
                L.pipe([q+v([x,-7.7,-1]),q+v([x,-7.7,-7.2]),q+v([x,7.7,-7.2]),q+v([x,7.7,-1])],.39,Steel,4)
    else:L.rect(q-3*Z,14,w-4,CreamLamp,-Z,X)

def portal(L,front):
    # Entry wall is built in X/Y local axes with +Y facing outdoors.
    w=Depth-Aisle
    for s in (-1,1):
        with L.at(v([s*(Depth-w*.5),0,0])):
            panel(L,w,variant=4+s,mode='plain')
        # Reinforcement gusset overlaps the side-wall return below the eaves.
        L.box((s*Depth,0,130),(14,14,280),Flap,L.pick(1.81,0,0))
        if L.mid:
            L.rect((s*Depth,7.21,132),12,264,Trim,Y)
            L.rect((s*(Depth+7.13),0,133),12,262,Trim,X*s)
        jamb(L,(Aisle*s,-7,0))
        tied(L,(Aisle*s,9,0),hand=-s,width=89)
        if L.mid:
            L.tubeRail((s*Depth,-5,257),(s*Aisle,-5,257),3.7)
            L.tubeRail((s*Aisle,-5,222),(s*(Aisle+53),-5,258),2.34,Steel)
            L.rope((s*Depth,0,263),(s*Depth,141,16),1.01,Twine,sag=2.7)
        if L.hi:
            L.rod((s*Depth,141,-4),(s*Depth,141,26),1.2,Iron,6)
    L.tubeRail((-Aisle,-7,262),(Aisle,-7,262),4.4,Aluminium)
    L.hit(-Aisle,Aisle,-9,16,243,272)
    if L.mid:roll(L,v([0,5,254]),Aisle*2+9,11.4,4.1)
    # A shallow triangular membrane stretches from the eaves to the ridge.
    u,t=grid(seq(L.pick(23,13,5)),seq(L.pick(7,4,2)))
    x=(u-.5)*2*Depth
    h=(Apex-Eave)*(1-np.abs(2*u-1))
    z=Eave-3+(1-t)*(h+3)
    y=-1.05+np.sin(t*pi)*np.sin(u*pi)*(5+.82*np.cos(23*u)+.73*np.cos(27*u+5*t))
    L.canvas(coords(x,y,z),Fly,Liner,Y,uv=vv(u,.54-(z-Eave)/430))
    for s in (-1,1):
        # Stepped shoulders hug the sloping canvas without leaving a broad
        # invisible lip at the roofline.
        a=v([0,-3,Apex-1]);b=v([s*Depth,-3,Eave])
        L.tubeRail(a,b,3.41,Bar)
        if L.mid:
            x0,y0,z0=(325*s,-4,342)
            L.tubeRail((x0,y0,268),(x0,y0,z0),2.98,Steel)
            L.tubeRail((x0,y0,z0),(x0-s*94,y0,268),2.34,Steel)
    # Both gable wings are already represented by the two wall colliders.
    L.hit(-422,422,-11,11,266,357)
    L.hit(-172,172,-11,11,356,411)
    # Front unit identity is legible from the approach and the ground aisle.
    n=seq(L.pick(17,8,2))
    t,k=grid(n,seq(L.pick(6,3,2)))
    x=(t-.5)*378
    y=12.1+np.sin(t*pi)*(3.1+1.6*np.cos(21*t+.43*k))+.63*np.sin(k*pi)
    z=361-91*k-4.1*np.sin(t*pi)*(.8+.2*k)
    P=coords(x,y,z)
    L.canvas(P,'banner',None,Y)
    L.canvas(P-[0,22,0],'banner',None,-Y,uv=vv(1-t,k))
    if L.mid:
        for s in [-1,1]:
            for h in [271,359]:
                p=v([s*186,13.83,h])
                L.pin(p,2.1,1.56,Brass,Y,6)
                L.tubeRail(p,(192*s,-4,h),1.01,Twine)
        for h in (371,379,387):
            L.box((0,8.5,h),(153-3*(h-371),7.4,6.41),Corner)
        if L.hi:
            for x in [-124,124]:
                L.box((x,14.4,372),(22.91,12.41,6.33),Iron,1.21)
                L.box((x,18.3,368.9),(18,7.61,2.4),CreamLamp)
    if front:
        if L.mid:
            # Front notice rail, times and intake forms fixed to a backer.
            L.box((-352,14,149),(127,4.7,85),Pine,L.pick(1.1,0,0))
            L.rect((-375,16.71,149),68,69,'notice',Y)
            L.rect((-315,16.81,153),35,48,'log',Y)
            if L.hi:
                for x in [-396,-355,-327,-304]:
                    L.pin((x,16.41,174),1.6,1.53,Brass,Y,6)
                for z in [111,188]:L.box((-352,18,z),(133,3.98,3.81),Bar)
        # External weather eyebrow above the widened entry.
        u,vv0=grid(seq(L.pick(14,7,3)),seq(L.pick(5,3,2)))
        q=coords((u-.5)*418,122*vv0,265-9*vv0-4.93*np.sin(u*pi)*np.sin(vv0*pi))
        L.canvas(q,Fly,Sail,Z)
        for s in [-1,1]:
            r=v([s*205,121,255])
            jamb(L,(s*205,121,0),255)
            L.hit(s*205-7,s*205+7,113,129,0,257)
            if L.mid:
                L.tubeRail(r,(s*205,0,262),3.45)
                L.tubeRail(r,(s*205,61,258),2.71,Steel)
                guy(L,r,(s*296,183,0))
        L.tubeRail((-205,121,254),(205,121,254),3.42,Galv)
        L.hit(-210,210,-6,122,246,266)
        L.canvas([q[-1],q[-1]+Y*3-Z*16],Hem,Sail,Y)
    return L

def framebar(L,x,span,ridge,eave,triage=False):
    # The arched ribs, tie members and bolts are grouped with their fly panel.
    for s in (-1,1):
        a=v([x,0,ridge-8.7]);b=v([x,s*(span-6.1),eave-6])
        L.tubeRail(a,b,4.19 if not triage else 3.13,Aluminium)
        if L.mid:
            L.rod(a,blend(a,b,.076),5.87,Iron,7)
            L.rod(blend(a,b,.924),b,5.32,Steel,7)
            v1=blend(a,b,.732)
            v2=b-Z*41
            L.tubeRail(v1,v2,2.91,Steel)
            if not triage:L.tubeRail(blend(a,b,.17),a-Z*36,2.44,Steel)
            if L.hi:
                for t in [.14,.58,.89]:
                    p=blend(a,b,t)
                    L.rod(p-3*unit(b-a),p+3*unit(b-a),5.11,Bar,6)
                    L.pin(p+X*4,1.63,2.73,Bolt,X,6)
    if L.mid:L.tubeRail((x,-span*.17,ridge-42),(x,span*.17,ridge-42),2.34,Iron)

def tentRoof(L,width,index,triage=False):
    w=width
    a=w*.5;span,ridge,eave=(400.,337.,262.) if triage else (Depth,Apex,Eave)
    slope=(eave-ridge)/span
    dip=9.7 if not triage else 7.3
    for s in [-1,1]:
        t,h=grid(seq(L.pick(12,6,3)),seq(L.pick(9,4,3)))
        x=(t-.5)*w;y=s*h*span
        ext=np.maximum(np.sin(t*pi),0)
        slack=.8*np.sin(23*t+2.7*h+index)+.86*np.cos(42*t-5.3*h+.36*index)
        z=blend(ridge,eave,h)-ext*(dip*np.sin(h*pi)+slack*.81+2.04)
        marked=(index==3 and s==1) or (index==1 and s==-1)
        if triage:
            skin=Mark if index==2 and s==1 else Skin
        else:
            skin=orig('stamp',.78,.01,.58) if marked else Fly
        uv=vv(t if s>0 else 1-t,h)
        p=coords(x,y,z)
        L.canvas(p,skin,Sail if triage else Lining,Z,uv=uv,inside=.94)
        L.collider((0,span*.5*s,(ridge+eave)*.5-dip*.47),(span+3,w,18),90,slope*s)
        # Eave patches turn down to a rounded, sewn valance.
        top=p[-1]
        lower=top+Y*(s*11.7)-Z*19
        lower[:,2]-=2.3*np.sin(21*t[-1]+index*.871)
        mid=top+Y*(s*7.9)-Z*1.6
        path=[top,mid,lower] if L.mid else [top,lower]
        L.canvas(path,Trim,Flap,Y*s)
        if L.mid:
            L.canvas([lower+Z*5.7+s*Y,lower-Z*.7+s*Y],Hem,Tape,Y*s)
            a1=p[:,0]+.87*Z
            L.canvas([a1-4.57*X,a1+4.57*X],Hem,None,Z,uv=vv(np.broadcast_to(h[:,0],(2,len(h))),np.array([[0],[1]])))
            L.tubeRail([-a,s*(span-6),eave-10],[a,s*(span-6),eave-10],3.7,Aluminium)
            b=v([a,s*span*.58,blend(ridge,eave,.58)-22.3])
            L.tubeRail(b-2*a*X,b,2.81,Steel)
            if L.hi:
                for r in (.19,.58,.84):
                    a0=blend(p[0,0],p[-1,0],r)
                    L.box(a0+Z*1.91,(11.97,6.67,3.73),Bar,.62,angles=(s*degrees(atan(slope)),0,0))
        if L.hi:
            L.pipe(p[0]+Y*s*4.41+Z*1.27,1.22,SlateCloth,4,caps=False)
    if L.mid:
        L.tubeRail((-a,0,ridge-7.42),(a,0,ridge-7.42),4.87,Bar)
        L.tubeRail((-a,0,ridge-.05),(a,0,ridge-.05),4.23,SlateCloth)
    framebar(L,-a,span,ridge,eave,triage)
    if index==(2 if triage else 4):framebar(L,a,span,ridge,eave,triage)
    if triage:
        for t in ([-a,a] if index==2 else [-a]):
            for s in (-1,1):
                y=s*(span-6.1)
                jamb(L,(t,y,0),eave-3.1)
                L.hit(t-6,t+6,y-6,y+6,-3,eave)
                if s>0 and (t<0 or index==2):
                    guy(L,v([t,y,eave-4.1]),(t+(1 if t>0 else -1)*56,y+156,0))
        if index==2:
            x,y=width*.5+7,0
            L.flatSign((x,y,277),294,73.5,'triage',X,both=True)
            L.tubeRail((x,-149,316),(x,149,316),2.72,Iron)
            for s in (-1,1):L.tubeRail((x,146*s,246),(x,146*s,306),2.1,Iron)
            L.hit(a-8,a+9,-148,148,242,316)
    if L.mid:
        H=228 if triage else 296
        pendant(L,v([0,0,ridge-9]),w*.265,H,warm=index%2==0)
        if L.hi:
            L.rope(v([-a,-4,ridge-12]),v([a,-4,ridge-12]),1.06,Gasket,32,between=Y*5.4)
    if not triage and index==2:
        for s in [-1,1]:
            with L.at(v([0,s*Depth,0]),angles=(0,0,0 if s==1 else 180)):
                roll(L,v([0,8.75,239.8]),w+3,10.67,2.31)
                for q in (-1,1):
                    tied(L,(a*q,2,0),242,hand=-q,width=59)
                L.hit(-a,a,-9,13,228,270)
    return L

def floorMats(g):
    L=g.piece('Deck','Fittings')
    # One low slab under all of the field tent keeps mats off uneven terrain.
    L.box((-240,0,-13),(2411,1153,26),Reef,0,skip=[3])
    L.hit(-1445,965,-576,576,-26,0)
    for i in range(5):
        a,b=Bay[i:i+2]
        for j in [-1,1]:
            y=j*288
            L.rect(((a+b)*.5,y,0),b-a,576,Mat,Z,Y)
            if L.mid:
                L.rect(((a+b)*.5,j*144,.19),b-a-9,3.71,Tape,Z,Y)
                L.rect(((a+b)*.5,j*134,.2),b-a-9,2.44,DarkBlue,Z,Y)
    for end,sign in [(960,1),(-1440,-1)]:
        L.box((end+sign*79,0,-4.73),(159,345,9.3),Reef)
        L.rect((end+sign*79,0,.06),339,152,Mat,Z,X)
    return L

def shelters(g):
    floorMats(g)
    for s,tag in [(1,'East'),(-1,'West')]:
        for i,mode in enumerate(('open','screen','open','open','open')):
            if i==2:continue
            if s==-1 and i==1:mode='open'
            if s==-1 and i==3:mode='screen'
            if s==1 and i==4:mode='plain'
            x0,x1=Bay[i:i+2];w=x1-x0
            L=g.piece(tag+str(i),'Wall')
            with L.at(((x0+x1)*.5,s*Depth,0),angles=(0,0,0 if s==1 else 180)):
                panel(L,w,variant=i+s,mode=mode)
                xs=[-.5*w*s]
                if i in (1,4):xs.append(.5*w*s)
                for x in xs:
                    jamb(L,(x,-6,0))
                    guy(L,v([x,0,262]),(x+(16 if x>0 else -16),126 if s==1 else 197,0))
    for x,yaw,tag in [(960,-90,'Entrance'),(-1440,90,'Rear')]:
        L=g.piece(tag,'Wall')
        with L.at((x,0,0),angles=(0,0,yaw)):portal(L,x>0)
    for i in range(5):
        x0,x1=Bay[i:i+2]
        L=g.piece('Fly'+str(i),'Roof')
        with L.at(((x0+x1)*.5,0,0)):tentRoof(L,x1-x0,i)
    for j in range(3):
        L=g.piece('Shade'+str(j),'Roof')
        with L.at((-260+480*j,1190,0)):tentRoof(L,480,j,True)
