"""Air patrol and runway silhouettes. Original cinematic aircraft exteriors."""
from forge import *
from fleet import disk,handle,round_light
from plane import REDNAV,GRNNAV,WHITENAV,STRIPE
from look import view
import sys
TOP=paint('6d7a80',.55,.18,0,.79)
BLUE=paint('65747c',.56,.16,0,.81,'skin')
LOWER=paint('8e999b',.59,.18,0,.85,'skin')
LEAD=paint('515c62',.62,.13,0,.81)
PANEL=paint('78858a',.57,.14,0,.85,'skin')
RIM=paint('4d595c',.51,.24,0,.84)
VELVET=paint('333e45',.68,.04,0,.91)
GRAPHITE=paint('1e262a',.62,.11,0,.77)
TITANIUM=paint('93928c',.39,.69,0,.83)
BURNT=paint('645d55',.53,.61,0,.87)
TARMAC=paint('313232',.79,.02,0,.97)
RUBBER=paint('222423',.83,.01,0,.97)
HUB=paint('aaa99e',.51,.38,0,.94)
SILVER=paint('c8c9bc',.42,.61,0,.86)
CLEAR=paint('637781',.12,.62,.045,.12,'glass')
IR=paint('abd0d0',.18,.5,.04,.16,'infra')
DRONE=paint('b8bfbd',.62,.06,0,.91,'skin')
KIN=paint('abb3b1',.67,.08,0,.87)
GREY=paint('829096',.62,.17,0,.92)
PATROL=paint('a5adae',.55,.17,0,.72,'flap')
DUSK=paint('5a6468',.63,.19,0,.86,'skin')
CYAN=paint('baffed',.33,.16,.41,.13)
INSIGNIA=WHITE.uv('roundel')*.81
def power(a,b=.86):return copysign(abs(a)**b,a)
def airframe(contour,n,col,p=.85):
    # Rows are X, half-beam, keel and crown. No ready-built model parts.
    pts=[]
    for x,w,b,t in contour:
        pts.append([V(x,w*power(sin(tau*i/n),p),.5*(t+b)+.5*(t-b)*power(cos(tau*i/n),p)) for i in range(n)])
    skin(pts,col,True)
def sail(x0,x1,h,mat,thick=4):
    path=[(x0,-thick*.5,0),(x1,-thick*.5,0),(x1-h*.46,-thick*.5,h),(x0-h*.16,-thick*.5,h)]
    prism(path,Y*thick,mat)
def tiplight(p,normal,s,detail=True,r=5.5):
    m=GRNNAV if s>0 else REDNAV
    q=V(p)
    if detail:round_light(q,normal,r,m,RIM,10)
    else:cylinder(q,q+V(normal)*2,r,m,6)
def surface(profile,detail=True,top=BLUE,bottom=LOWER,edge=LEAD,flap=None,marks=False,level=1.,camber=.07):
    # Positive local Y travels from root to tip. Returned function maps chords.
    tlist=(0,.026,.076,.157,.29,.45,.61,.697,.737,.858,.951,1) if detail else (0,.08,.314,.705,1)
    if flap is None:flap=top.uv('flap')
    def at(y,t,side=1,pad=0):
        for a,b in zip(profile,profile[1:]):
            if y<b[0]+1e-4:
                f=sat((y-a[0])/(b[0]-a[0]))
                l,r,z,w=list(mix(u,v,f) for u,v in zip(a[1:],b[1:]))
                h=2.86*sqrt(t)*(1-t)*(1-t*.27)+.062
                return V(mix(l,r,t),y,z+side*(w*h+pad)+w*sin(pi*t)*camber)
        raise ValueError(f'No span {y}')
    rows=[]
    for y,*_ in profile:
        rows.append([at(y,t,s) for s in (1,-1) for t in (tlist if s>0 else reversed(tlist))])
    steps=len(tlist)
    def material(i,j):
        k=min(j,2*steps-2-j)
        if k<=0:return edge
        if k>=steps-2 and detail:return edge*.96
        if j>=steps:return bottom*rnd(.967,1.023)
        if tlist[k]>.683:return flap*(.92 if i%2==1 else 1.)
        return top*rnd(.93,1.04)
    skin(rows,material,True)
    if detail:
        for t in (.139,.709):
            for side in S:
                line=[at(y,t,side,.46*level)for y,*_ in profile]
                pipe(line,.74*level,edge*.76,4)
        for y,lead,trail,z,w in profile[1:-1]:
            if y==profile[2][0] and len(profile)>5:continue
            p=at(y,.774,-1,.3)
            q=at(y,.912,-1,.1)
            bar(p,q,5.9*level,4.2*level,edge,.57*level)
            cylinder(p-X*1*level,q-X*19*level,3.8*level,RIM,6,r2=1.5*level)
        if marks:
            for a,b in zip(profile,profile[1:]):
                y=mix(a[0],b[0],.42)
                width=(b[0]-a[0])*.65
                c=at(y,.555,1,1.4*level)
                label(c,Y*min(width,54*level),-X*14*level,'step',WHITE*.79,n=Z)
    return at

def sensor(p,r,detail):
    c=V(p)
    sphere(c,V(r,r,r),LEAD,14 if detail else 9,8 if detail else 5)
    cylinder(c+Z*r*.61,c+Z*r*1.35,r*.77,RIM,10)
    u=V(.876,0,-.483).unit();v=V(.483,0,.876).unit()
    loc=c+u*r*.87
    cylinder(loc-u*r*.28,loc+u*r*.12,r*.63,GRAPHITE,12)
    if detail:
        disk(loc+u*r*.13+Y*r*.17,u,r*.366,IR,13,ref=-Y)
        disk(loc+u*r*.13-Y*r*.32+v*r*.19,u,r*.167,IR*.73,10)
        disk(loc+u*r*.13-Y*r*.32-v*r*.22,u,r*.197,CLEAR,10)
        for s in S:
            q=c+Y*s*r*.93
            cylinder(q-Y*s*r*.32,q+Y*s*r*.06,r*.51,TOP,10)
            disk(q+Y*s*r*.07,Y*s,r*.36,RIM,9)
            disk(q+Y*s*r*.08,Y*s,r*.23,STEEL,9)
    else:disk(loc+u*r*.14,u,r*.49,CLEAR,9)
def store_shape(pos,kind,detail,scale=1.):
    # Non-functional external stores. Decorative fins and bands are part of the skin.
    with frame(pos):
        if kind=='tank':
            shell=[(-202,5),(-182,12),(-137,24),(-79,31),(-35,33),(72,32),(118,27),(158,19),(180,11),(187,4)]
            lathe(O,X,[(x*scale,r*scale) for x,r in shell],LOWER,16 if detail else 9)
            if detail:
                for x,r in ((-88,31),(-42,33.5),(63,33),(121,27.2)):
                    cylinder(X*(x-1)*scale,X*(x+1)*scale,r*scale,RIM,12,cap=False)
                for s in S:
                    label((-16,33.8*s*scale,0),X*63*s*scale,Z*23*scale,'step',WHITE*.89)
                for t in (-42,42):
                    with frame(O,X,t):
                        pts=[V(x,-1.7,z)*scale for x,z in [(-119,-13),(-194,-3),(-202,-34),(-171,-36)]]
                        prism(pts,Y*3.4*scale,RIM)
            return
        compact=kind=='short'
        lc=scale*(.79 if compact else 1.06)
        width=scale*(.86 if compact else 1.)
        color=paint('b9bdba',.54,.18,0,.71)
        nose=GRAPHITE if compact else ASH_WHITE
        profile=[(-173,8,DARK),(-166,10,color),(-137,10,color),(-71,10,color),(66,10,color),
                 (102,9.8,nose),(124,8.5,nose),(149,5.4,nose),(161,1.6)]
        if not detail:profile=[(-173,8,color),(-155,10,color),(104,10,nose),(161,2)]
        lathe(O,X,[(x*lc,r*width,*m)for x,r,*m in profile],color,10 if detail else 6)
        for t in range(4):
            with frame(O,X,90*t+45):
                spans=[((-168,6),(-91,7),(-151,36),(-181,34))]
                spans.append(((25,8),(63,8),(34,21),(21,21)) if compact else ((-91,7),(33,7),(-53,31),(-93,31)))
                for curve in spans:
                    pts=[V(x*lc,-.96*width,z*width)for x,z in curve]
                    if detail:prism(pts,Y*1.92*width,color*.78)
                    else:
                        face(pts,color*.83,Y);face(pts,color*.74,-Y)
        if detail:
            for x,m in ((-131,LEAD),(-44,STRIPE),(80,STRIPE),(95,DARKER)):
                cylinder(X*x*lc,X*(x+5)*lc,10.26*width,m,10,cap=False)
            for s in S:
                label((1,10.47*s*width,0),X*28*s*lc,Z*8*width,'code',WHITE*.93)
            disk((-173*lc-.3,0,0),-X,6*width,BLACK,8)
ASH_WHITE=paint('dadcd3',.52,.07,0,.62)
DARKER=paint('394246',.59,.17,0,.9)
def pylon(c,length,height,width,detail,mc=LEAD):
    with frame(c):
        l=length*.5;w=width*.5
        pts=[V(-l*.84,-w,-height*.5),V(l*.7,-w,-height*.5),V(l,-w,height*.5),V(-l,-w,height*.5)]
        prism(pts,Y*width,mc)
        box((0,0,-height*.45),(length*.95,width*1.35,height*.16),RIM,1.3 if detail else 0)
        if detail:
            for x in (-l*.5,l*.45):
                box((x,0,-height*.49),(length*.136,width*1.66,height*.28),RIM,1.2)
                for s in S:bolt((x,s*width*.85,-height*.52),Y*s,min(1.7,width*.23),STEEL,5)
            for s in S:
                label((0,s*(w+.15),height*.081),X*.39*s*length,Z*.24*height,'code',WHITE*.81)
def jetwheel(c,r,depth,s=1):
    with frame(c,axes=(X,Y*s,Z)):
        half=depth*.5
        n=20 if r>26 else 15
        pts=[(-1.,.51),(-1.,.73),(-.86,.86),(-.62,.97),(-.35,1.),(.35,1.),(.62,.97),(.86,.86),(1.,.73),(1.,.51)]
        lathe(O,Y,[(a*half,b*r)for a,b in pts],RUBBER,n)
        for k in (-.35,.35):
            cylinder((0,k*half-.57,0),(0,k*half+.57,0),r*1.007,TARMAC*.43,n,cap=False)
        lathe(O,Y,[(half*.82,r*.54),(half*1.05,r*.57),(half*1.08,r*.46),(half*1.01,r*.4)],HUB,n)
        disk((0,half*1.082,0),Y,r*.357,RIM,14)
        cylinder((0,half*1.08,0),(0,half*1.23,0),r*.21,SILVER,10)
        for i in range(7):
            p=V(cos(tau*i/7),0,sin(tau*i/7))*r*.449+Y*half*1.13
            disk(p,Y,r*.058,TARMAC,6)
        for i in range(9):
            p=V(cos(tau*i/9),0,sin(tau*i/9))*r*.67+Y*half*1.01
            disk(p,Y,r*.026,TARMAC,5)
def gear(name,nose,rear,twin=True,small=False):
    begin(name+'Gear')
    for idx,st in enumerate((nose,rear)):
        x,y,h,r,depth=st
        if idx==0:
            with frame((x,0,0)):
                q=V(0,0,r)
                if twin:
                    for s in S:jetwheel(q+Y*s*depth*.89,r,depth,s)
                else:jetwheel(q,r,depth)
                p=V(-r*.34,0,h)
                box(p,(r*3,depth*3.1,14),VELVET,2)
                cylinder(q-Y*depth*.8,q+Y*depth*.91,r*.27,STEEL,10)
                m=V(-r*.37,0,r*1.61)
                if twin:cylinder(q,m,r*.26,HUB,10)
                else:
                    for s in S:cylinder(q+Y*s*depth*.77,m+Y*s*depth*.67,r*.136,HUB,8)
                    cylinder(m-Y*depth*.86,m+Y*depth*.86,r*.15,SILVER,8)
                cylinder(m,p,r*.18,SILVER,9)
                cylinder(mix(m,p,.33),p+Z*8,r*.251,HUB,9)
                for t in (.33,.4,.74):
                    a=mix(m,p,t)
                    cylinder(a,a+Z*3,r*.278,RIM,8)
                bar(p-X*r*1.43,mix(m,p,.38),r*.22,r*.25,RAIL)
                round_light(mix(m,p,.55)+X*r*.26,X,r*.23,WHITENAV,RIM,8)
                for s in S:
                    with frame((p.x,s*depth*1.44,h-14),X,-s*16):
                        box(O,(r*2.9,3.3,36 if not small else 24),LOWER,1.2)
                        label((0,s*1.91,0),X*r*1.67*s,Z*r*.68,'code',WHITE*.68)
                pipe([(p.x,depth*.78,h+3),(-r*.24,depth*.85,h*.65),(-r*.48,depth*.7,r*1.4),(0,depth*.77,r)],1.15,CABLE,6)
        else:
            for s in S:
                with frame((x,y*s,0),axes=(X,Y*s,Z)):
                    jetwheel((0,0,r),r,depth)
                    p=V(r*.26,-r*.51,r);q=V(r*.52,-r*1.44,h+3)
                    box(q,(r*2.67,r,12),RIM,2)
                    cylinder((0,2,r),p,r*.31,SILVER,10)
                    cylinder(p,q,r*.221,SILVER,9)
                    cylinder(mix(p,q,.32),q,r*.28,HUB,10)
                    for t in (.34,.63,.94):
                        a=mix(p,q,t)
                        cylinder(a,a+Z*4,r*.326,RIM,9)
                    a=p+V(r*.59,-r*.27,r*.73)
                    bar(p,a,r*.21,r*.2,HUB)
                    bar(a,mix(p,q,.57),r*.22,r*.2,HUB)
                    cylinder(mix(p,q,.34),q-X*r*1.31,r*.117,STEEL,8)
                    pipe([p,mix(p,q,.33)+X*r*.43,mix(p,q,.47)+X*r*.31,q+X*r*.51],1.7,CABLE,6)
                    with frame(q+V(0,12,-r*.71),X,18):
                        box(O,(r*2.4,4,r*1.4),LOWER,1.3)
                        panel((0,2.25,0),X*r*2.2,Z*r*1.3,PANEL,Y)
                        label((0,2.5,0),X*r*.51,Z*r*.25,'step',WHITE*.76)
    save(21,25,.39)
RAIL=paint('878f91',.57,.33,0,.84)

def fuselage(detail):
    rows=[(-802,22,187,209),(-768,49,185,217),(-713,108,173,239),(-655,136,155,249),
        (-512,149,140,261),(-403,163,129,271),(-272,181,125,282),(-119,173,128,287),
        (18,154,127,291),(118,128,131,288),(221,106,138,284),(311,86,143,278),(417,79,148,270),
        (519,74,151,257),(598,66,156,244),(658,59,160,236),(729,47,166,224),(793,33,175,213),
        (853,18,184,199),(886,8,189,194),(899,2,190,192)]
    if not detail:rows=[rows[j]for j in (0,2,4,6,8,10,12,14,16,18,20)]
    n=36 if detail else 14
    def shell(i,j):
        x=rows[i][0]
        if x>=598:return LEAD*rnd(.97,1.)
        if j>n*.29 and j<n*.71:return LOWER*rnd(.96,1.04)
        if x< -655:return RIM
        if n*.102<j<n*.21 or n*.79<j<n*.898:return PANEL*rnd(.95,1.04)
        return BLUE*rnd(.95,1.04)
    airframe(rows,n,shell,.74)
    cylinder((887,0,191),(968,0,187),2.7,TITANIUM,7 if detail else 4,r2=.8)
    if detail:
        for x,w,b,t in (rows[14],rows[15]):
            loop=[V(x,(w+.41)*power(sin(tau*i/n),.74),.5*(t+b)+(.5*(t-b)+.41)*power(cos(tau*i/n),.74)) for i in range(n)]
            pipe(loop,1.05,RIM if x>600 else VELVET,5,loop=True)
        for s in S:
            for x,w,z in ((613,61,195),(561,66,177),(544,66,169)):
                cylinder((x,s*w,z),(x+50,s*(w+6),z+1),1.84,SILVER,6,r2=.83)
                cylinder((x-2,s*(w-5),z),(x+12,s*(w+1),z),3.7,RIM,8)
            # Dorsal airbrake, refuelling receptacle and sensor strakes.
            with frame((431,s*74,218),Z,-s*4.1):
                label((0,s*6,-11),X*s*74,Z*20,'rescue',WHITE*.82)
                label((-8,s*3,-32),X*s*49,Z*18,'roundwarn',WHITE*.85)
                bar((42,0,-12),(84,-1*s,-14),3,3,STEEL)
            with frame((303,s*90,229),Z,-s*12):
                label((8,s*1,-30),X*s*61,Z*16,'pilot',WHITE*.9)
            # Low-visibility formation light strips.
            for x,y,z in [(532,73,202),(-543,171,203)]:
                with frame((x,y*s,z),Z,-s*(4 if x>0 else 0)):
                    box(O,(42,2,6),VELVET)
                    panel((0,1.12*s,0),X*37,Z*3,CYAN,Y*s)
        with frame((-90,0,286.3),Y,-1.7):
            box(O,(257,86,7),RIM,2.1)
            panel((0,0,3.8),X*249,Y*81,PANEL,Z)
            for x in (-89,12,109):
                box((x,0,4.2),(8,76,.8),LEAD)
            with frame((46,30,4.8)):sail(-21,32,28,LEAD)
        with frame((82,0,287),Y,3):
            ellipse((0,0,5),X*37,Y*25,LEAD,16)
            disk((0,0,5.5),Z,18,VELVET,14)
            disk((0,0,6),Z,11,PANEL,11)
        # Central bay doors and recessed service panels.
        box((9,0,130),(351,114,11),RIM,3.2)
        for s in S:
            panel((12,28*s,124.2),X*334,Y*53,LOWER,-Z)
            label((69,29*s,124),X*66,Y*35,'code',WHITE*.9,n=-Z)
            box((442,25*s,151),(175,50,12),LOWER,1.3)
            panel((440,25*s,144.6),X*157,Y*44,GREY.uv('flap'),-Z)
        # Infrared search dome rises above a short, blended pedestal.
        lathe((573,31,232),Z,[(0,16),(15,15),(21,10)],RIM,10)
        sphere((573,31,254),(12,12,12),CLEAR,12,5)
        disk((585.1,31,254),X,5.9,IR,9)
        round_light((131,0,131),-Z,6,REDNAV,LEAD,8)
def canopy(detail):
    # A single long smoked acrylic bubble. Local tint gives a softened suggestion
    # of a headrest and helmet inside while preserving an opaque exterior.
    profile=[(136,23,282,296),(163,36,279,309),(199,48,274,329),(246,58,272,348),
             (287,61,268,359),(320,61,263,365),(363,61,257,369),(392,60,254,369),
             (423,57,252,363),(451,54,252,352),(481,50,251,337),(512,44,250,316),
             (546,35,249,293),(569,27,246,272),(590,19,244,251)]
    if not detail:profile=[profile[i] for i in (0,2,4,6,8,10,12,14)]
    dim=24 if detail else 11
    rows=[]
    for x,w,b,t in profile:
        rows.append([V(x,-w*cos(pi*j/dim),b+(t-b)*power(sin(pi*j/dim),.89)) for j in range(dim+1)])
    def normals(i,j):
        return V((profile[max(i-1,0)][3]-profile[min(i+1,len(rows)-1)][3])*.007,-cos(pi*j/dim),sin(pi*j/dim)).unit()
    for i in range(len(rows)-1):
        for j in range(dim):
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            ps=[rows[m][k]for m,k in q]
            ns=[normals(m,k)for m,k in q]
            tone=[]
            for p in ps:
                h=sat((p.z-248)/124)
                helmet=sat(1.37-((p.x-367)/50)**2-((p.z-317)/44)**2)
                seat=sat((306-p.x)/43)*sat((p.x-192)/47)
                t=.55+.47*h-.43*helmet-.26*seat
                tone.append(t)
            c=paint('776954' if i<len(rows)*.69 else '655d50',.142,.53,.019,.09,'glass')
            uv=[(m/(len(rows)-1),abs(k/dim-.5)*2)for m,k in q]
            face(ps,c,ns,uv,tone)
    for idx in (0,len(rows)-1):
        face(rows[idx],LEAD,-X if idx==0 else X)
    for j in (0,-1):
        s=-1 if j==0 else 1
        edge=[row[j]for row in rows]
        pipe(edge,4.7,RIM,6 if detail else 4)
        if detail:
            pipe([p+V(0,2*s,4.3)for p in edge],1.3,TITANIUM,5)
            for k in (3,5,7,9,11):
                p=edge[k]
                bolt(p+Y*s*4.1,Y*s,1.64,TITANIUM)
    for i in ((2,9,13) if detail else (4,)):
        pipe(rows[i],3.7 if i!=2 else 5.2,LEAD,6 if detail else 4)
    if detail:
        # Blended dorsal spine carries into the tail.
        airframe([(-452,7,258,268),(-282,26,268,285),(-159,35,275,296),(21,42,283,310),
                  (119,43,278,319),(163,37,278,319),(210,36,277,328)],15,DUSK,.84)
        for x in (186,212):
            with frame((x,0,316)):sail(-13,15,21,LEAD,3)
        round_light((-196,0,295),Z,5.1,REDNAV,LEAD,8)
def duct(detail):
    # Shoulder-fed inlet. Intake lip is a sculpted outer shell with a black inset.
    pts=[(55,226),(68,239),(150,245),(183,234),(169,187),(155,153),(123,139),(74,143),(56,163)]
    if detail:
        pts=[(55,226),(63,237),(98,243),(144,247),(170,242),(183,234),(177,207),(159,164),
             (145,146),(122,138),(78,142),(62,149),(54,173),(53,206)]
    mid=V(0,111,191)
    def row(x,scale=1,dy=0,dz=0,skew=1):
        return [V(x+skew*((z-192)*.38-(y-112)*.22),111+(y-111)*scale+dy,191+(z-191)*scale+dz)for y,z in pts]
    a=row(245)
    b=row(250,.91)
    c=row(211,.85)
    d=row(139,.78)
    body=[a,row(164,1.035,-2,0,.7),row(13,1.04,-4,-1,.3),row(-193,1.04,-9,-3,0),row(-357,1.04,-18,-3,0)]
    def colors(i,j):
        return BLUE if j<len(a)*.35 else LOWER*rnd(.96,1.04)
    skin(body,colors,False,True,False)
    for i,j in run(list(range(len(a)))):
        n=(a[j]-a[i]).cross(b[i]-a[i]).unit()
        if n.x<0:n=-n
        quad(a[i],a[j],b[j],b[i],TITANIUM if i%3==0 else RIM,n)
        normal=(mid+X*236 - b[i]).unit()
        quad(b[i],b[j],c[j],c[i],LEAD*.76,normal)
        quad(c[i],c[j],d[j],d[i],GRAPHITE,normal)
    face(d,BLACK*.35,X)
    if detail:
        pipe(b,2.15,RIM,6,loop=True)
        pipe(a,2.47,BLUE,5,loop=True)
        with frame((174,178,205),X,-23):
            label(O,X*61,Z*29,'intake',WHITE*.82)
        box((32,165,207),(146,19,34),BLUE,5)
        label((35,175,207),X*112,Z*26,'vent',WHITE*.88)
        label((156,140,145),X*78,Y*28,'roundwarn',WHITE*.91,n=-Z)
def jet(detail):
    # Engine casing transitions from the upper fuselage into individual nacelles.
    with frame((0,84,194)):
        pts=[(-732,55,142,245),(-662,63,131,256),(-542,75,126,262),
             (-401,81,123,271),(-319,78,122,277),(-234,75,123,271),(-54,69,127,267)]
        airframe([(x,w,b-194,t-194)for x,w,b,t in pts],19 if detail else 10,lambda i,j: PANEL if i>=2 else RIM,.81)
        lathe(O,-X,[(666,64,RIM),(697,62,TITANIUM),(727,59,BURNT),(765,56)],RIM,19 if detail else 10,False)
        if detail:
            for x,r,c in ((696,63,RIM),(721,60.9,TITANIUM),(740,59.7,BURNT)):
                cylinder((-x,0,0),(-x-4,0,0),r,c,18,cap=False)
            # Variable petals are separate tapered faces with exposed heat tint.
            n=16
            for i in range(n):
                theta=tau*i/n
                p=V(0,cos(theta),sin(theta))
                l=V(0,cos(theta-.191),sin(theta-.191));r=V(0,cos(theta+.191),sin(theta+.191))
                a,b,c,d=l*59-X*744,r*59-X*744,r*46-X*835,l*46-X*835
                m=BURNT*rnd(.78,1.17)
                quad(a,b,c,d,m,(p-X*.13).unit(),tone=[1.,1.,.71,.71])
                quad(a,b,c,d,GRAPHITE,-p)
                bar(a-X*6,d,2.1,2.4,TITANIUM*.73,up=p)
                q=p*57-X*754
                bar(q,q-X*44-p*5,7,7,RIM,up=p)
                quad(d,c,c-X*11-p*3,d-X*11-p*3,TITANIUM*.7,-X)
            lathe(O,-X,[(764,52,GRAPHITE),(836,43,GRAPHITE),(825,40,BLACK),(787,38)],VELVET,16,False)
            for k in range(10):
                a=tau*k/10
                v=V(0,cos(a),sin(a))
                bar(v*12-X*791,v*39-X*795,3,4,GRAPHITE)
        else:
            lathe(O,-X,[(754,58,BURNT),(826,48,RIM),(846,44,TITANIUM),(846,39,GRAPHITE),(811,34)],TITANIUM,10,False)
        # Low-emission core leaves the afterburner to runtime effects.
        disk((-786,0,0),-X,43,paint('4d2218',.52,.23,.26,.52),16)
        cylinder((-782,0,0),(-805,0,0),16,GRAPHITE,9,r2=9)
        if detail:
            for x in (-597,-533,-457):
                with frame((x,0,66 if x< -491 else 73),Y,4):
                    box(O,(55,81,8),RIM,2.7)
                    panel((0,0,4.3),Y*71,X*42,GREY.uv('vent'),Z)
            for x in (-231,-430,-683):
                p=V(x,0,-72 if x> -600 else -59)
                panel(p,Y*61,X*86,LOWER.uv('flap'),-Z)
def wings(detail,s):
    # Forward strakes extend beyond the intake lip.
    surface([(38,532,-396,224,13),(79,477,-456,228,15),(105,378,-458,229,13),
             (169,285,-433,235,12),(222,89,-389,234,7)],detail,level=.7)
    profile=[(116,282,-488,231,25),(183,206,-481,236,25),(211,180,-474,237,24),
             (276,110,-454,235,22),(360,39,-432,232,19),(441,-38,-410,227,14),
             (520,-109,-389,222,10),(585,-171,-371,218,8),(627,-207,-359,212,6.1)]
    if not detail:profile=[profile[j]for j in (0,2,4,6,8)]
    at=surface(profile,detail,marks=True,level=.81)
    # Position and formation lights, carrier rails.
    q=at(627,.145)
    box(q-X*57,(242,15,16),RIM,3 if detail else 0)
    tiplight(q+Y*8,Y,s,detail,5.8)
    if detail:
        round_light(q-X*178,-X,5.2,WHITENAV,RIM,9)
        for y in (252,398,548):
            for t in (.19,.371,.594,.826):
                p=at(y,t,1,.6)
                disk(p,Z,2.17,RIM,7)
        for y in (216,323,462,579):
            p=at(y,.945,1,1.3)
            cylinder(p,p-X*51-Z*4,2.4,STEEL,6,r2=.81)
        q=at(481,.351,1,3)
        disk(q,Z,44,INSIGNIA,22,ref=Y*s)
        disk(at(437,.41,-1,3),-Z,39,INSIGNIA,18,ref=Y*s)
        bar(at(520,.691,1,1),at(585,.691,1,1),5,1.1,CYAN)
    # Composite centre tanks and paired short-range stores.
    pylon((-96,269,199),203,45,19,detail)
    store_shape((-88,269,150),'tank',detail,.91)
    pylon((-139,449,193),138,47,15,detail)
    store_shape((-136,449,159),'long',detail,.93)
    store_shape((-287,642,212),'short',detail,.86)
    # Elevon and canted twin fins.
    at=surface([(106,-411,-785,206,15),(184,-479,-802,198,13),(297,-597,-836,181,9),(362,-669,-859,166,5)],
               detail,BLUE,LOWER,LEAD,marks=False,level=.7)
    if detail:
        for y in (238,293):
            label(at(y,.45,1,1.6),Y*43,-X*17,'step',WHITE*.75,n=Z)
    with frame((0,118,232),X,69):
        fin=surface([(0,-243,-733,0,16),(52,-365,-754,0,15),(123,-441,-777,0,13),
                     (207,-523,-801,0,10),(281,-597,-818,0,8),(298,-637,-820,0,5)],
                     detail,TOP.uv('skin'),BLUE,RIM,level=.86,camber=0.)
        # Thin contrasting cap and unit panel on both fins.
        for side in S:
            for y,m in ((253,STRIPE),(266,VELVET)):
                a=fin(y,.025,side,2);b=fin(y,.97,side,2)
                c=fin(y+10,.97,side,2);d=fin(y+10,.025,side,2)
                quad(a,b,c,d,m,Z*side)
            if detail:
                for i in range(6):
                    for j in range(4):
                        u=i/6;v=j/4
                        def mark(x,h):return fin(107+110*h,.442+(x-.5)*side*s*.58,side,1.25)
                        a,b,c,d=mark(u,v),mark(u+1/6,v),mark(u+1/6,v+.25),mark(u,v+.25)
                        uv=((u,1-v),(u+1/6,1-v),(u+1/6,.75-v),(u,.75-v))
                        quad(a,b,c,d,WHITE.uv('strike')*1.14,Z*side,uv)
                a=fin(78,.42,side,2)
                label(a,X*(-107*side),Y*26,'code',WHITE*.92,n=Z*side)
        p=fin(295,.62)
        cylinder(p-X*67,p+X*89,12.7,RIM,9,r2=9)
        if detail:
            round_light(p-X*66,-X,7.3,WHITENAV,LEAD,8)
            cylinder(p+X*78,p+X*123,7,TITANIUM,7,r2=2.2)
    if detail:
        # Outer tail-mounted sensors and lower stabiliser.
        p=V(-684,151,199)
        cylinder(p-X*84,p+X*151,16,BLUE,12,r2=26)
        cylinder(p-X*104,p-X*82,10,GRAPHITE,9,r2=16)
        disk(p-X*104.5,-X,7.4,IR,9)
        with frame((-540,143,149),X,21):
            sail(-121,31,-55,LEAD,7)
def fighter(detail):
    begin('Fighter' if detail else 'FighterLow',673)
    fuselage(detail);canopy(detail)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            jet(detail);duct(detail);wings(detail,s)
    save(27 if detail else 19,54,.36)
def fighter_preview():
    props=dict(size=(1270,778),samples=2,fov=42,dir=(.63,.88,.79))
    view('fighter',['Fighter'],(2245,1750,1117),(34,0,216),**props)
    view('fighterlow',['FighterLow'],(2245,1750,1117),(34,0,216),**props)
    props['dir']=(-.51,-.89,.71)
    view('fightertail',['Fighter'],(-1933,-1897,1071),(-112,0,228),**props)
    props['dir']=(.6,-.93,.77)
    view('fighterline',['Fighter','FighterGear'],(1385,-1249,176),(165,0,223),fov=62,size=(1380,747),samples=2)
    view('fighterfly',['Fighter'],(1454,-1634,-1366),(31,0,182),**props)
    view('fightertop',['Fighter'],(110,265,2616),(0,0,202),fov=47,size=(1370,1032),samples=2)
def jets():
    if 'look' not in sys.argv:
        fighter(True);fighter(False);gear('Fighter',(477,0,145,27,13),(-147,149,142,39,26))
    if 'save' not in sys.argv:fighter_preview()

def side_sign(profile,x,z,width,height,key,col=WHITE,mirror=False):
    # Decals wrap the actual fuselage instead of hovering near the skin.
    def sample(u,v):
        xx=x+(u-.5)*width*(-1 if mirror else 1)
        zz=z+(v-.5)*height
        for a,b in zip(profile,profile[1:]):
            if xx<=b[0]:
                t=sat((xx-a[0])/(b[0]-a[0]))
                w,lo,hi=[mix(r,q,t) for r,q in zip(a[1:],b[1:])]
                d=min(1.,abs(2*(zz-.5*(lo+hi))/(hi-lo)))
                y=w*(1-d**(2/.812))**(.812*.5)
                return V(xx,y+.86,zz)
    for i in range(6):
        for j in range(3):
            u,v=i/6,j/3
            uv=[(u,v),(u+1/6,v),(u+1/6,v+1/3),(u,v+1/3)]
            pts=[sample(a,b) for a,b in uv]
            n=(pts[-1]-pts[0]).cross(pts[1]-pts[0]).unit()
            if n.y<0:n=-n
            face(pts,col.uv(key),n,[(a,1-b)for a,b in uv])
def drone_prop():
    begin('DroneProp')
    lathe(O,-X,[(-15,13,RIM),(-9,21,TITANIUM),(0,23,LEAD),(14,22,LEAD),(27,17,LEAD),(36,9,RIM),(39,3)],RIM,15)
    for k in range(4):
        with frame(O,X,90*k+21):
            cylinder((0,0,14),(0,0,32),7.4,TITANIUM,7)
            rows=[]
            for z,c,w,pitch in ((23,0,5,45),(34,0,9,38),(53,-1,12,29),(85,-6,11,22),(108,-11,8,17),(121,-16,5,15),(124,-18,2,14)):
                pts=[]
                for x,y in [(-1,-.72),(-1,.74),(.27,1),(1,.57),(.8,-.81),(0,-1)]:
                    p=rot(V(x*1.6,y*w,0),Z,pitch)
                    pts.append(V(0,c,z)+p)
                rows.append(pts)
            skin(rows,lambda i,j: (STRIPE if i==4 else RIM if j==4 else GRAPHITE),True)
    save(18,19,.32)

def dorsal_intake(pos,d,detail,mc=DRONE):
    length,w,h=d
    with frame(pos):
        # Elliptical tapered intake with a dark return.
        rows=[];n=12 if detail else 8
        for x,m,z in ((length*.5,.92,.07),(length*.44,1,.04),(length*.18,.95,.0),(-length*.31,.81,-.19),(-length*.5,.71,-.51)):
            rows.append([V(x+cos(tau*j/n)*h*.16,w*.5*m*sin(tau*j/n),h*z+h*.5*m*cos(tau*j/n))for j in range(n)])
        skin(rows,mc,True,True,False)
        p0=rows[0];p1=[a-X*length*.042-V(0,a.y*.17,a.z*.17)for a in p0]
        for j,k in run(list(range(n))):quad(p0[j],p0[k],p1[k],p1[j],RIM,X)
        face(p1,BLACK*.5,X)
        if detail:
            pipe(p0,1.8,RIM,5,loop=True)
            for s in S:bar((length*.45,s*w*.31,-h*.23),(length*.45,s*w*.31,h*.32),2,2,DARKER)
def drone(detail):
    begin('Drone' if detail else 'DroneLow',444)
    profile=[(-462,17,161,197),(-445,29,148,207),(-391,41,138,219),(-312,46,135,222),
             (-232,47,134,221),(-127,49,131,222),(-21,51,129,223),(107,53,128,222),
             (191,55,125,226),(251,57,124,233),(316,61,122,246),(384,67,120,255),
             (454,65,123,253),(493,59,132,244),(527,48,143,227),(552,28,161,208),
             (562,13,172,196),(566,3,179,187)]
    if not detail:profile=[profile[i] for i in (0,2,5,8,10,12,14,16,17)]
    n=27 if detail else 13
    def shell(i,j):
        x=profile[i][0]
        if x>486:return GREY
        if x< -405:return LEAD
        if n*.32<j<n*.68:return GREY.uv('skin')*rnd(.98,1.03)
        return DRONE*rnd(.967,1.025)
    airframe(profile,n,shell,.812)
    skin_rows=profile
    cylinder((-461,0,179),(-474,0,179),16,TITANIUM,11)
    cylinder((-464,0,179),(-469,0,179),18,RIM,9)
    dorsal_intake((-332,0,223),(139,61,43),detail)
    # Pylon-mounted wide area sensor.
    cylinder((428,0,145),(428,0,112),38,RIM,12)
    sensor((428,0,89),33,detail)
    if detail:
        for i in (2,4,8,10,13):
            x,w,b,t=profile[i]
            loop=[V(x,(w+.72)*power(sin(tau*k/n),.812),.5*(t+b)+(.5*(t-b)+.6)*power(cos(tau*k/n),.812))for k in range(n)]
            pipe(loop,1.14,LEAD if i in (2,13) else GREY,5,loop=True)
        for x,z,h in ((-410,204,33),(-134,215,37),(196,216,47),(248,226,32)):
            with frame((x,0,z)):sail(-17,21,h,LEAD,3)
        cylinder((534,0,184),(624,0,182),1.9,SILVER,6,r2=.8)
        box((243,0,126),(188,66,8),RIM,1.7)
        panel((243,0,121.8),X*184,Y*62,DRONE,-Z)
        box((-14,0,131),(134,78,11),RIM,1.9)
        panel((-11,0,125.3),X*121,Y*73,PANEL.uv('flap'),-Z)
        round_light((66,0,222),Z,7,REDNAV,LEAD,9)
        # Belly blade antenna.
        with frame((45,0,131)):sail(-29,21,-40,LEAD,3)
    # Ventral stabilizer.
    with frame((-304,0,149),X,-90):
        v=surface([(0,67,-133,0,10),(58,5,-142,0,7),(99,-62,-139,0,4)],
                  detail,DRONE,GREY,RIM,level=.52,camber=.0)
        if detail:
            for t in S:bar(v(77,.08,t,.55),v(77,.95,t,.55),3.7,1.4,STRIPE)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            # Full-length high aspect ratio wing, washed out into a swept winglet.
            profile=[(33,152,-161,182,21),(71,144,-159,183,20),(134,135,-155,183,19),
                     (238,117,-147,184,17),(353,99,-139,187,15),(491,78,-128,188,12),
                     (613,56,-121,190,10),(735,34,-112,193,9),(849,9,-106,196,7),
                     (939,-8,-101,198,6),(986,-23,-102,202,5)]
            if not detail:profile=[profile[i]for i in (0,3,6,9,10)]
            at=surface(profile,detail,DRONE,GREY.uv('skin'),LEAD,PATROL,level=.69,marks=False)
            with frame((-39,983,201),X,68):
                surface([(0,19,-68,0,4),(36,6,-65,0,3),(77,-29,-69,0,2.1)],
                         detail,KIN,GREY,RIM,level=.48)
            q=at(986,.27)
            tiplight(q+Y*1,Y,s,detail,5.3)
            # V-tail, a clear silhouette at flight distance.
            with frame((0,17,184),X,41):
                rows=[(0,-195,-432,0,12),(64,-243,-444,0,11),(125,-280,-456,0,10),
                      (198,-327,-458,0,7),(249,-364,-458,0,5)]
                fin=surface(rows,detail,DRONE,DRONE,RIM,level=.58,camber=0.)
                for side in S:
                    a,b=fin(210,.02,side,1),fin(210,.97,side,1)
                    d,c=fin(223,.02,side,1),fin(223,.97,side,1)
                    quad(a,b,c,d,STRIPE,Z*side)
                    if detail:
                        p=fin(132,.429,side,1.7)
                        label(p,-X*94*side,Y*44,'strike',WHITE*1.2,n=Z*side)
                        p=fin(82,.406,side,1.64)
                        label(p,-X*84*side,Y*24,'code',WHITE*1.2,n=Z*side)
                if detail:
                    cylinder((-409,245,0),(-457,245,0),6.2,GREY,7,r2=5.1)
                    round_light((-455,245,0),-X,4.2,WHITENAV,RIM,8)
            # Two outer and two inner pylons on each wing.
            for x,y,length,height,scale in ((-23,171,122,47,.65),(-29,355,114,42,.61),(-37,526,103,39,.58)):
                p=at(y,.517,-1,.0)
                c=V(x,y,p.z-height*.5+3)
                pylon(c,length,height,11,detail,GREY)
                store_shape(c-Z*(height*.5+scale*8.6),'short' if y>220 else 'long',detail,scale)
            if detail:
                for x in (-336,-238):
                    with frame((x,44,174),Z,4):
                        box(O,(79,9,37),GREY,1.2)
                        label((0,4.7,0),X*73,Z*32,'vent',WHITE*.82)
                cylinder((-348,36,202),(-407,55,201),10,BURNT,10,r2=9)
                disk((-407.5,55,201),-X,7.3,BLACK,10)
                sensor((295,46,155),11,True)
                side_sign(skin_rows,395,185,76,22,'code',WHITE*.91,s<0)
                side_sign(skin_rows,247,184,63,25,'strike',WHITE*.97,s<0)
                disk((171,56,182),Y,21,INSIGNIA,15,ref=X)
                cylinder((495,54,183),(541,66,187),1.7,TITANIUM,6,r2=.8)
                for y in (107,312,498,714,883):
                    p=at(y,.44,1,1.1)
                    label(p,Y*54,-X*18,'step',WHITE*.85,n=Z)
                for y in (226,465,669,852):
                    p=at(y,.965,1,.7)
                    cylinder(p,p-X*22,1.5,LEAD,6,r2=.8)
                for sign in S:
                    q=at(782,.459,sign,2.4)
                    disk(q,Z*sign,33,INSIGNIA,22,ref=Y*s)
                for y,m in ((915,STRIPE),(935,RIM)):
                    for t in S:
                        a,b=at(y,.04,t,1.1),at(y,.948,t,1.1)
                        d,c=at(y+10,.04,t,1.1),at(y+10,.948,t,1.1)
                        quad(a,b,c,d,m,Z*t)
    save(24 if detail else 16,45,.32)
def winglet_crown(at,y,level):
    # Non-reflective edge where the outer wing folds.
    for sign in S:
        for p,m in ((0,RIM),(7,STRIPE)):
            a,b=at(y+p,.02,sign,.8),at(y+p,.986,sign,.8)
            d,c=at(y+p+4,.02,sign,.8),at(y+p+4,.986,sign,.8)
            quad(a,b,c,d,m,Z*sign)
def scout(detail):
    begin('Scout' if detail else 'ScoutLow',636)
    # Angular, cranked flying wing. The centrebody tapers into the top inlet.
    rows=[(-210,21,97,129),(-188,39,89,136),(-132,67,79,148),(-65,76,76,151),
          (2,78,72,146),(67,69,69,140),(137,55,69,132),(209,28,85,118),(242,6,96,106)]
    n=14 if detail else 8
    airframe(rows,n,lambda i,j: (DUSK if j<n*.29 or j>n*.71 else TOP.uv('skin'))*rnd(.94,1.04),.56)
    dorsal_intake((-59,0,148),(179,76,48),detail,DUSK)
    with frame((-191,0,113)):
        lathe(O,-X,[(0,23,RIM),(13,22,BURNT),(31,19,TITANIUM),(36,17,GRAPHITE),(23,15)],RIM,11,False)
        disk((-19,0,0),-X,16,paint('4d251a',.51,.25,.23,.47),10)
    sensor((157,0,61),21,detail)
    if detail:
        cylinder((236,0,101),(270,0,102),1.8,TITANIUM,6,r2=.5)
        for x,z in ((-123,82),(-36,75)):
            box((x,0,z),(71,93,9),LEAD,1.42)
            panel((x,0,z-4.8),Y*87,X*61,DUSK.uv('vent'),-Z)
        box((99,0,71),(96,58,8),VELVET,1.1)
        panel((99,0,66.8),Y*54,X*91,DUSK,-Z)
        with frame((122,0,130)):sail(-13,15,19,RIM,2.6)
        round_light((-21,0,170),Z,4.7,REDNAV,LEAD,9)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            wing=[(2.5,238,-199,103,34),(55,187,-178,110,33),(92,140,-146,113,29),
                  (154,79,-173,114,23),(188,41,-192,116,18),(217,11,-177,118,16),
                  (262,-34,-151,118,13),(301,-77,-147,119,10),(346,-117,-170,122,7),
                  (391,-160,-196,126,4.8)]
            if not detail:wing=[wing[i]for i in (0,2,4,7,9)]
            at=surface(wing,detail,DUSK,TOP.uv('skin'),VELVET,LEAD.uv('flap'),level=.61,camber=.0)
            # Tip fences and small dorsal control surfaces.
            with frame((-157,389,126),X,71):
                tail=surface([(0,-2,-39,0,3.8),(28,-13,-46,0,2.9),(52,-35,-50,0,1.3)],
                            detail,DUSK,LEAD,RIM,level=.37,camber=0.)
            tiplight(at(391,.45)+Y*3,Y,s,detail,3.7)
            with frame((-54,123,113),X,51):
                f=surface([(0,72,-111,0,6.6),(47,11,-113,0,5.1),(102,-55,-115,0,3.1)],
                          detail,DUSK,LEAD,VELVET,level=.42,camber=0.)
                if detail:
                    winglet_crown(f,81,.5)
                    label(f(33,.48,-1,1.1),X*64,Y*21,'code',WHITE*.83,n=-Z)
            # Low-profile external stores.
            for x,y,z in ((-28,185,69),(-72,259,83)):
                p=at(y,.405,-1)
                h=p.z-z
                pylon((x,y,z+h*.5+1),69,h+3,8,detail,RIM)
                store_shape((x,y,z-4.5),'short',detail,.401 if y<200 else .32)
            if detail:
                winglet_crown(at,339,.5)
                for z in S:
                    disk(at(212,.536,z,2.1),Z*z,24,INSIGNIA,17,ref=Y*s)
                label(at(116,.29,1,2.1),X*45,Y*21,'step',WHITE*.78,n=Z)
                label(at(156,.31,-1,2.2),X*52,Y*22,'strike',WHITE*.84,n=-Z)
                label((5,79,113),X*53,Z*16,'code',WHITE*.92)
                bar((221,25,106),(241,38,103),2.2,2.1,TITANIUM)
                for x,z,y in ((-86,141,54),(-128,134,45)):
                    with frame((x,y,z),X,-23):
                        box((0,0,-8),(41,24,23),RIM,1.4)
                        panel((0,0,3.8),X*39,Y*20,GREY.uv('vent'),Z)
                bar(at(268,.875,1,.9),at(320,.875,1,.9),3.7,1,CYAN)
    save(22 if detail else 16,31,.36)
def drone_preview():
    props=dict(size=(1270,725),samples=2,fov=46,dir=(.65,.85,.77))
    prop=('DroneProp',V(-480,0,179))
    view('drone',['Drone',prop],(2038,1603,813),(-61,120,169),**props)
    view('dronelow',['DroneLow',prop],(2038,1603,813),(-61,120,169),**props)
    view('droneline',['Drone','DroneGear',prop],(924,-1000,148),(147,35,168),fov=62,size=(1270,725))
    props['dir']=(-.51,-.89,.71)
    view('dronetail',['Drone',prop],(-1749,-1638,899),(-94,-176,181),**props)
    props['dir']=(.6,-.93,.77)
    view('scout',['Scout'],(884,-768,481),(0,-25,111),**props)
    view('scoutline',['Scout','ScoutGear'],(497,343,94),(53,18,119),fov=62,size=(1270,725),dir=(.6,.81,.62))
    view('scoutlow',['ScoutLow'],(-869,-693,-374),(-31,-39,113),**props)
def drones():
    if 'look' not in sys.argv:
        drone(True);drone(False);drone_prop()
        gear('Drone',(286,0,124,18,11),(-65,112,171,22,14),False,True)
        scout(True);scout(False);gear('Scout',(118,0,70,12,7),(-53,97,102,15,9),False,True)
    if 'save' not in sys.argv:drone_preview()
if __name__=='__main__':
    if 'drones' not in sys.argv:jets()
    if 'jets' not in sys.argv:drones()
