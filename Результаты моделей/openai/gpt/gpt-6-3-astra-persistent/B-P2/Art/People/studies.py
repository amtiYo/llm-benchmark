"""Generate review renders with Blender and the local infantry pose harness."""
from check import *

def render(name,args,yaw,pitch,span,focus,aspect,palette=0,extra=[]):
    params=[str(HERE/'render.sh'),'--width',str(round(718*aspect)),'--height','718',
        '--out',name+'.png','--yaw',str(yaw),'--elev',str(pitch),'--target',*map(str,focus),
        '--span',str(span),'--samples','8','--palette',str(palette),'--ground']
    if isinstance(args,str):params+=['--mesh',args]
    else:
        if '--helmet' in extra:args['night']=1
        params+=['--pose',','.join(str(v) for v in state(**args)[:37])]
    subprocess.run(params+extra,check=True)
if __name__=='__main__':
    views=dict(
        prone=(dict(prone=1,aim=1,seed=0),-66,8,146,(15,0,32),1.99),
        crawl=(dict(prone=1,crawl=1,phase=1.27,seed=1,aim=.05,forward=91),63,13,140,(16,-4,30),1.91,1),
        marksman=(dict(prone=1,weapon=7,aim=1,seed=0),-19,4,91,(54,0,35),1.67,2),
        skid=(dict(slide=.471,forward=491,aim=.08,phase=3.72,seed=2,weapon=6),65,11,132,(18,0,51),1.66,1),
        charge=(dict(bash=.34,aim=.03,seed=1),10,9,119,(29,1,132),1.31,0),
        visor=(dict(wall=.4,aim=0,seed=3),33,8,81,(4,0,157),1.39,0,['--helmet']),
        readyNV=(dict(aim=.8,seed=3,weapon=0),-42,6,79,(41,0,148),1.81,0,['--helmet']),
        lowNV=(dict(prone=1,aim=1,seed=3,weapon=0),43,15,84,(57,0,36),1.79,1,['--helmet']),
        distantprone=('ManFarProne',69,14,145,(13,0,31),1.89,2),
    )
    for k in sys.argv[1:]:
        render(k,*views[k])
