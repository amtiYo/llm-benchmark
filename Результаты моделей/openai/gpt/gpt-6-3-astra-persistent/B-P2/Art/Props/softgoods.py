"""Upholstered furniture. Broad creases follow their seam, hem and gravity."""
from workshop import *

def cushion(L,p,dims,tint,angles=(0,0,0),shape=.43,roundness=.6,seed=.4,border=False,detail=1):
    half=.5*v(dims)
    if L.far:
        L.box(p,dims,tint,angles=angles)
        return
    with L.at(p,angles=angles):
        n=int(L.pick(16,9,6)*detail)
        n=max(6,4*round(n/4))
        a=np.linspace(-pi,pi,n+1)[None,:]
        b=np.linspace(-pi/2+.011,pi/2-.011,L.pick(7,4,3))[:,None]
        u=curve(np.cos(a),shape)*curve(np.cos(b),roundness)
        w=curve(np.sin(a),shape)*curve(np.cos(b),roundness)
        z=np.broadcast_to(curve(np.sin(b),roundness),u.shape).copy()
        f=1+.016*np.sin(3.1*a+seed+2.55*b)+.011*np.cos(5*a+2.42*seed-b)
        q=np.stack((u*f,w*f,z+.047*np.sin(7*a+.5*b+seed)*np.cos(b)**3),-1)
        p0=q*half
        # A continuous cut of cloth across each broad cushion face.
        uv=np.stack([.5+.45*u+.041*u*z,.5+.45*w+.041*w*z],-1)
        L.grid(p0,tint,wrap=True,uv=uv,shade=.91+.09*cl(z+1))
        L.disk(p0[-1],Z,tint)
        L.disk(p0[0],-Z,tint)
        if border and L.hi:
            L.pipe(p0[len(b)//2,:-1],min(half)*.044,fade(tint,.81),3,closed=True)

def blanket(L,start,end,width,level,tint,band,phase):
    # A rumpled bedcover with soft sags, narrow folds, a turned over top edge
    # and overhang at the sides. Coordinates in local bed axes.
    if L.far:
        L.box(((start+end)*.5,0,level+1.23),(end-start,width,5.97),tint)
        return
    xs=np.r_[np.linspace(0,.944,L.pick(15,8,6)),.977,1]
    ys=np.r_[-1,-.973,np.linspace(-.9375,.9375,L.pick(15,7,5)),.973,1]
    def fabric(t,s):
        x=start+t*(end-start)
        y=s*width*.5
        p=phase+.2
        # The edge drapes after the mattress turns down at the seam.
        side=soft((np.abs(s)-.9375)/.064)
        end0=soft((t-.944)/.057)
        dx=(1-t)**5*(7.11*np.sin(5.41*s+p)+3.6*np.cos(9.73*s-p)+.12*y)
        dx+=1.04*np.sin(4.61*s-8.21*t)
        dy=.51*np.sin(8.43*t+5.73*s+p)+.48*np.cos(6.41*t+2.49*s)
        dy-=np.sign(s)*np.maximum(0,np.abs(s)-.9375)*width*.471
        z=np.full_like(t,level)+4.08
        z+=1.32*np.sin(9.11*t+3.46*s+p)+1.08*np.cos(9.14*s-6.46*t)
        z+=.71*np.sin(17.31*s+19.23*t+p)+.32*np.cos(37.12*t-18.47*s)
        z+=2.37*np.exp(-((t-.084)/.04)**2)
        for t0,s0,dx0,dy0,length,amp in [(.22,.26,.54,-.84,.32,4.7),(.63,-.52,-.8,-.56,.23,4.11),
                 (.42,.87,.61,.41,.27,4.37),(.88,-.2,1.04,-.87,.31,3.8),(.09,-.63,.88,.62,.22,4.57)]:
            v0=(t-t0)*dy0-(s-s0)*dx0
            u0=(t-t0)*dx0+(s-s0)*dy0
            z+=amp*np.exp(-(u0/length)**2)*(np.exp(-(v0/.063)**2)-.54*np.exp(-((v0-.074)/.051)**2))
        z=level+1.09+np.maximum(0,z-level-1.09)*soft(t*17+.13)
        z-=15.47*side+6.07*end0
        z+=.92*side*np.sin(22.91*t+3.79*s+p)
        x=np.where(t>.943,end+.19*np.sin(s*9.84)-1.81+1.46*end0,x+dx)
        return np.stack((x,y+dy,z),-1)
    t,s=np.meshgrid(xs,ys)
    P=fabric(t,s)
    for i,j,material in [(0,2,band),(2,3,fade(tint,.88)),(3,len(xs)-1,tint)]:
        subset=P[:,i:j+1]
        L.grid(subset,material,shade=1-.12*soft((np.abs(s[:,i:j+1])-.8)/.21))
    # Edges are sewn down to an underside, with added fabric thickness.
    for j in [0,-1]:
        path=P[j]
        inside=path+Y*(1 if j==0 else -1)*3.14-2.37*Z
        L.grid([path,inside],fade(tint,.86),flip=j==0)
        edge=P[:,j]
        foot=edge.copy()
        foot[:,2]=np.minimum(level-.74,edge[:,2]-1.74)
        foot[:,0]+=2 if j==0 else -1
        L.grid([edge,foot],fade(tint,.86),flip=j<0)
    if L.hi:
        L.pipe(P[:,0],.77,fade(band,.84),4,caps=False)
        L.pipe(P[:,2]+.31*Z,.41,fade(band,.87),4,caps=False)
        L.pipe(P[:,-1],.68,fade(tint,.87),4,caps=False)
        for i in [0,-1]:L.pipe(P[i],.41,fade(tint,.79),4,caps=False)

def bed(L):
    L.radius=14;L.strength=.35
    frame=fade(Wood,.82)
    linen=cloth('c8c0ab')
    ticking=cloth('678087')
    for s in (-1,1):
        for t in (-1,1):
            L.box((94.81*s,67.31*t,8.44),(7.81,7.44,16.88),woodcut(49+s+t),L.pick(.59,0,0))
        L.box((-1.21,71.72*s,22.53),(190.61,4.51,20.87),woodcut(14+s),L.pick(.47,0,0))
    L.box((96.77,0,23.42),(6.41,147.67,22.92),woodcut(18),L.pick(.64,0,0))
    L.box((-97.46,0,49.94),(6.61,147.64,79.76),frame,L.pick(1.13,0,0))
    L.box((-97.31,0,89.86),(7.21,149.11,2.51),woodcut(21),L.pick(.34,0,0))
    if L.mid:
        for j in [-1,1]:
            L.box((-93.62,j*35.11,64.12),(2.14,66.94,39.17),woodcut(24+j),L.pick(.52,0,0))
    L.box((.13,0,25.44),(186,137,5.79),fade(frame,.68))
    L.box((0,0,37.07),(186.71,139.61,20.66),linen,L.pick(3.66,2.33,0))
    for j in [-1,1]:
        cushion(L,(-66.31,34.26*j,53.42),(45.71,63.81,15.77),fade(linen,.98+j*.033),
                angles=(.9*j,6+j*4,4+j*6.41),shape=.47,seed=1.87*j,border=True)
    blanket(L,-37.83,97.33,155.48,47.48,ticking,fade(linen,.91),.74)

def cot(L):
    L.radius=10;L.strength=.35
    olive=paint('656d5d',.54,.34)
    canvas=cloth('80806a',tex='burlap')
    for s in (-1,1):
        L.rod((41.67*s,-95.31,37.31),(41.67*s,95.31,37.31),1.71,olive,L.pick(8,5,4))
        L.rod((-43.36,95.31*s,37.31),(43.36,95.31*s,37.31),1.67,Steel,L.pick(8,5,4))
    for y in [-71.61,.71,76.21]:
        for s in [-1,1]:
            L.rod((-43.69*s,y+s*1.14,1.19),(41.9*s,y+s*1.14,37.49),1.24,olive,L.pick(7,5,3))
            if L.mid:
                L.box((-43.13*s,y+s*1.14,1.31),(4.71,4.34,2.62),Rubber,L.pick(.61,0,0))
                L.box((41.81*s,y,35.81),(3.86,7.3,4.06),Iron)
        if L.hi:
            L.rod((0,y-3.1,19.89),(0,y+3.1,19.89),1.94,Steel,7)
            L.pin((0,y-2.89,19.89),1.12,1.24,Bolt,-Y,6)
    L.box((0,0,38.44),(80.49,189.38,4.11),canvas,L.pick(1.29,.89,0))
    L.box((.39,-.66,42.19),(79.33,185.64,5.02),fade(canvas,1.13),L.pick(1.71,.89,0))
    with L.at(O,angles=(0,0,-90)):
        cushion(L,(-70.82,1.12,51.61),(38.16,62.71,15.61),cloth('a79e84'),angles=(-4,7,-4),border=True)
        blanket(L,-39.91,97.31,94.81,44.94,cloth('535e4e'),cloth('77715a'),2.31)
    if L.mid:
        # A folded towel beside the standard field pillow.
        L.box((28.31,49.71,48.69),(17.92,23.64,6.31),cloth('99927c'),L.pick(1.95,0,0),angles=(0,0,-8))

def sofa(L):
    L.radius=14;L.strength=.43
    uphol=cloth('846553',.84,.72)
    fabric=cloth('8f725b',.86,.8)
    for s in [-1,1]:
        for t in [-1,1]:
            L.box((34.21*s,90.13*t,5.52),(8.44,9.12,11.04),fade(woodcut(s*4+t),.72),L.pick(.68,0,0))
    L.box((.29,0,19.59),(88.16,201.94,21.62),uphol,L.pick(4.93,3.9,0))
    L.box((-36.34,0,50.77),(14.37,195.22,54.16),uphol,L.pick(4.38,2.63,0),angles=(0,-6,0))
    for s in [-1,1]:
        cushion(L,(2.21,93.36*s,44.36),(83.33,18.03,39.94),fade(uphol,1.09),
            shape=.31,roundness=.41,seed=1.18*s,border=True,angles=(s*3,0,0))
    for j in [-1,0,1]:
        cushion(L,(9.91,55.64*j,37.19),(69.44,55.26,16.69),fade(fabric,.95+j*.033),
             shape=.32,roundness=.46,border=True,angles=(j*.77,1.66,j*.97),seed=3.67*j)
        cushion(L,(-20.61,55.84*j,62.33),(51.64,55.87,18.61),fade(fabric,.95+j*.026),
            shape=.37,roundness=.62,angles=(j*2.46,76+j*2.71,0),seed=j*.48)
    if L.mid:
        # A woven scatter cushion leaning into the seam at one end.
        cushion(L,(6.62,-68.93,58.81),(34.74,35.61,13.71),cloth('596e6b'),angles=(-37,26,-18),
                shape=.34,roundness=.76,border=True,seed=2.27)
        if L.hi:
            L.pipe([(44.43,-95.11,19.11),(44.43,95.11,19.11)],.42,fade(uphol,.79),4)
            for k in (-1,1):
                for i in [-1,0,1]:
                    # Press-stud on each upholstered back cushion.
                    L.disc((-10.31,55.7*i+11.64*k,63.81),1.49,fade(uphol,.86),unit(X+.27*Z),6)

MODELS=dict(Bed=bed,Cot=cot,Sofa=sofa)
if __name__=='__main__':run(MODELS)
