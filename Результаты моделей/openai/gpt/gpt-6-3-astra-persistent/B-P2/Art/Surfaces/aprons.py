"""Lay lanes, quays, freight courts and vehicle stands out in site coordinates.
R and G describe tarmac and concrete respectively. B and A hold white and
yellow traffic paint. All four layers deform with the simulated ground.
"""
from pathlib import Path
import math
import random as R
from PIL import Image,ImageDraw,ImageFont,ImageChops
root=Path(__file__).absolute().parents[2]
R.seed(8102)
step=3
size=1365
total=size*step
parking=Image.new("RGBA",(4096,4096),(0,0,0,0))
heavy=ImageFont.truetype(str(root/'Content/Fonts/BarlowCondensed-Bold.ttf'),370)
units=[]
def uv(x,y):
    return int(.5*total+px*x+.5), int(.5*total+px*y+.5)
def begin(name,cm):
    global C,N,A,W,Y,px,cn
    cn=cm
    px=step/cm
    C=[Image.new('L',(total,total))for _ in range(4)]
    A,N,W,Y=[ImageDraw.Draw(mask) for mask in C]
    units.append(name)
def finish():
    i=len(units)-1
    # Compact tyre scrubs and a few patch repairs, only over existing tarmac
    # or cast concrete. The proximity shader provides aggregate and flaking.
    for j in range(2):
        grime=Image.new('L',(total,total),255)
        d=ImageDraw.Draw(grime)
        for k in range(16):
            u,v=R.randrange(-4960,4990),R.randrange(-4330,4202)
            for x in [u-78,u+78]:
                mark(d,[(x,v),(x+31,v+659)],R.randrange(18,33),R.randrange(167,219))
        for k in range(284):
            x,y=R.randrange(-5800,5800),R.randrange(-5600,5570)
            a,b=R.random()*55+8,R.random()*63+6
            d.ellipse((uv(x-a,y-b),uv(x+a,y+b)),R.randrange(120,224))
        if j==1:
            for x in range(-19,20):
                mark(d,[(x*451,-8100),(x*451,8100)],6,150)
                for y in range(-22,23):
                    mark(d,[(x*451,y*370),((x+1)*451,y*370)],6,147)
                    if R.random()>.54:
                        rect(d,x*451+6,y*370+6,(x+1)*451-6,(y+1)*370-6,R.randrange(212,249))
        C[j]=ImageChops.multiply(C[j],grime)
    q=Image.merge("RGBA",[c.resize((size,size),Image.Resampling.LANCZOS) for c in C])
    parking.paste(q,((i%3)*size,(i//3)*size))
    ix=(i%3-1)*size
    iy=(i//3-1)*size
    units[i]="    {EPort::%s, %.4ff, %d, %d},"%(units[i],cn,ix,iy)
def rect(d,x0,y0,x1,y1,v=255):
    d.rectangle((uv(min(x0,x1),min(y0,y1)),uv(max(x0,x1),max(y0,y1))),v)
def mark(d,pts,w=15,v=255):
    d.line([uv(x,y) for x,y in pts],v,width=max(1,int(.5+px*w)),joint='curve')
def ring(d,x,y,r,w=15,v=255):
    d.ellipse((uv(x-r,y-r),uv(x+r,y+r)),outline=v,width=max(1,int(.5+px*w)))
def badge(d,x,y,r,s,w=12,v=255):
    mark(d,[(x-r,y-s),(x-r,y+s),(x+r,y+s),(x+r,y-s),(x-r,y-s)],w,v)
def number(img,x,y,s,width,height,direction=0,v=255):
    box=heavy.getbbox(s)
    tmp=Image.new('L',(box[2]-box[0],box[3]-box[1]))
    ImageDraw.Draw(tmp).text((-box[0],-box[1]),s,fill=v,font=heavy)
    tmp=tmp.resize((round(width*px),round(height*px)),Image.Resampling.LANCZOS)
    if direction:tmp=tmp.rotate(direction,expand=True)
    u,k=uv(x,y)
    C[img].paste(v,(u-tmp.width//2,k-tmp.height//2,u-tmp.width//2+tmp.width,k-tmp.height//2+tmp.height),tmp)
def hatch(d,x,y,rx,ry,dist=157,w=19):
    badge(d,x,y,rx,ry,13)
    for k in range(dist,(rx+ry)*2,dist):
        t0=max(0,k-2*ry)
        t1=min(2*rx,k)
        mark(d,[(x-rx+t0,y+ry+t0-k),(x-rx+t1,y+ry+t1-k)],w)
def arrow(d,x,y,angle=0,s=1.):
    c=math.cos(math.radians(angle))*s
    a=math.sin(math.radians(angle))*s
    pts=[(-192,-20),(29,-20),(29,-61),(190,0),(29,61),(29,20),(-192,20)]
    d.polygon([uv(x+c*i-a*j,y+a*i+c*j) for i,j in pts],fill=255)
def crossings(x,span):
    for y in range(-span,span+1,88):
        rect(W,x-117,y-23,x+117,y+23,217)
def pads(x,y,r):
    ring(W,x,y,r,23)
    ring(Y,x,y,r-132,19)
    for i in [-1,1]:
        mark(W,[(x-248,y+136*i),(x+248,y+136*i)],83)
    mark(W,[(x,y-144),(x,y+144)],86)
def quay(x,y):
    rect(N,x-1151,-y,x,y,195)
    rect(A,x-1151,-y,x,y,0)
    for side in (-1,1):
        mark(Y,[(x-86,side*512),(x-86,side*(y-115))],22)
        for j in range(541,y-114,107):
            mark(Y,[(x-86,j*side),(x-167,(j+63)*side)],24)
def streets(start,end,count):
    for side in (-1,1):
        rect(N,start,side*587,end,side*954,163)
        rect(A,start,side*338,end,side*582,156)
        mark(W,[(start,side*337),(end,side*337)],12,177)
        for k in range(count):
            u=start+840+k*1770
            for x in [u-385,u+385]:
                mark(W,[(x,side*356),(x,side*500)],13)
            rect(N,u-714,side*823,u+705,side*2112,121)
            if k!=count-1:
                rect(N,u+670,side*793,u+1063,side*2620,179)
                mark(Y,[(u+545,side*361),(u+1150,side*361)],12,165)
            if k%2:
                rect(N,u-636,side*2999,u+603,side*4030,173)
        rect(A,start,side*2275,end+40,side*2915,165)
        for k in range(26):
            x=R.randint(start,end)
            mark(A,[(x,side*2286),(x+R.randrange(-100,150),side*2872)],R.randint(25,142),R.randrange(131,192))
        for y in [side*2424,side*2747]:
            mark(A,[(start,y),(end+40,y)],37,219)
        for x in [start,end]:
            rect(A,x-214,side*342,x+45,side*2680,166)
    crossings(start+70,352)
# Porto Alba. Departures, the coach stop, the drop-off lane, freight and taxi zones.
begin('Ferry',12)
streets(-5250,-1710,2)
rect(N,-283,-5793,6734,4541,165)
rect(N,-1596,725,993,3684,175)
rect(N,-1610,-810,-182,-3309,186)
rect(N,-1726,4092,4927,5213,189)
rect(N,-5700,4652,-1305,5364,168)
rect(N,-5323,-3867,1463,-6215,159)
for y in [1715,3326]:
    rect(A,-1730,y-412,-748,y+412,182)
rect(A,-1456,365,-758,4090,211)
rect(A,-1835,3681,4895,4053,187)
rect(A,-1672,-3995,5412,-2229,171)
rect(A,12,-2103,4999,-913,217)
for x in [390,4929]:
    rect(A,x-362,-3667,x+362,112,208)
for x in [1510,2990,4470]:
    for k in [-3029,-3562]:
        hatch(Y,x-529,k,101,220,126,19)
        badge(W,x,k,403,220,17)
    number(2,x,-2536,str((x-30)//1480).zfill(2),158,215)
for x in [598,1899,3194,4520]:
    badge(Y,x,-4622,470,299,14,195)
for x in range(-4800,530,688):
    badge(Y,x,-5434,313,554,14,186)
for x in range(845,4600,1169):
    mark(W,[(x,-2249),(x+519,-2249)],12,183)
for y in [1510,2921]:
    badge(Y,-1117,y,166,632,22)
number(3,-1117,1418,"BUS",221,451)
number(3,-351,2628,"TAXI",252,545,180)
rect(A,-1768,-432,6532,432,201)
rect(N,-1768,-432,6532,432,0)
# Terminal owns the crossing and signage beneath the canopy.
for s in [-1,1]:
    for a,b in [(-1765,438),(4303,6463)]:
        mark(W,[(a,s*309),(b,s*309)],15,223)
        for i in range(a,b-236,513):
            mark(W,[(i,0),(i+234,0)],14,200)
    for x in [-1250,4730,6100]:
        arrow(W,x,s*159,0 if s==1 else 180,.93)
    mark(Y,[(4307,s*456),(6531,s*456)],14)
    hatch(Y,5560,s*1076,484,159)
    for x in range(1814,4623,693):
        badge(W,x,s*1544,314,178,15,209)
number(2,-563,147,"01",206,253,-90)
number(2,5364,147,"01",206,253,-90)
crossings(17,352)
quay(6620,6203)
rect(A,5450,-401,6607,401,214)
rect(N,5450,-401,6607,401,0)
for y in (-1862,-1295,2426,3150):
    mark(Y,[(5345,y),(6558,y)],21)
finish()
# Naval yard
begin('Arsenal',10)
rect(N,-4792,-5353,5231,5687,181)
rect(A,-5212,-522,5140,504,188)
rect(N,-5212,-522,5140,504,0)
for side in [-1,1]:
    mark(W,[(-4753,side*390),(4933,side*390)],18)
    mark(Y,[(-4610,side*423),(-2519,side*423)],15)
    for x in range(-4523,4900,653):
        mark(W,[(x,4),(x+349,4)],17)
    for x in [-3808,-1298,2149]:
        arrow(W,x,side*203,0 if side==1 else 180)
for j in range(4):
    y=1176+1024*j
    badge(Y,1514,y+111,1340,316,15)
    for x in range(201,2686,652):
        mark(Y,[(x,y-202),(x,y+435)],12)
    number(2,-181,y+127,"B"+str(j+1),261,235,-90)
    mark(W,[(2987,y-325),(2987,y+176)],16)
for x,y,a,b in [(525,-1777,1428,357),(919,-3754,719,367),(-33,-4845,1058,204)]:
    badge(Y,x,y,a,b,18)
badge(Y,-3100,-3550,1550,1519,18)
rect(A,-4587,-1944,-1657,-498,198)
rect(N,-4587,-1944,-1657,-498,0)
hatch(Y,-3005,-1822,1258,178)
for x in [-3850,-2450]:
    arrow(W,x,-1162,90)
for x,y in [(3839,2353),(3794,-1903)]:
    badge(Y,x,y,948,854,21)
    for j in [-1,1]:
        hatch(Y,x+j*757,y,151,836)
rect(A,-4277,2268,-529,4504,137)
hatch(Y,-3627,789,623,138)
quay(4990,5230)
finish()
# Refinery and containment
begin('Refinery',10)
rect(N,-4828,-5451,5035,5661,177)
rect(A,-4867,-678,4828,723,208)
rect(N,-4867,-678,4828,723,0)
for s in [-1,1]:
    mark(W,[(-4838,s*395),(4285,s*395)],16)
    mark(Y,[(-4838,s*644),(2117,s*644)],14)
    for x in [-3986,-754,1422,3688]:
        arrow(W,x,205*s,0 if s==1 else 180)
    for x in range(-4408,4041,623):
        mark(W,[(x,-5),(x+239,-5)],14)
for i in range(2):
    for j in range(3):
        x=-3765+2308*j
        y=1958+2547*i
        ring(Y,x,y,894,22)
        ring(W,x,y,873,13,181)
        number(3,x,y-984,"T"+str(i*3+j+1).zfill(2),305,184)
    rect(A,-4800,2781,1718,3284,143)
for x,y in [(-3851,-1730),(-3837,-3640),(-2083,-1680),(-1841,-3892)]:
    badge(Y,x,y,548,558,23)
    mark(Y,[(x-446,y-586),(x-596,y-442)],16)
hatch(Y,-698,-2974,228,1277)
badge(W,1916,-3590,316,1799,17)
for y in [-3131,-4211,-1225]:
    mark(W,[(1600,y),(2230,y)],19)
mark(Y,[(2457,886),(2470,-2822),(4140,-2795)],19)
for y in [-3420,-4711]:
    badge(Y,3497,y,843,205,13)
hatch(Y,3280,3793,217,831)
quay(4990,5230)
finish()
# Fort Iris. Two security perimeters and a landing circle.
begin('Citadel',8)
rect(N,-4170,-3820,4120,3855,192)
rect(A,-4216,-538,4259,537,205)
rect(N,-4216,-538,4259,537,0)
for s in [-1,1]:
    mark(W,[(-4110,s*411),(4110,s*411)],13)
    mark(Y,[(3917,s*884),(2266,s*884)],15)
    for x in [-3485,3423]:
        mark(W,[(x,s*11),(x,s*371)],31)
        hatch(Y,x-546,s*719,215,257)
    for x in [-2125,2202]:
        arrow(W,x,s*222,0 if s==1 else 180)
for x in range(-3750,3711,576):
    mark(W,[(x,0),(x+263,0)],14)
for x,y in [(2981,3150),(-2407,-2916),(-2461,-3258)]:
    badge(Y,x,y,733,156,15)
badge(Y,987,2701,587,582)
rect(A,1458,-3313,3701,-1132,173)
rect(N,1458,-3313,3701,-1132,0)
pads(2543,-2248,929)
badge(W,-1437,-1652,239,461)
number(2,-1437,-2263,"P",167,185)
for x in [-906,1546]:
    crossings(x,352)
finish()
# Two lively streets and a marina
for n,coastal in [('Marina',True),('Town',False)]:
    begin(n,12 if coastal else 11)
    start=-5000 if coastal else -6500
    count=5 if coastal else 7
    end=start+count*1770
    streets(start,end,count)
    for x in [start+3270,end-884]:
        crossings(x,265)
    if coastal:
        rect(N,3678,-6611,5100,6848,212)
        quay(5055,6633)
        for j in (-1,1):
            mark(W,[(4054,j*750),(4054,j*6586)],16)
            for y in range(923,6100,747):
                mark(W,[(4110,j*y),(4709,j*y)],14)
    else:
        rect(N,end,-1176,end+637,1131,159)
    finish()
begin('Hospital',5)
rect(N,-2041,-1837,2730,1827,211)
rect(A,1573,-1790,2716,1752,217)
rect(N,1573,-1790,2716,1752,0)
for y in [-1189,561,1294]:
    badge(W,2310,y,306,265,14)
mark(Y,[(1661,-1715),(1661,1664)],15)
number(3,1880,-130,'SOS',293,202,-90)
hatch(Y,2255,-226,341,212)
crossings(2881,362)
finish()
begin('Relay',5.5)
rect(N,-2684,-2128,2677,2207,145)
for x,y in [(-2231,-1354),(-1291,-1458),(-323,-1395)]:
    ring(Y,x,y,409,14)
ring(W,886,1443,721,21)
ring(Y,886,1443,668,13)
for y in [-375,382]:
    mark(W,[(-2636,y),(2581,y)],14)
badge(Y,1816,-1443,486,482)
hatch(Y,1877,554,232,133)
finish()
begin('Lighthouse',6)
rect(N,-2245,-922,2679,1355,138)
rect(N,405,-2518,2173,1218,171)
quay(2599,3067)
for y in [1113,-798]:
    mark(W,[(-2161,y),(1069,y)],13,146)
finish()
parking.save(root/'Art/Surfaces/Ready/Aprons_P.png',compress_level=4)
(root/'Art/Surfaces/Aprons.inl').write_text('// Generated by aprons.py\n'+'\n'.join(units)+'\n')

