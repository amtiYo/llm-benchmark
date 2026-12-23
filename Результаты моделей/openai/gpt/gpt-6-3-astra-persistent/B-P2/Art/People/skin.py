"""Paint a weathered face into two adjoining 256 x 128 tiles and one eye tile.
All distances below correspond to the same cm landmarks as portrait.py.
"""
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd

PIGMENT=('b98160','9b674d','d49c7a')
STUBBLE=('463627','30221d','5a3b2a')
IRIS=('6a5638','513726','51636b')
SIZE=8.91
EY=3.24
EZ=14.06

def srgb(code):return np.array(tuple(bytes.fromhex(code)),float)
def ramp(a):a=np.clip(a,0,1);return a*a*(3-2*a)
def bell(x,origin=0,scale=1):return np.exp(-((x-origin)/scale)**2)
def ellipse(y,z,x,h,w,r):return bell(y,x,w)*bell(z,h,r)
def soften(c):return Image.fromarray(np.uint8(np.clip(c,0,255)),'RGB')
def tint(image,col,mask):
    return image + (col-image)*np.clip(mask[...,None],0,1)

def lipline(y):
    a=np.abs(y)
    return 6.47+.034*np.sin(1.7*y+.1)*bell(y,0,1.9)-.054*bell(a,.02,.47)+.032*bell(a,.79,.51)-.17*(a/2.71)**2
def eyebrow(y):
    a=np.abs(y)
    return 15.24+.38*bell(a,4.23,1.63)-.031*(a-2.95)+.046*np.sign(y)

def complexion(j):
    # Work in face space. Both tiles share overdraw at the z=10 seam,
    # including hair roots, follicles, freckles and pores.
    k=3
    r=np.random.default_rng(94517+j*283)
    H=244*k;W=256*k
    z,y=np.meshgrid(20-(np.arange(H)/k-6)*10/116,
                    (.5-(np.arange(W)/k-6)/244)*2*SIZE,indexing='ij')
    a=np.abs(y)
    def g(*args):return ellipse(a,z,*args)
    def sm(n):
        band=r.normal(size=(max(round(H/(n*k)),3),max(round(W/(n*k)),3)))
        out=nd.zoom(band,(H/band.shape[0],W/band.shape[1]),order=2,grid_mode=True,mode='mirror')
        return (out-out.mean())/out.std()
    tone=srgb(PIGMENT[j])
    density=sm(1)
    dust=sm(17)*.024+sm(4)*.018
    warm=sm(9)*.032+.164*g(4.62,10.8,2.07,1.8)+.27*g(.7,10.,1.4,1.13)
    face=(tone*(1.+dust[...,None]))+warm[...,None]*np.array([46,-25,-11])
    # Plane of the brow, under-eye shadows and cheek highlights.
    eyes=g(EY,14.18,2.31,1.3)
    shade=1.-.36*eyes-.117*g(EY,13.16,1.98,.61)-.17*g(1.25,9.24,1.16,.35)
    shade+=.103*g(5.11,11.38,1.34,.83)+.051*g(.1,11.7,.6,1.67)
    shade-=.093*g(2.31,12.41,.63,1.22)+.103*g(5.31,8.17,.92,1.64)
    shade-=.077*g(2.63,6.19,.47,.45)+.103*g(.23,4.96,1.62,.31)
    shade+=.057*g(.11,3.8,1.12,.84)+.067*g(3.78,15.95,2.13,.45)
    shade-=.15*ramp((a-6.8)/1.86)+.28*ramp((3.13-z)/2.43)
    face*=shade[...,None]
    face=tint(face,srgb('4a2d28'),.146*g(EY,13.37,2.71,.89)+.14*g(1.44,14.21,.56,1.31))
    # Coarse pores and individual freckles.
    pores=np.maximum(0,-sm(.53)-1.21)
    face*=1.+(.041*density-.068*pores+.027*sm(.45))[...,None]
    freckle=ramp((sm(.89)-1.93)*1.32)*(.09+g(4.21,11.51,2.44,1.63)*.17)
    face=tint(face,srgb('55281e'),freckle)
    # Creases that overtake the nasolabial and eye folds.
    fold=1.47+.86*(9.63-z)-.106*(9.63-z)**2
    fine=.19*bell(a,fold,.109)*bell(z,8.1,1.48)
    fine+=.21*g(1.37,9.57,.63,.156)
    fine+=.18*bell(z,13.18+.146*(a-2.8)**2,.077)*bell(a,3.11,1.38)
    fine+=.164*bell(z,12.79+.121*(a-3.1)**2,.084)*bell(a,3.11,1.39)
    fine+=.11*bell(z,14.81+.026*(a-3.1)**2,.063)*bell(a,3.14,1.81)
    for h,slope in [(13.91,-.24),(14.03,.22),(13.84,-.51)]:
        fine+=.21*bell(z,h+slope*(a-4.91),.046)*bell(a,5.51,.97)
    for h in (16.88,17.41,18.3):
        fine+=.16*bell(z,h+.082*np.sin(y*1.15+h)+.127*bell(a,2.67,1.9),.056)*bell(a,2.6,3.3)
    fine+=.23*bell(a,.65+.18*(z-15.31),.064)*bell(z,15.74,.81)
    fine+=.14*bell(a,.173,.07)*bell(z,7.77,.57)
    face*=1.-np.minimum(.55,fine)[...,None]
    # Lip colour bleeds softly into the surrounding skin. The closed
    # mouth has a narrow dark edge and a lighter lower lip.
    line=lipline(y)
    lip=bell(a,0,2.54)**.63*ramp((2.94-a)/.49)
    thick=.49+.17*bell(a,.71,.36)-.04*bell(a,0,.2)
    mouth=bell(z,line,thick)*lip
    face=tint(face,tone*np.array([.813,.676,.711]),mouth*.87)
    face*=1.+(.055*bell(z,line-.271,.174)*lip-.16*bell(z,line+.166,.216)*lip)[...,None]
    face=tint(face,srgb('3d211f'),bell(z,line,.112)*ramp((2.96-a)/.42)*.81)
    face=tint(face,srgb('361d16'),g(1.04,9.43,.44,.177)*.9)
    # Darker beard shadow is strongest at the jaw and sideburns, lighter
    # at the upper lip. Strands have a slightly different grain on each side.
    edge=5.29+.291*a+.047*a*a+.17*sm(4)
    fade=ramp((edge-z)/1.42)*ramp((a-1.11)/1.9+(.76*(4.99-z)))
    fade=np.maximum(fade,g(1.21,7.36,1.61,.77)*.95)
    fade=np.maximum(fade,ramp((a-6.58+.19*sm(4))/1.32)*ramp((16.43-z)/2.91))
    fade*=1.-.98*mouth
    brush=sm(.9)*.27+sm(.44)*.37
    shade=srgb(STUBBLE[j])
    face=tint(face,shade,fade*np.clip(.517+.122*brush+.057*sm(3.1),.05,.77))
    # Individual hairs, dark roots, short ash-coloured whiskers.
    layer=Image.new('L',(W,H))
    d=ImageDraw.Draw(layer)
    for x,h in zip(r.uniform(0,W,25820),r.uniform(0,H,25820)):
        if r.random()>fade[round(h)%H,round(x)%W]:continue
        side=np.sign(x-W*.5)
        orient=-.57*side+r.normal(0,.27)
        dist=r.uniform(2.2,6.6)
        d.line((x,h,x+dist*orient,h+dist),fill=int(r.uniform(43,211)),width=1)
    brush=np.asarray(layer)/255
    face=tint(face,shade*.76,brush*.74)
    # Tapered, asymmetric brows with short individual fibres.
    offset=eyebrow(y)
    width=.491-.086*(a-1.33)
    pad=(ramp((a-.79)/.78)*ramp((6.56-a)/1.87))
    mask=pad*bell(z,offset,np.maximum(.13,width))*(.87+.126*sm(.8))
    face=tint(face,shade*.74,mask)
    layer=Image.new('L',(W,H))
    d=ImageDraw.Draw(layer)
    for side in (-1,1):
        for i in range(387):
            l=r.uniform(1.11,5.86)
            y0=l*side
            h=eyebrow(y0)+r.normal(0,.174+.054*(3.74-l))
            length=r.uniform(.27,.59)
            x=(6+(.5-y0/(2*SIZE))*244)*k; zz=(6+(20-h)*11.6)*k
            dx=-side*length*13*k
            dz=(.37*(l-3.13)+r.normal(0,.37))*length*11*k
            d.line((x,zz,x+dx,zz+dz),fill=int(r.uniform(91,247)),width=int(r.choice([1,1,1,2])))
    face=tint(face,shade*.65,np.asarray(layer)/255)
    # Dust on high areas and a fine old scar on one cheek.
    scar=z-(11.23+.82*(y-4.74))
    fold=bell(y,4.94,1.08)
    face*=1.+((.15*bell(scar,0,.068)-.14*bell(scar,-.091,.058))*fold)[...,None]
    soot=ramp((sm(14)+.51*sm(3)+.36*sm(.8)-1.06)*.88)
    face=tint(face,srgb('574c42'),soot*(.08+.28*ramp((a-3.2)/2.43)))
    # Traces of camouflage rubbed thin across the orbital bone and
    # cheek. A different application for each uniform and skin tone.
    swipe=12.4+(a-3.74)*.72+.13*np.sin(1.87*y)+.21*sm(5)
    wear=.47+.12*sm(.83)+.117*sm(4)+.09*sm(13)
    for x0,jump,width,colour in [
        (4.71,.19,.44,'36332c'),(5.71,-.81,.67,'505438'),
        (-5.91,-.44,.63,'31312b'),(-5.47,-1.69,.49,'63613f')]:
        stroke=bell(z,swipe+jump,width)*bell(y,x0,2.23)
        face=tint(face,srgb(colour),stroke*wear*[1.21,.69,.97][j])
    face=tint(face,shade,.93*ramp((a-7.66+.043*sm(.63))/.37))
    im=soften(face).resize((256,244),Image.Resampling.LANCZOS)
    return dict(skinHigh=im.crop((0,0,256,128)),skinLow=im.crop((0,116,256,244)))

def iris(j):
    r=np.random.default_rng(2271+j*1987)
    zz,yy=np.mgrid[0:128,0:128].astype(float)
    x=(yy-64)/116*3.18;h=(64-zz)/116*1.58
    a=np.arctan2(h,x)
    rr=np.hypot(h,x)
    fore=srgb('9b8876')*(1-.18*np.abs(x)[...,None]/1.59)
    fore=tint(fore,srgb('742f26'),.31*ramp((abs(x)-.64)/.81))
    fore*=1+.021*r.normal(size=rr.shape)[...,None]
    fibre=.16*np.sin(57*a+rr*3)+.18*np.cos(113*a-rr*16)+.14*np.cos(63*a+rr*9)+.061*r.normal(size=rr.shape)
    colour=srgb(IRIS[j])*(.87+fibre)[...,None]
    colour=tint(colour,srgb('1e2221'),ramp((rr-.43)/.125))
    colour=tint(colour,srgb('aa6935'),.27*bell(rr,.32,.052))
    colour=tint(colour,srgb('111012'),ramp((.274-rr)/.045))
    eye=tint(fore,colour,ramp((.59-rr)/.055))
    eye*=1.-(.55*ramp((h-.025)/.28)+.23*ramp((-h-.041)/.34))[...,None]
    eye=tint(eye,srgb('aec4d2'),.17*bell(h,.194,.14)*bell(x,-.06,.431))
    eye=tint(eye,srgb('d8e6e9'),.88*ellipse(x,h,-.191,.119,.078,.073)+.31*ellipse(x,h,.34,-.23,.061,.041))
    return soften(eye)
