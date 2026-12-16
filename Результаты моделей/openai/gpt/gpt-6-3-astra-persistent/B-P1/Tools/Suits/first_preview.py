"""Frame contact sheets or a Cycles recipe from the independent pose bench.

python -B Tools/Suits/first_preview.py surge aim 0 .45 .8 1
python -B Tools/Suits/first_preview.py vortex recharge .41 --cycles
"""
import argparse
import io
import json
import os
from pathlib import Path
import subprocess
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[2]
TESTS=ROOT/'Saved'/'Tests'/'Suits'/'check'/'First'
DEVICES=['surge','breaker','prism','vortex','loop']


def frame(index,mode,u,width=480,fov=95,aspect=1.6,level=1,count=-1,reserve=120,rig='first',stage=False):
    executable=TESTS/rig
    env=dict(os.environ)
    if stage: env['RIPTIDE_SUIT_MESHES']=str(TESTS/'art')
    args=[str(v) for v in [index,mode,u,fov,aspect,level,count,reserve,width]]
    data=subprocess.run([executable,*args],cwd=ROOT,env=env,check=True,stdout=subprocess.PIPE).stdout
    return json.loads(data) if not width else Image.open(io.BytesIO(data)).copy()


def sheet(index,mode,times,width=480,name=None,columns=3,cycles=False,**options):
    name=name or (DEVICES[index] if index>=0 else 'swim')+'_'+mode
    if cycles:
        frames=[]
        for i,u in enumerate(times):
            recipe=frame(index,mode,u,0,**options)
            recipe['id']=name+'_'+str(i)
            frames.append(recipe)
        (TESTS/(name+'.json')).write_text(json.dumps(dict(size=[width,round(width/options.get('aspect',1.6))],
                                                          frames=frames,samples=6,detail=True,staging='art' if options.get('stage') else '')))
        return
    images=[frame(index,mode,u,width,**options) for u in times]
    w,h=images[0].size
    n=min(columns,len(images))
    out=Image.new('RGB',(n*w,((len(images)+n-1)//n)*h))
    for i,im in enumerate(images):
        if len(images)>1:
            d=ImageDraw.Draw(im)
            d.text((8,7),f'{mode}  {times[i]:.3f}',(242,246,247))
        out.paste(im,(i%n*w,i//n*h))
    out.save(TESTS/(name+'.png'))


def gallery(stage=False):
    """Prepare a set of silhouettes, display states and animation contacts for studio.py."""
    frames=[]
    for i,(k,mode,u) in enumerate([(0,'idle',.0),(1,'aim',1.),(3,'inspect',.442),
                                  (0,'recharge',.41),(0,'aid',.355),(4,'catch',.076),
                                  (2,'aim',1.),(1,'zoom',.129),(2,'inspect',.437),
                                  (1,'inspect',.283),(0,'inspect',.39),(3,'empty',0)]):
        f=frame(k,mode,u,width=0,stage=stage)
        f['id']='studio'+str(i)
        frames.append(f)
    (TESTS/'studio.json').write_text(json.dumps(dict(size=[1104,690],frames=frames,samples=6,
                                                      detail=True,staging='art' if stage else '')))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('gear',choices=DEVICES+['none'])
    cli.add_argument('mode')
    cli.add_argument('times',nargs='+',type=float)
    cli.add_argument('--width',type=int,default=480)
    cli.add_argument('--columns',type=int,default=3)
    cli.add_argument('--aspect',type=float,default=1.6)
    cli.add_argument('--level',type=int,default=1)
    cli.add_argument('--count',type=int,default=-1)
    cli.add_argument('--reserve',type=int,default=120)
    cli.add_argument('--name')
    cli.add_argument('--rig',default='first')
    cli.add_argument('--stage',action='store_true')
    cli.add_argument('--cycles',action='store_true')
    args=vars(cli.parse_args())
    device=args.pop('gear')
    sheet(DEVICES.index(device) if device!='none' else -1,**args)
