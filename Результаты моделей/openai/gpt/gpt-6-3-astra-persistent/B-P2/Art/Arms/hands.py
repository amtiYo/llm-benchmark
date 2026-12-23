"""Parametric modern tactical sleeves, field gloves and pose-specific hand structures."""
from parts import *

TWILL=M((124,107,81),.84,.018,'cord',.87,.07)
CUFF=M((80,77,65),.9,0,'nylon',.8,.07)
TAPE=M((99,89,69),.91,.013,'cord',.92,.1)
STITCH=M((159,143,108),.8,.0,'cord',.65,.05)
SEAM=M((55,48,37),.871,.0,'nylon',.73,.0)
LEATHER=M((120,104,77),.84,.016,'suede',.92,.1)
PALM=M((89,77,59),.87,.01,'suede',.95,.09)
PLATE=M((67,65,56),.697,.036,'poly',.78,.106)
PAD=M((51,49,42),.75,.004,'grip',.88,.085)
REAR=M((99,88,68),.85,.01,'nylon',.71,.075)
SLEEVE=M((214,214,199),.89,.01,'camo',.89,.085)
WATCH_C=(-7.69,0,4.627)
LEFT_W=(23.2,-5.89,-5.74);LEFT_E=(-3.75,-28.8,-18.95)
RIGHT_W=(-6.73,3.54,-10.65);RIGHT_E=(-24.7,18.12,-29.97)

def ellipse(g,profile,m,n=24,wrinkle=0.,seed=1,start=0.,end=tau,warp=0.,bias=0.,caps=False,uf=1.):
    # Ordered from smaller X to larger X. Explicit UV dimensions keep fibers consistent through folds.
    rings=[];tex=[];shade=[]
    closed=(end-start)>tau-.0001
    for j,q in enumerate(profile):
        x,w,h=q[:3]
        k=q[3] if len(q)>3 else 1.
        row=[];uvs=[];intensity=[]
        for i in range(n+1):
            t=mix(start,end,i/n)
            d=1+wrinkle*(.65*sin(7*t+seed+x*.54)+.35*cos(12*t-1.11*x-seed*3)+.21*cos(4*t+seed*.8))
            xx=x+warp*(sin(t*3+seed)*.71+sin(t*2+x*.43+seed)*.73)
            if i<n or not closed:
                row.append((xx,d*w*cos(t),d*h*sin(t)))
                intensity.append(k*(1+clamp((d-1)*1.76,-.22,.1)))
            uvs.append(uv(m,(x+bias)*uf,(t-.5*(start+end))*.5*(w+h)*uf))
        rings.append(row);tex.append(uvs);shade.append(intensity)
    ribbon(g,rings,m,closed=closed,tex=tex,caps=caps,shade=shade)

def thread(g,path,m=STITCH,r=.034,step=.32,coverage=.64):
    lengths=[0.]
    for a,b in zip(path,path[1:]):lengths.append(lengths[-1]+math.dist(a,b))
    n=max(1,int(round(lengths[-1]/step)))
    def point(v):
        j=0
        while j<len(path)-2 and lengths[j+1]<v:j+=1
        return lerp(path[j],path[j+1],(v-lengths[j])/max(.001,lengths[j+1]-lengths[j]))
    for k in range(n):
        a,b=point((k+.5-.5*coverage)*lengths[-1]/n),point((k+.5+.5*coverage)*lengths[-1]/n)
        beam(g,a,b,r,m,n=4)

def wristwatch(g):
    ellipse(g,[(-9.562,3.562,3.043),(-9.387,3.692,3.208),(-5.96,3.703,3.218),(-5.79,3.551,3.057)],RUBBER,n=26,bias=6.9,uf=.594)
    ellipse(g,[(-9.208,3.664,3.16),(-9.019,3.742,3.248),(-6.377,3.765,3.255),(-6.19,3.719,3.201)],GRIP,n=26,bias=6.63,uf=.478)
    for s in (-1,1):
        for j in range(4):
            t=(j-1.5)*.298
            with g.group(at=(-7.69,s*3.743*cos(t),3.217*sin(t)),rot=(0,0,-s*math.degrees(t))):
                box(g,(0,0,0),(2.259,.171,.413),RUBBER,b=.055)
    with g.group(at=(-7.69,0,3.169)):
        for s in (-1,1):
            box(g,(0,s*2.347,-.263),(2.967,1.379,1.323),BLACK,b=.172,r=.264,axis='z',steps=2)
            for x1 in (-1.451,1.451):
                box(g,(x1,s*2.023,.272),(.464,1.33,.945),GUN,b=.096,r=.145,axis='z',steps=2)
                screw(g,Z,(x1,s*2.243,.766),r=.165,m=STEEL,kind='hex')
            for x1 in (-1.086,1.086):
                cyl(g,'x',(s*2.198,x1,.668),.355,.632,GUN,b=.084,n=12)
                cyl(g,'x',(s*2.539,x1,.668),.286,.152,BROWN if x1>0 else BLACK,b=.044,n=12)
        cyl(g,'z',(0,0,.423),2.431,1.101,BLACK,b=.149,n=32)
        cyl(g,'z',(0,0,1.033),2.462,.264,GUN,b=.067,n=32)
        tube(g,'z',(0,0,1.283),2.338,1.876,.515,BLACK,b=.077,n=36,inside=DARK)
        tube(g,'z',(0,0,1.339),1.904,1.766,.317,IRON,b=.037,n=36,inside=BLACK)
        rectuv=MARK['watch']
        x0,y0,x1,y1=rectuv;rc=1.795
        panel=WHITE._replace(rough=.326,metal=.078,detail=.075,glow=.147)
        for j in range(36):
            a=math.tau*j/36;b=math.tau*(j+1)/36
            p=[(rc*cos(a),rc*sin(a),1.458),(rc*cos(b),rc*sin(b),1.458),(0,0,1.458)]
            tex=[(mix(x0,x1,.5+.5*y/rc),mix(y0,y1,.5-.5*x/rc)) for x,y,z in p]
            g.face(p,Z,panel,tex)
            if j%3==0:
                with g.group(rot=(0,j*10,0)):
                    box(g,(2.132,0,1.554),(.227,.098 if j%9 else .178,.047),LIME if j==0 else STEEL)
            if j%2==0:
                with g.group(rot=(0,j*10+5,0)):
                    box(g,(2.35,0,1.282),(.182,.304,.329),GUN,b=.032)

def sleeve(g,wrist,elbow,left=True,watch=True,seed=3,roll=0):
    axes=orient(sub(wrist,elbow),(-.39,-.122,.927) if left else (-.3,.09,.926))
    axes=matmul(axes,rotation((0,0,roll)))
    watch_center=add(wrist,matvec(axes,WATCH_C));watch_normal=axes[2]
    with g.group(at=wrist,axes=axes):
        # Fabric underlap and gathered elastic at wrist
        ellipse(g,[(-13.91,4.24,3.722),(-11.25,4.31,3.71),(-9.35,3.458,2.911),(-7.24,3.486,2.962),(-4.955,3.433,2.908),(-1.22,3.266,2.607),(1.2,2.775,2.44)],CUFF,n=28,wrinkle=.028,bias=7.1,uf=.52)
        ellipse(g,[(-5.554,3.485,2.884,.68),(-5.279,3.923,3.228),(-4.711,3.949,3.273),(-3.884,3.988,3.249),(-1.29,3.907,3.213),(-.921,3.682,3.076,.81),(.851,3.88,3.103), (1.476,3.477,2.683)],REAR,n=28,wrinkle=.036,warp=.111,seed=seed,bias=1.91,uf=.54)
        ellipse(g,[(-4.961,3.931,3.274),(-4.746,4.108,3.404),(-1.578,4.076,3.378),(-1.398,3.876,3.259)],PAD,n=28,wrinkle=.012,warp=.071,seed=seed,bias=2.23,uf=.413)
        # Webbing tab over hook-and-loop, interrupted stitching
        ellipse(g,[(-4.618,4.058,3.38),(-4.437,4.201,3.531),(-1.911,4.163,3.448),(-1.728,4.034,3.399)],TAPE,n=19,start=.206,end=3.991,wrinkle=.009,warp=.042,seed=seed,bias=3.27,uf=.651)
        for xj in (-4.238,-2.083):
            path=[(xj,4.179*cos(t),3.521*sin(t)) for t in (mix(.33,3.785,i/37) for i in range(38))]
            thread(g,path,STITCH.tint(.862),r=.041,step=.435)
        box(g,(-3.136,0,3.497),(2.224,4.344,.241),PLATE,b=.093,r=.293,axis='z')
        if left:mark(g,'glove',(-3.112,-.022,3.629),3.789,.939,'top')
        else:
            mark(g,'blackhead',(-3.112,-.022,3.629),1.647,1.291,'top')
            for s in (-1,1):
                for i in range(2):box(g,(-3.146,s*(1.179+.372*i),3.61),(1.469,.197,.107),PAD,b=.039)

        for s in (-1,1):
            for j in range(4):
                t=.364+j*.127
                box(g,(-3.116,s*(4.17*cos(t)),3.496*sin(t)),(1.71,.243,.236),SEAM,b=.042)
        if watch:wristwatch(g)
        else:
            ellipse(g,[(-9.89,3.71,3.233),(-6.029,3.557,3.073),(-5.92,3.413,2.991)],REAR,n=22,wrinkle=.041,bias=6.5,uf=.65)
        # Hem band and outer ripstop sleeve with asymmetric compression folds
        start=-10.64 if watch else -6.68
        ellipse(g,[(start-4.237,4.593,4.098),(start-3.998,4.548,4.205),(start-2.147,4.391,3.901),(start-.469,4.317,3.724),(start-.157,4.136,3.582),(start,3.589,3.201,.7)],TAPE,n=28,wrinkle=.041,warp=.139,seed=seed,bias=11.2,uf=.596)
        for k in (.59,1.04):
            ellipse(g,[(start-k-.248,4.249,3.681),(start-k-.153,4.444,3.917),(start-k,4.267,3.727)],SEAM.tint(1.17),n=25,wrinkle=.022,warp=.123,seed=seed,bias=9.4,uf=.48)
        length_cm=max(36.,math.dist(wrist,elbow)+5.7)
        nr=57;n=32
        folds=[];rng=random.Random(seed)
        for i in range(12):
            folds.append((start-2.97-2.46*i-rng.uniform(-.51,.51),rng.uniform(.37,1.07),rng.uniform(-1.9,2.15),rng.uniform(0,tau),rng.uniform(.46,.93),rng.uniform(.44,1.18)))
        rings=[];shade=[];coords=[]
        for j in range(nr):
            x=mix(-length_cm,start-1.47,j/(nr-1))
            tx=sat=(start-x)/length_cm
            r0=4.017+3.41*math.sqrt(sat)+.26*sin(.61*x+seed)
            if j>nr-5:r0=mix(r0,4.112,(j-nr+5)*.25)
            row=[];tint=[];uvs=[]
            for i in range(n+1):
                a=tau*i/n
                delta=.241*cos(3*a+1.6*tx)+.231*sin(6*a+x*.318+seed)+.118*cos(12*a-tx*5.36+seed)
                for center,ampl,sl,ph,width,whorl in folds:
                    d=(x-center+sl*cos(a+ph)+whorl*sin(2*a+ph))/width
                    if abs(d)<3.7:
                        delta+=ampl*(.77*math.exp(-d*d)-.929*math.exp(-(d-1.047)**2*1.873))*(.61+.42*cos(a+ph))
                w=(r0+delta)*.955;h=(r0+delta)*.926
                dd=.119*sin(a*4+tx*5.24+seed)+.127*delta
                if i<n:
                    row.append((x+dd,w*cos(a)-.61*tx*tx,h*sin(a)-.88*tx*tx))
                    tint.append(clamp(1+.161*delta,.66,1.153))
                uvs.append(uv(SLEEVE,x+length_cm*.51,(a-pi)*6.27))
            rings.append(row);shade.append(tint);coords.append(uvs)
        ribbon(g,rings,SLEEVE,tex=coords,shade=shade)
        for k in (6,21):
            p1=[row[k] for row in rings];p2=[row[k+1] for row in rings]
            hose(g,p1,.083,TAPE,n=5)
            thread(g,[lerp(a,b,.14) for a,b in zip(p1,p2)],STITCH,r=.031,step=.651)
        # sewn pull loop
        with g.group(at=(start-1.627,-3.982,1.387),rot=(0,0,68)):
            box(g,(0,0,0),(2.283,2.661,.293),CUFF,b=.092,r=.241)
            box(g,(0,1.626,.154),(1.879,1.391,.26),TAPE,b=.059,r=.117)
            mark(g,'tab',(0,0,.161),1.81,.667,'top')
    return watch_center,watch_normal,axes[0]

class Skin:
    def __init__(self,path,normal=None,widths=None,steps=2,seed=5,wrinkle=.031):
        """Oriented elliptical glove panel with soft edges and local compression."""
        self.path=spline(path,steps);self.n=len(self.path)
        self.wrinkle=wrinkle;self.seed=seed;self.rows=[];self.length=0
        if widths:
            widths=spline(widths,steps)
        p0=None;b0=normal
        for j,q in enumerate(self.path):
            p=q[:3]
            t=unit(sub(self.path[min(self.n-1,j+1)],self.path[max(0,j-1)]))
            if widths:
                a=unit(widths[j]);b=unit(cross(t,a))
            else:
                a=unit(cross(b0,t));b=unit(cross(t,a));b0=b
            if p0:self.length+=math.dist(p,p0)
            p0=p
            self.rows.append((p,mul(a,q[3]),mul(b,q[4]),self.length))
    def eval(self,t,a,d=0.):
        f=clamp(t)*(self.n-1)
        j=min(int(f),self.n-2);k=f-j
        q=self.rows[j];r=self.rows[j+1]
        p=lerp(q[0],r[0],k)
        x=lerp(q[1],r[1],k);y=lerp(q[2],r[2],k)
        def soft(v):return math.copysign(abs(v)**.856,v)
        radial=add(mul(x,soft(cos(a))),mul(y,soft(sin(a))))
        scale=1+self.wrinkle*(.57*sin(5*a+2.55*f+self.seed)+.66*cos(3*a-f*1.436+self.seed*.21)+.423*sin(4*a+f*.391))
        return mad(p,radial,scale+d/max(.035,length(radial)))
    def panel(self,g,m,n=16,begin=0,end=tau,shade=1.,caps=False,tip=None):
        closed=end-begin>tau-.0001
        rows=[];tex=[];sh=[]
        for j in range(self.n):
            t=j/(self.n-1);p,x,y,L=self.rows[j]
            ring=[];coords=[];tint=[]
            for i in range(n+1):
                a=mix(begin,end,i/n)
                if i<n or not closed:
                    ring.append(self.eval(t,a))
                    tint.append(shade*(.991+.034*sin(3*a+j*2.9+self.seed)+.027*cos(j*1.91-2*a)))
                coords.append(uv(m,(L-self.length*.5)*.81,(a-.5*(begin+end))*1.56+sin(self.seed)*.384))
            rows.append(ring);tex.append(coords);sh.append(tint)
        if tip is None:
            ribbon(g,rows,m,closed=closed,tex=tex,caps=caps,shade=sh)
            return
        # The last panel closes around the end of the glove. It has its own
        # suede grain and a compressed bound edge. Both strips share a ring.
        cut=round((self.n-1)*.625)
        for j in range(cut,self.n):
            L=self.rows[j][3]-self.rows[cut][3]
            tex[j]=[uv(tip,L-.773,(i/n-.5)*5.727) for i in range(n+1)]
            sh[j]=[v*(.735 if j==cut else .924 if j==cut+1 else 1.) for v in sh[j]]
        old_end=[uv(m,(self.rows[cut][3]-self.length*.5)*.81,(tau*i/n-pi)*1.56+sin(self.seed)*.384) for i in range(n+1)]
        ribbon(g,rows[:cut+1],m,tex=tex[:cut]+[old_end],shade=sh[:cut+1])
        # Round over the very end. A planar cap there reads as a dot when
        # the hand turns directly toward the eye.
        end=self.rows[-1][0]
        axis=unit(sub(end,self.rows[-2][0]))
        extension=.014*length(self.rows[-1][1])+.008
        rows.append([mad(lerp(end,p,.167),axis,extension) for p in rows[-1]])
        tex.append(tex[-1]);sh.append(sh[-1])
        ribbon(g,rows[cut:],tip,tex=tex[cut:],shade=sh[cut:])
        if caps:
            g.face(rows[0],unit(sub(self.rows[0][0],self.rows[1][0])),m)
            g.face(rows[-1],unit(sub(self.rows[-1][0],self.rows[-2][0])),tip)
        seam=[self.eval(.625,a,.018) for a in [tau*i/n for i in range(n+1)]]
        hose(g,seam,.039,SEAM,n=5)
    def pad(self,g,m,t0,t1,a0,a1,h=.133,n=6,nr=5,base=.033,edge=.082):
        rows=[];tex=[];sh=[];inside=[]
        for j in range(nr+1):
            t=j/nr
            fall=1.-(.5+.5*math.cos(min(1.,min(t,1.-t)*nr)*pi))
            ring=[];coords=[];col=[];inner=[]
            for i in range(n+1):
                s=i/n
                ss=clamp(s,0,1)
                k=1.-(.5+.5*math.cos(min(1.,min(ss,1.-ss)*n)*pi))
                round_a=edge*((1-fall)*(1.0-2*s))
                round_t=edge*((1-k)*(1.0-2*t))
                a=mix(a0,a1,s+round_a);q=mix(t0,t1,t+round_t)
                d=base+h*(.62+.38*math.sin(pi*t))*k*fall
                ring.append(self.eval(q,a,d))
                inner.append(self.eval(q,a,-.08))
                coords.append(uv(m,(q-.5)*8.0,(a-pi/2)*1.872))
                col.append(.859+.154*k*fall)
            rows.append(ring);tex.append(coords);sh.append(col);inside.append(inner)
        ribbon(g,rows,m,closed=False,tex=tex,shade=sh)
        if base>.04 or n>6:
            def perimeter(r):
                return r[0][:-1]+[a[-1] for a in r[:-1]]+r[-1][:0:-1]+[a[0] for a in r[:0:-1]]
            ring0=perimeter(inside);ring1=perimeter(rows)
            ribbon(g,[ring0,ring1],m.tint(.82),smooth=False)
    def line(self,g,m,t0,t1,a0,a1,h=.057,r=.047,n=9,stitches=False):
        p=[self.eval(mix(t0,t1,i/n),mix(a0,a1,i/n),h) for i in range(n+1)]
        if stitches:thread(g,p,m,r=r)
        else:hose(g,p,r,m,n=5)
        
def finger(g,path,normal,seed,accent=False,index=False):
    tailored=not g.low
    sk=Skin(path,normal,steps=3 if accent or tailored else 2,seed=seed,wrinkle=.024 if tailored else .032)
    cap=PALM.tint(.927) if not index else GRIP.tint(.918)
    sk.panel(g,LEATHER if accent else TWILL,n=18 if accent else (16 if tailored else 14),caps=True,tip=cap if tailored else None)
    mid=pi*.5
    # Thumb has a reinforced leather wrap and a rubberized dorsal impact pad.
    if accent:
        sk.pad(g,PALM,.12,.46,-.21,3.54,h=.11,n=10,nr=8)
        sk.pad(g,TWILL.tint(.851),.13,.432,.235,2.95,h=.131,n=10,nr=7,base=.057)
        sk.pad(g,REAR,.184,.396,.675,2.471,h=.075,n=9,nr=7,base=.168)
        for k in range(3):
            q=.229+k*.058
            sk.pad(g,PLATE,q,q+.027,.923,2.171,h=.071,n=8,nr=3,base=.206)
        for a in (.681,2.48):
            sk.line(g,STITCH,.204,.391,a,a,h=.22,r=.032,n=8,stitches=True)
        sk.pad(g,PLATE,.398,.747,.377,2.741,h=.175,n=10,nr=9)
        for k in range(4):
            q=.442+k*.071
            sk.pad(g,PAD,q,q+.043,.666,2.464,h=.072,n=10,nr=4,base=.204)
        sk.pad(g,PALM,.723,.959,.019,3.173,h=.094,n=10,nr=7)
        sk.pad(g,PLATE,.757,.906,.548,2.593,h=.093,n=6,nr=4,base=.063)
        for a in (.218,2.988):
            sk.line(g,SEAM,.211,.881,a,a+.045,h=.087,r=.052,n=16)
            sk.line(g,STITCH,.241,.88,a+.111,a+.158,h=.117,r=.031,n=16,stitches=True)
        for q in (.407,.749):
            sk.line(g,SEAM,q,q,.28,2.814,h=.128,r=.042,n=10)
        if tailored:
            # Pleated thumb gusset and double-needle topstitching.
            for j in range(2):
                t=.578+j*.114
                sk.line(g,SEAM,t,t+.043,2.701,3.193,h=.086,r=.024,n=6)
                sk.line(g,PALM.tint(1.13),t-.009,t+.032,2.751,3.143,h=.091,r=.021,n=6)
            sk.line(g,STITCH.tint(.832),.743,.743,.569,2.572,h=.152,r=.023,n=11,stitches=True)
        return sk
    sk.pad(g,PLATE,.117,.354,.416,2.732,h=.129,n=6,nr=4)
    sk.pad(g,PAD,.389,.573,.539,2.627,h=.137,n=6,nr=4)
    if tailored:
        sk.pad(g,cap,.603,.913,-.114,3.293,h=.067,n=11,nr=8)
        nail=PLATE if index else PAD.tint(1.11)
        sk.pad(g,nail,.637,.834,.371,2.679,h=.076,n=9,nr=6,base=.091,edge=.127)
        sk.line(g,SEAM,.622,.621,.241,2.931,h=.089,r=.031,n=11)
        for a in (.262,2.803):
            sk.line(g,STITCH.tint(.814),.645,.828,a,a+.036,h=.108,r=.024,n=9,stitches=True)
        sk.line(g,STITCH.tint(.791),.852,.856,.443,2.598,h=.111,r=.026,n=11,stitches=True)
        # Three small molded ridges break across the gripping pad.
        for j in range(3):
            t=.687+j*.048
            inset=.129*abs(j-1)
            sk.line(g,SEAM,t,t+.016,.691+inset,2.281-inset,h=.168,r=.022,n=8)
            sk.line(g,PLATE.tint(1.09),t-.006,t+.01,.702+inset,2.264-inset,h=.164,r=.021,n=8)
        # Compressed corduroy folds show between the knuckle guards.
        for t in (.368,.593):
            sk.line(g,SEAM,t,t+.009,.482,2.659,h=.037,r=.032,n=9)
    else:
        sk.pad(g,PALM if not index else GRIP,.621,.914,-.123,3.302,h=.088,n=7,nr=5)
        if index:
            sk.pad(g,PLATE,.628,.794,.436,2.768,h=.104,n=7,nr=4,base=.087)
    sk.line(g,SEAM,.132,.866,.292,.256,h=.082,r=.035,n=11)
    return sk

def lhand(g):
    palm=Skin(
        [(21.216,-7.125,-6.421,2.117,1.726),(23.381,-5.812,-5.637,3.148,2.495),(25.436,-4.958,-4.732,4.037,2.709),(27.413,-4.273,-4.347,4.437,2.613),(29.212,-3.718,-4.189,4.621,2.247),(30.313,-2.883,-4.209,4.719,1.824),(30.837,-1.65,-4.413,4.403,1.401),(30.938,-.784,-4.402,3.813,.786)],
        widths=[(.695,-.702,-.191),(.734,-.668,-.092),(.779,-.619,.102),(.862,-.452,.198),(.937,-.271,.16),(.979,-.168,.097),(.996,-.065,.044),(1.,0,.034)],steps=3,seed=23)
    palm.panel(g,LEATHER,n=26,caps=True)
    palm.pad(g,PALM,.231,.77,2.941,5.183,h=.127,n=11,nr=13)
    palm.pad(g,REAR,.24,.646,.197,3.011,h=.16,n=12,nr=9)
    palm.pad(g,GRIP,.489,.902,.186,2.913,h=.19,n=18,nr=10,base=.05)
    for j in range(4):
        a0=.344+j*.644
        palm.pad(g,PLATE,.547,.872,a0,a0+.58,h=.227,n=6,nr=6,base=.149)
    palm.line(g,SEAM,.246,.727,3.624,3.233,h=.148,r=.047)
    palm.line(g,STITCH,.247,.728,3.694,3.313,h=.162,r=.029,stitches=True)
    # Opposed thumb along left face of the forend
    finger(g,[(23.432,-5.644,-5.231,1.431,1.029),(25.827,-5.571,-3.383,2.271,1.87),(27.659,-4.922,-1.447,2.237,1.779),(29.272,-4.213,-.132,1.69,1.432),(30.882,-3.844,.621,1.331,1.281),(33.111,-3.584,1.216,1.251,1.104),(34.373,-3.291,1.283,1.133,1.039),(35.062,-3.193,1.152,.716,.64),(35.381,-3.166,1.02,.16,.152)],(-.274,-.797,.653),seed=3,accent=True)
    for j,(x,r,z,tip) in enumerate(((34.016,1.056,-4.267,.832),(31.842,1.12,-4.378,1.137),(29.709,1.055,-4.41,.63),(27.736,.931,-4.562,-.493))):
        # Cupped fingers; separate tendons and fingertip pads.
        p=[(x-.532,-3.043,z-.095,r,.972*r),(x-.212,-1.754,z-.237,1.043*r,1.047*r),(x,-.122,z-.018,r,1.01*r),(x+.028,1.772,z+.348,.977*r,.941*r),(x+.078,2.926,-2.862,.944*r,.887*r),(x+.135,3.385,mix(-2.639,tip,.45),.926*r,.853*r),(x+.214,3.452,tip-.565,.847*r,.766*r),(x+.247,3.321,tip-.162,.546*r,.553*r),(x+.267,3.213,tip,.121,.137)]
        finger(g,p,(.057,-.25,-1),seed=j+12,index=(j==0))

def rhand(g):
    palm=Skin(
        [(-8.064,4.456,-11.822,3.066,2.329),(-6.359,3.489,-10.751,3.631,2.548),(-4.684,3.049,-10.338,4.087,2.338),(-2.865,2.947,-10.082,4.423,2.079),(-1.032,3.136,-9.991,4.563,1.811),(.744,3.033,-9.972,4.166,1.722),(1.758,2.539,-10.222,3.739,1.216)],
        widths=[(.412,-.481,-.77),(.307,-.342,-.912),(-.137,-.183,-.977),(-.264,-.106,-.951),(-.248,-.051,-.969),(-.241,-.069,-.966),(-.257,-.137,-.954)],steps=3,seed=27)
    palm.panel(g,LEATHER,n=24,caps=True)
    palm.pad(g,PALM,.167,.813,3.346,5.667,h=.127,n=11,nr=12)
    palm.pad(g,REAR,.188,.686,.227,3.002,h=.143,n=12,nr=10)
    palm.pad(g,GRIP,.446,.924,.221,2.934,h=.197,n=18,nr=10,base=.06)
    for j in range(4):
        a0=.307+j*.665
        palm.pad(g,PLATE,.547,.88,a0,a0+.588,h=.21,n=6,nr=6,base=.166)
    palm.line(g,STITCH,.256,.812,.181,.113,h=.121,r=.033,stitches=True)
    heel=Skin([(-7.121,3.451,-10.53,2.573,1.804),(-5.927,1.773,-10.542,3.298,1.975),(-5.517,.402,-10.564,3.311,1.931),(-4.798,-.815,-10.521,2.879,1.448),(-3.719,-1.429,-10.523,1.574,.799)],
              widths=[(.232,-.091,.967),(.264,-.173,.931),(.289,-.088,.928),(.29,.084,.94),(.279,.033,.966)],steps=3,seed=17)
    heel.panel(g,LEATHER,n=22,caps=True)
    heel.pad(g,PALM,.139,.721,.288,2.761,h=.105,n=11,nr=11)
    heel.line(g,STITCH,.174,.727,.336,.317,h=.137,r=.031,n=11,stitches=True)
    finger(g,[(-6.823,3.046,-9.984,1.206,.98),(-5.644,.85,-8.192,1.833,1.584),(-4.702,-1.289,-7.53,1.898,1.586),(-3.172,-2.346,-7.044,1.476,1.228),(-1.69,-2.607,-6.774,1.292,1.132),(-.307,-2.776,-6.677,1.169,1.076),(.796,-2.792,-6.763,1.066,.978),(1.32,-2.718,-6.883,.611,.548),(1.522,-2.676,-6.993,.182,.163)],(-.498,-.5,.659),seed=19,accent=True)
    # Index isolated from other three fingers.
    finger(g,[(.032,3.188,-7.618,1.166,1.046),(1.938,3.049,-7.044,1.151,1.031),(3.862,2.886,-6.439,1.047,.941),(5.093,2.371,-6.256,.981,.913),(5.479,1.29,-6.324,.943,.902),(5.159,.088,-6.506,.912,.826),(4.782,-.709,-6.635,.751,.739),(4.481,-1.065,-6.711,.392,.348),(4.292,-1.164,-6.792,.13,.131)],(.211,.978,.111),seed=33,index=True)
    for j,(x,z,r) in enumerate(((2.919,-9.545,1.043),(2.342,-11.556,1.002),(1.76,-13.434,.897))):
        p=[(x-2.816,3.278,z-.192,r*1.114,r),(x-.982,2.857,z-.052,r*1.069,1.048*r),(x+.623,2.211,z,r,r),(x+.959,.631,z+.061,.968*r,.955*r),(x+.816,-.981,z+.119,.92*r,.88*r),(x+.094,-2.284,z+.147,.902*r,.891*r),(x-1.153,-2.616,z+.161,.88*r,.813*r),(x-1.762,-2.567,z+.211,.611*r,.539*r),(x-2.127,-2.498,z+.232,.181*r,.171*r)]
        finger(g,p,(.144,.968,.022),seed=21+j)
def carbine_hands(l,r):
    lhand(l)
    sleeve(l,LEFT_W,LEFT_E)
    rhand(r)
    sleeve(r,RIGHT_W,RIGHT_E,False,False,5)
