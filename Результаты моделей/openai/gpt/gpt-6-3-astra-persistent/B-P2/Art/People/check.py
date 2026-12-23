"""Generate compact contact sheets from the production pose script."""
import struct,math,sys,subprocess
from pathlib import Path
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
MODELS=HERE.parent.parent/'Content'/'Models'

def state(mode=0,time=0,phase=0,seed=0,forward=0,right=0,aim=1,pitch=0,crouch=0,fire=0,reload=0,death=0,armed=1,yaw=90,elev=0,span=205,target=(10,0,90),
          weapon=0,lean=0,hit=0,hitYaw=0,rise=-1,push=0,exit=1,deploy=1,vault=0,climb=0,reach=60,dismount=0,rung=30.5,top=100000,signal=0,low=0,
          prone=0,crawl=0,slide=0,bash=0,wall=0,contact=0,night=-1,cast=0,short=0):
    return [mode,time,phase,seed,forward,right,aim,pitch,crouch,fire,reload,death,armed,weapon,lean,hit,hitYaw,rise,push,exit,deploy,vault,climb,reach,dismount,rung,top,signal,prone,crawl,slide,bash,wall,contact,night,cast,short,yaw,elev,span,*target,low]

def sheet(path,states,w=200,h=225,cols=6,ss=2):
    buf=b''.join(struct.pack('44d',*s) for s in states)
    raw=subprocess.check_output([str(HERE/'review'),str(MODELS),str(w*ss),str(h*ss)],input=buf)
    n=len(states)
    im=Image.frombytes('RGB',(w*ss,h*n*ss),raw)
    out=Image.new('RGB',(w*cols,h*math.ceil(n/cols)))
    for i in range(n):
        tile=im.crop((0,h*i*ss,w*ss,h*(i+1)*ss)).resize((w,h),Image.Resampling.LANCZOS)
        out.paste(tile,(w*(i%cols),h*(i//cols)))
    out.save(HERE/path)
if __name__=='__main__':
    group=sys.argv[1] if len(sys.argv)>1 else 'walk'
    if group=='walk':
        states=[state(time=i*.04,phase=i*math.tau/12,forward=f,aim=0,yaw=-90) for f in [162,565] for i in range(12)]
        sheet('walk.png',states)
    elif group=='variety':
        states=[state(1,seed=i,yaw=(i%2*2-1)*21,elev=7,span=176,target=(18,0,75)) for i in range(12)]
        states.extend(state(2,seed=i,yaw=-21,elev=8) for i in range(6))
        sheet('variety.png',states)
    elif group=='fall':
        states=[state(5,seed=j,yaw=76,elev=16,span=210,death=i/5,target=(0,0,75)) for j in range(4) for i in range(6)]
        sheet('fall.png',states,w=245,h=205)
    elif group=='air':
        states=[state(3,seed=i,yaw=-45,elev=9,forward=i*460) for i in range(6)]
        states.extend(state(4,seed=i,yaw=i*60,elev=-9,span=231,target=(0,0,100)) for i in range(6))
        states.extend(state(6,phase=i*math.tau/6,yaw=-90,elev=5,span=150,target=(0,0,-18)) for i in range(6))
        sheet('air.png',states,w=240,h=205)
    elif group=='combat':
        states=[state(0,aim=j,pitch=p,yaw=-71,elev=6) for j in (0,1) for p in (-62,-36,-13,0,41,77)]
        states.extend(state(0,aim=1,reload=r/7,yaw=69,elev=6) for r in range(1,7))
        states.extend(state(0,phase=i*math.tau/6,right=370,yaw=0,crouch=.3) for i in range(6))
        sheet('combat.png',states,w=220,h=240)
    elif group=='cabin':
        states=[state(1,time=1,seed=k,yaw=angle,elev=7,span=125,target=(19,0,97)) for angle in [14,85] for k in range(10)]
        states.extend(state(2,time=1+2*i,seed=k,yaw=67,elev=7,span=123,target=(15,0,122)) for k in (10,11) for i in range(5))
        sheet('cabin.png',states,w=225,h=275,cols=5)
    elif group=='arms':
        states=[state(0,seed=j,yaw=y,elev=9,weapon=j,span=138,target=(19,0,129)) for y in [58,-75,5] for j in range(8)]
        sheet('tools.png',states,w=230,h=210,cols=8)
    elif group=='weapons':
        states=[state(0,phase=.34,seed=1,aim=1,forward=speed,crouch=duck,
                      yaw=-78,elev=7,span=205,target=(39,0,87),weapon=g,low=lod)
                for g in [6,7] for lod in [0,2] for speed,duck in [(0,0),(0,1),(546,0),(235,1)]]
        sheet('paired.png',states,w=236,h=220,cols=4)
    elif group=='drop':
        states=[state(0,armed=0,seed=5,yaw=-75,crouch=1-i/5,phase=2.3*i,forward=404*i/5,rise=i/5) for i in range(6)]
        states.extend(state(0,armed=0,seed=5,yaw=-75,phase=i*.56,forward=404,push=i/5) for i in range(6))
        states.extend(state(3,armed=0,seed=5,yaw=-75,forward=500,exit=i/5) for i in range(6))
        states.extend(state(4,armed=0,seed=5,yaw=-75,forward=500,deploy=i/5,span=230,target=(0,0,115)) for i in range(6))
        sheet('drop.png',states,w=221,h=227)
    elif group=='ladder':
        states=[state(7,seed=1,yaw=y,elev=3,climb=61*i/6,span=223,target=(25,0,95)) for y in [80,154,8] for i in range(6)]
        states.extend(state(8,seed=j,yaw=60*j,elev=5,span=155,target=(-12,0,45)) for j in range(6))
        sheet('ladder.png',states,w=199,h=243)
    elif group=='rest':
        states=[state(5,seed=j,yaw=y,elev=e,span=225,death=1,target=(0,0,23)) for y,e in [(0,82),(86,9),(-42,14)] for j in range(6)]
        sheet('rest.png',states,w=260,h=221)
    elif group=='injured':
        states=[state(0,seed=j,hit=i/6,hitYaw=a,phase=i*.35,forward=267,yaw=37,elev=7) for j,a in enumerate((0,90,180,270)) for i in range(6)]
        sheet('injured.png',states)

    elif group=='direct':
        states=[state(2,seed=j,yaw=y,signal=i/5,span=184,target=(6,0,118)) for j in [10,11] for y in [13,77] for i in range(6)]
        sheet('direct.png',states,w=231,h=255)
    elif group=='deck':
        states=[state(7,seed=1,yaw=y,elev=5,climb=2140-198+198*i/5,rung=2140/70,reach=62,top=2140,span=208,target=(25,0,95)) for y in [84,152] for i in range(6)]
        states.extend(state(7,seed=1,yaw=y,elev=5,climb=2140,rung=2140/70,reach=62,top=2140,dismount=i/5,span=208,target=(25,0,95)) for y in [84,152] for i in range(6))
        sheet('deck.png',states,w=204,h=229)
