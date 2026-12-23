"""Common external details: molded cases, painted hardware, optical sights, accessory housings."""
from mesh import *
import markings
MARK=markings.load()
def mark(g,key,p,w,h,axis='l',rot=0.,m=WHITE):
    # Seen from left, right, back, front, top, bottom.
    a,b={'l':(NX,Z),'r':(X,Z),'back':(Y,Z),'front':(NY,Z),'top':(Y,X),'bottom':(NY,X)}[axis]
    if rot:
        t=math.radians(rot);a,b=add(mul(a,cos(t)),mul(b,sin(t))),add(mul(a,-sin(t)),mul(b,cos(t)))
    patch(g,p,a,b,w,h,MARK[key],m,normal=mul(cross(a,b),-1.))

def bands(g,axis,c,sections,smooth=True):
    # Closed, constant vertex-count ornamental body profile. Sections are (depth, section path, next-band material).
    a,u,v=basis(axis)
    allrings=[]
    for t,path,m in sections:
        allrings.append([mad(mad(mad(c,a,t),u,x),v,y) for x,y in path])
    for j,(t,path,m) in enumerate(sections):
        nxt=(j+1)%len(sections)
        if not m:continue
        row0=allrings[j];row1=allrings[nxt]
        n=len(path)
        assert len(row1)==n
        normals=[]
        for i in range(n):
            k=(i+1)%n
            across=add(sub(row0[k],row0[i]),sub(row1[k],row1[i]))
            along=add(sub(row1[k],row0[k]),sub(row1[i],row0[i]))
            normals.append(mul(unit(cross(across,along)),-1. if axis=='y' else 1.))
        for i in range(n):
            k=(i+1)%n
            n0=n1=normals[i]
            if smooth:
                if dot(n0,normals[i-1])>.68:n0=unit(add(n0,normals[i-1]))
                if dot(n1,normals[k])>.68:n1=unit(add(n1,normals[k]))
            g.face([row0[i],row0[k],row1[k],row1[i]],[n0,n1,n1,n0],m)

def frame(g,axis,c,w,h,d,r,thick,m,inner=None,b=.05,steps=4,base=None):
    if g.low:b=0;steps=1
    inner=inner or m;t=d*.5
    def shape(k):
        rr=tuple(max(.012,v-k) for v in r) if type(r)==tuple else max(.012,r-k)
        return rect(w-2*k,h-2*k,r=rr,steps=steps)
    mid=shape(0);ins=shape(thick)
    if b:
        m2=m.tint(1.+m.wear*.65)
        bands(g,axis,c,[(-t,shape(b),m2),(-t+b,mid,m),(t-b,mid,m2),(t,shape(b),base or m),(t,shape(thick-b),inner),(t-b,ins,inner),(-t+b,ins,inner),(-t,shape(thick-b),base or m)])
    else:bands(g,axis,c,[(-t,mid,m),(t,mid,m), (t,ins,inner),(-t,ins,m)])

def screw(g,normal,p,r=.22,m=STEEL,kind='hex',out=.05,ring=False,angle=0):
    if g.low:return
    with g.group(at=p,axes=orient(normal)):
        if ring:cyl(g,'x',O,1.3*r,.026,DARK,n=12,cap='hi')
        cyl(g,'x',(.5*out,0,0),r,out+.022,m,b=min(out*.45,r*.16),n=12,cap='hi')
        if kind=='hex':
            cyl(g,'x',(out+.019,0,0),.5*r,.017,SLOT,n=6,smooth=False,offset=angle+.18,cap='hi')
        elif kind=='torx':
            path=[((.61 if j%2==0 else .32)*r*cos(tau*j/12+angle),(.61 if j%2==0 else .32)*r*sin(tau*j/12+angle)) for j in range(12)]
            profile(g,'x',path,out+.011,out+.024,SLOT,caps='hi')
        elif kind=='slot':
            with g.group(rot=(0,0,angle)):
                box(g,(out+.022,0,0),(.026,r*1.72,.34*r),SLOT)
        elif kind=='cross':
            for j in (0,90):
                with g.group(rot=(0,0,angle+j)):box(g,(out+.023,0,0),(.027,r*1.32,.30*r),SLOT)

def scallop(g,axis,c,r,h,m,tooth=.055,n=18,offset=0):
    if g.low:
        cyl(g,axis,c,r,h,m,n=12);return
    sides=[]
    for i in range(n):
        for k,rho in ((.05,r-tooth),(.22,r),(.78,r),(.95,r-tooth)):
            t=(i+k)*tau/n+offset;sides.append((rho*cos(t),rho*sin(t)))
    with g.group(at=c):profile(g,axis,sides,-h*.5,h*.5,m,caps=False)
    cyl(g,axis,c,r-tooth*.65,h+.022,m,n=n*2)

def knurl(g,axis,c,r,h,m=GUN,n=16,b=.05):
    cyl(g,axis,c,r-.02,h,m,b=b,n=n*2)
    if not g.low:scallop(g,axis,c,r+.027,h*.74,m.tint(.96),n=n,tooth=.058)

def rail(g,x0,x1,z,m=GUN,w=2.2,pitch=1.04):
    # exposed upper spine
    span=x1-x0
    prof=[(-w*.35,0),(w*.35,0),(w*.35,.19),(w*.50,.38),(-w*.50,.38),(-w*.35,.19)]
    with g.group(at=(0,0,z)):
        profile(g,'x',prof,x0,x1,m)
        n=max(1,int(round(span/pitch)));step=span/n
        if g.low:
            for i in range(n):
                box(g,(x0+(i+.5)*step,0,.502),(step*.59,w,.26),m)
            return
        for i in range(n):
            x=x0+(i+.5)*step
            p=[(-.5*w,.355),(.5*w,.355),(.5*w,.49),(.41*w,.68),(-.41*w,.68),(-.5*w,.49)]
            profile(g,'x',p,x-step*.276,x+step*.276,m)
            if i<n-1:box(g,(x+step*.5,0,.378),(step*.4,w*.83,.025),m.tint(.73))

def rail_mount(g,x,z,len_x,width=3.98,side=-1,label=False):
    # Rail saddle and QD throw lever
    x0=x-len_x*.5;x1=x+len_x*.5
    with g.group(at=(x,0,z)):
        shape=[(-1.6,0),(1.6,0),(width*.5,.34),(width*.5,.78),(1.77,.97),(-1.77,.97),(-width*.5,.76),(-width*.5,.4)]
        profile(g,'x',shape,-len_x*.5,len_x*.5,BLACK,b=.073)
        if not g.low:
            for d in (-1,1):
                y=d*width*.5
                box(g,(0,y,.396),(len_x*.92,.29,.67),GUN,b=.066,axis='y')
                screw(g,mul(Y,d),(len_x*.31,y+d*.14,.38),r=.268,m=STEEL,kind='torx')
                screw(g,mul(Y,d),(-len_x*.31,y+d*.14,.38),r=.268,m=STEEL,kind='torx')
            y=side*(width*.5+.35)
            cyl(g,'y',(-len_x*.26,y,.54),.45,.31,DARK,n=14,b=.053)
            box(g,(-len_x*.072,y+.22*side,.59),(len_x*.47,.39,.45),GUN,b=.055,axis='y')
            box(g,(len_x*.134,y+.28*side,.59),(len_x*.20,.52,.65),DULL,b=.073,axis='y')
            for j in range(4):box(g,(len_x*.134+(j-1.5)*.24,y+.552*side,.59),(.083,.048,.42),DARK)
            screw(g,mul(Y,side),(-len_x*.26,y+side*.4,.54),r=.25,m=IRON,kind='slot',angle=-24)
            if label:mark(g,'uid',(0,-width*.5-.174,.39),len_x*.27,.365)
            
def reflex(g,x=2.,z=8.,paint=KHAKI,compact=False):
    # Kestrel / Atlas field optic. x is the rear aperture plane.
    h=paint
    with g.group(at=(x,0,z)):
        rail_mount(g,3.54,-5.58,8.52,width=4.62,label=True)
        box(g,(3.47,0,-4.43),(8.64,5.02,.58),DARK,b=.09)
        side=[(-.74,-4.25),(7.81,-4.25),(8.64,-3.53),(8.64,-2.61),(7.86,-2.14),(5.43,-2.14),(4.52,-2.15),(-.48,-2.15),(-.86,-2.71)]
        profile(g,'y',side,-2.54,2.54,h.tint(.88),b=.14,r=.17,steps=2)
        box(g,(2.75,0,-2.41),(5.75,5.32,.79),BLACK,b=.12)
        # Outer fiber-reinforced shroud around the smaller emitter window
        def arch(w,bot,top,t):
            return rect(w,top-bot,y=(bot+top)*.5,r=(.53,.53,t,t),steps=1 if g.low else 5)
        Hood=arch(6.39,-3.72,2.98,1.53)
        inner=arch(5.82,-3.42,2.665,1.26)
        if g.low:
            bands(g,'x',O,[(-.19,Hood,h),(4.98,Hood,h),(4.98,inner,BLACK),(-.19,inner,h)])
        else:
            bb=arch(6.25,-3.65,2.91,1.46);ib=arch(5.96,-3.49,2.73,1.32)
            bands(g,'x',O,[(-.26,bb,h.tint(1.14)),(-.18,Hood,h),(4.84,Hood,h.tint(1.1)),(4.92,bb,h),(4.92,ib,h.tint(.85)),(4.84,inner,h.tint(.65)),(-.18,inner,h.tint(.87)),(-.26,ib,h)])
        # Black recess with thin anti-reflective blue-green lip
        frame(g,'x',(2.40,0,.03),5.58,4.98,4.7,(1.13,1.13,1.49,1.49),.42,BLACK,DARK,b=.066,steps=5)
        frame(g,'x',(.63,0,.03),4.87,4.28,.97,(.77,.77,1.04,1.04),.19,GUN,BLACK,b=.024,steps=4)
        if g.low:
            box(g,(-.848,0,-3.234),(.39,4.63,1.58),BLACK)
            mark(g,'optic',(-1.064,0,-3.234),2.477,.481,'back')
            box(g,(1.725,-3.326,-1.498),(3.69,.29,1.62),DARK)
            cyl(g,'y',(7.05,-.10,-3.256),1.396,5.79,h,n=12)
            cyl(g,'y',(7.05,-3.47,-3.256),1.28,1.05,BLACK,n=12)
            return
        frame(g,'x',(2.42,0,.035),4.65,4.05,.59,(.62,.62,.97,.97),.133,GLASS,GLASS,b=.02,steps=4)
        frame(g,'x',(4.49,0,.035),4.74,4.12,.44,(.68,.68,1.01,1.01),.122,DARK,DARK,b=.025,steps=4)
        # Reinforcement feet, recessed bolts, vent at front
        for s in (-1,1):
            box(g,(2.39,3.043*s,-2.02),(5.16,.33,2.8),h,b=.063,r=.26,axis='y',steps=2)
            for x1 in (.54,4.17):
                cyl(g,'y',(x1,s*3.22,-2.91),.45,.078,h.tint(.81),b=.026,n=16)
                screw(g,mul(Y,s),(x1,s*3.257,-2.91),r=.345,m=STEEL,kind='torx',out=.068,angle=x1*4.12)
            for j in range(4):
                box(g,(3.14+j*.367,s*3.212,-.09),(.18,.059,.76),h.tint(.71),b=.02,r=.079,axis='y',steps=2)
            box(g,(5.1,s*2.35,-3.7),(.74,.58,.43),GUN,b=.044)
        # User-facing bezel, laser etched model plate and witness stripe
        box(g,(-.824,0,-3.25),(.26,4.67,1.55),BLACK,b=.084,axis='x',r=.17)
        box(g,(-.962,0,-3.23),(.11,3.37,1.13),DARK,b=.042,axis='x',r=.16)
        mark(g,'optic',(-1.025,0,-3.15),2.453,.447,'back',m=WHITE.tint(.675))
        box(g,(-1.029,.12,-3.58),(.019,1.63,.036),DULL)
        for s in (-1,1):
            screw(g,NX,(-.969,1.983*s,-3.26),r=.224,m=STEEL,kind='torx',out=.051,angle=s*.457)
            box(g,(-.371,s*2.586,-2.64),(.32,.23,.54),h.tint(.81),b=.035,r=.11,axis='x')
        for s in (-1,1):
            box(g,(-.27,s*1.115,2.828),(.027,.42,.056),STEEL)
        mark(g,'optic2',(2.04,-3.216,1.05),3.38,.503)
        # Overmolded side switch plate
        box(g,(1.725,-3.268,-1.498),(3.69,.29,1.62),DARK,b=.1,r=.27,axis='y')
        for j,k in enumerate([2,1,0]):
            xx=.635+j*1.09
            box(g,(xx,-3.483,-1.488),(.95,.276,1.12),RUBBER,b=.057,r=.16,axis='y')
            mark(g,'btn'+str(k),(xx,-3.634,-1.48),.698,.697)
        for j in range(2):
            z1=-1.52+j*1.95
            cyl(g,'y',(1.25,3.204,z1),.66,.196,h.tint(.78),b=.04,n=18)
            screw(g,Y,(1.25,3.32,z1),r=.51,m=STEEL,kind='slot',out=.13,angle=11+j*67)
        # Battery tube and knurled cap at front
        cyl(g,'y',(7.05,-.10,-3.256),1.44,5.79,h,b=.144,n=25)
        cyl(g,'y',(7.05,-3.035,-3.256),1.28,.19,DARK,n=24)
        knurl(g,'y',(7.05,-3.48,-3.256),1.311,.81,GUN,n=18,b=.083)
        cyl(g,'y',(7.05,-3.91,-3.256),1.04,.112,BLACK,b=.041,n=22)
        box(g,(7.05,-3.978,-3.256),(1.58,.04,.281),SLOT,b=.018)
        hose(g,[(7.63,-3.647,-2.104),(8.5,-3.736,-2.464),(8.829,-3.335,-3.634),(8.45,-2.754,-3.92),(7.5,-2.17,-4.13)],.071,RUBBER,n=7,steps=3)
        mark(g,'serial2',(2.33,0,3.003),2.586,.36,'top',rot=90)
        box(g,(-.101,0,-4.783),(.19,1.1,.148),GUN,b=.03)

def micro_reflex(g,z=7.,x=3):
    with g.group(at=(x,0,z)):
        rail_mount(g,2.11,-4.59,6.53,4.28)
        profile(g,'x',[(-2.01,-3.83),(2.01,-3.83),(1.63,-3.07),(1.39,-1.95),(-1.39,-1.95),(-1.63,-3.07)],-.51,4.67,BLACK,b=.116)
        tube(g,'x',(2.32,0,0),2.48,1.78,4.48,GUN,b=.096,n=36,inside=BLACK)
        tube(g,'x',(.21,0,0),2.407,1.79,.65,BLACK,b=.061,n=36,inside=DARK)
        tube(g,'x',(4.33,0,0),2.317,1.742,.82,BLACK,b=.051,n=32,inside=GLASS)
        if g.low:return
        tube(g,'x',(.24,0,0),1.801,1.67,.33,GLASS,b=.027,n=36)
        tube(g,'x',(.034,0,0),2.223,2.105,.305,BROWN,b=.026,n=36)
        tube(g,'x',(1.86,0,0),2.574,2.46,2.07,DULL,b=.032,n=34)
        for j in range(8):
            with g.group(rot=(0,0,j*45)):
                box(g,(1.88,0,2.519),(1.48,.239,.189),GUN,b=.034)
        cyl(g,'y',(2.13,-2.543,-.29),1.26,1.04,BLACK,b=.077,n=24)
        knurl(g,'y',(2.13,-3.396,-.29),1.21,.88,GUN,n=20)
        screw(g,NY,(2.13,-3.85,-.29),r=.79,m=BLACK,kind='slot',out=.163,angle=13)
        cyl(g,'z',(2.11,0,2.702),.93,.84,DARK,b=.074,n=22)
        knurl(g,'z',(2.11,0,3.165),.88,.476,GUN,n=14)
        cyl(g,'y',(2.13,2.737,-.1),.92,.87,DARK,b=.077,n=19)
        knurl(g,'y',(2.13,3.199,-.1),.84,.49,GUN,n=14)
        mark(g,'glass',(-.532,0,-3.158),2.11,.746,'back')
        for s in (-1,1):
            screw(g,NX,(-.528,s*1.362,-3.394),r=.164,m=STEEL)
        box(g,(-.128,0,2.274),(.043,.115,.15),LIME)

def module(g,x=39.,z=2.27,y=.53,h=BROWN):
    # External illuminator case. Breaks up the long line of the upper.
    with g.group(at=(x,y,z)):
        box(g,(0,0,.35),(10.2,3.39,.69),BLACK,b=.128)
        body=[(-2.53,.42),(2.68,.42),(2.95,.96),(2.95,2.28),(2.47,2.67),(-.46,2.67),(-1,2.16),(-2.36,2.16),(-2.86,1.79),(-2.86,.79)]
        profile(g,'x',body,-5.1,5.68,h,b=.122)
        for yy,r in ((-1.48,1.037),(1.35,1.36)):
            cyl(g,'x',(3.67,yy,1.59),r,5.606,h,b=.084,n=16)
            cyl(g,'x',(6.28,yy,1.59),r*1.038,1.19,BLACK,b=.069,n=16)
            cyl(g,'x',(6.895,yy,1.59),r*.796,.132,GLASS,b=.043,n=16)
        if g.low:return
        for j in range(3):
            xx=-3.6+j*1.38
            box(g,(xx,-2.84,1.31),(.57,.21,1.04),h.tint(.91),b=.053)
            screw(g,NY,(xx,-2.951,1.31),r=.169,m=BLACK,kind='hex')
        box(g,(-1.6,1.157,2.721),(5.8,2.36,.137),h.tint(.81),b=.051)
        mark(g,'danger',(-1.646,1.136,2.807),4.984,2.073,'top',rot=90)
        mark(g,'ir',(-5.123,1.184,1.509),2.01,.8,'back')
        knurl(g,'x',(-5.41,-1.27,1.302),.82,.755,BLACK,n=14)
        cyl(g,'x',(-5.844,-1.27,1.302),.49,.18,RUBBER,b=.061,n=16)
        knurl(g,'z',(2.318,.95,2.961),.86,.646,DULL,n=14)
        screw(g,Z,(2.318,.95,3.297),r=.558,m=GUN,kind='slot',angle=17,out=.076)
        for x1 in (-3.38,-1.04):
            cyl(g,'z',(x1,-1.634,2.324),.636,.397,DARK,b=.076,n=16)
            screw(g,Z,(x1,-1.634,2.514),r=.476,m=GUN,kind='slot',angle=63*x1,out=.129)
        hose(g,[(-5.9,-1.27,1.33),(-7.52,-1.27,1.11),(-8.14,-1.951,.57),(-7.89,-2.51,-.47),(-6.07,-2.74,-1.206),(-4.42,-2.59,-1.58)],.114,RUBBER,n=7,steps=3)
        for yy,r in ((-1.48,1.037),(1.35,1.36)):
            tube(g,'x',(4.98,yy,1.59),r*1.055,r*.966,.42,DULL,b=.032,n=18)
            cyl(g,'x',(6.951,yy,1.59),r*.414,.083,GLASS.tint(1.64),b=.019,n=14)

def short_barrel(g,start=44,end=56,wide=.99,m=GUN):
    cyl(g,'x',((start+end-3.63)*.5,0,0),wide,end-3.63-start,m,b=.075,n=18)
    cyl(g,'x',(start+1.94,0,0),wide*1.175,1.12,BLACK,b=.074,n=18)
    cyl(g,'x',(end-5.31,0,0),wide*1.272,1.19,STEEL,b=.046,n=6,smooth=False,offset=pi/6)
    tube(g,'x',(end-2.485,0,0),wide*1.32,wide*.667,4.97,BLACK,b=.07,n=20,inside=SLOT)
    cyl(g,'x',(end-2.81,0,0),wide*.83,.19,SLOT,n=12)
    if g.low:return
    for j in range(6):
        with g.group(rot=(0,0,j*60)):
            box(g,(end-1.74,0,1.308*wide),(2.26,.563,.053),SLOT,r=.274,axis='z',steps=2)
    for x in (end-3.93,end-4.413):
        tube(g,'x',(x,0,0),wide*1.375,wide*1.277,.21,m,b=.032,n=20)

def suppressor(g,start,end,rad=1.965,m=BLACK,core=GUN):
    cyl(g,'x',(start+1.21,0,0),rad*.873,2.42,core,n=12,b=.096,smooth=False)
    tube(g,'x',((end+start)*.5+.837,0,0),rad,rad*.34,end-start-1.674,m,n=32,b=.107,inside=SLOT)
    cyl(g,'x',(end-1.8,0,0),rad*.54,.2,SLOT,n=12)
    if g.low:return
    for j in range(3):
        cyl(g,'x',(start+2.036+j*.439,0,0),rad+.067,.214,core,b=.035,n=24)
    tube(g,'x',(end-.367,0,0),rad+.068,rad-.08,.37,core,n=32,b=.053)
    for j in range(8):
        with g.group(rot=(0,0,j*45)):
            box(g,(start+4.282,0,rad-.006),(1.712,.379,.068),DARK,b=.024,axis='z',r=.166,steps=2)

def folded(g,x,z,m=BLACK):
    with g.group(at=(x,0,z)):
        box(g,(0,0,.361),(4.57,2.995,.739),m,b=.08)
        cyl(g,'y',(1.69,0,.923),.659,3.41,m,n=14,b=.071)
        box(g,(-.845,0,.998),(3.93,2.035,.74),DULL,b=.131)
        if g.low:return
        for s in (-1,1):
            screw(g,mul(Y,s),(1.69,s*1.715,.921),r=.415,m=GUN,kind='hex')
            box(g,(-.58,s*1.143,1.337),(3.647,.36,.83),GUN,b=.082,axis='y',r=.23)
            for j in range(4):
                box(g,(-1.81+j*.419,s*1.326,1.35),(.198,.041,.44),BLACK)
        cyl(g,'z',(-2.039,0,1.372),.63,.205,BLACK,n=16,b=.042)
        screw(g,Z,(-2.039,0,1.48),r=.38,m=STEEL,kind='slot',angle=80)

def loop(g,p,rot=O,w=3.35,h=1.69,r=.185,m=GUN):
    with g.group(at=p,rot=rot):
        frame(g,'z',O,w,h,r*1.8,min(h*.47,w*.37),r*1.723,m,b=.049,steps=3)

def magazine_edge(g,p,angle,a,b):
    # A shallow stamped crown with a warm glint in the inset. Only the
    # exposed finish is visible during the exchange.
    if g.low:return
    with g.group(at=p,rot=(angle,0,0)):
        box(g,(0,0,.086),(.976*a,.965*b,.257),BLACK,b=.092,r=.217,steps=2)
        box(g,(0,0,.231),(.932*a,.831*b,.126),SLOT,b=.041,r=.24)
        for side in (-1,1):
            box(g,(-.119*a,.404*b*side,.289),(.681*a,.092*b,.284),STEEL,b=.033,r=.086)
            box(g,(.317*a,.347*b*side,.245),(.139*a,.173*b,.183),DULL,b=.066,r=.096)
        # Recessed brass-colored band framed by dark molded shoulders.
        h=b*.154
        cyl(g,'x',(-.132*a,-.089*b,.228),h,.549*a,BRASS.tint(.917),b=.028,n=12)
        cyl(g,'x',(-.361*a,-.089*b,.23),h+.024,.049*a,BRASS.tint(.692),b=.021,n=12)
        cyl(g,'x',(.213*a,-.089*b,.228),h*.859,.226*a,BRASS.tint(.752),b=.071,n=12)
        for k in range(2):
            box(g,(-.342*a+k*.277*a,.271*b,.292),(.211*a,.097*b,.067),GUN,b=.019)
