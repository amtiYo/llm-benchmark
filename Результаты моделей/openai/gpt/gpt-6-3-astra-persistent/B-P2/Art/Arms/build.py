"""Generate and validate the BWM files for game-side static mesh creation."""
from carbine import *
from hands import *
from dmr import *
from smg import *
from pistol import *
from launcher import *
from lmg import *
from shotgun import shotgun,shotgun_hands
from bolt import bolt,bolt_hands
from previews import bake,default
import argparse,sys,time

def make(key,fn,samples=24,hands=None):
    start=time.monotonic()
    name='Arm'+key
    meshes=[Mesh(name+s) for s in ('','Mag','Bolt')]
    fn(*meshes)
    if hands:
        l=Mesh(name+'L');r=Mesh(name+'R')
        hands(l,r);meshes+=[l,r]
    data=[g.data() for g in meshes]
    print(key,'triangles',sum(len(i) for v,i in data),[(g.name,len(v),len(i)) for g,(v,i) in zip(meshes,data)],flush=True)
    if samples:
        bake(data,samples=samples)
    for g,d in zip(meshes,data):
        if g.name in (name,name+'Mag',name+'Bolt'):
            d=distress(d,seed=sum(map(ord,g.name)))
        write(g.name,d)
    low=Mesh(name+'Low',low=True);fn(low,low,low)
    d=low.data()
    if samples:bake([d],samples=min(samples,16),strength=.27)
    write(low.name,d)
    print(key,'low',len(d[1]),'took %.2fs'%(time.monotonic()-start),flush=True)

models={
    'Carbine':(carbine,carbine_hands),
    'DMR':(dmr,dmr_hands),
    'SMG':(smg,smg_hands),
    'Pistol':(pistol,pistol_hands),
    'Tube':(launcher,launcher_hands),
    'LMG':(lmg,lmg_hands),
    'Shotgun':(shotgun,shotgun_hands),
    'Bolt':(bolt,bolt_hands),
}
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('keys',nargs='*')
    parser.add_argument('--ao',type=int,default=24)
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    for key in args.keys or models.keys():
        fn,hands=models[key]
        make(key,fn,samples=args.ao,hands=hands)
        if args.preview:default(key)
