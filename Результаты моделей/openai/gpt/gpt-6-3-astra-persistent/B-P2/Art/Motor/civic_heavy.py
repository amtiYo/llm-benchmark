"""Formed heavyweight cabs and municipal fleet fittings."""
from civic_van import *

GASKET=paint('21272a',.42,.19,0,.59)
TINT=paint('9eb1bb',.25,.31,.009,.29,'passenger')
GRILLE=WHITE.uv('matrix').m(rough=.63,metal=.28,detail=.97)*.68
WALK=WHITE.uv('step').m(rough=.72,metal=.46,detail=.95)
RESP=paint('d3d4c6',.59,.18,0,.91,'lacquer')

class Upper:
    """One continuous bus body or rescue cab from the belt to the crown."""
    def __init__(self,c,a,side_height,front_rake,back_rake=3.,rise=6.4,tumble=5.8):
        self.c=c;self.a=a;self.b=c.x
        self.z=side_height;self.rise=rise;self.front=front_rake
        self.back=back_rake;self.tumble=tumble
    def roof(self,x,v,h=.0):
        c=self.c
        f=sat((x-self.a)/(self.b-self.a))
        p=c.upper(x,v)
        z=self.z+self.rise*(1.-abs(v)**5)-1.81*abs(f*2.-1.)**4
        setback=self.front*f**5-self.back*(1.-f)**5
        return V(p.x-setback,p.y-self.tumble*v,z+h)
    def side(self,s,x,t,d=.0):
        p=mix(self.c.upper(x,s),self.roof(x,s),t)
        bulge=sin(t*pi)*(1.54 if self.c.k==4 else 1.86)
        return p+Y*s*(d+bulge)
    def face(self,s,u,t,d=.0):
        x=self.b if s>0 else self.a
        y=u*2.-1
        p=mix(self.c.upper(x,y),self.roof(x,y),t)
        arc=sin(t*pi)*(1.54 if self.c.k==4 else 1.86)
        lean=(2.76 if s>0 else 1.41)*sin(t*pi)*(1.-y*y)
        return p+X*s*(d+lean)+Y*(y*arc)
    def crown(self,colour):
        c=self.c
        n=22 if c.k==4 else 12
        if not c.full:n=n//3+1
        us=sorted(set(c.marks(self.a,self.b)+grid(self.a,self.b,n)))
        vs=[-1.,-.93,-.794,-.54,-.27,.0,.27,.54,.794,.93,1.] if c.full else [-1,-.77,0,.77,1]
        patch(self.roof,us,vs,colour,Z)
        if c.hurt:patch(lambda x,v:self.roof(x,v,-4.21),us,vs,CAB,-Z)
        for s in S:
            edge=[self.roof(x,s*.94,.8) for x in us]
            patch(lambda x,d:self.roof(x,s,-d)-Y*s*.36*d,us,[0.,5.4],ROUGH,Y*s)
            if c.full:
                seam(edge,1.91,DARKSTEEL,Z)
                patch(lambda x,v:self.roof(x,v*s,1.5),us,[.831,.861],colour*1.1,Z)
    def glass(self,s,a,b,material,gone=False,lo=.035,hi=.778,frame_mat=GASKET):
        c=self.c
        fn=lambda u,t:self.side(s,mix(a,b,u),t)
        pane(c,fn,Y*s,material,frame_mat,gone,(.028,.972,lo,hi))
    def close(self,s,a,b,m):
        n=8 if self.c.full else 3
        f=lambda x,t:self.side(s,x,t)
        patch(f,grid(a,b,max(1,int((b-a)/35.))),grid(0.,1.,n),m,Y*s)
        if self.c.hurt and self.c.full:
            patch(lambda x,t:f(x,t)-Y*s*3.,[a,b],[0.,.5,1.],INSIDE,-Y*s)
    def ledge(self,s,cut,material):
        c=self.c
        n=(38 if c.hurt else 22) if c.full else 10
        xs=sorted(set(c.marks(self.a,self.b)+grid(self.a,self.b,n)))
        fn=lambda x,t:self.side(s,x,t,1.58 if c.hurt else .92)
        patch(fn,xs,[cut,cut+.031],SKIRT,Y*s)
        patch(fn,xs,[cut+.031,.945,1.],material,Y*s)
        if c.full:
            patch(lambda x,t:self.side(s,x,t,1.84),xs,[.933,.948],DULL,Y*s)
            patch(lambda x,t:self.side(s,x,t,1.07),xs,[.016,.031],PLASTIC,Y*s)
        for x in ((self.a+31,0.,self.b-42) if c.k==4 else (self.a+36,self.b-41)):
            p=fn(x,.901)
            if c.full:box(p,(14.8,2.1,5.6),PLASTIC,.74)
            panel(p+Y*s*1.18,X*12,Z*4.6,GLOWAMBER,Y*s)

def bus_mirror(c,p,s,rise=1.):
    # Long dual mirrors on rigid cast arms, including the low curb mirror.
    with frame(p,axes=(X,Y*s,Z)):
        box(O,(15.,7.,19.),SKIRT,2.33 if c.full else 0)
        a=V(27.,22.,.0);b=V(36.,31.,-4.)
        if c.hurt and s<0:b=V(16.,32.,-21.)
        bar(O,a,5.2,6.,PLASTIC,.83 if c.full else 0)
        bar(a,b,4.6,4.3,PLASTIC,.72 if c.full else 0)
        if c.burnt and s<0:return
        with frame(b,Z,-8):
            box((.0,.0,-26.*rise),(14.,20.,53.*rise),SKIRT,4.46 if c.full else 0)
            if c.full:
                for pos,h in ((-16.,28.),(-40.,14.)):
                    box((-6.7,0.,pos*rise),(2.3,18.3,h*rise+1.),OBSIDIAN,.73)
                    panel((-7.89,0,pos*rise),Y*16.4,Z*h*rise,REFLECT*.79,-X)
                panel((7.07,.0,-36.*rise),Y*14.1,Z*3.47,GLOWAMBER,X)
                seam([(0.,0.,1.),(-5.,0.,-13.),(-6.,0.,-25.)],2.42,ROUGH)
def truck_lamps(c,body):
    lorry=c.k==5
    k=.07 if lorry else 0.
    bumper(c,1,.022,.46+k,body,end=43.,depth=4.3)
    for s in S:
        shear=(c.hurt and s<0) or c.burnt
        front=lambda u,f:c.front(1,s*u,f,5.0)
        lamp=OBSIDIAN if shear else POLY.uv('halogen' if lorry else 'projector')
        stamp_panel(front,bevel_outline(.537,.916,.252+k,.468+k,.041,.045),X,lamp,OBSIDIAN,.111)
        if c.full:
            center=front(.732,.385+k)
            if shear:
                for q in (-11.,6.):
                    p=center+Y*s*q
                    cylinder(p-X*2,p+X,6.2,ROUGH,11,4.6)
                    disk(p+X*1.21,X,4.4,OBSIDIAN,10,ref=Y)
            else:
                seam([front(u,.469+k) for u in (.541,.733,.876)],1.26,SATIN,X)
            fn=lambda u,f:c.front(1,s*u,f,5.3)
            stamp_panel(fn,bevel_outline(.629,.909,.109,.213,.042,.032),X,OBSIDIAN,SKIRT,.084)
            p=fn(.783,.171)
            cylinder(p-X*2,p+X*.66,4.3,ALLOY,11)
            disk(p+X*.81,X,3.8,GLOWWHITE,9,ref=Y)
            for u in (.428,.934):bolt(fn(u,.253),X,1.26,DULL,6)
            x=c.x-13
            p=c.sidepoint(x,.363+k,s,3.2)
            panel(p,X*15.3,Z*6.4,GLOWAMBER,Y*s)
        else:
            panel(front(.776,.171),Y*11,Z*5,GLOWWHITE,X)
    reg(c.plate,c.front(1,.0,.269,6.53),X,full=c.full)
    front_strip(c,1,-.949,.949,.052,.082,OBSIDIAN,3.9,12)

def louver(c,fn,normal,a,b,lo,hi,n=7,silver=False):
    base=bevel_outline(a,b,lo,hi,(b-a)*.06,(hi-lo)*.111)
    stamp_panel(fn,base,normal,GRILLE,ROUGH,.061)
    rows=n if c.full else min(3,n)
    for i in range(rows):
        v=mix(lo,hi,(i+.62)/(rows+.53))
        ua=mix(a,b,.061);ub=mix(a,b,.939)
        patch(lambda x,t:fn(x,t)+normal*1.18,grid(ua,ub,4 if c.full else 2),
              [v,v+(hi-lo)*.31/rows],SATIN if silver else SKIRT,normal)
def strobe(c,p,s):
    if c.full:box(p,(13.4,2.8,5.7),PLASTIC,1.2)
    panel(p+Y*s*1.61,X*11.7,Z*4.4,GLOWAMBER,Y*s)
def heavy(c):
    if c.k==4:
        from civic_bus import bus
        bus(c)
    else:
        from civic_fire import rescue
        rescue(c)
