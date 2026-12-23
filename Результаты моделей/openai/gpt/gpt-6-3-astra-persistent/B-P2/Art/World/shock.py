"""Small original sprite, trail and surface breakup library. No flat backdrop."""
from pathlib import Path
import math
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter,map_coordinates
root=Path(__file__).absolute().parents[2]
rng=np.random.default_rng(4221)
N=256
yy,xx=np.mgrid[0:N,0:N]
x=(xx+.5)/128.-1
y=(yy+.5)/128.-1
r=np.hypot(x,y)
phase=np.arctan2(y,x)
def sat(m):return np.clip(m,0.,1.)
def ease(a,b,m):
    v=sat((m-a)/(b-a))
    return v*v*(3.-2.*v)
def noise(size,rate=1):
    a=rng.standard_normal((N,N))
    b=gaussian_filter(a,(size,size*rate))
    return b/np.std(b)
def fbm(scale=1):
    g=noise(34*scale)*.39
    for radius,k in [(12,.24),(5,.12),(2,.066),(.7,.041)]:g+=noise(radius*scale)*k
    return g
def pix(data):return ((sat(data)*255.).round()).astype(np.uint8)
output=np.zeros((N*4,N*4,4),np.uint8)
def frame(i,color,alpha):
    u=N*(i%4);v=N*(i//4)
    if np.ndim(color)<3:color=np.broadcast_to(np.broadcast_to(color,x.shape)[:,:,None],(N,N,3))
    output[v:v+N,u:u+N,:3]=pix(color)
    output[v:v+N,u:u+N,3]=pix(alpha*ease(.992,.944,np.maximum(abs(x),abs(y))))
def rgb(a,b,c):return np.stack([a,b,c],axis=2)
# Stretched hot core, halo, flat ellipse and five-component glare.
taper=np.maximum(.12,.78+.4*x)
hot=np.exp(-np.power((y/taper)*5,2))
side=sat(.64+x*.46)*ease(-.94,-.55,x)*ease(1.,.823,x)
frame(0,.84+.16*hot,(hot*.87+.28*np.exp(-np.abs(y/taper*3.4)))*side)
frame(1,1.,np.exp(-15*r*r)*.75+.48*np.exp(-6.8*r)+.1*ease(1.,0.,r))
frame(2,1.,ease(.95,.05,r)**1.48)
flare=np.exp(-26*r)+.51*np.exp(-5*r)
for ang,s in [(0,44),(math.pi*.5,64),(.42,122),(.42+math.pi*.5,116)]:
    flare+=np.exp(-s*np.abs(x*np.sin(ang)+y*np.cos(ang)))*np.exp(-r*4.6)
frame(3,1.,flare)
for i in range(4,8):
    n=fbm()
    body=fbm(.78)*.19+fbm(.38)*.06+ease(.98,-.28,r)
    edge=ease(.17,.8,body)*ease(.955,.35,r)
    yoff=gaussian_filter((-np.gradient(edge)[0]),3)
    v=sat(.805+.26*n-1.6*yoff-.10*edge-.11*y)
    frame(i,v,sat(edge*(1.71+noise(.91)*.12)))
# Pressure front, rotor wash and illuminated impact chips
crisp=r+.044*fbm(1.)
frame(8,1.,(np.exp(-np.square((crisp-.739)*34))*.6+.23*ease(.778,.503,crisp))*ease(.277,.616,crisp))
frame(9,1.,sat(.92*np.exp(-90*r*r)+.46*np.exp(-5*r)+.091*np.exp(-7*abs(y))*ease(.99,.31,r)))
frame(10,.94+.15*noise(4),ease(.966,.60,r)*ease(.24,.51,r+.071*noise(5))*ease(.21,.81,.62+.6*fbm()))
def shatter(n):
    img=Image.new('L',(N,N));d=ImageDraw.Draw(img)
    for k in range(n):
        pos=rng.standard_normal(2)*44+128
        a=rng.uniform(-np.pi,np.pi)
        size=rng.random()*13+2
        q=np.array([np.cos(a),np.sin(a)])
        b=np.array([q[1],-q[0]])
        v=[tuple(pos+q*i*size+b*j*size) for i,j in [(-1.,0.),(.64,.36),(.92,-.13),(-.31,-.42)]]
        d.polygon(v,int(rng.uniform(96,255)))
    return np.array(img)/255.
frame(11,1.,shatter(81)*ease(.96,.64,r))
# Fractured glass, shorn metal, chalky masonry spall and deep blast ring.
mask=Image.new('L',(N,N));d=ImageDraw.Draw(mask)
for a in np.sort(rng.uniform(-np.pi,np.pi,19)):
    dist=rng.integers(30,126)
    p=np.array([128.,128.])
    for u in range(0,dist,5):
        a+=rng.normal(0,.21)
        out=p+5*np.array([math.cos(a),math.sin(a)])
        d.line((tuple(p),tuple(out)),rng.integers(103,255).item(),1 if u>28 else 2)
        if rng.random()<.16:
            ang=a+(-1 if rng.random()<.5 else 1)*.92
            d.line((tuple(p),tuple(p+np.array([np.cos(ang),np.sin(ang)])*rng.uniform(9,35))),133,1)
        p=out
frame(12,.81+.13*noise(3),np.maximum(ease(.24,.12,r)*.8,np.array(mask)/255.)*ease(.979,.71,r))
rough=noise(8)*.026+noise(2.4)*.014+noise(.8)*.009
u=r+rough
rim=ease(.418,.291,u)*ease(.237,.292,u)
frame(13,sat(.139+.087*noise(1)+rim*(.63-1.82*y)+.18*ease(.32,.68,u)),
      sat(ease(.63,.221,u)+.56*shatter(126))*ease(.98,.65,r))
u=r+.16*fbm(.75)
shade=.29+.13*noise(1)+.09*noise(4)
stone=ease(.12,.34,u)*(.73+.21*noise(2))*(.85+.65*y)
frame(14,sat(np.maximum(stone,shade*.41)),sat(ease(.81,.29,u)+.56*shatter(158))*ease(1.,.61,r))
u=r+.129*fbm(.51)+.058*noise(1)
soot=sat(.081+.21*ease(.13,.9,u)+.069*noise(1.7))
frame(15,rgb(soot,soot*.89,soot*.84),sat(ease(.98,.11,u)-.26*ease(.23,.05,r))*ease(.991,.54,r))
Image.fromarray(output).save(root/'Art/Surfaces/Ready/Spall.png')
