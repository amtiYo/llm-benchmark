"""Generate Breaker's leaf cards entirely from tapered branches and leaf polygons.
Run with Python + Pillow + numpy. Coordinates below are local to each atlas tile.
"""
from pathlib import Path
import math
import random as rng
import sys
sys.path.insert(0,str(Path(__file__).parent/'packages'))
from PIL import Image, ImageDraw
import numpy as np

rng.seed(219751)
r=rng.uniform
S=2
sheet=Image.new("RGBA",(2048,2048))

def start(w,h):
    global img, pen, size
    size=w,h
    img=Image.new("RGBA",(w*S,h*S))
    pen=ImageDraw.Draw(img)

def store(x,y):
    # Keep eight pixels free around each motif to avoid neighbouring mips.
    w,h=size
    sample=img.resize((w-16,h-16),Image.Resampling.LANCZOS)
    sheet.paste(sample,(x+8,y+8))

def scale(c,s):
    return tuple(min(252,int(a*s)) for a in c)

def poly(c,*pts):
    pen.polygon([(int(S*p.real),int(S*p.imag)) for p in pts],c)
def line(a,b,width,c):
    pen.line((a.real*S,a.imag*S,b.real*S,b.imag*S),fill=c,width=max(1,int(width*S)))
def rot(rad):
    return complex(math.cos(rad),math.sin(rad))
def basic(a,b,r0,r1,c):
    n=(b-a)*1j/(abs(b-a) or 1)
    poly(c,a-n*r0,b-n*r1,b+n*r1,a+n*r0)
def leaf(a,b,w,c):
    v=b-a
    n=v*1j/(abs(v) or 1)
    mid=a+v*r(.41,.70)
    q=n*w
    poly(c,a,mid-q,b,mid+.34*q)
    poly(scale(c,r(.69,.9)),a,mid+q,b,mid)
def olive(a,b,w,c):
    v=b-a
    q=v*1j*w/abs(v)
    belly=a+v*r(.37,.58)
    tip=b-v*.19
    arc=a+v*.18
    poly(c,a,arc-q*.72,belly-q,tip-q*.64,b,belly+q*.5)
    poly(scale(c,r(.71,.95)),a,arc+q*.58,belly+q,tip+q*.64,b,belly)
    line(a+v*.21,tip,w*.076,scale(c,1.15))
def twig(a,b,radius):
    c=scale((107,84,55),r(.63,1.2))
    basic(a,b,radius,.52*radius,c)
    basic(a,b,radius*.35,.27*radius,scale(c,1.24))

def pine(a,b,light):
    v=(b-a)/abs(b-a)
    twig(a,b,3.8)
    col=(100,120,67)
    for i in range(50):
        t=r(.06,1)
        angle=r(-1.39,1.39)*(1-.45*t)
        p=a+(b-a)*t
        d=v*rot(angle)*r(38,77)
        c=scale(col,light*r(.64,1.21)*(.75+.4*t))
        basic(p,p+d,r(1.3,4),.28,c)
        if i%7==0:
            line(p+d*.36,p+d,r(.55,1.3),scale(c,1.26))

def plume(a,b,light):
    d=b-a
    v=d/abs(d)
    twig(a,b,5)
    col=(85,109,66)
    for side in (-1,1):
        for i in range(16):
            p=a+d*i/16
            tip=p+rot(r(.32,1.)*side)*v*r(34,68)
            c=scale(col,light*r(.86,1.1))
            leaf(p,tip,8,c)
            for k in range(6):
                q=p+(tip-p)*(k/7)
                leaf(q,q+(tip-p)*r(.3,.6)*rot(r(-.68,.7)),r(3.55,7.85),scale(c,r(.84,1.16)))
def broad(a,b,light):
    twig(a,b,4)
    d=b-a
    for i in range(9):
        p=a+d*i/9
        tip=p+d/abs(d)*rot(r(.25,1.2)*(-1 if i%2 else 1))*r(47,98)
        col=rng.choice(((95,118,62),(93,114,64),(153,149,84),(82,107,58),(112,131,75)))
        olive(p,tip,r(9,24),scale(col,light*r(.68,1.17)))
def fan(method):
    start(1024,1024)
    root=512+1032j
    head=527+120j
    twig(root,head,19)
    for layer in range(2):
        for i in range(6):
            for side in (-1,1):
                y=900-i*128
                power=(1.-abs(i-1.6)*.165)*r(.74,1.05)
                base=root*.999+(head-root)*((1030-y)/912)
                end=base+complex(side*r(322,396)*power,-r(105,201))
                mid=(base+end)*.5+complex(r(-28,28),r(-30,60))
                twig(base,mid,10); twig(mid,end,7)
                for k in range(5):
                    t=(k+r(.1,.98))/5
                    p=base+(mid-base)*2*t if t<.5 else mid+(end-mid)*(t*2-1)
                    d=rot(r(-1.34,.66)*side)*complex(side*1,-.28)*r(87,146)
                    tip=p+d
                    tip=complex(min(948,max(76,tip.real)),min(947,max(77,tip.imag)))
                    if abs(tip-p)<25:continue
                    method(p,tip,(.53+layer*.41)*r(.85,1.30)*(.85+.28*t))
    for i in range(4):
        method(522+247j,complex(r(448,593),r(73,132)),r(.85,1.19))

def palm():
    start(512,1024)
    def spine(t):
        return complex(256+12*math.sin(4*t),1027-1015*t)
    for side in (-1,1):
        for i in range(58):
            t=.031+.928*(i+r(.01,.98))/58
            if rng.random()<.057: continue
            p=spine(t)
            width=(.36+.64*math.sin(3.67*t+.045))**.81
            tip=p+complex(side*r(173,245)*width,-min(p.imag-13,r(73,169)*(1+.43*t)))
            ctl=(p+tip)*.5+complex(side*r(0,39),r(-11,62))
            c=scale(rng.choice(((115,131,58),(100,122,53),(99,113,51),(132,132,66))),r(.67,1.17))
            if i<6:c=scale((152,122,65),r(.65,1.32))
            prev=p
            for k in range(1,6):
                q=k/5
                nxt=p*(1-q)**2+2*(1-q)*q*ctl+tip*q*q
                col=scale(c,.73+.38*q)
                basic(prev,nxt,10-8*q,8-8*q,col)
                line(prev,nxt,1.1,scale(c,1.26))
                prev=nxt
    for j in range(16):
        basic(spine(j/16),spine((j+1)/16),13-.71*j,12-.71*j,scale((141,137,72),.69+j*.018))

def grass(flowers=False):
    start(512,512)
    for blade in range(110 if not flowers else 56):
        x=r(107,405)
        p=complex(x,526)
        leany=r(190,510)
        m=x+r(-96,96)
        tip=complex(max(13,min(498,m+r(-118,118))),526-leany)
        control=complex(m,tip.imag-r(-63,64))
        dry=blade%6==0
        c=scale((176,153,87) if dry else (123,139,65),r(.63,1.15))
        if flowers:c=scale((94,126,60),r(.69,1.1))
        prev=p
        width=r(2.9,7.5)
        for k in range(1,6):
            q=k/5
            nxt=p*(1-q)**2+2*(1-q)*q*control+tip*q*q
            col=scale(c,.36+.76*q)
            basic(prev,nxt,width*(1.24-q),width*(1-q),col)
            if dry:
                line(prev,nxt,1.1,scale(col,1.14))
            elif flowers and k<4:
                olive(prev,prev+rot(r(-2.87,-.37))*r(43,112),r(6,18),col)
            prev=nxt
        if dry and not flowers:
            for j in range(11):
                a=tip+(control-tip)*j*.086
                b=a+complex((-1 if j%2 else 1)*r(7,12),-r(14,32))
                leaf(a,b,3.2,scale((214,177,106),r(.79,1.18)))
        if flowers:
            if blade%4:continue
            radius=r(13,25)
            for i in range(8):
                pt=tip+rot(.7854*i)*radius*r(.8,1.17)
                olive(tip,pt,r(5.2,9),scale((221,213,181),r(.76,1.14)))
            for i in range(6):
                pt=tip+rot(1.047*i)*radius*.31
                olive(tip,pt,4,scale((228,169,61),r(.71,1.08)))

fan(pine); store(0,0)
fan(plume); store(1024,0)
palm();store(0,1024)
grass();store(512,1024)
grass(True);store(512,1536)
fan(broad); store(1024,1024)
data=np.array(sheet)
# Empty texels retain a leaf-like colour for the lowest mip levels.
data[data[:,:,3]<6]=[89,103,63,0]
atlas=Image.fromarray(data)
atlas.save(Path(__file__).with_name("branch.png"))
