"""Generate wearable accessories, off-hand poses and compact original loot props."""
import argparse
from fit_hardware import *
from fit_optics import magnifier,magnifier_base
from fit_lights import spotlight,shine
from fit_grips import GRIPS,grip,pocket
from previews import bake

BACKING=M((87,89,73),.735,.017,'nylon',.94,.101)
TRIM=M((143,121,82),.79,.018,'cord',.956,.071)
TAG=M((191,82,33),.668,.017,'nylon',.939,.023)

def holder(g,length,width,title):
    """Sewn edge, split ring, retaining loops and a visible name strip."""
    x=length*.5;y=width*.5
    with g.group(at=(0.,-.241,0.)):
        box(g,(0,0,-.483),(length,width,.966),BACKING,b=.18,r=.82,steps=2)
        box(g,(0,0,-.246),(length-.427,width-.427,.667),TRIM,b=.151,r=.91,steps=2)
        box(g,(0,0,-.132),(length-1.046,width-1.046,.611),BACKING.tint(.774),b=.121,r=.748,steps=2)
        box(g,(0,-y+1.846,.216),(length-2.267,1.799,.229),FLAT,b=.073,r=.397,steps=2)
        mark(g,title,(.0,-y+1.853,.336),6.342,1.024,'top',rot=-90.,m=WHITE.tint(.919))
        for j in (-1,1):
            box(g,(j*(x-2.14),-y+1.864,.351),(.497,1.243,.17),TAG,b=.056,r=.079,steps=1)
            for k in (-1,1):
                yp=k*(y-1.461)
                # Recessed grommets keep their shape at pickup distance.
                cyl(g,'z',(j*(x-.781),yp,.177),.373,.18,BLAST,n=8)
                cyl(g,'z',(j*(x-.781),yp,.287),.19,.079,SLOT,n=6)
        with g.group(at=(x,1.016,-.391)):
            box(g,(.278,.0,0.),(1.727,2.369,.4),TAG,b=.126,r=.298,steps=2)
            for k in range(3):box(g,(.301+.223*k,0,.191),(.081,1.943,.071),STITCH)
            with g.group(rot=(0,12,0)):
                hose(g,[(.261,-1.136,0),(.73,-1.491,0),(1.546,-1.491,0),(2.046,-1.064,0),
                        (2.046,.971,0),(1.602,1.457,0),(.831,1.457,0),(.261,1.066,0)],.136,OIL,n=6)
        # A long fabric pull tab doubles as the hinge on the fabric envelope.
        box(g,(0,y-.658,.137),(length-4.383,1.109,.466),TRIM,b=.147,r=.23,steps=2)
        box(g,(0,y-.641,.353),(length-5.061,.144,.103),SEAM,b=.04)

def pickup(g,key):
    if key=='Cove':
        holder(g,21.331,10.96,'fitCan')
        with g.group(at=(-9.06,.841,2.331)):
            g.low=True
            shell_shape(g,0);g.low=False
            cyl(g,'x',(1.543,0,0),2.074,1.961,GUN,b=.13,n=16)
            for k in range(12):
                with g.group(rot=(0,0,k*30.)):
                    box(g,(1.573,0,2.073),(1.619,.323,.114),SMOKE if k else ORANGE)
            for j in (4.219,15.11):
                cyl(g,'x',(j,0,0),2.314,.977,TRIM,b=.046,n=18)
                for k in range(14):
                    with g.group(rot=(0,0,k*360/14.)):
                        box(g,(j,0,2.327),(.711,.387,.096),BROWN)
            stencil(g,'fitCan',9.36,2.161,5.631,.833,ang=57.)
            stencil(g,'fitCanID',9.36,2.161,5.631,.427,ang=34.)
            for xx in (6.091,12.41):cyl(g,'x',(xx,0,0),2.16,.19,BLAST,n=20)
    elif key=='AER':
        holder(g,12.38,13.418,'fit3x')
        for side in (-1,1):
            box(g,(side*1.94,.827,.401),(1.81,5.83,.744),TRIM,b=.183,r=.626,steps=2)
            box(g,(side*1.94,.827,.766),(1.531,5.411,.297),BACKING,b=.086,r=.37,steps=1)
        with g.group(at=(3.33,-.727,2.964),rot=(0,0,-90.)):
            g.low=True
            magnifier_base(g);magnifier(g);g.low=False
            cyl(g,'x',(-6.371,0,0),1.66,.171,SAGE,n=18)
            tube(g,'x',(-6.45,0,0),1.441,1.157,.147,BLUE,n=16)
            for k in range(15):
                with g.group(rot=(0,0,k*24.)):
                    box(g,(-5.747,0,2.396),(1.067,.43,.157),FLAT)
            for k in range(5):box(g,(-4.336+k*.703,2.713,-4.271),(.397,.08,.781),BLAST)
            cyl(g,'y',(-2.797,-2.131,0),.61,.474,BLACK,n=12,b=.124)
            cyl(g,'y',(-2.797,-2.387,0),.321,.203,GUN,n=12,b=.067)
            box(g,(-2.797,-2.503,0),(.514,.064,.089),DARK)
            stencil(g,'fit3x',-3.094,2.146,2.781,.461,ang=141.)
    elif key=='Beam':
        holder(g,14.479,10.617,'fitLamp')
        with g.group(at=(-.836,.64,1.867)):
            g.low=True
            spotlight(g);g.low=False
            cyl(g,'x',(-3.773,0,0),1.456,.986,GUN,n=16,b=.101)
            tube(g,'x',(6.129,0,0),1.686,1.227,.233,BLAST,n=18,b=.067)
            cyl(g,'x',(5.963,0,0),.394,.167,GOLD,n=12,b=.057)
            for k in range(11):
                with g.group(rot=(0,0,k*360/11.)):
                    box(g,(4.177,0,1.712),(2.171,.514,.163),SMOKE,b=.047)
            for xx in (-2.794,1.141):cyl(g,'x',(xx,0,0),1.519,.33,OIL,n=16,b=.077)
            for xx in (-2.634,-.061):cyl(g,'z',(xx,1.887,1.087),.279,.557,GUN,n=10,b=.077)
            box(g,(-.896,0,1.368),(3.511,1.139,.34),BLACK,b=.076,r=.171,steps=2)
            for k in range(7):box(g,(-2.074+k*.381,0,1.573),(.217,.866,.147),SMOKE if k else ORANGE)
            stencil(g,'fitLamp',-.923,1.418,3.126,.581,ang=37.)
            stencil(g,'fitSwitch',-.931,1.418,2.847,.314,ang=9.)

def emit(name,fn,*args,low=False,samples=88,part=None):
    g=Mesh('ArmFit'+name,low=low)
    fn(g,*args)
    d=g.data()
    if part=='pickup':
        p=d[0]['p']
        d=transform(d,at=-.5*(p.max(axis=0)+p.min(axis=0)))
    if samples:bake([d],samples=samples,strength=.34 if low else .44)
    if not low and part=='hardware':d=distress(d,seed=sum(map(ord,g.name)))
    write(g.name,d)
    print(g.name,len(d[1]),'tri',np.ptp(d[0]['p'],axis=0).round(3) if part=='pickup' else '',flush=True)
    return d

def build(samples=88,parts=()):
    if not parts or 'hardware' in parts:
        for i in CAN:
            emit('Can'+str(i),shell_shape,i,samples=samples,part='hardware')
            emit('Can'+str(i)+'Low',shell_shape,i,low=True,samples=min(18,samples))
        for i in (0,2):emit('Shoe'+str(i),magnifier_base,i,samples=samples,part='hardware')
        emit('MX',magnifier,samples=samples,part='hardware')
        for sidearm in (False,True):
            suffix='P' if sidearm else ''
            emit('Lamp'+suffix,spotlight,sidearm,samples=samples,part='hardware')
            emit('Lux'+suffix,shine,sidearm,samples=0)
    if not parts or 'grips' in parts:
        for key in GRIPS:emit('Grip'+key,grip,key,samples=samples,part='hand')
    if not parts or 'grips' in parts or 'pocket' in parts:emit('GripPocket',pocket,samples=samples,part='hand')
    if not parts or 'pickups' in parts:
        for key in ('Cove','AER','Beam'):emit(key,pickup,key,samples=samples,part='pickup')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('parts',nargs='*')
    parser.add_argument('--ao',type=int,default=88)
    args=parser.parse_args()
    build(args.ao,args.parts)
