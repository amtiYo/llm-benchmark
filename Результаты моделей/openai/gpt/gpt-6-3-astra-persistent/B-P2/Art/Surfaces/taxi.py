"""Make the pressure-washed runway, concrete taxiways and their markings.
One pixel is 8 cm. Unused rows above the northern shoulder hold runway numerals.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import math
import random as R
import numpy as np
root=Path(__file__).absolute().parents[2]
R.seed(8102)
scale=2
W,H=4096*scale,2048*scale
PX=scale/8
def uv(x,y):
    return int(.5*W+PX*x+.5), int(.5*H+PX*y+.5)
def rect(d,x0,y0,x1,y1,v=255):
    d.rectangle((uv(min(x0,x1),min(y0,y1)),uv(max(x0,x1),max(y0,y1))),v)
def mark(d,pts,w=15,v=255):
    d.line([uv(x,y) for x,y in pts],v,width=max(1,int(.5+PX*w)),joint='curve')
def ring(d,x,y,r,w,v=255):
    d.ellipse((uv(x-r,y-r),uv(x+r,y+r)),outline=v,width=max(1,int(.5+PX*w)))
def badge(d,x,y,r,w=12,v=255):
    mark(d,[(x-r,y-r),(x-r,y+r),(x+r,y+r),(x+r,y-r),(x-r,y-r)],w,v)
font=ImageFont.truetype(str(root/'Content/Fonts/BarlowCondensed-Bold.ttf'),370)
def text(canvas,x,y,s,width,height,direction=0,v=255):
    bounds=font.getbbox(s)
    tmp=Image.new('L',(bounds[2]-bounds[0],bounds[3]-bounds[1]))
    ImageDraw.Draw(tmp).text((-bounds[0],-bounds[1]),s,fill=v,font=font)
    tmp=tmp.resize((round(width*PX),round(height*PX)),Image.Resampling.LANCZOS)
    if direction:tmp=tmp.rotate(direction,expand=True)
    u,v=uv(x,y)
    canvas.paste(tmp,(u-tmp.width//2,v-tmp.height//2))
def reduce(layer):
    return layer.resize((4096,2048),Image.Resampling.LANCZOS)
def empty():
    layer=Image.new('L',(W,H))
    return layer,ImageDraw.Draw(layer)
# R, the swept shoulders and the casting lines for expansion joints
bed,d=empty()
rect(d,-14350,-5000,-4520,-1060)
rect(d,6990,1150,11500,4960)
rect(d,-8460,1160,4850,4760)
rect(d,-4300,-4580,6950,-1040)
rect(d,-15000,-1082,15000,1082)
rect(d,4300,1120,7920,3590)
rect(d,-14300,1190,-8100,4250)
rect(d,6550,-4180,10150,-1400)
for x,y in [(-11950,-3520),(-6940,-3520),(9390,3490),(6900,-3000),(-11110,2450)]:
    mark(d,[(x,y),(x,0)],1810)
bed=reduce(bed)
# G, paint. The ends reverse, including the heading labels sampled by the shader.
stencil,d=empty()
for s in (-1,1):
    for k in range(5):
        for j in (-1,1):
            rect(d,s*12900,(133+154*k)*j,s*13930,(210+154*k)*j)
    rect(d,14030*s,-939,14075*s,939)
    rect(d,-14060,938*s,14060,964*s)
    for k in range(2):
        x=(14270+k*298)*s
        mark(d,[(x,-841),(x+206*s,0),(x,841)],42)
    for k in range(3):
        x=(9360-k*2480)*s
        for j in (-1,1):
            for m in range(3-k):
                rect(d,x,(426+m*83)*j,x+s*594,(475+m*83)*j)
    for j in (-1,1):
        rect(d,10450*s,392*j,11260*s,596*j)
    for k in range(8):
        x=(409+k*1442)*s
        rect(d,x,-17,x+703*s,17)
# extra top row, 160 x 256 px slots for dynamically selected reciprocal numbers
for k in range(10):
    text(stencil,-16384+1280*(k+.5),-7168,str(k),1010,1610)
for x,y,angle,n in [(-5800,3050,-12,'1'),(1410,-3020,14,'2')]:
    ring(d,x,y,836,40)
    def frame(u,v):
        c=math.cos(math.radians(angle))
        s=math.sin(math.radians(angle))
        return x+c*u-s*v,y+s*u+c*v
    for v in [-176,176]:
        mark(d,[frame(-282,v),frame(282,v)],85)
    mark(d,[frame(0,-201),frame(0,201)],85)
    # Wing walk and turn limits
    text(stencil,x-548,y,'H'+n,174,113,-90)
for x,y in [(-2020,-3410),(-3990,-2740),(5120,-2640)]:
    for k in (-1,1):
        mark(d,[(x-516,y+k*231),(x+501,y+k*231)],14)
    mark(d,[(x-516,y-231),(x-516,y+231)],14)
for k in range(5):
    x=5060+k*321
    mark(d,[(x,2230),(x,3011),(x+321,3011)],13)
for x,y in [(-11620,-1923),(-6550,-1923),(8990,1890)]:
    text(stencil,x,y,'KEEP   CLEAR',785,128,180 if y>0 else 0)
for k in range(7):
    rect(d,2206,1480+72*k,2647,1500+72*k)
white=reduce(stencil)
# B, ochre parking lines, lead-in curves, numbered stops, road crossing and aprons
paint,d=empty()
for y in (-1,1):
    for x0,x1 in ([(-14500,-12840),(-11070,-7750),(-6120,5552),(8350,14550)] if y<0 else [(-14500,-12300),(-9910,8420),(10360,14500)]):
        for dy in (0,32):
            mark(d,[(x0,(1115+dy)*y),(x1,(1115+dy)*y)],14)
for x,y in [(-11950,-1),(-6940,-1),(9390,1),(-11110,1),(6900,-1)]:
    mark(d,[(x,3850*y),(x,965*y)],17)
    for s in (-1,1):
        mark(d,[(x+s*910*(1-math.cos(a*.05)),y*(966-966*math.sin(a*.05))) for a in range(32)],17)
        mark(d,[(x+s*854,1860*y),(x+s*854,1510*y),(x+s*744,1455*y)],15)
    for dy in [0,33]:
        mark(d,[(x-644,(1385+dy)*y),(x+644,(1385+dy)*y)],14)
        for k in range(-5,5):
            mark(d,[(x+k*122,(1312+dy)*y),(x+k*122+72,(1312+dy)*y)],14)
for x,y in [(-5800,3050),(1410,-3020)]:
    badge(d,x,y,1084)
    for i in range(16):
        a=i*math.pi/8
        mark(d,[(x+r*math.cos(a),y+r*math.sin(a)) for r in (930,983)],41)
for x,y in [(-11110,2810),(6900,-3000)]:
    for k in range(3):
        mark(d,[(x-148,y+k*139-139),(x+148,y+k*139-139)],13)
for k,xx in enumerate((-3520,-2050,-580)):
    x=xx+R.uniform(-80,80)
    mark(d,[(x-696,2231),(x-696,4350),(x+710,4350),(x+710,2231)],17)
    text(paint,x,2390,'A'+str(3-k),232,140,180)
    for j in range(3):
        rect(d,x-321,3045+j*67,x+321,3054+j*67)
mark(d,[(7280,1612),(4521,1612),(3321,2190),(2760,2190),(1511,1612),(-8740,1612)],18)
mark(d,[(-9438,-1691),(-8250,-1691),(-8200,-1938),(-8180,-4100)],17)
orange=reduce(paint)
# A, touchdown marks, casting seams and wheel scuffs
scuff,d=empty()
for s in [-1,1]:
    for k in range(124):
        x=(R.random()**.88*5430+5260)*s
        offset=R.gauss(0,98)
        for j in [-1,1]:
            y=205*j+offset
            length=R.uniform(175,2565)
            mark(d,[(x,y),(x-length*s,y+R.uniform(-12,12))],R.uniform(7,22),R.randint(27,128))
    for k in range(700):
        x=R.uniform(-14145,14145)
        y=R.uniform(-980,980)
        mark(d,[(x,y),(x+R.uniform(42,733),y+R.uniform(-12,12))],R.uniform(4,12),R.randint(8,41))
for x,y in [(-11110,2895),(7121,-3011),(3411,-3310),(6056,2464),(-3603,2451)]:
    for i in range(12):
        rr=R.randint(410,1203)
        a=R.randint(0,280)
        v=R.randint(24,78)
        for p in (0,142):
            r=rr+p
            d.arc((uv(x-r,y-r),uv(x+r,y+r)),a,a+R.randint(22,144),v,4)
for x in range(-15000,15000,475):
    for s in (-1,1):
        mark(d,[(x,1073*s),(x,5020*s)],6,R.randint(62,137))
for y in range(1073,5020,463):
    for s in (-1,1):
        mark(d,[(-15000,y*s),(15000,y*s)],6,R.randint(72,123))
rubber=reduce(scuff)
Image.merge('RGBA',(bed,white,orange,rubber)).save(root/'Art/Surfaces/Ready/Runway_P.png',compress_level=4)
out=np.zeros((2048,4096,3),float)
out[:]=[65,59,45]
out+=np.array(bed)[:,:,None]*.37
out[889:1159]*=.68
out+=np.array(white)[:,:,None]*.92
out+=np.array(orange)[:,:,None]*[.63,.37,-.43]
out*=1.-np.array(rubber)[:,:,None]*.0031
Image.fromarray(np.uint8(out.clip(0,255))).crop((0,353,4096,1695)).resize((1536,504),Image.Resampling.LANCZOS).save(root/'QA/Apron.png')
