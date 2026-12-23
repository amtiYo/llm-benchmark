"""Formed windscreens, daylight openings and fittings of the light vehicles."""
from civic_body import *

def pane(c,fn,normal,material,paintwork,opened=False,bounds=(.045,.955,.055,.94),slope=0):
    """Continuous seals around one variable-width window panel."""
    u0,u1,t0,t1=bounds;thick=.018 if c.full else 0
    us=[0,u0];ts=[0,t0]
    if c.full:
        us+=[u0+thick,mix(u0,u1,.092),mix(u0,u1,.35),mix(u0,u1,.65),mix(u0,u1,.908),u1-thick]
        ts+=[t0+thick,mix(t0,t1,.142),mix(t0,t1,.492),mix(t0,t1,.858),t1-thick]
        raw=fn
        def fn(u,t):
            # Ease the perimeter corners but preserve the welded outer skin.
            if u<=.0001 or t<=.0001 or u>=.9999 or t>=.9999:return raw(u,t)
            du=min(u-u0,u1-u);dt=min(t-t0,t1-t)
            amt=sat(1.-du/.094)*sat(1.-dt/.126)
            q=1 if u<.5*(u0+u1) else -1
            r=1 if t<.5*(t0+t1) else -1
            return raw(u+q*.029*amt,t+r*.059*amt)
    else:us+=[.5];ts+=[.5]
    us.extend((u1,1.));ts.extend((t1,1.))
    def part(i,j):
        if i in (0,len(ts)-2) or j in (0,len(us)-2):return paintwork
        if c.full and (i in (1,len(ts)-3) or j in (1,len(us)-3)):return OBSIDIAN
        return None if opened else material
    patch(fn,us,ts,part,normal)
    if not opened:
        if c.hurt and c.full:
            patch(lambda u,t:fn(u,t)-normal*1.72,[u0,.5,u1],[t0,.5,t1],material*.58,-normal)
        return
    if c.full:
        def reverse(i,j):
            return PANEL if part(i,j) is not None else None
        patch(lambda u,t:fn(u,t)-normal*2.15,us,ts,reverse,-normal)
    # Return lips and inner faces around missing glass, visible across the cabin.
    low=2 if c.full else 1
    high=len(us)-1-low
    hu=len(ts)-1-low
    def rim(seq,axis):
        for a,b in zip(seq,seq[1:]):
            p=fn(*a);q=fn(*b)
            u=p-normal*2.15;v=q-normal*2.15
            n=(q-p).unit().cross(normal)
            if n.dot(axis)<0:n=-n
            quad(p,q,v,u,ROUGH,n.unit())
            if not c.full:continue
            for i in range(3):
                if rnd()<.33:continue
                d=mix(u,p,.56);e=mix(v,q,.56)
                g=mix(d,e,(i+.11)/3);h=mix(d,e,(i+.94)/3)
                pt=mix(g,h,rnd(.19,.89))+n.unit()*rnd(1.7,7.3)+normal*rnd(-.9,.8)
                face((g,h,pt),CRACKED*.79,normal)
                face((g,h,pt),WINDOW*.64,-normal)
    for i,sign in ((low,1),(hu,-1)):rim([(u,ts[i]) for u in us[low:high+1]],Z*sign)
    for j,sign in ((low,1),(high,-1)):
        rim([(us[j],t) for t in ts[low:hu+1]],(fn(.65,.5)-fn(.35,.5))*sign)

def mirror(c,point,s,scale=1.):
    # Aerodynamic housing with a graphite stalk, painted cap and smoked lens.
    with frame(point,axes=(X,Y*s,Z)):
        bar((0,0,0),(-5,scale*13,3),5.4,5.1,PLASTIC,.73 if c.full else 0)
        p=V(-6,19*scale,5)
        if c.burnt and s<0:return
        with frame((-5,scale*13,3),X,-41 if c.hurt and s<0 else 0):
            p=p-V(-5,scale*13,3)
            with frame(p,Z,-8):
                box(O,(13*scale,21*scale,11*scale),c.paint,3.8 if c.full else 0)
                if c.full:
                    box((-5.1*scale,0,0),(3.1*scale,20.7*scale,10.58*scale),SKIRT,1.43)
                    panel((-6.74*scale,0,0),Y*18.6*scale,Z*8.6*scale,(CRACKED if c.hurt else REFLECT)*.79,-X)
                    panel((6.62*scale,.9,0),Y*11*scale,Z*1.83,GLOWAMBER*.82,X)

def seat(c,center,scale=1.,w=49):
    with frame(center):
        n=5 if c.full else 0
        box((0,0,0),(46*scale,w,13),CAB,n)
        with frame((-21*scale,0,0),Y,-11 if not c.burnt else -25):
            box((0,0,25*scale),(12,w,55*scale),CAB,n)
            box((0,0,59*scale),(12,w*.61,16*scale),PANEL,n*.79)
            if c.full:
                for s in S:box((6.9,s*w*.439,23*scale),(9,6,43*scale),PANEL,2.4)
def interior(c,rear,front,base,level,roof,backseat=True):
    # Interior seen through missing glazing in the two damaged states.
    if not c.hurt:return
    x=.5*(rear+front);w=2*c.y-29
    floor=level-12
    panel((x,0,floor),X*(front-rear+2),Y*w,INSIDE,Z)
    for s in S:
        xs=grid(rear,front,14 if c.full else 6)
        def lining(u,t):
            b=c.upper(u,s)
            inner=V(b.x,b.y*.83,floor)
            return mix(inner,b-Y*s*2.9-Z*2.,t)
        patch(lining,xs,[0.,.61,1.],PANEL,-Y*s)
        patch(lambda u,t:mix(lining(u,1.),c.upper(u,s),t),xs,[0.,1.],ROUGH,Z)
        seat(c,(front-98,(w*.261)*s,level),.96)
        if backseat:seat(c,(rear+45,(w*.244)*s,level+3),.91,w*.45)
    # Dashboard tucks into the cowl, below the windscreen seal.
    for pos,s in ((rear,-1),(front,1)):
        def edge(v,t):
            upper=c.upper(pos,v)
            return mix(V(upper.x-36*s,v*w*.49,base-(8 if s<0 else 5)),upper-Z*.83,t)
        vs=grid(-1.,1.,10 if c.full else 5)
        patch(edge,vs,[0.,.46,1.],PANEL if s<0 else OBSIDIAN,Z)
        patch(lambda v,t:mix(edge(v,0),V(pos-37*s,v*w*.47,floor),t),vs,[0.,1.],INSIDE,-s*X)
    box((front-37,0,base-14),(9,w*.77,21),OBSIDIAN,3.8 if c.full else 0)
    if c.full:
        cylinder((front-23,-w*.25,base-7),(front-54,-w*.25,base+6),4,SKIRT,6)
        torus((front-54,-w*.25,base+6),V(.83,0,-.42).unit(),17,1.73,PLASTIC,14,5,ref=Y)
        bar((front-54,-w*.25-17,base+6),(front-54,-w*.25+17,base+6),5,4,OBSIDIAN)

def door_handle(c,x,yheight,s):
    p=c.side(x,yheight,s,1.)
    with frame(p,axes=(X,Y*s,Z)):
        if c.full:
            ellipse(O,X*11,Z*3.6,c.paint*.51,12,Y)
            box((-.22,1.1,.37),(18,3.1,3.33),c.paint if c.k<=1 else PLASTIC,1.23)
            cylinder((6.2,2.5,.4),(6.2,3.1,.4),.84,CHROME,7)
        else:box(O,(18,3.6,3.3),c.paint*.54)

def wiper(fn,u,v,end,drop,base=0):
    a=fn(u,base+.048);b=fn(v,base+.122);d=fn(end,base+drop)
    bar(a,b,1.33,1.19,PLASTIC)
    bar(b,d,1.44,.88,SKIRT)
    bar(mix(b,d,-.29),mix(b,d,1.14),1.08,1.03,OBSIDIAN)
    cylinder(a-Z*.61,a+Z*.67,1.7,ROUGH,6)

class Cabin:
    def __init__(self,c,a,b,d,e,width,sideh,curve=4.2):
        self.c=c;self.a=a;self.b=b;self.d=d;self.e=e;self.width=width
        self.sideh=sideh;self.curve=curve
    def roof(self,x,v,h=0.):
        centre=.5*(self.b+self.d)
        t=(x-centre)/(.5*(self.d-self.b))
        w=self.width-1.6*t*t
        z=self.sideh+(self.c.h-self.sideh)*(1-abs(v)**3.4)-self.curve*t*t
        return V(x-4.1*t*abs(v)**3,w*v,z+h)
    def roofskin(self,ribs=0):
        c=self.c
        ts=[-1,-.91,-.76,-.55,0,.55,.76,.91,1] if c.full else [-1,-.787,0,.787,1]
        xs=grid(self.b,self.d,(14 if c.burnt else 7) if c.full else 3)
        patch(self.roof,xs,ts,c.paint,Z)
        if c.hurt:
            patch(lambda u,v:self.roof(u,v,-2),xs,ts,PANEL,-Z)
            for s in S:
                # Rolled edge of the roof and the dark inner seal.
                patch(lambda u,t:self.roof(u,s,-t)-Y*t*s*.14,xs,[0,3.8],PANEL,Y*s)
                patch(lambda u,t:self.roof(u,s,-t)-Y*t*s*.14,xs,[0,3.8],PANEL,-Y*s)
            for s,x in ((-1,self.b),(1,self.d)):
                patch(lambda u,t:self.roof(x,u,-t)-X*t*s*.14,ts,[0,3.8],PANEL,X*s)
        if c.full:
            for s in S:
                patch(lambda u,v:self.roof(u,v*s,.29),xs,[.922,.94],SKIRT,Z)
            if ribs:
                for y in range(ribs):
                    v=(y-.5*(ribs-1))*(1.38/ribs)
                    us=grid(self.b+17,self.d-44,5)
                    patch(lambda u,v:self.roof(u,v,1.36),us,[v-.051,v+.051],c.paint*1.07,Z)
                    for s in S:seam([self.roof(x,v+s*.051,.78)for x in us],1.6,c.paint*.77,up=Z)
    def side(self,left,right,s,u,t,off=0.):
        q=mix(left[0],right[0],u);v=mix(left[1],right[1],u)
        p=mix(self.c.upper(q,s),self.roof(v,s),t)
        return p+Y*s*(2.33*sin(t*pi)+off)
    def screen(self,s,u,t,off=0.):
        a,b=(self.a,self.b) if s<0 else (self.e,self.d)
        y=u*2.-1
        p=mix(self.c.upper(a,y),self.roof(b,y),t)
        return p+Y*y*(2.33*sin(t*pi))+X*s*(off+2.46*(1-y*y)*sin(pi*t))
    def glass(self,s):
        c=self.c
        shade=CRACKED if c.hurt and s>0 else WINDOW
        fn=lambda u,t:self.screen(s,u,t)
        rearout=c.hurt and s<0
        pane(c,fn,V(s,0,.77).unit(),shade,c.paint,c.burnt or rearout,(.032,.968,.067,.944))
        if not c.full:return
        if s>0 and not c.burnt:
            F=lambda u,t:self.screen(s,u,t,2.1)+Z*.37
            wiper(F,.188,.295,.58,.164)
            wiper(F,.515,.668,.86,.161,base=.022)
            p=F(.874,.18)
            normal=V(.74,.11,.68).unit()
            label(p,-Y*8,normal.cross(Y)*8,'permit',WHITE*.82,n=normal)
        if s<0 and not c.hurt and c.k in (0,1):
            for t in (.23,.34,.45,.56,.67,.78):
                patch(lambda u,v:self.screen(s,u,v,.53),grid(.089,.91,7),[t,t+.0041],DARKSTEEL,-X,smooth=False)
        if s<0 and not c.burnt and c.k==0:
            wiper(lambda u,t:self.screen(s,u,t,1.6),.5,.456,.212,.211)
    def sidewalls(self,segments):
        c=self.c
        for sign in S:
            at=(self.a,self.b)
            for i,(until,style) in enumerate(segments):
                def fn(u,t):return self.side(at,until,sign,u,t)
                n=Y*sign
                if style in ('glass','quarter','screen'):
                    gone=c.burnt or (c.hurt and (style=='screen' and sign<0 or style=='glass' and sign>0))
                    cracked=c.hurt and not gone and style!='quarter'
                    mat=CRACKED if cracked else WINDOW
                    w=min(until[0]-at[0],until[1]-at[1])
                    bead=min(.154,2.25/max(w,12.))
                    pane(c,fn,n,mat,c.paint,gone,(bead,1.-bead,.064,.911))
                    if c.full:
                        accent=SATIN if c.k==1 and not c.burnt else OBSIDIAN
                        patch(lambda u,t:fn(u,t)+n*.47,grid(.015,.985,4),[.041,.066],accent,n)
                else:
                    mat=OBSIDIAN if style=='divider' else c.paint
                    patch(fn,grid(0.,1.,3 if c.full else 1),grid(0.,1.,5 if c.full else 2),mat,n)
                    if c.hurt:
                        patch(lambda u,t:fn(u,t)-n*2.5,[0,1],[0,.49,1],PANEL,-n)
                at=until
    def light(self):
        c=self.c
        configs=(
            [((-134,-111),'pillar'),((-112,-96),'quarter'),((-106,-91),'divider'),
             ((-34,-39),'glass'),((-22,-29),'divider'),((93,24),'screen'),((self.e,self.d),'pillar')],
            [((-137,-80),'pillar'),((-33,-22),'glass'),((-18,-9),'divider'),((95,32),'screen'),((self.e,self.d),'pillar')],
            [((-68,-55),'pillar'),((-21,-22),'glass'),((-7,-7),'divider'),((115,43),'screen'),((self.e,self.d),'pillar')])
        self.roofskin(ribs=4 if c.k==2 else 0)
        self.glass(-1);self.glass(1)
        self.sidewalls(configs[c.k])
        interior(c,self.a,self.e,91 if c.k<2 else 111,48 if c.k<2 else 72,self.sideh,c.k<2)
        for s in S:
            x=(65,64,88)[c.k]
            p=c.upper(x,s)
            mirror(c,p+Z*5.7,s,1.13 if c.k==2 else 1.)
            door(c,s)
        if c.full:
            r=V(self.b+25,0,self.c.h-1.86)
            if c.k==0:
                box(r,(11,7,5),PLASTIC,1.7)
                cylinder(r,r+V(-16,0,28),.92,SKIRT,6,.46)
                # Rear aero lip, top stop lamp and rain edge.
                bar(self.roof(self.b,-.82),self.roof(self.b,.82),14.7,6,c.paint,2.1)
                panel((self.b-7.7,0,c.h-4.7),Y*37,Z*2.5,GLOWTAIL,-X)
            if c.k==1:
                prism([r+V(-9,-2,0),r+V(12,-2,0),r+V(4,-2,6)],Y*4,c.paint)

def door(c,s):
    rear,front=c.axles
    a=-80 if c.k==2 else rear+c.arch+1.
    b=front-c.arch-1.
    pivot=(-27,-24,-14)[c.k]
    top=c.profile(pivot)[1]
    if c.k<2:
        rearx=(-126,-134)[c.k]
        door_handle(c,(-109,-116)[c.k],c.profile(rearx)[1]-10.5,s)
    door_handle(c,pivot+19,c.profile(pivot)[1]-9.5,s)
    if c.k==2:
        box((-5,s*(c.y+3),19),(215,11,7),SKIRT,2.4 if c.full else 0)
        if c.full:panel((-5,s*(c.y+3),22.61),X*186,Y*8,WHITE.uv('step'),Z)
    if not c.full:return
    side=lambda x,z:c.side(x,z,s,.61)
    bottom=c.clear+6.5
    rearx=(-126,-134,-77)[c.k]
    frontx=(79,94,106)[c.k]
    back=(
        ((rearx,c.profile(rearx)[1]),(rearx+3,c.profile(rearx)[1]-13),
          (min(a-12,rearx+14),c.r*2.26),(a-7,c.r*1.78),(a+2,c.r*1.12),(a+3,bottom+1)))
    if c.k==2:back=tuple((-74,z) for z in (c.profile(-74)[1],96,71,44,bottom))
    for values in (
        back,
        ((a+3,bottom+1),(.5*(a+b),bottom),(b-3,bottom),(b-1,bottom+10),
         (b-3,c.r*1.75),(frontx-4,c.profile(frontx)[1]-6),(frontx,c.profile(frontx)[1])),
        ((pivot,top),(pivot-2,top-12),(pivot-4,top-24),(pivot-2,bottom+7),(pivot-2,bottom))):
        seam([side(x,z) for x,z in values],.69,OBSIDIAN,Y*s)
    xs=grid(a+3,b-3,6)
    patch(lambda u,v:c.side(u,c.clear+v,s,1.1),xs,[.4,4.2],SKIRT if c.k==2 else c.paint*.74,Y*s)
    if c.k!=2:
        patch(lambda u,v:c.sidepoint(u,v,s,.73),c.marks(rear-8,front+4),[.854,.866],c.paint*.79,Y*s)
    if c.k==0:
        patch(lambda u,v:c.sidepoint(u,v,s,1.14),xs,[.35,.41],SKIRT,Y*s)
    if s==1:
        x=rear-34;z=c.profile(x)[1]-15
        ellipse(c.side(x,z,s,.83),X*7.7,Z*7.7,SKIRT,14,Y*s)
        ellipse(c.side(x,z,s,1.03),X*7.2,Z*7.2,c.paint*.991,14,Y*s)
    if c.variant==2 and s<0:
        for i in range(5):
            x=22+i*5+sin(i*3)*6;z=c.r*1.8-18+i*5+cos(i*3)*4
            angular_dark(c.side(x,z,s,1.1),s*Y,2.51)
