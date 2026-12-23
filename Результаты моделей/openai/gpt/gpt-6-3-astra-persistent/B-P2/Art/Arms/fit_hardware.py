"""Fictional field accessories, exterior meshwork only.
All offsets are in the common coordinates of the existing game viewmodels.
"""
from hands import *
from bolt import binding,STONE,SHALE,BLUED,MOSS,CASE,FELT

SALT=M((135,129,111),.46,.62,'steel',.776,.217)
BLAST=M((74,69,62),.503,.591,'steel',.826,.318)
OIL=M((46,48,48),.437,.551,'steel',.776,.273)
SMOKE=M((52,53,52),.538,.427,'cast',.863,.226)
FLAT=M((38,39,39),.599,.084,'poly',.633,.131)
HOT=M((98,84,66),.478,.679,'steel',.868,.331)
WELD=M((107,103,91),.494,.647,'steel',.887,.383)
WIRE=M((103,96,79),.827,.037,'cord',.893,.097)
ORANGE=M((198,114,42),.577,.14,'paint',.544,.073)
MUTE=M((86,91,78),.61,.28,'paint',.794,.214)
VIOLET=M((32,39,56),.113,.643,None,.073,.01)
BLUE=M((44,87,104),.107,.694,None,.043,.013)
SAGE=M((37,67,65),.141,.713,None,.067,.017)
SAND=M((135,118,86),.571,.294,'paint',.787,.262)
GOLD=M((194,166,96),.493,.51,'steel',.51,.131)

# Exterior silhouette, contact point and visible muzzle socket.
# A low-detail world shell uses the same local origin as its first-person component.
CAN={
    0:(50.831,68.931,2.127,SMOKE),
    1:(72.124,95.743,2.178,MUTE),
    2:(38.691,55.769,2.068,OIL),
    3:(16.712,31.367,1.746,BLACK),
    5:(62.137,85.641,2.272,BLAST),
    6:(54.117,76.873,2.462,CASE),
    7:(81.163,109.313,2.667,SHALE),
}

def stencil(g,key,x,r,w,h,ang=0.,color=.854,n=6):
    """Wrap a flat ID marking across the exterior of a rolled housing."""
    if g.low:return
    x0,y0,x1,y1=MARK[key]
    with g.group(rot=(0,0,ang)):
        for j in range(n):
            t=j/n;u=(j+1)/n
            a=(.5-t)*h/r;b=(.5-u)*h/r
            uv=[(x0,mix(y0,y1,t)),(x1,mix(y0,y1,t)),(x1,mix(y0,y1,u)),(x0,mix(y0,y1,u))]
            na=(0,-cos(a),sin(a));nb=(0,-cos(b),sin(b))
            ps=[(x+f*w/2,r*v[1],r*v[2]) for f,v in [(1,na),(-1,na),(-1,nb),(1,nb)]]
            g.face(ps,[na,na,nb,nb],WHITE.tint(color),uv)

def braid(g,start,end,r,kind):
    """Weathered insulating wrap, slightly uneven, with a turned hem."""
    primary=FELT if kind==1 else WIRE.tint(.714)
    web=MOSS._replace(tile='nylon',rough=.79,metal=.037) if kind==1 else TAPE.tint(.781)
    if g.low:
        cyl(g,'x',((start+end)*.5,0,0),r+.161,end-start,primary,n=18)
        for t in (.129,.881):
            cyl(g,'x',(mix(start,end,t),0,0),r+.271,1.19,web,n=18)
        return
    rng=random.Random(kind+31)
    length=end-start
    n=27
    rows=[];colors=[];tex=[]
    for j in range(34):
        t=j/33.
        x=mix(start,end,t)
        hem=1.-clamp(min(t,1.-t)*27.)
        row=[];sh=[];uvs=[]
        for i in range(n+1):
            a=tau*i/n
            r0=r+.179+rng.uniform(-.026,.026)+.023*sin(3.*a+1.23*t)+.019*sin(5.*a-13.43*t)
            r0+=.016*sin(11.*a+8.733*t)-.181*hem
            f=x+.091*sin(2.*a+2.724*t)
            if i<n:
                row.append((f,r0*cos(a),r0*sin(a)))
                sh.append(1.-hem*.246+rng.uniform(-.041,.051))
            uvs.append(uv(primary,(t-.5)*length*.769,(i/n-.5)*r*tau*.7))
        rows.append(row);colors.append(sh);tex.append(uvs)
    ribbon(g,rows,primary,shade=colors,tex=tex)
    for i,angle in enumerate([8.,-7.]):
        with g.group(rot=(0,0,angle)):
            h=r+.27
            box(g,((start+end)*.5,-h,.016),(length-.517,.136,.493),web,b=.063,r=.126,axis='y',steps=2)
            thread(g,[(start+.391,-h-.096,.021),(end-.393,-h-.096,.021)],STITCH.tint(.731),r=.033,step=.427)
    for j,t in enumerate((.129,.889)):
        pos=mix(start,end,t)
        with g.group(at=(pos,0,0),rot=((-4.,.0,12.) if j else (2.,.0,-6.))):
            h=r+.283
            ellipse(g,[(-.686,h-.159,h-.137,.816),(-.594,h+.037,h+.043),(.51,h+.067,h+.091),
                       (.697,h-.104,h-.067,.764)],web,n=26,wrinkle=.031,seed=kind*7+j,warp=.074,bias=2.004,uf=.614)
            box(g,(0,-h-.08,.03),(1.189,.416,1.174),web,b=.077)
            for k in (-1,1):
                box(g,(.0,-h-.297,k*.516),(1.426,.157,.211),SMOKE,b=.069)
            for k in (-1,1):
                box(g,(k*.636,-h-.301,0),(.163,.151,1.063),OIL,b=.067)
            for k in range(4):
                x=-.412+.294*k
                hose(g,[(x,-h-.161,-.47),(x+.076,-h-.184,-.719),
                        (x+rng.uniform(-.1,.12),-h-.115,-rng.uniform(.839,1.14))],.031,STITCH.tint(.76),n=4)
    for angle in (78.,-24.):
        with g.group(rot=(0,0,angle)):
            for j in range(4):
                row=(start+.517+j*.077,end-.717-j*.091)
                path=[]
                for i in range(14):
                    z=.541+.047*sin(i*1.71)+.164*j
                    path.append((mix(*row,i/13.),-sqrt((r+.19)**2-z*z)-.044*sin(i*.713),z))
                hose(g,path,.026,STITCH.tint(.647 if j%2 else .81),n=5)
    with g.group(rot=(0,0,38.)):
        box(g,((start+end)*.5,-r-.178,0),(5.191,.153,1.193),FLAT,b=.063,r=.212,axis='y',steps=2)
        mark(g,'fitCan',((start+end)*.5,-r-.267,.117),3.907,.549,m=WHITE.tint(.784))
        mark(g,'fitCanID',((start+end)*.5,-r-.267,-.316),3.907,.293,m=WHITE.tint(.64))

def shell_shape(g,kind):
    x,end,r,paint=CAN[kind]
    length=end-x
    core=HOT if kind in (3,5) else BLUED if kind in (0,7) else GUN
    shoulder=2.013 if kind==3 else 3.133
    hole=(.541,.639,.598,.633,.5,.647,1.161,.633)[kind]
    if g.low:
        cyl(g,'x',(shoulder*.5,0,0),r*.916,shoulder,OIL,n=16)
        cyl(g,'x',((length+shoulder-1.)*.5,0,0),r,length-shoulder-.37,paint,n=18)
        tube(g,'x',(length-.442,0,0),r*.943,hole,.884,core,n=18,inside=SLOT)
        if kind in (1,5):braid(g,4.71,length-2.37,r,kind)
        if kind==7:binding(g,6.69,length-3.84,r,7,17)
        if kind in (0,6):
            cyl(g,'x',(4.16,0,0),r+.082,.66,core,n=16)
            cyl(g,'x',(length-2.73,0,0),r+.043,.41,core,n=16)
        return
    # Dark lacquer at the rear edge, broad transition to a cast shell.
    c=shoulder
    shell=[(0.,0.),(.0,r*.78),(.11,r*.829),(.316,r*.911),(c-.116,r*.911),
           (c,r*.876),(c+.131,r*.876),(c+.471,r),(length-1.08,r),
           (length-.873,r-.097),(length-.72,r-.097),(length-.496,r-.157),
           (length-.496,.0)]
    lathe(g,'x',O,shell,paint,n=42,bands={0:DARK,1:core,2:OIL,3:OIL,4:STEEL,5:SLOT,6:core,
                                         7:paint,8:core,9:OIL,10:STEEL,11:SLOT})
    # Two distinct ring profiles. All visible muzzle recesses end in a dark cap.
    nose=[(length-.839,hole),(length-.839,r-.339),(length-.706,r-.13),(length-.479,r-.097),
          (length-.416,r-.151),(length-.327,r-.167),(length-.166,r-.311),(length-.166,hole+.367),
          (length-.056,hole+.241),(length,hole+.187),(length,hole+.077),(length-.113,hole)]
    lathe(g,'x',O,nose,OIL,n=42,closed=True,bands={1:core,2:BLAST,4:core,6:BLACK,7:core,8:IRON,10:STEEL,11:SLOT})
    cyl(g,'x',(length-.226,0,0),hole+.01,.048,SLOT,n=24)
    tube(g,'x',(length-.274,0,0),hole+.031,hole-.033,.068,DARK,b=.013,n=28)
    for j in range(8):
        with g.group(rot=(0,0,j*45)):
            box(g,(length-.154,0,(r+hole)*.5),(.037,.323,.431 if kind!=3 else .241),SLOT,b=.014,r=.12,axis='x',steps=2)
    if kind==6:
        # Broad chamfered flats give the Gannet a heavier silhouette.
        cyl(g,'x',((length+c)*.5,0,0),r+.147,length-c-2.19,paint,n=10,smooth=False,offset=pi/10,b=.169)
    # Alternating burnished and blackened friction ridges. An asymmetric
    # witness tab gives the quick-turn animation an easy-to-read contact.
    scallop(g,'x',(c*.49,0,0),r*.981,c*.626,core,tooth=.157,n=18 if kind!=3 else 12,offset=pi/18)
    tube(g,'x',(c*.192,0,0),r*.973,r*.855,.29,BLACK,b=.042,n=32)
    tube(g,'x',(c*.819,0,0),r*.967,r*.858,.267,STEEL,b=.033,n=32)
    for idx,ang in enumerate((0.,-23.,-48.,-71.,-93.,-117.,-141.,-161.,-178.,-203.,-224.,-244.,-268.,-284.,-311.,-338.)):
        with g.group(rot=(0,0,ang)):
            box(g,(c*.491,0,r*.961),(c*.46,.263,.114),SMOKE if idx else ORANGE,b=.036,r=.123,axis='z',steps=2)
    with g.group(rot=(0,0,63.)):
        box(g,(c*.613,0,r+.04),(c*.683,.973,.314),BLACK,b=.09,r=.197,steps=2)
        for k in range(4):
            box(g,(c*(.441+.122*k),0,r+.213),(.116,.747,.111),DULL,b=.041)
        screw(g,Z,(c*.344,0,r+.196),r=.153,m=STEEL,kind='hex',out=.031)
    if kind in (1,5):
        braid(g,4.703,length-2.338,r,kind)
    elif kind==7:
        binding(g,6.69,length-3.84,r,7,17)
        stencil(g,'fitLock',5.04,r+.024,2.339,.441,ang=32.,color=.883)
        stencil(g,'fitCan',length-2.337,r+.026,2.196,.333,ang=17.,color=.737)
    else:
        span=length-c-2.337
        angle=12. if kind!=6 else 18.
        if kind==6:
            # Contrasting insets run along separate faces.
            for j in range(10):
                with g.group(rot=(0,0,j*36.)):
                    box(g,((length+c)*.5,0,r+.016),(length-c-2.933,1.133,.118),DARK,b=.049,r=.341,steps=3)
                    for k in range(3):
                        box(g,(c+2.21+.769*k,0,r+.079),(.434,.741,.073),GUN,b=.034,r=.174,steps=2)
            with g.group(rot=(0,0,18.)):
                box(g,((length+c)*.5,-r-.076,.0),(6.067,.169,1.119),SMOKE,b=.047,r=.23,axis='y')
                mark(g,'fitCan',((length+c)*.5,-r-.174,.163),4.841,.636,m=WHITE.tint(.861))
                mark(g,'fitCanID',((length+c)*.5,-r-.174,-.37),5.276,.301,m=WHITE.tint(.7))
        else:
            # Grip textures differ on the short carbine and the compact sidearm.
            if kind==0:
                band=KHAKI.tint(.748)
                for k,xx in enumerate((c+1.094,length-3.094)):
                    tube(g,'x',(xx,0,0),r+.144,r-.07,.977,band,b=.062,n=40)
                    for j in range(12):
                        with g.group(rot=(0,0,j*30.)):
                            box(g,(xx,0,r+.153),(.717,.458,.097),BROWN,b=.027,r=.187,steps=2)
            if kind==3:
                tube(g,'x',(c+1.16,0,0),r+.063,r-.053,.923,HOT,b=.029,n=34)
                for j in range(12):
                    with g.group(rot=(0,0,j*30)):
                        box(g,(length-2.051,0,r+.021),(1.444,.294,.041),BLAST,b=.017,r=.144,steps=2)
            center=c+span*.49+.247
            stencil(g,'fitCan',center,r+.033,4.741,.647,ang=angle,color=.837)
            stencil(g,'fitCanID',center,r+.031,4.741,.318,ang=angle-17.5,color=.667)
            stencil(g,'fitCoast',center,r+.029,5.013,.32,ang=155.,color=.716)
            stencil(g,'fitLock',c+2.69,r+.029,2.177,.38,ang=78.,color=.713)
            for angle in (43.,116.,207.,248.):
                with g.group(rot=(0,0,angle)):
                    z=r+.016
                    box(g,(center,0,z),(6.791,.36,.076),OIL if kind!=2 else DARK,b=.032,r=.17,steps=2)
                    if kind==2:
                        for j in range(3):
                            box(g,(center,j*.29-.29,z+.034),(7.191,.153,.079),BLACK,b=.029,r=.067,steps=2)
    for i,xx in enumerate((c+.38,length-1.731,length-1.353)):
        tube(g,'x',(xx,0,0),r+.034,r-.083,.147,core if i==0 else BLAST,b=.027,n=36)
    for xx in (c+.636,length-2.019):
        tube(g,'x',(xx,0,0),r+.019,r-.057,.073,DARK,b=.018,n=36)
