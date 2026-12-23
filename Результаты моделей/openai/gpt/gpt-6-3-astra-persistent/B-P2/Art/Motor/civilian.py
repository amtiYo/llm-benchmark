"""Generate, validate and optionally inspect the original local road fleet."""
import argparse
from civic_light import *
from wreck_core import ramp,between,clip
from validate import check
from look import view

def fragments(c):
    if not c.burnt or not c.full:return
    # In situ remains of the wheel covers and fractured front valance.
    for sign in S:
        for i in range(2 if sign<0 else 1):
            p=V(c.x-33-i*14,sign*(c.y-4),c.clear+4)
            with frame(p,X,sign*12):
                path=[V(0,0,8),V(14,0,5),V(11,0,-6),V(5,0,-4),V(-3,0,-8)]
                prism(path,Y*1.3,CHARRED)
        q=V(c.x-13,sign*c.y*.79,c.clear+17)
        seam([q,q+V(12,sign*2,-8),q+V(9,sign*2,-14),q+V(19,sign*3,-19)],1.8,DARKSTEEL)
        x=c.axles[1]-c.arch-16
        p=V(x,sign*(c.y-3.1),c.clear+8)
        q=p+V(-59,sign*8,-7)
        bar(p,q,3.8,7.1,ROUGH)
        box(q,(5,6.1,4.2),CHARRED,1.)
        # Weathered, lightly deformed sill edges continue behind the break.
        bar(q,q+V(-18,-sign*3,3),3.7,5.6,DARKSTEEL)
def deformation(c,p):
    x,y,z=p.T
    f=np.sign(x);sign=np.sign(y)
    q=p.copy()
    # Soften the four formed corners across panel boundaries.
    xf=c.x-np.where(x>0,c.nose,c.tail)
    yf=np.where(x>0,c.pts[-1][1],c.pts[0][1])-1.86
    r=12.4 if c.k<=1 else 13.9
    corner=np.exp(-((np.abs(x)-xf)/r)**2-((np.abs(y)-yf)/r)**2)
    q[:,0]-=f*corner*(2.71 if c.k<2 else 2.16)
    q[:,1]-=sign*corner*(2.38 if c.k<2 else 2.1)
    if not c.hurt:return q
    a,b=c.axles
    front=np.exp(-((x-c.x+9)/(.128*c.x+17.))**2-((y+.66*c.y)/(.64*c.y))**2)
    back=np.exp(-((x+c.x-19)/(.104*c.x+28))**2-((y-.71*c.y)/(.5*c.y))**2)
    side=np.exp(-((x-.1*b)/(.178*c.x+15))**2-((y+.93*c.y)/(.34*c.y))**2)
    amount=1.0 if c.burnt else .57
    base=(90,90,115,126,126,130)[c.k]
    # The shoulder stroke folds into the wheel arch at the contact point.
    h=amount*ramp(z,c.clear-5,c.clear+30)
    pucker=np.sin(.136*x+.094*y+.064*z)
    shunt=1.05 if c.k<2 else 1.24
    q[:,0]+=h*((-24.8+3.8*pucker)*front+(16.+2.64*pucker)*back)*shunt
    q[:,1]+=h*((14.3-3.8*pucker)*front-8*back+(12.2+1.6*pucker)*side)
    q[:,2]+=h*((6.5+pucker*6.02)*front-(7.6+1.78*pucker)*back)
    # A raised ridge on the buckled bonnet. Glass and roof stay attached.
    hood=between(p,(c.x-32,-.31*c.y,c.pts[-1][2]+8),(31,.71*c.y,26))
    q[:,2]+=amount*hood*(12.1+3.61*np.cos(x*.231+y*.051))
    if c.burnt:
        crown=ramp(z,base-2,c.h-12)
        span=min(1.,210./c.x)
        crush=np.cos(x*.041*span+y*.012)*np.cos(y*.037)
        q[:,0]+=crown*(4.4*crush-3.72+3.96*np.sin(y*.009))
        q[:,1]+=crown*(3.74-2.7*np.sin(z*.09+x*.034))
        q[:,2]-=c.drop+crown*(c.crush+4.9*crush+4.21*np.cos(x*.088*span+y*.061))
        lift=between(p,(b,-c.track,c.r-16),(40,32,28))
        q[:,2]+=lift*1.22
    return q

def age(c,v):
    """Match the cooling pattern across doors, glass, equipment and chassis."""
    if not c.hurt:return
    x,y,z=v['p'].astype('d').T
    p=v['p'].astype('d')
    u,w=v['uv'].astype('d').T*SIZE
    rgb=v['c'][:,:3].astype('d')
    hot=between(p,(c.x*.71,-c.y*.51,c.h*.49),(108.,128.,101.))
    hot+=between(p,(-c.x*.39,c.y*.72,c.h*.64),(157.,134.,112.))*.63
    hot=clip(hot)
    stain=(np.sin(x*.024+y*.043-z*.021)+np.cos(x*.043-y*.063+z*.035))*.5
    streak=np.cos(x*.13+y*.154+z*.0067+np.sin(.031*x))
    high=.32*np.sin(.221*x-.154*y+.19*z)+.27*np.cos(.321*z-.19*x-.18*y)+.21*np.cos(.29*x+.28*y-.37*z)
    if not c.burnt:
        # Keep the original colour visible under the soot in the damaged paint.
        smoke=clip(.031+.79*hot**1.67+.12*stain+.06*streak+.09*high)
        rgb=rgb*(1.-smoke[:,None])+(np.asarray([45.,43.,39.])*smoke[:,None])
        v['c'][:,:3]=np.clip(rgb,8,255).astype('u1')
        v['m'][:,0]=clip(v['m'][:,0]+smoke*.313)
        return
    # Exposed paint has a rust bloom. Inset fittings retain a little bare metal.
    oxide=(u>1536.)&(u<1920.)&(w<512.)
    monochrome=(u>1984.)&(w<64.)
    hub=(u>896.)&(u<1152.)&(w>1792.)
    dark=clip(.37*hot+.23*stain+.069*streak+.116*high)
    base=clip(.34+.27*stain-.22*hot+.14*high+.157*streak)
    luma=rgb.mean(axis=1)
    fittings=clip((luma-27)/109.)
    bare=clip((v['m'][:,1]-.34)*1.71)*clip(.6+.58*high-.48*hot)
    ash=np.asarray([52.,48.,44.])+np.asarray([69.,41.,22.])*base[:,None]
    ash=ash*(.53+.68*fittings+.11*high+.49*bare-.38*dark)[:,None]
    ash[~monochrome]*=1.34
    ash[oxide]=rgb[oxide]*(1.04-.72*dark[oxide]+.13*base[oxide])[:,None]
    ash[hub]=rgb[hub]*(.94-.32*dark[hub])[:,None]
    v['c'][:,:3]=np.clip(ash,13,255).astype('u1')
    v['m'][:,0]=clip(.71+.08*dark+.091*high-.16*bare)
    v['m'][:,1]=clip(.21+.22*fittings+.32*bare-.11*dark)
    v['m'][:,2]=0
    v['m'][:,3]=.97

def finish(c):
    v=np.frombuffer(b''.join(c.obj.v),dtype=DTYPE).copy()
    age(c,v)
    move(v,lambda p:deformation(c,p))
    # Restore the outside winding on narrow triangles where a collision
    # creased the panel past the plane of one of its original corners.
    i=np.reshape(c.obj.i,(-1,3))
    p=v['p'].astype(float)[i];n=v['n'].astype(float)[i].mean(axis=1)
    area=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    folded=np.sum(area*n,axis=1)>0
    assert folded.sum()<=len(i)*.005
    i[folded]=i[folded,::-1]
    c.obj.i=i.ravel().tolist()
    c.obj.v=[row.tobytes() for row in v]

def make(k,variant,full):
    c=Car(k,variant,full)
    c.wall();c.wheels()
    if k<3:light(c)
    elif k==3:
        from civic_van import van
        van(c)
    else:
        from civic_heavy import heavy
        heavy(c)
    fragments(c);finish(c)
    return c

def pavement():
    m=begin('Paving')
    panel((0,0,-.7),X*25000,Y*25000,paint('a39b88',.88),Z)
    path=WORK/'pave.bwm';m.save(path)
    return path

def review(c,path,angles=None):
    ground=pavement()
    l=c.x*2
    for t in angles or [1]:
        name=c.tag.lower()+('rear' if t<0 else '')
        y=1 if c.variant==0 else -1
        view(name,[(path,O),(ground,O)],(l*.91*t,l*y*.953,l*.441),(l*.048*t,0,c.h*.451),46,
             size=(1152,677),samples=2,atlas='MotCivil',dir=(.69*t,.86*y,.834))

def publish(c,preview=0,dry=False):
    if dry:
        path=WORK/'trial.bwm';c.obj.save(path)
    else:path=save(22 if c.full else 12,33,.49)
    result=check(path)
    if max(result[2:]):print('check',c.tag,result,flush=True)
    if preview:review(c,path,S if preview==2 else None)
    return result

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('kinds',type=int,nargs='*')
    parser.add_argument('--variants',type=int,nargs='+')
    parser.add_argument('--lod',choices=['both','full','low'],default='both')
    parser.add_argument('--dry',action='store_true')
    parser.add_argument('--preview',action='count')
    a=parser.parse_args()
    checks=[]
    for k in a.kinds or range(6):
        for v in a.variants or range(5 if k==3 else 4):
            for full in {'both':(True,False),'full':(True,),'low':(False,)}[a.lod]:
                model=make(k,v,full)
                checks.append(publish(model,a.preview,a.dry))
    total=np.sum(checks,axis=0)
    print(total)
    assert max(total[2:])==0
if __name__=='__main__':main()
