"""Braced gloves for the run-up, two-handed catch and push over a ledge.

The local +X axis runs from wrist to fingertips. The origin is at the
wrist hinge. In a planted pose the underside of the grip pads rests
44.8 mm below that hinge. The left glove is the source for both sides.
"""
from pathlib import Path
import argparse
import numpy as np
from model import Mesh,CACHE,OUT,unit
from gloves import palm,WEAVE,PLATE,FLEX,THREAD,PACIFIC,SEAL,PIPING,PAD
from verify import inspect


def pressed(glove):
    """Compress rubber near contact and spread the glove laterally.

    Transform normals with the inverse-transpose Jacobian. Leave the wrist
    and grip hardware above the contact region in their original shapes.
    """
    def smooth(a,b,v):
        t=np.clip((v-a)/(b-a),0.,1.)
        return t*t*(3.-2.*t)

    def load(p):
        x,y,z=p.T
        fingers=smooth(77.,129.,x)
        inside=smooth(29.,64.,y)
        # A progressive taper lowers the fingertips without twisting the
        # knuckle guards. The thumb and finger pads carry most of the load.
        down=12.6*fingers+.7*inside+1.3*smooth(0.,51.,x)
        delta=z+42.33-down
        heel=3.1
        surface=.31*delta+.345*(delta+np.sqrt(delta*delta+heel*heel))-42.33
        spread=y*(1.+.113*fingers+.058*inside)
        at=x+1.7*smooth(45.,96.,x)*smooth(8.,-23.,z)
        return np.column_stack((at,spread,surface))

    data,tris=glove.arrays()
    pts=data[:,:3]*1e3
    diff=np.eye(3)*.008
    jac=np.stack([(load(pts+h)-load(pts-h))/.016 for h in diff],axis=1)
    data[:,3:6]=unit(np.linalg.solve(jac,data[:,3:6,None])[:,:,0])
    data[:,:3]=load(pts)*1.e-3
    result=Mesh()
    result.v.append(data)
    result.t.append(tris)
    result.count=len(data)
    return result


def crowd(hand):
    """A low-cost hand with the same contact patch and silhouette."""
    hand.body([(-24,29,25),(-11,34,27),(12,37,29,2,-3),(44,48,32,1,-7),
               (71,47,29,0,-12),(84,43,23,0,-12),(93,34,16,2,-13)],
              WEAVE,n=10,power=.74)
    hand.body([(6,27,6,0,20),(26,32,10,1,22),(49,32,9,1,18),(67,26,6,0,16)],
              PACIFIC,n=8,power=.73)
    with hand.at((38,0,26),(0,9,0)):
        hand.box((0,0,0),(41,43,11),SEAL,3)
        for i in range(-1,2):
            hand.box((0,i*7,6),(15,4,1.3),THREAD)
        hand.box((-12,0,6),(3,21,1.4),PIPING)
    for i,(x,y,r,d,fan) in enumerate([(84,31.9,11.6,88,15),(88,10.4,11.9,94,5),
                                       (82,-11.2,10.7,89,-8),(72,-32.,9.7,71,-23)]):
        hand.ball((x-8.,y*.96,9.),(18,11,14),FLEX,8,4,.83)
        hand.ball((x-8.,y*.96,17.),(12,9,7),PLATE,7,4,.8)
        route=[(x+d*u,y+fan*u,z-i*.69) for u,z in
               [(-.12,-12.),(.10,-12.),(.42,-17.),(.71,-28.),(.94,-34.),(1.,-35.)]]
        hand.pipe(route,r*np.array([1.13,1.17,1.09,1.,.79,.49]),WEAVE,7,up=(0,0,1))
        hand.pipe([(x+d*.21,y+fan*.21,-3.),(x+d*.41,y+fan*.41,-7.),
                   (x+d*.62,y+fan*.62,-15.)],[4,6,3],PAD,5)
    hand.pipe([(12,19,-6),(23,34,-13),(39,50,-20),(52,65,-24),
               (74,78,-29),(86,83,-31),(95,85,-33)],
              [17,18,16,15,12,10,7],WEAVE,7,up=(0,0,1))
    hand.pipe([(40,51,-11),(56,66,-12),(77,78,-20)],[5,7,4],PAD,5)


def build(samples=64, target=OUT):
    target=Path(target)
    target.mkdir(parents=True,exist_ok=True)
    full=Mesh()
    with full.at(rot=(-90,0,0)):
        palm(full,opened=True)
    model=pressed(full)
    simple=Mesh(detail=0)
    crowd(simple)
    for suffix,sign in (('l',1),('r',-1)):
        for fine,source in ((True,model),(False,simple)):
            assembled=Mesh()
            with assembled.at(scale=(1,sign,1)):
                assembled.append(source)
            name=('ledge_' if fine else 'ledge_palm_')+suffix
            path=assembled.write(name,ao=min(samples,64 if fine else 36),
                                 reach=.031,weight=.60,close=fine,target=target)
            assert not inspect(path)[-1],path


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--samples',type=int,default=64)
    args.add_argument('--publish',action='store_true')
    a=args.parse_args()
    build(a.samples,OUT if a.publish else CACHE/'check'/'Ledge'/'art')
