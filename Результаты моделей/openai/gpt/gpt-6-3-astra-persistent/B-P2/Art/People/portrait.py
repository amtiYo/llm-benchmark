"""Parametric heads for unmasked daylight troops. Units are centimetres.
The chin, temple, brow and bridge share one continuous sculpt. Tear ducts,
lids, lips and communications gear are separate features of the same BWM.
"""
from tailor import *
from skin import bell,ellipse,lipline,eyebrow,SIZE,EY,EZ
from head import helmet,ears
from fieldkit import boonie

# z, foremost point of the face at that level, back, lateral radius, exponent
PROFILE=v([
 (-5.11,4.71,-5.24,5.51,1.1),(-1.32,6.51,-6.14,5.97,1.1),
 (  .26,8.29,-6.27,5.61,1.07),(.91,9.23,-6.44,5.75,.87),
 ( 1.62,9.81,-6.71,5.97,.91),(2.8,10.07,-7.2,6.71,.86),
 ( 3.73,9.91,-7.56,6.93,.77),(4.71,9.79,-7.9,7.05,.71),
 ( 5.85,10.03,-8.35,7.19,.67),(7.13,10.07,-8.66,7.31,.68),
 ( 8.44,10.02,-8.94,7.48,.65),(9.82,10.04,-9.41,7.68,.64),
 (11.54,10.08,-9.73,7.91,.64),(13.44,10.03,-9.92,7.91,.69),
 (14.33,10.12,-10.07,7.81,.68),(16.47,10.23,-10.23,7.96,.79),
 (18.71,10.17,-10.57,8.04,.91),(21.72,9.03,-10.19,7.61,.91),
 (24.64,6.14,-8.91,6.14,.91),(26.53,2.77,-4.97,3.54,.92),
 (26.87,.11,-1.34,.73,1.)])
SECTION=PchipInterpolator(PROFILE[:,0],PROFILE[:,1:])
FACE=mat('skinHigh',rough=.58,grain=.191)
JAW=mat('skinLow',rough=.61,grain=.237)

class Sculpt:
    def __init__(self,ridge=False):
        self.ridge=ridge
        self.lateral=1.037 if ridge else 1.
        self.bridge=.954 if ridge else 1.
    def indent(self,y,z):
        # Bone structure and expression. A broad jaw narrows toward the
        # chin. The cheekbone sits high over a shallow masseter hollow.
        a=np.abs(y)
        def g(*args):return ellipse(a,z,*args)
        dx=.52*g(4.96,11.55,1.93,1.52)-.47*g(4.97,8.01,1.87,1.68)
        dx+=.56*g(5.37,4.83,1.77,1.91)+.13*g(.31,3.37,2.08,1.24)
        dx-=.14*g(3.21,4.43,1.34,1.36)+.039*g(.04,3.19,.34,.71)
        dx+=.27*g(2.84,12.37,1.39,.73)-.32*g(EY,14.01,1.67,.82)
        dx-=.28*g(2.04,13.43,.68,1.05)+.29*g(6.31,14.84,1.41,1.81)
        dx+=.81*bell(a,3.37,2.39)*bell(z,eyebrow(y)+.011,.68)
        dx+=.41*g(EY,13.967,1.27,.87)+.19*g(EY,13.45,1.51,.34)
        dx-=.21*g(2.94,14.65,1.54,.21)+.063*g(2.61,12.97,1.67,.25)
        dx+=.21*g(1.11,15.34,1.29,.87)-.091*g(.06,15.54,.29,.86)
        # Nose bridge, cartilage, tip, alae and nostril recesses.
        dx+=.86*g(.04,13.28,.97,2.18)+.33*g(.74,12.26,.79,1.71)
        dx+=1.13*g(.01,11.53,1.12,1.47)*self.bridge+1.79*g(.04,10.37,1.12,1.01)
        dx+=.59*g(.01,9.68,.47,.71)+1.17*g(1.36,9.88,.61,.59)
        dx-=.16*g(1.81,9.87,.26,.59)+.39*g(.97,9.43,.44,.185)
        # Upper lip, philtrum, buccal pads and closed lip line.
        dx+=.51*g(1.07,7.91,1.36,1.38)+.26*g(.11,7.06,2.04,1.33)
        dx+=.17*g(.51,7.91,.25,.76)-.12*g(2.6,6.11,.41,.38)
        dx-=.117*g(1.29,5.07,1.24,.42)-.14*g(.44,5.76,1.64,.58)
        dx-=.13*bell(a,1.52+.71*(9.61-z)-.073*(9.61-z)**2,.25)*bell(z,8.21,1.47)
        # Sculpt the lips in the same topology as the cheek to carry
        # shading continuously around the corners of the mouth.
        u=lipline(y)
        volume=cl(1-(a/2.83)**2)**.71
        top=u+.237+.071*bell(a,.71,.43)
        dx+=volume*(.164*bell(z,top,.26)+.151*bell(z,u-.27,.24)-.057*bell(z,u,.087))
        if self.ridge:
            dx+=.21*g(.14,3.44,1.87,1.34)+.17*g(3.04,11.47,1.73,1.54)
        dx+=.073*ellipse(y,z,-4.3,10.6,2.61,2.17)-.054*ellipse(y,z,3.57,4.27,1.61,1.17)
        return dx
    def coords(self,y,z,cosine=None):
        x1,x0,ry,scale=np.moveaxis(SECTION(z),-1,0)
        if cosine is None:cosine=np.sqrt(np.maximum(0,1-(y/(ry*self.lateral))**2))
        radial=curve(cosine,mix(np.ones_like(scale),scale,soft(cosine/.34)))
        x=(x1+x0)*.5+(x1-x0)*.5*radial+self.indent(y,z)*soft((cosine-.1)/.4)
        return np.stack((x,y,z),axis=-1)
    def face(self,L):
        if L.detailed:
            # Finer sampling of lips, nose and orbits.
            z=v([-5.11,-2.61,-.77,0,.37,.87,1.49,2.27,3.01,3.91,4.61,
                5.17,5.61,5.87,6.07,6.26,6.41,6.54,6.73,6.91,7.15,7.58,8.09,8.63,9.07,9.31,
                9.56,9.83,10.,10.29,10.61,10.98,11.42,11.96,12.41,12.94,13.4,
                13.82,14.16,14.51,14.86,15.23,15.68,16.07,16.66,17.4,18.3,
                19.31,20.47,22.21,24.27,26.24,26.87])
            pts=v([0,.034,.069,.101,.136,.171,.207,.239,.278,.311,.347,.384,.417,
                  .46,.5,.543,.587,.63,.684,.735,.797,.87,.96,1.05,1.17,1.34,
                  1.56,1.76,2.07,2.41,2.79,pi])
        else:
            z=v([-4.9,.86,2.51,4.74,6.52,8.81,10.,10.83,12.37,14.1,15.61,17.91,21.43,25.81])
            pts=v([0,.147,.31,.51,.73,1.,1.41,2.11,pi])
        angles=np.r_[-pts[:0:-1],pts]
        theta,z=np.meshgrid(angles,z)
        radius=SECTION(z)[...,2]*self.lateral
        y=np.sin(theta)*radius
        points=self.coords(y,z,np.cos(theta))
        n=unit(np.cross(deriv(points,1,True),deriv(points,0)))
        alpha=np.abs(theta)
        # Rear of head uses the close-cropped hair along both sides of
        # the atlas. The seam lies at z=10 so skin shading stays continuous.
        u=.5-np.sign(theta)*mix(np.abs(y)/(2*SIZE),.491,soft((alpha-1.11)/.53))
        j=np.where(z[:,0]==10)[0][0]
        for rows,m,top in [(slice(None,j+1),JAW,10.),(slice(j,None),FACE,20.)]:
            uv=np.stack([u[rows],(top-z[rows])/10],axis=-1)
            shade=1.-.24*soft((alpha[rows]-1.09)/1.31)-.2*soft((z[rows]-17.7)/2.3)
            L.grid(points[rows],m,N=n[rows],uv=uv,wrap=True,shade=shade)
        L.disk(points[0],[0,0,-1],'mesh')
        L.disk(points[-1],[0,0,1],plastic)
    def eye(self,L,s):
        u,t=np.meshgrid(np.linspace(-1,1,L.lod(17,7)),np.linspace(-1,1,L.lod(6,3)))
        half=1.446
        h=cl(1-u**2)**.76
        center=EZ+.096*u+.021*s
        y=s*(EY+u*half)
        z=center+h*(-.037+.343*t-.024*u)
        glob=self.coords(y,z)
        x=glob[...,0]+.077+(.109-.021*u)*h-.041*t*t*h
        if L.low:x+=.113
        eye=np.stack([x,y,z],axis=-1)
        uv=np.stack([.5-(y-s*EY)/3.18,.5-(z-EZ-.029)/1.58],axis=-1)
        L.grid(eye,mat('iris',.917,rough=.34,grain=.031),uv=uv,flip=s<0)
        if not L.detailed:return
        # Narrow lid, wet line inside, and a soft crease under the brow.
        for top in (True,False):
            edge=eye[-1 if top else 0]
            hh=h[0]
            sign=1 if top else -1
            base=edge[:,2]
            drift=sign*(.13+.39*hh)
            end=self.coords(edge[:,1],base+drift)
            end[:,0]-=.143
            strip=[]
            for j,lip in ((0,.0),(.21,.036),(.45,.018),(.75,-.016),(1.,-.071)):
                band=mix(edge,end,j)
                native=self.coords(edge[:,1],band[:,2])
                band[:,0]=mix(edge[:,0],native[:,0]-.02,j)+lip*hh
                strip.append(band)
            p=np.array(strip)
            uv=np.stack([.5-p[...,1]/(2*SIZE),(20-p[...,2])/10],axis=-1)
            regular=unit(np.cross(deriv(p,1),deriv(p,0)))
            if (s<0)==top:regular=-regular
            y0,z0=p[...,1],p[...,2]
            side=self.coords(y0+.051,z0)-self.coords(y0-.051,z0)
            up=self.coords(y0,z0+.051)-self.coords(y0,z0-.051)
            skin=unit(np.cross(side,up))
            norm=unit(mix(regular,skin,np.linspace(.0,.91,len(p))[:,None,None]))
            L.grid(p,FACE,N=norm,uv=uv,shade=1.)
            if top:
                rim=edge[1:-1]
                L.tube(rim+v([.017,0,0]),.037,mat('4a372e',rough=.58,grain=.03),4)
    def mouth(self,L):
        # Shallow shadow in the contact line.
        if not L.detailed:return
        y=np.linspace(-2.84,2.84,25)
        mid=lipline(y)
        k=cl(1-(y/2.89)**2)**.69
        line=self.coords(y,mid)
        line[:,0]+=.117*k
        L.tube(line,.028,mat('492527',rough=.597),4)
        for side in (-1,1):
            # Recessed nostril openings curl around the alar wings.
            y=np.linspace(.52,1.42,8)*side
            z=9.36+.143*bell(abs(y),.96,.353)+.082*(abs(y)-1)
            p=self.coords(y,z)
            p[:,0]+=.081
            L.tube(p,[.019,.067,.105,.115,.112,.103,.071,.021],mat('341e19'),5,flatten=.73)
    def features(self,L):
        self.face(L)
        L.loft([(-5.3,6.57,6.11,-.74),(-2.31,7.56,6.67,-.63),(-.56,7.81,6.53,-.44),(.41,7.19,6.27,-.67),(.91,6.41,5.87,-.61)],mat('jersey',.81),n=L.lod(16,7))
        self.mouth(L)
        if not self.ridge:
            for s in (-1,1):self.eye(L,s)
        else:
            shades(L)

def chinstrap(L):
    hi=L.detailed
    for s in (-1,1):
        route=[(1.56,7.99*s,15.64),(2.17,7.91*s,9.76),(2.7,7.43*s,6.51),
             (3.77,6.81*s,4.21),(4.93,6.23*s,2.61),(6.13,5.13*s,1.31),
             (7.19,3.31*s,.51),(7.81,0,.18)]
        L.band(route,1.77,'band',cross=(-1,0,0),thick=.24,flip=s>0)
        if hi:
            L.block((3.5,6.99*s,4.46),(2.54,.92,2.42),plastic,.17,angles=(12*-s,6,-5*s))
            L.block((3.54,7.43*s,4.59),(1.18,.26,1.24),'mold',.061,angles=(12*-s,6,-5*s))
            L.band([(3.14,7.11*s,5.31),(-.74,7.61*s,7.71),(-4.37,7.9*s,11.91)],
                   1.11,mat('gear',.91),cross=(0,0,-1),thick=.16,flip=s<0)
    L.oval((8.41,0,.58),(1.41,3.71,.83),mat('band',.8),n=L.lod(12,6),k=L.lod(6,3),shape=.61)
    if hi:
        L.block((9.36,0,1.06),(.47,3.76,1.07),mat('mold',.94),.18,angles=(0,-23,0))

def shades(L):
    # Slim smoke-tinted impact glasses above the cheeks.
    for s in (-1,1):
        u,t=np.meshgrid(np.linspace(0,1,L.lod(15,7)),np.linspace(0,1,L.lod(6,3)))
        y=(.74+7.61*u+.66*cl(1-t)**4*(1-u)**4-.71*cl(1-t)**4*u**4)*s
        z1=16.48-.57*u-.47*u**6
        z0=11.67+1.41*(1-u)**4+.84*u**3
        z=mix(z0,z1,t)
        x=12.19-.069*y*y-.051*(z-14.61)**2
        p=np.stack([x,y,z],axis=-1)
        uv=np.stack([.5-y/17,1-t],axis=-1)
        L.grid(p,mat('optic',.91,rough=.17,metal=.38),uv=uv,flip=s<0)
        path=np.concatenate([p[0,:-1],p[:-1,-1],p[-1,::-1],p[-2:0:-1,0]])
        L.tube(path,.131,rubber,n=L.lod(5,3),closed=True)
        L.tube(p[-1]+v([0,0,.091]),.261,plastic,n=L.lod(6,3))
        temple=[(7.43,s*8.01,15.1),(6.67,s*8.39,15.04),(3.1,s*8.64,14.79),(-.17,s*8.71,14.34)]
        L.tube(temple,.37,rubber,n=L.lod(6,3))
        if L.detailed:
            L.block((6.19,s*8.31,15.1),(2.97,.41,1.15),plastic,.21,angles=(0,-2,-12*s))
            L.rod((6.21,s*8.37,15.14),(6.21,s*8.65,15.14),.19,iron,7)
            L.oval((11.39,s*1.04,13.91),(.61,.23,.47),rubber,n=7,k=4)
    L.tube([(11.79,-1.52,15.86),(12.04,-.76,15.87),(12.17,0,15.91),
            (12.04,.76,15.87),(11.79,1.52,15.86)],.35,rubber,n=L.lod(7,4))

def portrait(low=False,ridge=False):
    L=Loom('ManHead'+('Ridge' if ridge else 'Mare'),low)
    Sculpt(ridge).features(L)
    if ridge:
        boonie(L)
    else:
        helmet(L)
        chinstrap(L)
    ears(L)
    return L

def portraits(low):
    for ridge in (False,True):yield portrait(low,ridge)
