"""Generate botanical opacity cards from branching and venation rules."""
from pathlib import Path
import math,sys,struct,random
import numpy as np
from scipy import ndimage as ndi
from PIL import Image,ImageDraw
R=random.Random(93815)
r=R.uniform
S=1024
P=Path(__file__).resolve().parents[1]/'Surfaces'/'Generated'
P.mkdir(exist_ok=True,parents=True)
atlas=Image.new('RGBA',(2048,1024))
def unit(t):return np.array([math.cos(t),math.sin(t)])
def ink(v):return (int(min(255,v*226)),int(min(255,v*235)),int(min(255,v*210)),255)
def line(a,b,width,tone):d.line([tuple(a),tuple(b)],fill=ink(tone),width=max(1,int(width)))
def strip(pts,w,v,vein=True):
    side=unit(math.atan2(*(pts[-1]-pts[0])[::-1])+math.pi*.5)
    points=[p+side*a for p,a in zip(pts,w)]
    points+=[p-side*a for p,a in zip(pts[::-1],w[::-1])]
    d.polygon([tuple(p) for p in points],fill=ink(v))
    if vein:
        d.polygon([tuple(p) for p in (points[:len(pts)]+pts[::-1])],fill=ink(v*.81))
        d.line([tuple(p) for p in pts],fill=ink(v*1.14),width=max(1,int(max(w)*.081)))
def lance(start,end,width,tone,sag=0):
    m=end-start
    strip([start,start+.32*m+np.array([0,sag]),start+.63*m+np.array([0,sag*.8]),end],[0.,width,width*.74,.1],tone)
def palm():
    spine=[np.array([503+9*math.sin(y*.009),float(y)]) for y in range(28,999,3)]
    strip(spine,[2+9.*(1-i/len(spine)) for i in range(len(spine))],.89)
    for sign in (-1,1):
        for j in range(63):
            t=(j+r(-.2,.2))/63.;p=np.array([503.,65+t*877])
            side=sign*(92+341*math.sin(t*math.pi)**.62)*r(.86,1.08)
            if r(0,1)<.06:side*=.68
            q=p+np.array([side,min((1001-p[1])*.93,r(65,201))])
            w=r(9.,14.)*(.54+.46*math.sin(t*math.pi)**.62)
            lance(p,q,w,r(.69,1.04),r(-15,8))
def banana():
    for sign in (-1,1):
        for j in range(49):
            t=j/49.
            u=(j+1.6)/49.
            w=435*math.sin(t*math.pi)**.64
            if r(0,1)<.08:w*=.6
            h=t*920+38
            p=np.array([511,h]);q=p+np.array([w*sign,(1.-t)*160])
            strip([p,p+.5*(q-p)+np.array([0,-15]),q],[14,15,12],r(.68,.93))
    line((512,12),(512,998),13,1.1)
def broadleaf():
    def branch(a,t,size,n):
        b=a+unit(t)*size
        line(a,b,n*2.7+1,.49)
        if n>0:
            branch(b,t+r(-.31,.31),size*r(.64,.86),n-1)
            for s in (-1,1):branch(a+(b-a)*r(.26,.85),t+s*r(.49,.94),size*r(.62,.95),n-1)
        if n<=2:
            for i in range(8):
                p=a+r(.13,1.18)*(b-a)
                lance(p,p+unit(t+(-1 if i%2 else 1)*r(.12,1.55))*r(47,104),r(12,30),r(.51,1.12),r(-8,8))
    branch(np.array([506,28]),1.58,235,4)
def canopy():
    for q in range(61):
        angle=r(0,math.tau)
        c=np.array([510,510])+unit(angle)*r(32,355)
        for i in range(74):
            theta=r(0,math.tau);p=c+unit(theta)*r(0,100)
            q=p+unit(theta)*r(29,66)
            lance(p,q,r(7,19),r(.61,1.12)*(.68+.38*p[1]/1024),r(-9,8))
def grass():
    for i in range(177):
        x=r(44,988)
        p=np.array([x,r(6,255)])
        q=p+np.array([r(-174,187),r(179,731)*(.43+.57*math.sin(x/1024*math.pi))])
        m=p+.63*(q-p)+np.array([r(-28,28),r(18,100)])
        strip([p,m,q],[r(5,14),r(5,9),.47],r(.66,1.05),False)
        if i%13==0:line(m+(q-m)*.78,q,10,1.09)
def fern():
    for sign in (-1,1):
        for j in range(24):
            t=j/24.;p=np.array([510.,77+t*879])
            w=sign*430*(.3+.7*math.sin(math.pi*t)**.66)*(1.-.4*t)
            q=p+np.array([w,min((1000-p[1])*.85,120)])
            lance(p,q,21,r(.68,1.07),-12)
    line((510,20),(510,966),14,.88)
def flower():
    for i in range(21):
        p=np.array([r(140,920),r(220,835)])
        line(np.array([p[0]+r(-88,88),5]),p,5,.34)
        for j in range(7):
            lance(p,p+unit(j*math.tau/7)*r(34,66),r(13,24),r(.77,1.09))
        d.ellipse((p[0]-11,p[1]-11,p[0]+11,p[1]+11),fill=(255,236,108,255))
def distant():
    center=np.array([512,512])
    for i in range(19):
        t=i*2.4;direction=unit(t);cross=unit(t+math.pi*.5)
        end=center+direction*r(355,455)
        for j in range(28):
            s=j/28.;p=center+(end-center)*s
            for sign in (-1,1):
                q=p+cross*sign*(35+55*math.sin(math.pi*s)**.7)+direction*r(27,58)
                lance(p,q,r(7,12),r(.62,.98))
        line(center,end,12,.84)
for i,f in enumerate([palm,banana,broadleaf,canopy,grass,fern,flower,distant]):
    image=Image.new('RGBA',(S,S))
    d=ImageDraw.Draw(image);f()
    a=np.asarray(image.resize((492,492),Image.Resampling.LANCZOS)).copy()
    # Dilate the pigments into transparent texels to keep edge colors clean in mipmaps.
    coords=ndi.distance_transform_edt(a[:,:,3]<88,return_indices=True,return_distances=False)
    a[:,:,:3]=a[tuple(coords)][:,:,:3]
    atlas.paste(Image.fromarray(a),(i%4*512+10,i//4*512+10))
with (P/'T_Leaves.bin').open('wb') as file:
    file.write(struct.pack('<II',2048,1024));file.write(np.array(atlas)[:,:,[2,1,0,3]].tobytes())
atlas.resize((1024,512)).save(P.parents[2]/'Saved'/'Tests'/'flora.png')
