"""Signal utilities for equipment cues. No audio devices or audio players."""
import os,sys,pathlib
for tag in ('VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'):os.environ[tag]='1'
sys.path.append(str(pathlib.Path(__file__).resolve().parent.parent/'Arms'))
import studio,kit_sources as catalog
from studio import *
from acoustics import *
import foley
from reports import VOICES
ROOT=catalog.ROOT
WORK=catalog.WORK
RAW=catalog.RAW
READY=catalog.READY
WORK.mkdir(exist_ok=True)
READY.mkdir(exist_ok=True)

def bounce(name,x,**kw):
    before=studio.READY,studio.WORK
    try:
        studio.READY=READY
        studio.WORK=WORK
        return studio.export(name,x,**kw)
    finally:studio.READY,studio.WORK=before

def clip(name):
    with wave.open(str(READY/(name+'.wav')),'rb') as f:
        assert f.getframerate()==RATE and f.getsampwidth()==2 and f.getnchannels()==1
        return np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(np.float64)/32768.

@lru_cache(maxsize=7)
def donor(name):
    path=RAW/(name+'.mp3')
    assert catalog.digest(path)==catalog.donors()[name]['sha256']
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-threads','1','-i',str(path),'-vn','-sn',
         '-ac','1','-ar',str(RATE),'-f','f32le','-']
    raw=subprocess.check_output(cmd,env={**os.environ,'TMPDIR':str(WORK)})
    return np.frombuffer(raw,dtype='<f4').astype(np.float64)

def part(name,start,s,speed=1.,low=75.,high=17200.,head=.0001,tail=.009):
    src=donor(name)[count(start):count(start+speed*s+.007)]
    x=color(bend(src,speed)[:count(s)],low,high)
    assert len(x)>count(.004) and np.isfinite(x).all()
    return fade(x,head,tail)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('sources',nargs='*')
    parser.add_argument('--distance',type=float,default=.094)
    parser.add_argument('--minimum',type=float,default=-22.)
    args=parser.parse_args()
    for source in args.sources or catalog.donors():
        x=donor(source)
        print('%s %.3fs pk %.1f rms %.1f'%(source,duration(x),db(peak(x)),db(rms(x))))
        print(' '.join('%.5f/%d'%(t,d) for t,d in onsets(x,args.minimum,args.distance)))
