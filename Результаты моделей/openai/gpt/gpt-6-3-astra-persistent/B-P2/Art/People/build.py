"""Generate every infantry mesh and bake subtle self-occlusion per moving part."""
import argparse,subprocess,tempfile,os
from tailor import *
from head import head
from vest import vest,pelvis
from arms import arm,sleeve,glove
from legs import thigh,calf,boot
from canopy import chute
from far import POSES,state,writeHeader,HERE
from fieldkit import variants
from portrait import portraits

def generate():
    for low in (False,True):
        for fn in (head,vest,pelvis):yield fn(low)
        for side in (-1,1):
            for fn in (arm,sleeve,glove,thigh,calf,boot):yield fn(side,low)
        yield chute(low)
        yield from variants(low)
        yield from portraits(low)
    for name,args in POSES.items():yield state(name,args)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--no-ao',action='store_true')
    parser.add_argument('--only',nargs='*')
    args=parser.parse_args()
    subprocess.run([str(HERE/'compile.sh')],check=True)
    writeHeader()
    counts=[0,0]
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        tmp=Path(tmp)
        for loom in generate():
            name=loom.name+('Low' if loom.low else '')
            if args.only and name not in args.only:continue
            base=tmp/(name+'.bwm')
            tri=loom.write(base)
            if not name.startswith(('ManFar','ManChute','ManRest','ManGrip','ManToss','ManFlick','ManHeadMare','ManHeadRidge')) and 'Scout' not in name and 'Signal' not in name:
                counts[loom.low]+=tri
            if not args.no_ao and not name.startswith('ManChute'):
                dest=tmp/(name+'.occluded')
                radius,amount=(10,.31) if loom.low or name.startswith('ManFar') else (7.5,.49)
                if name.startswith(('ManGlove','ManRest','ManGrip','ManToss','ManFlick')):radius=3.41
                if name.startswith('ManVest'):radius=10.4
                subprocess.run([str(HERE/'bake'),str(base),str(dest),str(radius),str(amount),'112'],check=True)
                os.replace(dest,base)
            target=OUT/base.name
            if not target.is_file() or base.read_bytes()!=target.read_bytes():os.replace(base,target)
    print('Body triangles:',counts)
if __name__=='__main__':main()
