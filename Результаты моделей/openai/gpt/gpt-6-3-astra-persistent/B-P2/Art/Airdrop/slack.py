"""Loose harnesses, tangled lines, one wind-folded canopy and the signal pot."""
from rigging import *

def smoke(L):
    p=v([73,-93,0])
    # Small discarded marker at the effect socket, lying on the ground.
    with L.at(p+Z*3.93,angles=(0,0,-13)):
        L.rod(-X*7.7,X*7.7,3.98,Moss,L.lod(13,5))
        L.rod(-X*2,X*3.41,4.14,Gold,L.lod(13,5))
        if L.hi:
            L.rod(-X*7.97,-X*7.1,4.23,Iron,13)
            L.rod(X*7.31,X*8.14,4.21,Slate,13)
            L.rod(X*8.14,X*10.4,2.1,Steel,9)
            L.rect((0,0,4.21),6.87,4.21,'ticket',Z,Y)

def fold(t,u):
    # t runs away from the unloaded lines to the rolled vent. Higher frequency
    # edge waves are damped in the broad central folds.
    u,t=np.broadcast_arrays(u,t)
    r=2*u-1
    loft=np.maximum(0,(np.sin(u*pi)*np.sin(pi*t)))**.39
    front=-214.7+24*np.sin(9.4*u+.17)+13.1*np.cos(17.2*u-.41)+22.2*r**2
    tail=-427.4+19*np.cos(6.51*u+4)+23*r**2
    x=front*(1-t)+tail*t
    y=125.4*r*(1.17-.67*t)+12*np.cos(5.3*t-.71)+6.3*np.cos(12.81*t+u*1.1)
    w=5.1*t+u*24.1+.36*np.sin(12*t)
    ridges=13.7*np.sin(w)+8.97*np.cos(42.7*u-4.81*t)+4.13*np.sin(11.9*t+37*u)
    ridges+=3.8*np.sin(59*u-9*t)+4.37*np.cos(t*22.1+18.3*u)
    z=2.23+loft*(37.9+ridges+6.1*np.sin(t*7.7+2*u))
    # A few steep lips turn the tangent back over the cloth.
    x+=loft*(3.74*np.sin(6*w+t*2.7)+8.17*np.sin(7.7*t+31*u))
    y+=loft*(3.47*np.cos(47*u-2.8*t)+6.8*np.cos(19*u+7*t))
    x+=2.21*np.cos(47*u+11*t)
    z+=1.46*np.cos(t*13.9+31*u)-.8*abs(r)**4
    return coords(x,y,np.maximum(.69,z))

def clothPile(L):
    bands=[MossFly,OliveFly,OliveFly,MossFly,LightFly,Linen,CopperFly,MarkerFly,
           CopperFly,Linen,ShadeFly,OliveFly,MossFly,LightFly,MossFly]
    for j,m in enumerate(bands):
        a,b=j/len(bands),(j+1)/len(bands)
        if L.low:
            u,t=grid([a,b],seq(6))
        else:
            u,t=grid(np.linspace(a,b,6),seq(22))
        p=fold(t,u)
        shade=.85+.14*soft(p[:,:,2]/42.)
        L.sheet(p,m,Z,uv=vv((u-a)/(b-a),t),shade=shade)
        if L.hi:
            q=p[:,0]+.61*Z
            L.tape(q,1.57,fade(Web,.72),cross=Y,aim=Z,back=True)
            L.pipe(p[0],.54,Lashing,4,caps=False)
    if L.hi:
        t=seq(34)
        for side in (-1,1):
            u=(side+1)*.5
            edge=fold(t,u)
            edge[:,2]=np.maximum(edge[:,2],1.61)
            curled=edge+Y*side*7.8+coords(2.1*np.cos(t*23),0,1.94+2.7*np.sin(t*23.1))
            L.sheet([edge,curled],ShadeFly,Z,back=MossFly)
        # Loose hem turns back over a section of the gathered skirt.
        for j,m in [(0,OliveFly),(1,MarkerFly),(2,ShadeFly)]:
            center=[.23,.54,.79][j]
            t,u=grid(seq(13),seq(9))
            near=center+(t-.5)*.11
            base=fold(.01+.13*u,near)
            base[:,:,0]+=u*(13.9+8.41*np.sin(t*4.7))
            base[:,:,1]+=2.14*np.sin(t*7.63+u)
            base[:,:,2]=np.maximum(1,base[:,:,2]+11.43*np.sin(u*pi)-8.14*u)
            L.sheet(base,m,Z,m)
            L.tape(base[-1],1.31,Web,cross=X,aim=Z)
        # An empty vent ring and a small pilot canopy have come to rest aft.
        with L.at((-417,-21,9),angles=(13,4,0)):
            L.ring(O,26.21,13.13,1.12,m=Lashing,count=19)
            for s in (-1,1):L.rod(X*19+Y*7*s,-X*19-Y*7*s,.47,Line,5)
        t,u=grid(seq(17),seq(19))
        q=coords(-428.7-54.3*t+7.13*np.sin(16*u-t),54+48.7*(u-.5)+9.4*np.sin(t*3),
                 1.7+(13.1+6.31*np.sin(24*u+4*t)+3.71*np.sin(18*t+5*u))*np.maximum(0,np.sin(u*pi)*np.sin(t*pi))**.45)
        for rows,m in [(slice(None,9),CopperFly),(slice(8,12),Linen),(slice(11,None),CopperFly)]:L.sheet(q[rows],m,Z)
        L.pipe([(-416,-21,11),(-447,-19,4),(-461,-11,2),(-477,9,1),(-469,21,1),(-464,38,4)],.89,Line,4,samples=17)

def looseLines(L):
    hook=v((-123,4,4.43))
    L.ring(hook,9.17,8.17,1.23,m=Iron,count=L.lod(13,7))
    n=21 if L.hi else 6
    for j,u in enumerate(np.linspace(.03,.969,n)):
        q=fold(0.,u)
        t=seq(L.lod(17,5))[:,None]
        y=41.4*sin(j*2.41)
        if not L.hi:y*=.62
        a=hook+az(j*tau/n)*8.7
        p=a*(1-t)+q*t
        p[:,1]+=np.sin(t[:,0]*pi)*y+2.61*np.sin(t[:,0]*11.1+j)
        p[:,0]+=np.sin(t[:,0]*2*pi+.4)*6.67
        p[:,2]=np.maximum(.91,4.01-2.1*np.sin(t[:,0]*pi)+1.4*np.cos(t[:,0]*16.4+j))
        p[-1]=q
        L.pipe(p,L.lod(.54,1.13),Line if j%2 else LineDusk,3,caps=False)
    for j,s in enumerate((-1,1)):
        p=v([(-82,46*s,1.7),(-97,47*s,3.71),(-111,37*s,5.17),(-116,19*s,6.21),(-118,8*s,5.71)])
        L.tape(p,6.31,Tie,cross=v([1,-.74*s,0]),aim=Z,back=True)
        if L.hi:
            q=v([(-122,7*s,3.91),(-153,33*s,3.3),(-168,49*s,1.84),(-165,68*s,3.1),(-138,74*s,1.77),(-114,64*s,3.67),(-102,49*s,2.13)])
            L.tape(q,6.31,Lashing,cross=v([1,-s*.7,0]),aim=Z,back=True)
            L.box((-101,45*s,5.94),(11.74,7.37,3.1),Iron,.61,angles=(0,0,17*s))
            L.box((-101,45*s,7.6),(7.73,5.69,.87),Bronze,.34,angles=(0,0,17*s))
            L.ring((-119,10*s,6.77),4.37,3.61,.91,axis=Y,along=X,m=Bronze,count=8)

def spent(low):
    L=Relief('Spent',low)
    smoke(L)
    looseLines(L)
    clothPile(L)
    return L
