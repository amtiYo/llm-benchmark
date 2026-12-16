"""Vector markings and micro-mechanical trim, authored in face-local space."""
from model import *

# Compact signal lettering. Coordinates in six-by-eight drafting cells.
GLYPH = {
'A':'000627476660/0262','B':'00084867654604/44636000','C':'68081701000060',
'D':'00084866624000','E':'68080060/0454','F':'000868/0454','G':'67481807011050616434',
'H':'0800/0464/6860','I':'1555/3878','J':'28686150100102','K':'0800/680360','L':'080060',
'M':'0008356860','N':'00086068','O':'10506167185818070110','P':'00085867655404',
'Q':'105061675818070110/3360','R':'00085867655404/3460','S':'6718080514546361501001',
'T':'0868/3830','U':'080110506168','V':'08104068','W':'0800336068','X':'0860/0068',
'Y':'083468/3430','Z':'08680060','0':'105061675818070110/1266','1':'173830/1050',
'2':'071858676544020060','3':'085867655434/5463615000','4':'480464/5850',
'5':'680804546361501001','6':'6858180701105061635404','7':'08686620',
'8':'0414060718586765540413011050616354','9':'64540405175867615000',
'.':'3031','/':'0068','-':'1464','+':'1464/3237',':':'3132/3637',' ':''
}
GLYPH.update({
    'A':'000528486560/0363','B':'00085867655404/5463615000',
    'C':'6758180701105061','I':'1858/3830/1050',
    'O':'105061675818070110','P':'00085867655404','Q':'105061675818070110/3360',
    'S':'675818070514546361501001','T':'0868/3830','V':'08204068',
    '0':'105061675818070110/1167',
    '8':'14546567581807051403011050616354',
    '9':'6454140507185867615000',
})

@contextlib.contextmanager
def face(m,c,normal=(-1,0,0),up=(0,0,1)):
    """Face local X toward viewer, Y screen right, Z screen up."""
    b = basis(normal,up)
    b[:,1] *= -1
    with m.at(c,b):
        yield


def stroke(m,path,t,mat=INK,x=0):
    """Expand monoline strokes with clipped miter joins and square caps."""
    p=np.asarray(path,float).copy()
    if len(p)<2: return
    p=p[np.r_[True,np.linalg.norm(np.diff(p,axis=0),axis=1)>1.e-6]]
    if len(p)<2: return
    closed=np.linalg.norm(p[-1]-p[0])<1.e-6
    tangent=unit(np.diff(p,axis=0))
    n=perp(tangent)
    prev=np.vstack((n[-1] if closed else n[0],n))
    nextn=np.vstack((n,n[0] if closed else n[-1]))
    offset=(prev+nextn)*(.5*t/np.maximum(1.+(prev*nextn).sum(axis=1,keepdims=True),.55))
    if not closed:
        p[0]-=.5*t*tangent[0]
        p[-1]+=.5*t*tangent[-1]
    a=p-offset
    b=p+offset
    for i in range(len(p)-1):
        m.plate(x,[a[i],a[i+1],b[i+1],b[i]],mat)


def text(m,phrase,y,z,h,mat=WHITE,x=.1,w=.75,bold=.145,tracking=.29,slant=0,align=0):
    phrase=phrase.upper()
    width=(w+tracking)*len(phrase)-tracking
    left=y-h*width*(.5+.5*align)
    for i,c in enumerate(phrase):
        glyph=GLYPH.get(c,'')
        for s in glyph.split('/'):
            if not s: continue
            p=np.array(list(map(int,s))).reshape((-1,2))
            p=(p/[6,8]-[0,.5])*[w,1.]
            p[:,0]+=p[:,1]*slant
            p*=h
            p[:,0]+=left+(w+tracking)*h*i
            p[:,1]+=z
            stroke(m,p,h*bold,mat,x)


def slash(m,y,z,h,mat,x=.1,w=.27,count=3):
    for i in range(count):
        d=(i-(count-1)*.5)*h*(w+.15)+y
        m.plate(x,np.array([[-w/2-.23,-.5],[w/2-.23,-.5],[w/2+.23,.5],[-w/2+.23,.5]])*h+(d,z),mat)


def warning(m,y,z,h,mat,x=.1):
    p=np.array([[-.59,-.48],[.59,-.48],[0,.52],[-.59,-.48]])*h+(y,z)
    stroke(m,p,.086*h,mat,x)
    stroke(m,[(y,z+.15*h),(y,z-.12*h)],.09*h,mat,x)
    stroke(m,[(y,z-.24*h),(y,z-.28*h)],.09*h,mat,x)


def tickrow(m,y,z,w,h,n,mat=INK,x=.12):
    for i in range(n):
        yy=y+w*((i+.5)/n-.5)
        hh=h*(1 if i%5==0 else .63 if i%2==0 else .45)
        m.plate(x,rect(.41*w/n,hh,center=(yy,z-h*.5+hh*.5)),mat)


def code(m,y,z,h,w,seed,mat=INK,x=.09):
    rng = np.random.default_rng(seed)
    n=27
    widths=rng.uniform(.64,2.4,n)
    widths*=w/widths.sum()
    at=y-w/2
    for i,d in enumerate(widths):
        if i%2==0: m.plate(x,rect(d,h,center=(at+d/2,z)),mat)
        at+=d


def screw(m,y,z,r,mat=STEEL,x=0,rows=10,detail=True):
    """Press-fit torx-shaped trim."""
    with m.at((x,y,z),scale=(r,r,r)):
        m.lathe([(-.18,1.08),(.055,1.08),(.11,.96)],BLACK,rows)
        m.lathe([(.03,.89),(.12,.89),(.2,.72)],mat,rows)
        m.plate(.215,orbit(.42,.42,6),C19)
        if detail:
            m.plate(.23,orbit(.28,.28,6),BLACK)
            m.plate(.24,rotate(rect(1.48,.105),-34),SEAL)


def wear(m,path,seed,bright=NICKEL,dark=C19,n=5,x=.12,width=.6):
    """Short irregular salt scuffs along a planar panel contour."""
    p=np.asarray(path)
    rng=np.random.default_rng(seed)
    segments=np.diff(p,axis=0)
    lengths=np.linalg.norm(segments,axis=1)
    for j in range(n):
        k=rng.choice(len(segments),p=lengths/lengths.sum())
        v=segments[k]
        d=unit(v)
        up=perp(d)
        start=p[k]+v*rng.uniform(.12,.84)
        l=min(rng.uniform(.54,6.8),lengths[k]*.13)
        a=start-d*l*.45
        b=start+d*l*.55
        depth=rng.uniform(.24,1.1)*width
        m.plate(x,[a,b,start+d*.2*l+depth*up,start-d*.21*l+.62*depth*up],dark if j%3==2 else bright)
