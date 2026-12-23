"""Hull lofts, upper works and fittings for the distant shipping lane."""
from forge import *
from frigate import form,section,DEEP,LIT,NAV_L,NAV_R,OFF,TINT
import naval_sheet

BONE=paint('edead9',.64,.06,0,.92)
GREY=paint('8d9ba4',.63,.18,0,.88)
MARINE=paint('697a84',.60,.14,0,.82)
CHAR=paint('30373c',.75,.15,0,.89)
STEELGREY=paint('606a6d',.5,.35,0,.87)
TRIM=paint('c8c9bc',.57,.14,0,.82)
FADE=paint('c8b68d',.71,.12,0,.97)
RUST=paint('9c523c',.79,.15,0,.97)
PIPE=paint('bec5bf',.48,.41,0,.74)
SLATE=paint('364f61',.68,.13,0,.95)
HEAVE=paint('edc769',.68,.12,0,.89)
BUOY=paint('ea6326',.59,.07,0,.81)
PILOT=paint('c14d37',.68,.06,0,.94)
VOID=paint('182125',.74,.01)
PANE=TINT*.84
BELT=paint('7c3d32',.78,.09,0,.96)
DARKWATER=paint('293538',.79,.05)
CAMBER=paint('8e8781',.8,.05,0,.96,'nonskid')

def line(a,b,width=7,mat=CHAR):
    cylinder(a,b,width*.5,mat,4,cap=False)
def wall(c,size,mat):
    box(c,size,mat,omit=(-3,))
def average(points):
    return sum(points,O)/len(points)
def strip(a,b,c,d,mat,ref=None,tones=None):
    n=(V(c)-V(a)).cross(V(d)-V(b)).unit()
    if ref is not None and n.dot(ref)<0:n=-n
    quad(a,b,c,d,mat,n,tone=tones)

class Hull:
    """Station data describe the sheer. A second loft gives keel and boot stripe."""
    def __init__(self,stations,freeboard,belly,rake,bow_tuck=.17,stern_tuck=.085,water=42):
        self.st=stations;self.x=stations[-1][0]
        self.y=max(p[1] for p in stations)
        self.z=freeboard;self.d=belly;self.rake=rake;self.water=water
        self.tuck=bow_tuck;self.stern=stern_tuck
        assert stations[0][0]==-self.x and all(a[0]<b[0] for a,b in zip(stations,stations[1:]))
        self.wake=self.row(-self.x,0)[2].x
        self.bow=self.row(self.x,0)[2].x
    def top(self,x,s=1):
        for a,b in zip(self.st,self.st[1:]):
            if a[0]<=x<=b[0]:
                u=(x-a[0])/(b[0]-a[0])
                return V(x,mix(a[1],b[1],u)*s,mix(a[2],b[2],u))
        raise ValueError(f'Outside hull X={x}')
    def row(self,x,s):
        p=self.top(x,s)
        f=sat((x/self.x-.52)/.48)**1.85;r=sat((-x/self.x-.71)/.29)**2
        k=1.-.015-self.tuck*f-self.stern*r
        q=V(x-self.rake*f+self.rake*.29*r,p.y*k,self.water)
        a=self.d*.6
        return [V(q.x+self.rake*.3*f+self.rake*.6*r,p.y*k*.62,-a),
                V(q.x,p.y*k*.97,-max(22,self.water*.43)),q,
                mix(q,p,1.-min(38,p.z*.063)/(p.z-self.water)),p]
    def side(self,x,s,t,off=0):
        r=self.row(x,s)
        return mix(r[2],r[3],t)+V(0,s*off,0)
    def build(self,paintwork,deck=CAMBER,trim=TRIM,boot=DARKWATER,underline=BELT,patrol=False):
        for i,((a,_,_),(b,_,_)) in enumerate(zip(self.st,self.st[1:])):
            taper=1.-.045*((i+1)%3==0)
            for s in S:
                la=self.row(a,s);lb=self.row(b,s)
                mats=(BELT*.84,underline,paintwork.uv('tide' if i%2 else 'weather')*taper,trim)
                for j,mat in enumerate(mats):
                    strip(la[j],lb[j],lb[j+1],la[j+1],mat,Y*s,(.84,.84,1.,1.) if j==2 else None)
                # A narrow boot stripe sits just above the anti-fouling paint.
                if boot:
                    pa=la[2]+Y*s*2;pb=lb[2]+Y*s*2
                    qa=self.side(a,s,.052,2);qb=self.side(b,s,.052,2)
                    strip(pa,pb,qb,qa,boot,Y*s)
            v=self.row(a,1);u=self.row(b,1)
            w=self.row(a,-1);q=self.row(b,-1)
            strip(v[0],u[0],q[0],w[0],BELT*.66,-Z)
            strip(w[-1],q[-1],u[-1],v[-1],deck*taper,Z)
        for t in S:
            v=self.row(t*self.x,1);w=self.row(t*self.x,-1)
            for j,mat in enumerate((BELT*.84,underline,paintwork.uv('tide'),trim)):
                strip(v[j],w[j],w[j+1],v[j+1],mat,X*t)
        for s in S:
            # Port and starboard hawse pockets, anchor flukes and draft ticks.
            x=self.x*.847
            p=self.side(x,s,.48,5)
            right=(self.side(x+6,s,.48)-self.side(x-6,s,.48)).unit()
            up=(self.side(x,s,.72)-self.side(x,s,.29)).unit()
            n=up.cross(right).unit()*s
            scale=max(.86,min(1.7,self.z/405))
            ellipse(p+n*4,right*80*scale,up*54*scale,VOID,8,n)
            bar(p+n*11+up*11,p+n*13-up*77*scale,24*scale,27*scale,CHAR)
            for t in S:
                bar(p+n*19-up*72*scale,p+n*19+right*62*t*scale-up*22*scale,19*scale,32*scale,CHAR)
            for x in (-self.x*.76,self.x*.72):
                p=self.side(x,s,.165,5)
                right=(self.side(x+8,s,.165)-self.side(x-8,s,.165)).unit()
                up=(self.side(x,s,.27)-self.side(x,s,.05)).unit()
                label(p,up*min(211,self.z*.32),-right*44*s,'depth',WHITE*.88,n=up.cross(right).unit()*s)
            # Dark openings through the bulwark.
            for x in ((-.887,.706,.782,.881) if patrol else (-.887,-.79,.706,.782,.881)):
                x*=self.x
                p=self.side(x,s,.86,6)
                right=(self.side(x+9,s,.86)-self.side(x-9,s,.86)).unit()
                up=(self.side(x,s,.95)-self.side(x,s,.64)).unit()
                n=up.cross(right).unit()*s
                panel(p,right*(93 if patrol else 127),up*26,CHAR,n)
    def curbs(self,start,end,height,mat,thick=16):
        for (x,y,z),(a,b,c) in zip(self.st,self.st[1:]):
            if x<start or a>end:continue
            for s in S:
                bar((x,s*(y-thick*.54),z+height*.48),(a,s*(b-thick*.54),c+height*.48),thick,height,mat)
    def deckgear(self,fore,aft=None,pole=835,mat=BONE):
        p=self.top(fore,0)
        navpost(p,pole,mat)
        for s in S:
            q=self.top(fore-180,s)
            y=(abs(q.y)-60)*.49
            with frame((q.x,s*y,q.z)):
                wall((0,0,49),(177,134,91),CHAR)
                cylinder((0,-84,102),(0,84,102),68,STEELGREY,6)
                for d in (-1,1):
                    line((d*94,0,132),(d*94,0,208),42,CHAR)
            if aft is not None:
                q=self.top(aft,s)
                wall((q.x,q.y*.72,q.z+49),(177,146,101),STEELGREY)
                for t in S:cylinder((q.x+t*51,q.y*.72,q.z+90),(q.x+t*51,q.y*.72,q.z+165),32,CHAR,5)

def globe(c,r=68,mat=BONE):
    with frame(c):
        lathe(O,Z,[(0,r*.86),(r*.29,r),(r*1.03,r*.934),(r*1.51,r*.54),(r*1.6,r*.22)],mat,7)
def navpost(c,h=940,mat=BONE,tow=False):
    with frame(c):
        cylinder(O,Z*h,19,mat,6,9)
        for s in S:
            line((0,0,h*.56),(-112,s*133,0),17,mat)
            line((0,0,h*.76),(0,s*153,h*.76),19,mat)
        wall((0,0,h+7),(26,26,34),LIT)
        if tow:
            with frame((0,0,h*.89),Z,32):
                box(O,(42,360,35),TRIM)
            line((0,0,h),(-335,0,121),6.5)
def mast(c,h=970,mat=BONE,hue=PILOT,patrol=False):
    with frame(c):
        cylinder(O,Z*h*.71,48,mat,6,24)
        cylinder(Z*h*.69,Z*h,15,TRIM,6,11)
        for s in S:
            anchor=V(-62,s*110,-25) if patrol else V(-117,s*162,0)
            line(anchor,(0,0,h*.48),26,mat)
            line((0,s*44,h*.27),(-53,s*204,h*.43),21,mat)
            line((-39,s*202,h*.45),(-39,s*202,h*.68),10,CHAR)
            line((0,0,h*.69),(-56,s*258,-20) if patrol else (-206,s*266,0),5.5)
        for factor,width in ((.46,562),(.71,369)):
            box((0,0,h*factor),(93,width,26),mat)
            line((0,-width*.466,h*factor),(0,width*.466,h*factor),32,mat)
        with frame((63,0,h*.76),Z,-26):
            box(O,(52,486,43),TRIM)
            box((0,0,-34),(97,71,55),mat)
        box((0,0,h*.36),(103,143,111),hue)
        box((0,0,h),(24,24,33),NAV_L)
        # A folded pennant hangs from the outer halyard.
        a=V(0,-153,h*.71);b=V(-96,-151,h*.68);d=V(-202,-172,h*.67)
        for n in S:
            quad(a-Z*106,b-Z*106,b,a,WHITE.uv('pennant'),Y*n,((0,1),(.48,1),(.48,0),(0,0)))
            quad(b-Z*106,d-Z*99,d,b,WHITE.uv('pennant'),Y*n,((.48,1),(1,1),(1,0),(.48,0)))
def windows(xa,xb,y,z,nx,ny,w=72,h=88,lit=False):
    # Place portholes on each wall without tiny bevels at a distance.
    for s in S:
        for i in range(nx):
            x=mix(xa,xb,(i+.5)/nx)
            col=OFF if lit and s==1 and i==nx-2 else PANE
            panel((x,s*(y+3),z),X*w,Z*h,col,Y*s)
        for j in range(ny):
            u=y*2*((j+.5)/ny-.5)
            col=OFF if lit and s==1 and j==2 else PANE
            panel(((xa-3 if s<0 else xb+3),u,z),Y*w,Z*h,col,X*s)
def gallery(c,depth,width,wing,mat=BONE,deck=STEELGREY,h=298):
    # Reverse-raked, glare-resistant wheelhouse with real mullions.
    with frame(c):
        r=depth*.5
        a,b,d=-(r+33),r+33,width
        wall((0,0,6),(depth+176,wing*2,36),deck)
        form([(-r,r,width*.94,19,112),(-r,r,width*.94,102,112)],mat)
        window=form([(-r,r,width*.94,102,112),(a,b,d,h-32,134)],PANE,TRIM)
        for side in range(8):
            u=window[0][side];v=window[0][(side+1)%8]
            p=window[1][side];q=window[1][(side+1)%8]
            n=max(1,round((q-p).length()/122.))
            for i in range(n):
                t=i/n;fa=mix(u,v,t);fb=mix(p,q,t)
                nrm=(q-p).unit().cross(Z)
                strip(fa+nrm*3.6,mix(u,v,t+.092/n)+nrm*3.6,mix(p,q,t+.092/n)+nrm*3.6,fb+nrm*3.6,mat,nrm)
        form([(a-18,b+18,width+22,h-35,135),(a-18,b+18,width+22,h,135)],mat,deck)
        for s in S:
            y=s*(wing-17)
            if wing>width+65:
                bar((r,0,12),(r,y,12),31,54,mat)
                wall((r,s*(wing+width+19)*.5,58),(43,wing-width-33,91),mat)
                line((r-30,s*(width-60),-231),(r-30,s*(wing-57),-6),42,mat)
            wall((r+9,y,118),(48,41,38),NAV_L if s<0 else NAV_R)
            wall((r-12,y,67),(41,43,118),mat)
            if s==1:globe((-111,width*.66,h),58)
            else:wall((-92,-width*.73,h+55),(112,153,106),TRIM)
def exhaust(c,w,d,h,colour,hue=BONE,slope=0):
    # Rectangular, chamfered and slightly raked exhaust casing.
    with frame(c):
        profiles=[]
        ts=(0,.57,.72,.86,1)
        for t in ts:
            p=w*(1-t*.073)
            f=d*(1-t*.034)
            profiles.append((-f-slope*t,f-slope*t,p,h*t,47))
        form(profiles,lambda i,j:(colour.uv('plate') if i==0 else (hue if i==1 else colour if i==2 else CHAR)),CHAR)
        for i in S:
            cylinder((-slope,w*i*.46,h-2),(-slope-23,w*i*.46,h+93),w*.239,CHAR,7)
            line((-slope-23,w*i*.46,h+91),(-slope-23,w*i*.46,h+108),w*.56,VOID)
            # Dark louvers keep the funnel readable when partly silhouetted.
            top=.41;bottom=.14
            strip(V(-d*.63-slope*bottom,i*(w*(1.-bottom*.073)+3),h*bottom),
                  V(d*.63-slope*bottom,i*(w*(1.-bottom*.073)+3),h*bottom),
                  V(d*.63-slope*top,i*(w*(1.-top*.073)+3),h*top),
                  V(-d*.63-slope*top,i*(w*(1.-top*.073)+3),h*top),
                  WHITE.uv('shutter')*.87,Y*i)
    return V(c)+V(-slope-23,0,h+118)
def rescue_capsule(c,length=650,r=124,overhang=89):
    with frame(c):
        # Enclosed orange abandonment boat on a pair of white davits.
        a=length*.5
        form([(-a*.73,a*.67,r*.58,27,42),(-a,a,r,102,88),
              (-a*.79,a*.81,r*.97,161,67),(-a*.55,a*.63,r*.41,232,42)],BUOY,BUOY*1.05)
        for s in S:
            box((0,r*s,112),(length*.71,12,23),BONE)
            panel((0,r*s*.96+4*s,143),X*216,Z*33,VOID,Y*s)
            line((a*s*.58,-overhang,-31),(a*s*.58,0,44),27,BONE)
            line((a*s*.58,-overhang,-26),(a*s*.58,-overhang,293),23,TRIM)
            line((a*s*.58,-overhang,293),(a*s*.58,0,314),22,TRIM)
            line((a*s*.58,0,314),(a*s*.58,0,116),6,CHAR)

def house(x,z,length,w,levels,wing,hue,deck=STEELGREY,wallmat=BONE,pitch=268,stack=None,trim=TRIM,boat=True,detail=True):
    # Superstructure and lifeboats are fitted to the ship beam. Deck heights
    # are kept close to 2.7 m as they define the perceived size of the vessel.
    xa=x-length*.5;xb=x+length*.5
    for i in range(levels):
        floor=z+i*pitch;y=w*(1.-.045*max(0.,i-levels+2))
        a=xa+max(0,i-levels+3)*86
        wall(((a+xb)*.5,0,floor+pitch*.5),(xb-a,2*y,pitch),wallmat.uv('plate'))
        wall(((a+xb)*.5,0,floor+pitch-12),(xb-a+60,2*y+68,30),trim)
        nx=max(4,round((xb-a)/205));ny=max(5,round(y/117.))
        windows(a,xb,y,floor+pitch*.54,nx,ny,71,84,lit=i==levels-2)
        if i==0:
            for s in S:
                label((a+155,s*(y+7),floor+pitch*.51),X*287*s,Z*187,'shutter',WHITE)
                label((xb-124,s*(y+6),floor+pitch*.47),X*109*s,Z*194,'hatch',WHITE)
    bridge=V(xb-169,0,z+pitch*levels)
    gallery(bridge,536,w*.9,wing,wallmat,deck)
    mast(bridge+V(-71,0,298),928 if levels<5 else 1104,wallmat,hue)
    for s in S:
        p=bridge+V(154,s*w*.62,298)
        line(p,p+Z*(294-73*s),10,TRIM)
        if detail:
            # Covered stairways and folded bridge wing rails.
            with frame(bridge,axes=(X,Y*s,Z)):
                for d in (-313,242):
                    line((d,wing-63,12),(d,wing-63,121),15,TRIM)
                line((-319,wing-63,119),(251,wing-63,119),15,TRIM)
                line((-313,wing-63,119),(-313,w*.74,119),15,TRIM)
                box((-311,w*.74,59),(26,88,133),TRIM)
                box((-143,w+86,63),(189,91,92),wallmat)
            wall((xa+325,(w*.97-99)*s,bridge.z+74),(277,159,153),wallmat)
            panel((xa+325,s*(w*.97-15),bridge.z+84),X*226,Z*109,WHITE.uv('shutter'),s*Y)
            wall((xa+263,(w*.97-147)*s,bridge.z+182),(143,94,83),TRIM)
            for i in range(1,levels-1):
                floor=z+pitch*i
                y=(w+67)*s
                bar((xa+262,y,floor+31),(xa+493,y,floor+pitch-17),126,39,TRIM)
                line((xa+255,y+s*51,floor+122),(xa+488,y+s*51,floor+pitch+80),12,wallmat)
                line((xa+256,y+s*51,floor+31),(xa+256,y+s*51,floor+125),14,wallmat)
                wall((xa+377,y,floor+6),(362,139,27),wallmat)
                wall((xa+377,y,floor+pitch),(362,139,27),wallmat)
    if boat:
        for s in S:
            with frame((x+44,(w+124)*s,z+pitch*.92),axes=(X,Y*s,Z)):
                rescue_capsule(O,min(726,length*.61),109,146)
    if stack is None:
        c=V(xa-36,0,z+pitch*max(0,levels-3))
        if levels>=3:wall((xa-44,0,(c.z+z)*.5),(452,514,max(16,c.z-z)),wallmat.uv('plate'))
        stack=(c,184,197,min(3,levels)*pitch+457,79)
    c,width,depth,ht,slope=stack
    return exhaust(c,width,depth,ht,hue,wallmat,slope)
