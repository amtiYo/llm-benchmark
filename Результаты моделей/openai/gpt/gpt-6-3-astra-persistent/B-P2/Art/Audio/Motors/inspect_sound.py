"""Silent spectral inspection and optional AudioSet category check."""
from console import *
import survey
survey.WORK=WORK

def clip(spec,seconds):
    key,_,start=spec.partition(':')
    if key.startswith(('V','GTank','GFTank')):
        start=count(float(start or 0.))
        return sound(key)[start:start+count(seconds)]
    return local(key,float(start or 0.),seconds)

def atlas(keys,path,seconds,width=830,height=123):
    survey.image([(k,clip(k,seconds)) for k in keys],path,seconds,width,height)

def inspect(keys,seconds=1.):
    for k in keys:
        x=clip(k,seconds)
        band=db(survey.levels(x))
        print('%14s pk %4.1f rms %5.1f | '%(k,db(peak(x)),db(rms(x)))+' '.join('%2d'%-round(z) for z in band)+' | '+' '.join(str(int(f)) for f,v in peaks(x)[:7]))

def classify(keys,seconds,step):
    from audit import Classifier
    m=Classifier()
    for k in keys:
        x=clip(k,seconds)
        if duration(x)<1.02:x=np.pad(x,(0,count(1.02)-len(x)))
        scores=np.array([m.predict(norm(x[count(pos):count(pos+1.01)])*.5,shift=(.0,)) for pos in np.arange(0,duration(x)-.97,step)])
        print('%14s'%k,m.summary(scores.mean(axis=0),4),'speech max %.3f @ %.2fs'%(np.max(scores[:,0]),np.argmax(scores[:,0])*step))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('clips',nargs='+')
    parser.add_argument('-s','--seconds',type=float,default=5.)
    parser.add_argument('-i','--image',type=str)
    parser.add_argument('-c','--classify',action='store_true')
    parser.add_argument('--step',type=float,default=.76)
    args=parser.parse_args()
    if args.image:atlas(args.clips,args.image,args.seconds)
    if args.classify:classify(args.clips,args.seconds,args.step)
    inspect(args.clips,args.seconds)
