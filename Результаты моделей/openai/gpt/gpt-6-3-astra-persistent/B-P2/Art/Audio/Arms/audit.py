"""Optional, silent semantic spot checks using the public AudioSet YAMNet
weights. This independent NumPy reader evaluates sound recognition only.
Use a local work/net/net.h5 and work/net/labels.csv from the official release.
No inference models or framework are used by the game or asset generator.
"""
import os,sys,pathlib
for k in ('VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
sys.path.insert(0,str(pathlib.Path(__file__).parent/'work'/'net'))
import csv,h5py
from scipy.special import expit
from studio import *
from reports import VOICES,KEYS

class Classifier:
    def __init__(self):
        folder=WORK/'net'
        with (folder/'labels.csv').open() as f:
            self.classes=[row[2] for row in list(csv.reader(f))[1:]]
        self.params={}
        with h5py.File(str(folder/'net.h5'),'r') as f:
            def add(name,value):
                if isinstance(value,h5py.Dataset):
                    chunks=name.split('/')
                    self.params['/'.join(chunks[len(chunks)//2:])[:-2]]=np.array(value)
            f.visititems(add)
        def mel(hz):return 1127.*np.log1p(hz/700.)
        grid=np.linspace(mel(125),mel(7500),66)
        center=mel(np.arange(257)*31.25)[:,None]
        self.kernel=np.maximum(0.,1.-np.abs(center-grid[1:-1][None,:])/(grid[1]-grid[0])).astype(np.float32)
    def feature(self,x,t=.08):
        data=blank(.975)
        play(data,t,x)
        data=signal.resample_poly(data,1,3)
        frames=np.lib.stride_tricks.sliding_window_view(data,400)[::160]
        spectrum=np.abs(np.fft.rfft(frames*np.hanning(401)[:-1],n=512,axis=1))
        return np.log(spectrum@self.kernel+.001).astype(np.float32)
    def activation(self,key,x):
        p=self.params
        key+='/bn/'
        return np.maximum(0.,(x-p[key+'moving_mean'])/np.sqrt(1.e-4+p[key+'moving_variance'])+p[key+'beta'])
    def embedding(self,b):
        x=b[:,:,:,None]
        for j,s in enumerate([2,1,2,1,2,1,2,1,1,1,1,1,2,1],1):
            k=f'layer{j}/'
            down=2-s
            a=np.pad(x,((0,0),(down,1),(down,1),(0,0)))
            if j==1:
                key=k+'conv'
                w=self.params[key+'/kernel'][:,:,0,:]
            else:
                key=k+'depthwise_conv'
                w=self.params[key+'/depthwise_kernel'][:,:,:,0]
            x=sum(a[:,i:i+a.shape[1]-2:s,h:h+a.shape[2]-2:s,:]*w[i,h] for i,h in np.ndindex(3,3))
            x=self.activation(key,x)
            if j>1:
                key=k+'pointwise_conv'
                w=self.params[key+'/kernel'][0,0]
                x=self.activation(key,(x.reshape(-1,w.shape[0])@w).reshape(*x.shape[:3],-1))
        return x.mean(axis=(1,2))
    def predict(self,x,shift=(.029,.142)):
        inputs=np.stack([self.feature(x,t) for t in shift])
        y=self.embedding(inputs)
        return expit(y@self.params['logits/kernel']+self.params['logits/bias']).mean(axis=0)
    def summary(self,scores,n=4):
        return ' '.join('%s=%.3f'%(self.classes[i],scores[i]) for i in np.argsort(-scores)[:n])

def pattern(name,far=False,number=7,first=0):
    x=blank(max(.99,number*VOICES[name].cadence+2.))
    for j in range(number):
        n=(first+j)%(2 if far else 4)
        shot=wav(('GF' if far else 'G')+name+str(n))
        play(x,j*VOICES[name].cadence,shot)
    return x

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('clips',nargs='*')
    args=parser.parse_args()
    model=Classifier()
    if not args.clips:
        t=clock(1.)
        for wave,label in [(blank(1.),'Silence'),(random('noise').normal(size=count(1.))*.3,'White noise'),(.4*np.sin(t*tau*550.),'Sine wave')]:
            scores=model.predict(wave,shift=(0.,))
            assert label in model.summary(scores,10),label
            print('self-check',model.summary(scores))
    for key in args.clips or KEYS:
        if key in KEYS:
            x=wav('G'+key+'0')
            a=model.predict(x)
            b=model.predict(wav('GF'+key+'0'))
            c=model.predict(pattern(key)*.68)
            print('%9s  direct %s'%(key,model.summary(a,3)))
            print('           field  %s'%model.summary(b,3))
            print('           volley %s'%model.summary(c,3))
        else:
            if key.startswith('G'):x=wav(key)
            else:
                src,_,t=key.partition(':')
                x=read(src)[count(float(t or '0')):]
            print(key,model.summary(model.predict(x),5))
if __name__=='__main__':main()
