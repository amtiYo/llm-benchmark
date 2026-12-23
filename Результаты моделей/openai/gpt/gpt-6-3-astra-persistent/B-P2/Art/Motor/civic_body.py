"""Parametric pressed panels and running gear of abandoned local road traffic."""
from forge import *
from fleet import disk,handle
import civic_sheet
from wreck_core import DTYPE,move
import numpy as np
from bisect import bisect_right

OBSIDIAN=paint('16191c',.66,.08,0,.79)
TYRE=paint('414142',.81,.02,0,.93)
SKIRT=paint('3b4042',.63,.19,0,.92)
ROUGH=paint('595c5c',.54,.22,0,.92)
SATIN=paint('a3a39c',.44,.55,0,.68)
CHROME=paint('d9dcd7',.3,.77,0,.41)
PANEL=paint('33383a',.71,.14,0,.88,'cloth')
DUSTY=paint('807d76',.73,.26,0,.89)
BLANK=paint('202426',.85,.02,0,.6)
FADE=paint('cbc6b1',.58,.16,0,.88)
POLY=paint('eff3ed',.29,.17,0,.39)
WINDOW=paint('d4e4e6',.21,.36,.011,.13,'defrost')
CRACKED=paint('ccd5d5',.34,.31,0,.43,'shatter')
INSIDE=paint('2b2c2d',.87,.03,0,.83)
DARKSTEEL=paint('525657',.51,.49,0,.91)
DULL=paint('838585',.54,.43,0,.9)
ALLOY=paint('bdbeb9',.44,.58,0,.72)
PLASTIC=paint('383b39',.74,.06,0,.92)
CAB=paint('454a49',.74,.02,0,.81,'cloth')
GLOWWHITE=POLY.uv('clearcap')
GLOWTAIL=POLY.uv('tailcap')
GLOWAMBER=POLY.uv('ambercap')
REFLECT=paint('d8e6e9',.22,.55,0,.2,'defrost')
TYPE_IDS=('Hatch','Saloon','Pickup','Van','Bus','Fire')
COLOURS=(('e0d1a2','964634','44828d'),('9da5a9','344955','9c7961'),
         ('506f81','c6c4ac','7e5745'),('e5e3d8','545a42','5c6065'),
         ('e4dfcd','aea99d','c4b498'),('bd3427','d1ba3c','883b30'))
STRIPE=(('555951','615949','44474a'),('9b9f9e','242e34','5d584a'),
        ('3c4e55','575f4f','382f2a'),('315865','44483b','834436'),
        ('337069','364d68','963f32'),('dfd7c6','394850','cbc2b1'))
# length, width, height, bottom, fore and aft edge setback, axle x positions,
# track radius, wheel radius, tire half-width, wreck drop, cabin collapse.
SIZES=((394,172,148,15,13,9, -120,124,73,30,10.6,11,13),
       (468,182,146,15,16,12, -138,135,77,33,11.6,12,11),
       (527,188,189,23,9,8, -159,148,79,38,12.5,16,14),
       (581,207,254,21,17,7, -174,183,87,36,12,14,19),
       (942,246,312,29,12,10, -265,299,103,44,15.8,18,21),
       (770,246,295,31,9,6, -184,226,101,49,16,21,19))
# X station, half breadth at the belt, belt height, crown rise.
PROFILES=(
    ((-197,76,88,5.3),(-183,81,92,5.7),(-151,84,95,5.7),(-103,85,94,5.9),
     (-49,85.5,90,6.1),(8,86,87,6.7),(61,85.6,85,6.8),(99,85,84,6.3),
     (132,84.6,81,5.5),(164,83,75,5.3),(184,79,67,4.6),(197,72,61,3.8)),
    ((-234,79,89,6.6),(-214,85,93,6.6),(-185,89,95.4,6.8),(-136,91,95,6.8),
     (-86,90,93.7,6.6),(-6,89,90.1,6.6),(56,89.2,88.8,7.1),(91,90.1,87,7.3),
     (137,90,83,6.4),(188,87.6,78,5.3),(211,84,73,5.1),(234,78,64,3.8)),
    ((-263.5,87,114,4),(-247,90,114,3),(-226,91,114,3),(-98,92,115,3),
     (-79,91,115,3.5),(-12,93,115,4.2),(85,93,114,5.4),(126,92,113,6.3),
     (169,92.4,110,6.3),(212,91,107,5.9),(248,88,104,4.2),(263.5,81,98,3.6)),
    ((-290.5,96,132,5),(-276,101,132,5),(-226,102,132,5),(-36,103,132,5),
     (71,103,130,5),(132,102,127,5),(196,101,121,6.4),(232,98,114,5.6),
     (267,92,101,4.7),(290.5,82,87,4)),
    ((-471,113,126,1),(-455,119,126,1),(-430,121,126,1),(-188,122,126,1),
     (160,122,126,1),(398,121,126,1),(445,119,125,1),(471,111,125,1)),
    ((-385,115,132,1),(-349,118,132,1),(-196,119,132,1),(-56,119,132,1),
     (62,119,132,1),(307,119,132,1),(360,117,129,1),(385,111,127,1)))
def sampled(points,x):
    i=max(0,min(len(points)-2,bisect_right(points,(x,10000))-1))
    u,v=points[i],points[i+1];t=sat((x-u[0])/(v[0]-u[0]))
    return tuple(mix(a,b,t) for a,b in zip(u[1:],v[1:]))
def grid(a,b,n):
    return [mix(a,b,i/n) for i in range(n+1)]
def flipped(uv):
    return [(1.-u,v) for u,v in uv]
def normalized(point,eps=.0001):
    a=point.length()
    return point/a if a>eps else O
def patch(fn,us,ts,m,ref,uvfn=None,smooth=True,tint=None):
    rows=[[fn(u,t) for u in us] for t in ts]
    normals=[]
    if smooth:
        for i,row in enumerate(rows):
            ns=[]
            for j,p in enumerate(row):
                du=row[min(j+1,len(row)-1)]-row[max(j-1,0)]
                dt=rows[min(i+1,len(rows)-1)][j]-rows[max(i-1,0)][j]
                n=du.cross(dt).unit()
                if n.length()<.1:n=ref
                if n.dot(ref)<0:n=-n
                ns.append(n)
            normals.append(ns)
    U=uvfn or (lambda u,t:((u-us[0])/(us[-1]-us[0]),(ts[-1]-t)/(ts[-1]-ts[0])))
    for i in range(len(ts)-1):
        for j in range(len(us)-1):
            ids=((i,j),(i,j+1),(i+1,j+1),(i+1,j))
            ps=[rows[a][b] for a,b in ids]
            if smooth:n=[normals[a][b] for a,b in ids]
            else:
                n=(ps[2]-ps[0]).cross(ps[3]-ps[1]).unit()
                if n.dot(ref)<0:n=-n
            col=m(i,j) if callable(m) else m
            uv=[U(us[b],ts[a]) for a,b in ids]
            tones=[tint(us[b],ts[a]) for a,b in ids] if tint else None
            if col:face(ps,col,n,uv,tones)
def stamp_panel(fn,outline,normal,material,bead=None,edge=.055,mirror=False):
    """Press a convex insert into a curved face with a thin perimeter bead."""
    us,ts=zip(*outline)
    lo,hi=min(us),max(us);a,b=min(ts),max(ts)
    mid=sum(us)/len(us),sum(ts)/len(ts)
    def uv(p):
        u=(p[0]-lo)/(hi-lo)
        return (1.-u if mirror else u,(b-p[1])/(b-a))
    def shrink(q):
        return tuple(mix(x,y,edge) for x,y in zip(q,mid))
    c=fn(*mid)
    for k,j in run(outline):
        u,v=(shrink(k),shrink(j)) if bead else (k,j)
        q,r=fn(*u),fn(*v)
        n=(q-c).cross(r-c).unit()
        if n.dot(normal)<0:n=-n
        if n.length()<.05:continue
        face((c,q,r),material,n,(uv(mid),uv(u),uv(v)))
        if bead:quad(fn(*k),fn(*j),r,q,bead,n)
def bevel_outline(x1,x2,z1,z2,dx=2.,dy=None):
    if dy is None:dy=dx
    return ((x1+dx,z1),(x2-dx,z1),(x2,z1+dy),(x2,z2-dy),(x2-dx,z2),(x1+dx,z2),(x1,z2-dy),(x1,z1+dy))
def seam(points,w=.77,mat=OBSIDIAN,up=Y):
    for a,b in zip(points,points[1:]):bar(a,b,w,w*.72,mat,up=up)
def badge(c,n,size,mat=CHROME):
    n=V(n);u=n.cross(Z).unit();v=Z
    c=V(c)
    ellipse(c,u*size,v*size*.614,OBSIDIAN,12,n)
    for s in S:
        p=c+u*(s*size*.68)+n*.18
        q=c+n*.18
        bar(p,q+v*size*.41,size*.136,.27,mat,up=n)
        bar(p,q-v*size*.41,size*.136,.27,mat,up=n)
    bar(c+u*size*.96+n*.43,c-u*size*.96+n*.43,size*.137,.24,mat,up=n)
def reg(tag,c,n,w=51,h=12.3,frame_mat=OBSIDIAN,full=True):
    n=V(n);c=V(c);up=Z
    right=n.cross(up)
    with frame(c,axes=(-n,right,Z)):
        us=grid(-.5*w,.5*w,6 if full else 3)
        vs=[-.5*h,.0,.5*h] if full else [-.5*h,.5*h]
        patch(lambda y,z:V(-.61,y,z),us,vs,WHITE.uv(tag)*.93,-X)
        if full:
            for s in S:
                bar((-.12,s*(.5*w+.56),-h*.5-1.1),(-.12,s*(.5*w+.56),h*.5+1.1),1.2,2.,frame_mat,up=X)
                patch(lambda y,t:V(t,s*y,s*(.5*h+1.03)),us,[-.65,2.1],frame_mat,Z*s)
                patch(lambda y,t:V(-.51,y,s*(h*.5+t)),us,[0.,1.1],frame_mat,-X)
        else:
            patch(lambda y,z:V(.98,y,z),[u*1.06 for u in us],[-h*.63,h*.63],frame_mat,-X)
        if full:
            for s in S:bolt((-.48,s*w*.31,h*.337),-X,.34,STEEL,6)
def angular_dark(c,n,r):
    n=V(n);c=V(c);v=Z;u=n.cross(v)
    pts=[c+(u*cos(tau*i/12)+v*sin(tau*i/12))*r*rnd(.72,1.23) for i in range(12)]
    for p,q in run(pts):
        a,b=mix(c,p,.43),mix(c,q,.43)
        quad(p,q,b,a,ROUGH*rnd(.54,1.3),n)
        face([a,b,c],BLANK*.48,n)
    if rnd()>.31:bar(c,c-Z*r*1.6,.47,.42,CHARRED)
CHARRED=paint('443730',.83,.21,0,.96)
class Car:
    def __init__(self,k,variant,detail):
        self.utility=k==3 and variant==4
        if self.utility:variant=1
        self.k=k;self.variant=variant;self.full=detail;self.burnt=variant==3
        self.hurt=variant>=2
        self.name=TYPE_IDS[k]
        self.tag='Civil'+self.name+('','B','C','Burn')[variant]+('' if detail else 'Low')
        if self.utility:self.tag='CivilVanWorks'+('' if detail else 'Low')
        self.obj=begin(self.tag,14673+371*k+variant)
        length,width,ht,self.clear,front,rear,rx,fx,self.track,radius,tread,self.drop,self.crush=SIZES[k]
        self.h=ht;self.x=length*.5;self.y=width*.5
        self.nose=front;self.tail=rear;self.r=radius;self.tread=tread
        self.axles=(rx,fx)
        self.pts=PROFILES[k]
        self.plate='local'+str(k*3+variant%3)
        idx=variant%3
        if self.burnt:
            self.paint=paint('ded5c7',.7,.25,0,.96,'scorch')
            self.trim=self.paint*.8
        else:
            self.paint=paint(COLOURS[k][idx],.35 if k in (0,1) else .44,.32 if k==1 else .24,0,.62,'lacquer')
            self.trim=paint(STRIPE[k][idx],.46,.22,0,.74,'lacquer')
            if self.utility:
                self.paint=paint('dfa932',.44,.24,0,.62,'lacquer')
                self.trim=paint('b97c26',.46,.22,0,.74,'lacquer')
        self.arch=self.r+(.12*self.r if self.k>1 else 3.8)
        self.off=self.r-1
        self.tube=self.arch+2.82
    def profile(self,x):return sampled(self.pts,x)
    def edge(self,x):
        retreat=self.nose if x>=0 else self.tail
        return retreat*sat((abs(x)-self.x*.64)/(.36*self.x))**2.7
    def reach(self,x):return x-copysign(self.edge(x),x)
    def archz(self,x,outer=0.):
        d=min(abs(x-a) for a in self.axles)
        r=self.arch+outer
        if d<=r:return self.off+sqrt(max(0.,r*r-d*d))
        return mix(self.off,self.clear,sat((d-r)/2.8))
    def side(self,x,z,s,offset=0):
        w,h,_=self.profile(x)
        t=sat((z-self.clear)/(h-self.clear))
        taper=(1.-t)**2*4.6+1.6*(sat((t-.86)/.14))**1.7
        if self.k>=4:taper*=.38
        y=w-taper
        d=min(hypot(x-a,max(0.,z-self.off)) for a in self.axles)
        y+=max(0.,1.-abs(d-self.tube)*.034)**2*(1.56 if self.k<4 else .61)
        return V(self.reach(x),s*(y+offset),z)
    def upper(self,x,v,h=0.):
        w,b,z=self.profile(x)
        rise=z*(1.-abs(v)**4)
        weight=sat((abs(x)-self.x*.33)/(self.x*.4))
        rise+=(1.2*sin(v*pi*1.41)**4-.51*cos(v*pi*2.7))*(1-abs(v))*weight
        e=abs(self.side(x,b,1).y)
        return V(x-copysign(self.edge(x)*abs(v)**3,x),v*e,b+rise+h)
    def front(self,t,u,f,offset=0.):
        # t=+1 front or -1 rear, u is lateral (-1..1), f rises 0..1.
        q=self.upper(t*self.x,u)
        z=mix(self.clear,q.z,f)
        edge=self.side(t*self.x,mix(self.clear,self.profile(t*self.x)[1],f),1)
        d=(1.-abs(u)**3)*(self.k<4)*(3.1*sat((.3-f)/.31)+1.2*sat((f-.62)/.28)*sat((1.-f)/.22))
        return V(q.x+(offset-d)*t,u*edge.y,z)
    def sidepoint(self,x,f,s,offset=0.):
        return self.side(x,mix(self.clear,self.profile(x)[1],f),s,offset)
    def marks(self,a,b):
        return [a]+[x for x,w,z,c in self.pts if a<x<b]+[b]
    def wall(self):
        for s in S:
            xs={x for x,w,b,h in self.pts}
            if self.full:
                for t in S:xs.update((t*(self.x-5),t*(self.x-11)))
            for x in self.axles:
                n=18 if self.full else 8
                for i in range(n+1):xs.add(x+self.arch*cos(i*pi/n))
                for d in S:xs.add(x+(self.arch+2.8)*d)
            xs=sorted(x for x in xs if -self.x<=x<=self.x)
            # Avoid sub-millimetre strips where a station coincides with a brow.
            keep=[xs[0]]
            for x in xs[1:]:
                if x>keep[-1]+.076:keep.append(x)
            if self.hurt and self.k>=3:
                # Large pressed side sheets need intermediate control points
                # where a dent crosses a decal or the edge of a sliding door.
                new=[keep[0]]
                for a,b in zip(keep,keep[1:]):
                    n=ceil((b-a)/(18.5 if self.full else 41.))
                    new.extend(grid(a,b,n)[1:])
                keep=new
            self.skin_stations=keep
            ts=([0,.15,.45,.68,.85,.958,1] if self.full else [0,.45,.93,1])
            def side(x,f):
                z=mix(self.archz(x),self.profile(x)[1],f)
                return self.side(x,z,s)
            def uv(x,f):
                v=(self.profile(x)[1]-side(x,f).z)/(self.profile(x)[1]-self.clear)
                return (x/self.x+1)*.5,sat(v)
            def tint(x,f):
                return .83+.11*sin(f*1.69)+.078*sin(f*pi)
            def colour(i,j):
                if self.burnt:return self.paint
                trim=(self.k==4 and i<(2 if self.full else 1))
                return (self.trim if trim else self.paint).uv('roadgrime')
            patch(side,keep,ts,colour,Y*s,uv,tint=tint)
            for x in self.axles:self.opening(x,s)
            # Box sections underneath stop the dark wheel wells seeing through.
            for a,b in ((-self.x,self.axles[0]-self.arch),(self.axles[0]+self.arch,self.axles[1]-self.arch),
                        (self.axles[1]+self.arch,self.x)):
                if b-a>2:
                    u=self.side(a,self.clear,s);v=self.side(b,self.clear,s)
                    quad(u,v,V(v.x,s*self.y*.64,self.clear),V(u.x,s*self.y*.64,self.clear),INSIDE,-Z)
        box((0,0,self.clear+5.9),(self.x*1.79,self.y*1.24,12),INSIDE)
        for t in S:
            ref=X*t
            uv=grid(-1.,1.,14 if self.full else 6)
            if self.full:uv=sorted(uv+[-.944,.944])
            self.front_stations=uv
            hs=[0,.18,.39,.61,.786,1.] if self.full else [0,.51,1.]
            patch(lambda u,f:self.front(t,u,f),uv,hs,self.paint,ref,tint=lambda u,f:.85+.15*f)
            for u,v in zip(uv,uv[1:]):
                quad(self.front(t,u,0),self.front(t,v,0),
                     V(t*self.x*.857,v*self.y*.64,self.clear),V(t*self.x*.857,u*self.y*.64,self.clear),
                     INSIDE,-Z)
    def opening(self,x,s):
        fill=self.k>=2
        trim=(self.trim if self.k in (2,3) else SKIRT) if fill else self.paint
        n=18 if self.full else 8
        angles=[None]+grid(pi,0,n)+[None]
        def row(i,h,ext):
            angle=angles[i]
            if angle is None:
                u=x+(-1 if i==0 else 1)*(self.arch+2.8+h)
                z=self.clear+.31
            else:
                d=self.arch+h
                u=x+cos(angle)*d;z=self.off+sin(angle)*d
            return self.side(u,z,s,ext)
        for i in range(n+2):
            a=row(i,-.08,.44);b=row(i+1,-.08,.44)
            d=row(i,4.3 if fill else 2.8,1.17);c=row(i+1,4.3 if fill else 2.8,1.17)
            quad(a,b,c,d,trim,Y*s)
            middle=V(x,0,self.r)
            h=V(middle.x-a.x,0,middle.z-a.z).unit()
            quad(a,b,b-Y*s*34,a-Y*s*34,OBSIDIAN,h)
            if self.full:
                span=6.7 if fill else 4.9
                quad(d,c,row(i+1,span,.17),row(i,span,.17),trim*1.12,Y*s)
        back=[]
        for i in range(n+3):
            point=row(i,1.34,.0)
            back.append(V(point.x,(self.track-22)*s,max(self.clear,point.z)))
        face(back,OBSIDIAN,Y*s)
    def upper_deck(self,xa,xb):
        us=[xa]+[x for x in self.skin_stations if xa+.2<x<xb-.2]+[xb]
        if not self.full:us=self.marks(xa,xb)
        ts=self.front_stations
        patch(lambda x,v:self.upper(x,v),us,ts,self.paint,Z,tint=lambda x,t:.94+.085*(1-abs(t)))
        if self.full:
            for s in S:
                patch(lambda x,v:self.upper(x,v*s,.29),us,[.726,.733],OBSIDIAN,Z)
    def wheels(self):
        for q,x in enumerate(self.axles):
            for s in S:
                angle=0 if q==0 else (3.,-10.,14.,11.)[self.variant]
                if self.k>=4:angle*=.4
                if self.burnt and q and s<0:angle=21
                # Slight toe and suspension tilt after a hard strike.
                with frame((x,self.track*s,self.r),Z,angle),frame(axes=(X,Y*s,Z)):
                    with frame(O,X,12 if self.burnt and q and s<0 else 0):
                        self.wheel()
    def wheel(self):
        n=(24 if self.k<3 else 28) if self.full else 12
        r=self.r;w=self.tread;rim=r-self.drop
        def at(a,y,h):return V(cos(a)*h,y,sin(a)*h)
        if not self.burnt:
            # Rounded shoulder profile with transverse grooves on the tread.
            prof=[(-w,r*.69),(-w*.975,r*.894),(-w*.77,r),(w*.77,r),(w*.968,r*.902),(w,r*.726),(w*.93,rim)]
            if not self.full:prof=[(-w,r*.79),(-w*.81,r),(w*.81,r),(w,r*.82),(w*.92,rim)]
            for j,((y,h),(v,k)) in enumerate(zip(prof,prof[1:])):
                middle=abs(y-v)>w*.84
                for i in range(n):
                    a=tau*i/n;b=tau*(i+1)/n
                    pts=[at(a,y,h),at(b,y,h),at(b,v,k),at(a,v,k)]
                    ns=[V(cos(t)*(v-y),h-k,sin(t)*(v-y)).unit() for t in (a,b,b,a)]
                    if middle:
                        q=n//4;lo=i%q/q;hi=lo+1/q
                        face(pts,TYRE.uv('radial'),ns,[(0,lo),(0,hi),(1,hi),(1,lo)])
                    else:
                        uv=[(.5+p.x/r*.5,.5-p.z/r*.5) for p in pts]
                        face(pts,TYRE.uv('sidewall'),ns,uv)
        # Recessed rim and outer lip.
        alloy=self.k==1 or (self.k==0 and self.variant==1)
        spokes=alloy and self.full
        bright=DULL if self.burnt else (CHROME if alloy else ALLOY*.91)
        if self.burnt:
            cylinder((0,-w*.86,0),(0,w*.84,0),rim*.98,CHARRED.uv('scorch'),n,cap=False)
        if self.full:
            lathe((0,0,0),Y,[(w*.56,rim*.79),(w*.98,rim*.87),(w*1.015,rim*.966),(w*.91,rim)],bright,n,False)
        if spokes:
            disk((0,w*.553,0),Y,rim*.819,OBSIDIAN,n,ref=X)
            disk((0,w*.562,0),Y,rim*.681,DULL,n,ref=X)
            box((.52*rim,w*.633,0),(.23*rim,2,.61*rim),DARKSTEEL,1.1)
            for i in range(5):
                with frame(O,Y,72*i+9):
                    for q in S:
                        path=[V(.17*rim,w*.94,q*1),V(.84*rim,w*.94,q*2.4),V(.85*rim,w*.94,q*4.79),V(.23*rim,w*.94,q*2.95)]
                        prism(path,-Y*2.94,bright)
            cylinder((0,w*.72,0),(0,w*1.05,0),rim*.358,ALLOY,13)
        else:
            disk((0,w*.942,0),Y,rim*(.889 if self.full else 1),WHITE.uv('corroded' if self.burnt else 'hub')*.97,n,ref=X)
        if self.full:
            cylinder((0,w*.895,0),(0,w*1.081,0),rim*.232,ROUGH if self.burnt else SATIN,10)
            count=5 if self.k<4 else 8
            for i in range(count):
                a=tau*i/count
                cylinder(at(a,w*.907,rim*.308),at(a,w*1.121,rim*.308),.98 if self.k<4 else 1.18,ROUGH,6)
            if not self.burnt:badge((0,w*1.103,0),Y,1.86,ALLOY)
