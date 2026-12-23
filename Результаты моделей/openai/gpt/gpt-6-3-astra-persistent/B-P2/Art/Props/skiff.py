"""A traditional open fishing skiff stored ashore on wooden keel blocks."""
from ironworks import *
from scipy.interpolate import PchipInterpolator

# The sheer line rises at the bow and the bottom carries a pronounced keel.
stations=v([-248,-218,-180,-111,-40,14,81,143,197,231,259])
sheer=PchipInterpolator(stations,[91.41,89.41,86.46,83.37,82.64,83.31,88.36,95.67,107.11,119.71,134.11])
beam=PchipInterpolator(stations,[71.71,82.41,94.31,102.74,106.11,105.34,97.71,82.73,55.19,29.61,.14])
keel=PchipInterpolator(stations,[26.61,18.64,14.31,10.36,9.13,9.11,11.44,14.31,19.41,24.51,30.41])

def hull(x,t,s):
    radius=beam(x)
    scaled=.97*np.sqrt(np.maximum(0,t))*(1.79-.81*t)+.049*t
    y=radius*scaled
    z=mix(keel(x),sheer(x),t)
    rise=48.31*soft((x-140)/127)-11.71*soft((-x-154)/94)
    xx=x-rise*(1-t)
    return pts(xx,y*s,z)

IvoryPaint=paint('dfdac5',.53,.1,.79)
BluePaint=paint('3b6874',.54,.21,.78)
GreenPaint=paint('53766c',.66,.08,.56)
Pitch=paint('303732',.63,.02,.56)
Cord=cloth('ac8f69',tex='rope')

def body(L):
    n=L.pick(30,18,11)
    x=np.linspace(-248,259,n)
    profile=v([0,.034,.127,.211,.327,.377,.434,.507,.67,.794,.899,.964,1] if L.hi else
              [0,.121,.377,.54,.79,.96,1] if L.mid else [0,.25,.58,1])
    q,t=np.meshgrid(x,profile)
    for s in [-1,1]:
        P=hull(q,t,s)
        a=P[-1]
        N=unit(np.cross(deriv(P,1),deriv(P,0)))*(-s)
        for j in range(len(t)-1):
            t0=profile[j]
            tint=BluePaint if t0<.352 else IvoryPaint
            if t0>=.87:tint=BluePaint
            if .365<t0<.42:tint=fade(BluePaint,.68)
            uv=np.stack([.5+s*q[j:j+2]/530,1-t[j:j+2]],axis=-1)
            L.grid(P[j:j+2],tint,N=N[j:j+2],uv=uv,shade=.8+.2*soft(t[j:j+2]*2.7))
        # Open hull with inner skin, breasthook and cap rails.
        inner=P.copy()
        inner[...,1]-=s*np.minimum(4.21,np.abs(inner[...,1])*.27)
        inner[...,2]+=3.81*(1-t)
        inner[...,0]+=(1-t)*1.13
        L.grid(inner,GreenPaint,N=-N)
        L.grid([a,inner[-1]],Wood,flip=s>0)
        L.pipe(a,3.31,fade(Wood,.82),L.pick(7,4,3),caps=False)
        if L.mid:
            L.pipe(hull(x,.922,s)+Y*s*2.01,2.77,Pitch,L.pick(6,4,3),caps=False)
            if L.hi:
                for t0 in [.462,.559,.662,.771]:
                    L.pipe(hull(x,t0,s)+Y*s*.41,.37,fade(IvoryPaint,.77),3,caps=False)
                for x0 in [-198,-134,-91,-26,41,95,148,193]:
                    z=hull(x0,v([.17,.29,.47,.77,.96]),s)
                    L.pipe(z-Y*s*5.61,2.17,fade(Wood,.84),5)
        # Registration exactly follows the same hull triangles as the planking.
        if L.mid:
            i0,i1=np.argmin(abs(x-65.46)),np.argmin(abs(x-174.11))
            j0,j1=np.argmin(abs(profile-.53)),np.argmin(abs(profile-.834))
            d=np.s_[j0:j1+1,i0:i1+1]
            U=(q[d]-x[i0])/(x[i1]-x[i0])
            V=(t[d]-profile[j0])/(profile[j1]-profile[j0])
            uv=np.stack([U if s>0 else 1-U,1-V],axis=-1)
            L.grid(P[d]+N[d]*1.17,orig('skiff',.56,.12,.43),N=N[d],uv=uv)
    # Vertical transom and the center seam at the stem.
    stern=hull(-248,profile,1)
    span=stern[...,1]
    transom=pts(stern[:,0,None],span[:,None]*v([-1,1]),stern[:,2,None])
    L.grid(transom,BluePaint,flip=True)
    L.grid(transom+X*3.14,GreenPaint)
    L.pipe(transom[-1],3.54,woodcut(61),L.pick(8,5,4))
    L.pipe(hull(259,profile,1),4.37,BluePaint,L.pick(7,5,4))
    L.pipe(hull(x,0,1),5.41,fade(Iron,.76),L.pick(7,4,3))
    # Keel blocks leave a visible strip of daylight under each chine.
    for s in [-1,1]:
        L.box((s*128,0,6.41),(31.11,171.61,12.82),woodcut(3+s),L.pick(.61,0,0))
        for t in [-1,1]:
            L.box((s*128,t*62.31,17.27),(29.67,32.71,23.41),woodcut(77+s+t),L.pick(.91,0,0),angles=(-12*t,0,0))

def rigging(L):
    # Foredeck slats span the tapered hull, swept at the raised bow.
    for s in [-1,1]:
        a=np.linspace(154,258,L.pick(10,6,3))
        p0=hull(a,.922,s)
        p0[:,1]*=.961
        p1=p0.copy();p1[:,1]=0
        L.grid([p1,p0],Wood,flip=s<0)
    # Thwarts, inner sole and locker at the transom.
    L.box((-32,0,31.41),(379,113.71,6.86),Wood,L.pick(.79,0,0))
    L.box((-205.71,0,49.61),(68.47,133.41,44.31),BluePaint,L.pick(1.71,0,0))
    L.box((-204.11,0,72.71),(73.41,138.16,4.87),woodcut(94),L.pick(.67,0,0))
    for j,x0 in enumerate((-117,-9.41,102)):
        w=2*beam(x0)*.943
        L.box((x0,0,64.71),(33.64,w,5.61),woodcut(103+j),L.pick(.51,0,0))
        if L.mid:
            for s in [-1,1]:
                L.box((x0,s*w*.42,47.41),(8.64,7.23,31.64),BluePaint,L.pick(.67,0,0))
                if L.hi:L.disc((x0,s*w*.43,67.63),1.31,Zinc,Z,7)
    if L.far:return
    # A pair of loose oars resting across the benches.
    for i in [0,1]:
        p=(-14.71+i*23.71,-49.61+i*14.61,70.54+i*3.31)
        with L.at(p,angles=(0,-1.31+i*.51,6.41-i*4.77)):
            L.rod((-143,0,0),(79.31,0,0),2.61,woodcut(68+i),L.pick(8,5,4))
            L.rod((-111,0,0),(-88,0,0),3.01,Rubber,6)
            # Swept spoon blade with sleeve collars.
            q=v([(74.71,0,0),(96,0,1.1),(143,0,2.7),(149,0,2.81)])
            L.strip(q,[5.41,14.16,16.31,11.61],BluePaint if i else IvoryPaint,Y,back=True)
            L.rod((-146,0,0),(-132,0,0),2.91,Iron,6)
    for s in [-1,1]:
        for x0 in [-219,159]:
            p=hull(x0,1,s)
            L.box(p+Z*2.67,(23.61,9.31,4.61),Zinc,L.pick(.67,0,0))
            for u in [-1,1]:L.pin(p+X*5.71*u+Z*3.81,2.31,6.31,Iron,Z,6)
            L.rod(p-X*12.41+Z*9.63,p+X*12.41+Z*9.63,2.31,Steel,7)
        p=hull(20.71,1,s)
        L.pin(p,4.71,4.61,Zinc,Z,8)
        L.pipe([p-9*X+Z*16.36,p-6*X+Z*6.31,p+X*6+Z*6.31,p+X*9+Z*16.31],1.47,Iron,6)
    if L.hi:
        # A coiled warp on the aft locker and several white net floats.
        a=np.linspace(0,7.11*pi,59)
        r=21.31-.53*a
        coil=pts(-205+r*np.cos(a),27.31+r*np.sin(a),77.66+.16*a)
        L.pipe(coil,1.97,Cord,6)
        p=hull(-218,1,1)
        L.pipe([coil[0],(-177,47.1,79.7),(-184,71.64,87.46),p+6.11*Z,
                p+Y*13+2*Z,(-212,104,34),(-198,111,3.01),(-161,108,2.41)],1.86,Cord,6,samples=18)
        L.oval((-63,34,41),(33.91,39.61,19.71),fade(orig('net'),.67),11,6,.71)
        path=[]
        for i in range(7):
            a=.21+i*.84
            p=v((-63+26.74*cos(a),34+28.61*sin(a),56.71+2.01*sin(4.71*a)))
            L.oval(p,(5.71,5.71,7.61),[Red,Ivory,Saffron][i%3],7,4,.79,R=rot(i*31,24,i*42))
            path.append(p)
        L.pipe(path,1.41,Cord,5)
        L.lathe((48,32,34.41),[(0,14.67),(2.81,16.71),(32.41,18.67),(32.41,17.41),(2.74,15.11)],Steel,n=15,flat=True)
        L.disc((48,32,37.31),14.91,Iron,Z,12)
        a=np.linspace(0,pi,9)
        L.pipe(pts(48+18.47*np.cos(a),32,61.61+18.11*np.sin(a)),.63,Zinc,4)
        # Contact strips in the sole boards.
        for j in range(6):
            L.rod((-158,-49+j*19,35.81),(139,-49+j*19,35.81),1.31,fade(Wood,.74),4,caps=False)

def skiff(L):
    L.radius=21;L.strength=.38
    body(L)
    rigging(L)

MODELS=dict(Skiff=skiff)
if __name__=='__main__':dockrun(MODELS)
