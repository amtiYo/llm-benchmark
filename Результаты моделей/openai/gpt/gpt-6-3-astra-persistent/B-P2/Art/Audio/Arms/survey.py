"""Silent waveform audit and source micro-editing helpers."""
from studio import *
BANDS=(24,65,123,238,472,922,1800,3530,6940,13600,21300)
def levels(x,bands=BANDS):
    a=np.fft.rfft(x)
    f=np.fft.rfftfreq(len(x),1./RATE)
    e=np.abs(a)*(np.sqrt(2.)/len(x))
    return np.array([np.sqrt(np.sum(e[(f>=lo)&(f<hi)]**2)) for lo,hi in zip(bands,bands[1:])])

def profile(x,range_db=54,segments=None):
    if segments is None:segments=(0.,.002,.005,.01,.02,.04,.06,.08,.105,.15,.20,.25,.35,.45,.6,.75,1.,1.4,1.9,2.4)
    print('    time peak   RMS  |  '+' '.join(str(i).rjust(4) for i in BANDS[1:]))
    for a,b in zip(segments,segments[1:]):
        if count(a)>=len(x):break
        y=x[count(a):count(b)]
        if len(y)<2:continue
        row=' '.join(('%4d'%round(d)) if d>-range_db else '    ' for d in db(levels(y)))
        print('%8.4f  %3d   %3d  |  %s'%(a,db(peak(y)),db(rms(y)),row))

def image(channels,path,seconds=.45,width=760,height=176):
    from PIL import Image,ImageDraw,ImageFont
    colors=np.array([[4,12,17],[12,44,61],[26,101,135],[64,153,167],[131,187,154],[227,198,133],[255,163,75],[255,225,199],[255,253,228]],np.uint8)
    def maps(z):
        u=np.clip(1.+db(z+1.e-12)/75.,0.,1.)
        return colors[(u*(len(colors)-.001)).astype(int)]
    out=Image.new('RGB',(width,len(channels)*(height+32)),(8,19,23));d=ImageDraw.Draw(out)
    for i,(name,x) in enumerate(channels):
        x=x[:count(seconds)]
        if len(x)<count(seconds):x=np.pad(x,(0,count(seconds)-len(x)))
        yoff=i*(height+32)
        d.text((5,yoff+3),name,fill=(245,244,238))
        for t in np.arange(0.,seconds,.10 if seconds<1.6 else .5):
            d.text((round(t/seconds*width),yoff+16),str(round(t,2)),fill=(154,181,173))
        size=704 if seconds<1.6 else 1536
        f,t,a=signal.stft(x,fs=RATE,nperseg=size,noverlap=size-max(3,min(size//2,len(x)//width)),nfft=2*size)
        bins=np.rint(np.geomspace(18200,60,height)/f[1]).astype(int)
        spec=maps(np.abs(a[bins]))
        out.paste(Image.fromarray(spec).resize((width,height)),(0,yoff+32))
    out.save(WORK/(path+'.jpg'),quality=92)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('clips',nargs='+',help='source[:starttime] or output key')
    parser.add_argument('--seconds',type=float,default=1.2)
    parser.add_argument('--image',type=str,default='')
    parser.add_argument('--peaks',action='store_true')
    parser.add_argument('--margin',type=float,default=.05)
    parser.add_argument('--db',type=float,default=-22.)
    args=parser.parse_args()
    clips=[]
    for spec in args.clips:
        key,_,start=spec.partition(':')
        t=float(start or 0)
        x=wav(key) if key.startswith('G') else read(key)
        x=x[count(t):count(t+args.seconds)]
        clips.append((spec,x))
        if args.peaks:
            print(spec,' '.join('%.5f/%d'%(a+t,d) for a,d in onsets(x,args.db,args.margin)))
        elif not args.image:
            print(spec);profile(x)
    if args.image:image(clips,args.image,args.seconds)
