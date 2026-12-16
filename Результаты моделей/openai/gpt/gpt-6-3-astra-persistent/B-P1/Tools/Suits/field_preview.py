"""Generate Blender study recipes from original uniform exports."""
from pathlib import Path
import argparse
import json
import numpy as np
from scipy.spatial.transform import Rotation
from field import STAGE


def portrait():
    frames=[]
    for name,yaw,mid in [('front',0.,False),('turn',42.,False),('rear',149.,False),
                         ('profile',-78.,False),('mid',24.,True)]:
        objects=[]
        for i in range(8):
            matrix=np.eye(4)
            matrix[:3,:3]=Rotation.from_euler('z',yaw,degrees=True).as_matrix()
            matrix[:3,3]=[0.,(.5*3-i%4)*.437,.202-.404*(i//4)]
            model=f'suit_runner_helmet{i}'+('_mid' if mid else '')
            objects.append(dict(name=model,matrix=matrix.ravel().tolist()))
        frames.append(dict(id='headgear_'+name,eye=[2.725,0.,.336],look=[0.,0.,.137],fov=36.8,objects=objects))
    return dict(frames=frames,size=[1280,662],samples=6)


def grid(path):
    from model import Mesh,Surface
    surface=(Surface('4a5a58',.72,.03),Surface('596761',.72,.03))
    m=Mesh(0)
    for i in range(-13,13):
        for j in range(-13,13):
            m.label(np.array([[i,j],[i+1,j],[i+1,j+1],[i,j+1]])*250.,-.1,surface[(i+j)&1],face='xy')
    m.write('grid',target=path,prefix='')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--grid',type=Path)
    parser.add_argument('names',nargs='*')
    args=parser.parse_args()
    if args.grid:
        grid(args.grid)
        return
    recipe=portrait()
    if args.names:
        recipe['frames']=[f for f in recipe['frames'] if f['id'][9:] in args.names]
    (STAGE/'helmets.json').write_text(json.dumps(recipe))


if __name__=='__main__': main()
