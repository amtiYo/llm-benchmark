"""Wind driven, periodic short wave spectrum, slopes and crest mask."""
from prepare import *
def write():
    n=1024
    rng=np.random.default_rng(706)
    x,y=np.meshgrid(np.fft.fftfreq(n),np.fft.fftfreq(n))
    k=np.maximum(.00001,np.hypot(x,y))
    along=(x*.89+y*.45)/k
    ed=np.exp(-(.005/k)**2)*(.17+.86*along**4)/k**3.8*np.exp(-(k*9)**1.39)
    f=np.fft.fft2(rng.standard_normal((n,n)))*ed**.5
    def normalize(v):
        a=np.fft.ifft2(v).real
        return a/np.std(a)
    waves=np.stack([normalize(f*1j*x),normalize(f*1j*y)*.68,normalize(f)*.67+normalize(f*k)*.4,normalize(f*k*k)],axis=2)
    save('Ripples_P',127.5+waves*48)
if __name__=='__main__': write()
