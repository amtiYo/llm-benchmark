"""Generate pose sheets and optional Cycles stills from the shared C++ poses."""
import argparse
import io
import json
import os
from pathlib import Path
import subprocess
from PIL import Image,ImageDraw
from model import Mesh,Surface,CACHE

D=CACHE/'check'/'Ledge'
ASSETS=D/'art'


def block():
    """A ruler and two neutral slabs for collision inspection."""
    ASSETS.mkdir(exist_ok=True,parents=True)
    chalk=Surface('d1beb0',.86,.02)
    red=Surface('e57a52',.67,.17,tex=3)
    blue=Surface('485f6e',.58,.22)
    low=Surface('4f6362',.77,.04,tex=2)
    high=Surface('607473',.76,.04,tex=2)
    m=Mesh()
    for i in range(10):
        for j in range(20):
            center=(i*100+50,j*150-1425,-500)
            m.box(center,(100,150,1000),high if (i+j)&1 else low)
    for i in range(30):
        m.box((18,i*100-1450,.6),(34,100,1),red if i%2 else chalk)
        m.box((-1,i*100-1450,-52),(1.6,100,41),red if i%2 else chalk)
    m.write('ledge_panel',prefix='',target=ASSETS)
    m=Mesh()
    for i in range(12):
        for j in range(12):
            m.box((i*250+125,j*250-1375,-32),(250,250,64),blue if (i+j)&1 else low)
    m.write('ledge_landing',prefix='',target=ASSETS)


def frame(mode,t,rise=1.15,depth=0.,drop=0.,approach=.56,advance=.64,right=1,
          yaw=0.,pitch=0.,gear=0,fov=None,aspect=1.6,width=440,variant=1,distance=2.):
    if not (ASSETS/'ledge_panel.rip').exists():block()
    if fov is None:fov=95. if mode=='fp' else 56.
    args=(mode,t,rise,depth,drop,approach,advance,right,yaw,pitch,gear,fov,aspect,width,variant,distance)
    env=dict(os.environ,RIPTIDE_SUIT_MESHES=str(ASSETS))
    result=subprocess.run([D/'ledge',*map(str,args)],env=env,cwd=Path(__file__).resolve().parents[2],
                          stdout=subprocess.PIPE,check=True)
    return json.loads(result.stdout) if width==0 else Image.open(io.BytesIO(result.stdout)).copy()


def sheet(name,mode,times,columns=4,width=380,cycles=False,**options):
    if cycles:
        frames=[]
        for i,u in enumerate(times):
            scene=frame(mode,u,width=0,**options)
            scene['id']=name+'_'+str(i)
            frames.append(scene)
        height=round(width/options.get('aspect',1.6))
        (D/(name+'.json')).write_text(json.dumps(dict(size=[width,height],samples=5,frames=frames,
                                                       detail=True,staging='art')))
        return
    images=[frame(mode,t,width=width,**options)for t in times]
    w,h=images[0].size
    n=min(columns,len(images))
    out=Image.new('RGB',(n*w,((len(images)+n-1)//n)*h))
    for i,im in enumerate(images):
        d=ImageDraw.Draw(im)
        d.text((7,5),f'{mode}  {times[i]:.3f}',(242,246,247))
        out.paste(im,(i%n*w,i//n*h))
    out.save(D/(name+'.png'))


def study():
    """Make pose strips and a render manifest from the very same pose outputs."""
    for i,(rise,depth,drop) in enumerate([(1.28,0.,0.),(2.07,0.,0.),(.85,.65,.79)]):
        for mode in ('side','fp'):
            sheet(mode+str(i),mode,[.06,.12,.17,.24,.31,.405,.49,.559,.623,.684,.75,.811,.844,.881,.921,.983],
                  rise=rise,depth=depth,drop=drop,width=337)
    poses=[
        ('fp',1.31,0.,0.,.246,95), ('fp',2.08,0.,0.,.324,95), ('fp',.82,.76,.82,.629,95),
        ('front',1.31,0.,0.,.384,64), ('detail',1.31,0.,0.,.284,65),
        ('three',2.1,0.,0.,.37,58), ('three',.82,.76,.82,.56,58), ('front',.82,.76,.82,.623,58)]
    frames=[]
    for i,(mode,rise,depth,drop,t,fov) in enumerate(poses):
        scene=frame(mode,t,rise,depth,drop,fov=fov,width=0)
        scene['id']='study'+str(i)
        frames.append(scene)
    (D/'study.json').write_text(json.dumps(dict(size=[936,585],frames=frames,samples=6,detail=True,staging='art')))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mode',choices=('side','fp','three','front','detail','over'))
    cli.add_argument('times',nargs='+',type=float)
    cli.add_argument('--name',default='ledge')
    cli.add_argument('--width',type=int,default=380)
    cli.add_argument('--columns',type=int,default=4)
    cli.add_argument('--rise',type=float,default=1.15)
    cli.add_argument('--depth',type=float,default=0.)
    cli.add_argument('--drop',type=float,default=0.)
    cli.add_argument('--aspect',type=float,default=1.6)
    cli.add_argument('--pitch',type=float,default=0.)
    cli.add_argument('--yaw',type=float,default=0.)
    cli.add_argument('--cycles',action='store_true')
    sheet(**vars(cli.parse_args()))
