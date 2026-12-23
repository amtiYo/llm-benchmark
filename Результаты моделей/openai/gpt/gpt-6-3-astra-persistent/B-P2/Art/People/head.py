"""Covered helmet, communications headset and articulated balaclava."""
from tailor import *

def face(L):
    hi=L.detailed
    # Dome through forehead, brow, cheekbones, jaw and chin.
    skull=[
        (-5,5.2,5.2,-.4),(-2,6.8,6,-.4),(-.2,7.5,6.2,.3),(1.2,8.35,6.25,1.4),
        (2.1,8.8,6.35,1.85),(3.3,9.12,6.76,1.9),(5,9.6,7.1,1.72),
        (6.4,9.7,7.3,1.58),(8.2,9.9,7.57,1.32),(10.1,10.05,7.74,.94),
        (12.2,10.45,8.15,.42),(14.6,10.31,8.15,.2),(16.4,10.7,8.3,.17),
        (19,10.75,8.22,.13),(21.5,9.6,7.63,-.23),(24.5,7.1,5.8,-1),(26,4,4,-1.1),(26.3,.8,.8,-1.1)]
    def warp(x,y,z,a):
        front=cl(np.cos(a))**4
        nose=np.exp(-((z-10.1)/3)**2-(y/2.1)**2)
        x=x+2.35*front*nose+.93*front*np.exp(-((z-9.4)/3)**2)
        x=x+.36*front*np.exp(-((z-6.1)/1.8)**2)-.38*front*np.exp(-((z-4.1)/1.35)**2)
        fold=.12*np.sin(z*1.7+.7*y+2*np.cos(2*a))+.15*np.sin(z*2.7+.74*y+.7*np.cos(4*a))
        r=fold*(1-front*.65)*soft((14-z)/4)
        return x+r*np.cos(a), y+(r+.41*front*np.sin(a)*np.exp(-((z-10)/3)**2))*np.sin(a),z
    L.loft(skull if hi else skull[::2],'mesh',n=L.lod(32,10),smooth=L.lod(33,0),deform=warp,
           shade=lambda x,y,z,a: .73+.27*soft((z+2)/4)*soft((17-z)/8))
    # Nose guard and sewn-in filter panel.
    if hi:
        for side in (-1,1):
            L.tube([(8.58,side*4.9,11.3),(9.87,side*4.3,8.8),(10.5,side*3.25,6.5),(10.3,side*2.45,4.2),
                    (9.94,side*2.1,2.1),(8.1,side*2.6,.6)],.102,mat('mesh',.86),4)
            L.tube([(4.3,side*7.54,10),(5,side*7.19,7.1),(5.8,side*6.7,4.6),
                    (6.2,side*6.45,2.5),(5.9,side*5.7,.1)],.095,rubber,4)
        # Exhalation holes in a narrow central fabric insert.
        for j in range(4):
            for i in range(-2,3):
                y=i*.52+(j%2)*.2
                z=5.45+j*.54
                x=11.6+.1*j-.061*y*y
                L.patch((x,y,z),(.23,.18),ebony)
    for side in (-1,1):
        pts=[(2.5,side*7.71,12),(3.34,side*7.62,8),(3.7,side*7.28,5.03),
             (4.39,side*6.56,2.28),(5.8,side*5.3,.77),(7.7,side*3.2,.6),(8.4,0,.7)]
        L.band(pts,1.92,mat('band',.74),cross=(-1,0,0),thick=.28,flip=side>0)
        if hi:
            L.block((3.93,side*7.14,4.4),(2.55,.97,2.76),rubber,.21,angles=(12*-side,4,-6*side))
            L.block((3.98,side*7.64,4.4),(1.19,.25,1.34),'mold',.05,angles=(12*-side,4,-6*side))

def goggles(L):
    hi=L.detailed
    # Curved wrap-around lens and four levels of face gasket.
    def lens(y,vv):
        r=np.abs(y/9.3)
        top=17.87-.46*r-.62*r**5
        bottom=10.89+2.71*np.exp(-(y/2.42)**2)+1.04*r**4
        z=mix(bottom,top,vv)
        x=14.13-.075*y**2-.066*(z-14.4)**2
        return np.stack([x,y,z],axis=-1)
    def gasket(span,zlo,zhi,d,m,rows,cols):
        y,t=np.meshgrid(np.linspace(-span,span,cols),np.linspace(zlo,zhi,rows))
        y*=1-.063*(2*t-1)**6
        P=lens(y,t)+v((d,0,0))
        uv=np.stack([.5-y/(2*span),1-(t-zlo)/(zhi-zlo)],axis=-1)
        L.grid(P,m,uv=uv)
        return np.concatenate([P[0,:-1],P[:-1,-1],P[-1,::-1],P[-2:0:-1,0]])
    base=gasket(9.74,-.05,1.08,-1.22,rubber,L.lod(6,3),L.lod(25,11))
    rim=gasket(9.69,0,1.02,-.31,mat('mold',.85),L.lod(6,3),L.lod(25,11))
    if hi:
        lip=gasket(9.4,.046,.986,-.11,plastic,6,25)
        shell=np.stack([np.vstack([base,base[0]]),np.vstack([rim,rim[0]])])
        L.grid(shell,ebony,wrap=True,flip=True)
        L.grid(np.stack([np.vstack([rim,rim[0]]),np.vstack([lip,lip[0]])]),'mold',wrap=True,flip=True)
        L.tube(lip,.19,rubber,n=5,closed=True)
        L.tube(base-v([.27,0,0]),.41,ebony,n=5,closed=True)
    lensrim=gasket(9.14,.11,.93,.051,'optic',L.lod(7,3),L.lod(33,11))
    if hi:
        L.tube(lensrim,.121,iron,n=4,closed=True)
        L.block((13.26,0,17.64),(1.09,3.8,.59),'mold',.17,angles=(0,-6,0))
        for j in range(-2,3):L.patch((13.84,.62*j,17.67),(.31,.18),ebony)
    for side in (-1,1):
        with L.at((5.95,side*9.24,14.56),angles=(0,0,side*24)):
            L.block((0,0,0),(2.37,1.53,4.05),plastic,.29)
            if hi:
                L.block((.07,side*.73,.13),(2,.34,2.66),'mold',.15)
                L.rod((.14,side*.7,.11),(.14,side*1,.11),.43,iron,n=8)
        L.band([(6.5,side*9.13,14.6),(4,side*10.1,15.2),(-2,side*10.2,15.5)],3,
               mat('band',.78),cross=(0,0,1),flip=side==1)
    if hi:
        L.patch((10.42,-6.59,16.02),(1.9,.38),mat('metal',.78),normal=(.83,-.55,.02))

def helmet(L):
    hi=L.detailed
    n=L.lod(42,13)
    # The high-cut sides leave room for active ear protection. The front rim
    # protrudes over the lens while the back wraps down the occipital ridge.
    def dome(az,u,offset=0):
        c=np.cos(az);s=np.sin(az)
        lower=14.8+3.96*c+4.12*np.exp(-((c+.05)/.49)**4)
        lower+=.61*np.cos(3*az)
        theta=u*pi*.49
        r=np.cos(theta)*(.945+.083*np.sin(u*4.5)) + offset
        x=-.49+13.41*c*r+.83*cl(c)**6*(1-u)**5
        y=11.16*s*r
        z=lower+(30.41-lower)*np.sin(theta)**.93
        return np.stack([x,y,z],axis=-1)
    az,t=np.meshgrid(np.linspace(-pi,pi,n+1),np.linspace(0,1,L.lod(12,6)))
    P=dome(az,t)
    if hi:
        P+=.051*np.sin(az*26+t*5)[...,None]*np.stack([np.cos(az),np.sin(az),t*.48],axis=-1)
    uv=np.stack([.5-az/(2*pi),1-.76*t],axis=-1)
    L.grid(P,mat('camo',1),uv=uv,wrap=True)
    L.disk(P[-1],(0,0,1),'gear')
    edge=P[0]
    L.tube(edge,L.lod(.54,.62),mat('mold',.9),n=L.lod(7,4),closed=True)
    inner=edge*v([.73,.72,1])-v([0,0,.31])
    L.grid(np.stack([inner,edge]),rubber,wrap=True,flip=True)
    if hi:
        L.tube(inner,.4,ebony,5,closed=True)
        # Crown panel seams, texture transitions and hook panels.
        for theta in (-2.32,-1.08,-.58,.58,1.08,2.32):
            a=np.linspace(.03,.88,12)
            pts=dome(np.full_like(a,theta),a,.002)
            L.tube(pts,.103,'gear',n=4)
        for side in [-1,1]:
            for a0,a1,u0,u1 in [(.42,.89,.26,.77),(1.04,1.98,.375,.778),(2.19,2.92,.17,.7)]:
                aa,tt=np.meshgrid(np.linspace(a0*side,a1*side,9),np.linspace(u0,u1,7))
                surf=dome(aa,tt,.018)+v([0,0,.095])
                L.grid(surf,mat('velcro',1),flip=side<0)
                for arc in (surf[0],surf[-1],surf[:,0],surf[:,-1]):L.tube(arc,.066,'band',n=4)
            # Retention elastic from mount to rails.
            pts=[(13.13,side*2.65,20.05),(11.74,side*5.83,20.38),(9.64,side*8.15,20.65),(7.4,side*9.31,20.97)]
            L.tube(pts,.143,rubber,6)
            L.rod(pts[-1],pts[-2],.235,iron,6)
    # Three point NVG interface.
    outline=[(-3.17,-2.16),(-1.57,-3.22),(1.57,-3.22),(3.17,-2.16),(3.76,1.21),
             (2.01,2.88),(-2.01,2.88),(-3.76,1.21)]
    with L.at((12.28,0,22.72),angles=(0,-24,0)):
        L.plate(outline,-.8,.94,'mold',bevel=.39,bend=.39)
        L.block((1.02,0,0),(.57,3.62,3.24),rubber,.11)
        if hi:
            L.block((1.26,0,.16),(.51,2.64,2.06),iron,.08)
            L.block((1.39,0,.07),(.41,2.13,1.51),ebony,.1)
            for s in (-1,1):
                L.block((1.73,0,s*1.33),(.59,3.42,.51),iron,.1)
                L.rod((.41,s*2.68,.92),(1.1,s*2.68,.92),.39,bolt,8)
                L.patch((1.13,s*2.68,.92),(.42,.12),plastic)
                L.block((1.35,s*1.96,0),(.57,.34,3),'mold',.08)
            L.rod((.77,0,-2.43),(1.1,0,-2.43),.34,bolt,8)
    # Rear counterweight / power pack and battery lead.
    with L.at((-12.99,0,17.16),angles=(0,13,180)):
        L.block((0,0,0),(4.34,12.37,7.31),'gear',.85)
        if hi:
            L.block((1.95,0,.64),(1.05,11,5.2),mat('band',.82),.43)
            L.patch((2.52,0,.84),(6.1,2.83),'id')
            for side in (-1,1):
                L.band([(2.63,side*4.58,-2.68),(2.59,side*4.58,2.77),(1.62,side*4.58,3.63),(-.5,side*4.58,3.63)],
                       1.15,'band',cross=(0,-1,0))
    if hi:
        L.tube([(-14.21,3.1,19.4),(-13.11,3.9,21.5),(-9.24,4.1,25.79),(-6.5,3.7,28.2),(-4.22,2.32,29.03)],.23,ebony,n=6,samples=12)
        with L.at((-3.44,0,29.87),angles=(0,-9,0)):
            L.block((0,0,0),(7.06,5.44,1.51),rubber,.43)
            L.block((.48,0,.72),(4.97,4.6,.92),plastic,.31)
            L.block((1.56,0,1.21),(1.48,3.47,.45),mat('7f877f',rough=.2,metal=.25),.19)
            L.patch((-.93,0,1.22),(3.2,1.11),'serial',normal=(0,0,1),up=(-1,0,0))
    for side in (-1,1):
        # Wraparound rail, split ends, countersunk fasteners.
        path=[(8.43,side*8.42,19.68),(5.64,side*10.04,20.08),(2.28,side*11.01,20.26),
              (-1.9,side*11.22,19.71),(-5.96,side*10.16,18.16),(-8.57,side*8.88,14.78),
              (-9.87,side*7.8,12.99)]
        L.tube(path,.94,mat('mold',.93),n=L.lod(7,4))
        if hi:
            q=v(path)+v((0,.89*side,.06))
            L.tube(q,.34,iron,n=6)
            for ii in (0,2,4,6):
                a=v(path[ii])
                L.rod(a,a+v((0,side*1.29,0)),.59,plastic,9)
                L.rod(a,a+v((0,side*1.42,0)),.32,bolt,7)
            for j in range(4):
                L.block((2.6+j*1.11,side*(11.7-.30*j),20.31-j*.06),(.61,1.11,1.15),'mold',.16,
                        angles=(0,0,-12*side))

def ears(L):
    hi=L.detailed
    for side in [-1,1]:
        with L.at((-.6,side*9.34,11.45),angles=(-side*4,5,0)):
            L.oval((0,0,0),(4.66,1.95,5.68),rubber,n=L.lod(13,7),k=L.lod(8,5),shape=.66)
            L.oval((-.23,side*2,0),(4.22,2.32,5.3),'mold',n=L.lod(15,8),k=L.lod(9,5),shape=.64)
            if hi:
                L.oval((-.43,side*3.5,-.05),(3.25,1.21,4.42),mat('mold',.8),n=11,k=7,shape=.48)
                L.block((-.59,side*4.52,.38),(3.57,.82,4.32),mat('mold',.81),.32)
                L.patch((-.52,side*4.94,.76),(2.98,1.2),'serial',normal=(0,side,0))
                for j in range(3):L.block((-.52,side*4.96,-.36-j*.52),(2.31,.10,.23),plastic,0)
                for key in (-1,1):
                    L.rod((key*3.3,side*2.6,.45),(key*3.3,side*4.12,.45),.8,iron,n=10)
                    L.rod((key*3.3,side*3.66,.45),(key*3.3,side*4.3,.45),.42,bolt,n=8)
                    L.tube([(key*3.3,side*4.04,.45),(key*3.62,side*4.04,3.1),(key*2,side*3.84,5.42),
                            (key*.88,side*3.32,6.18),(key*.81,side*2.5,8.81)],.164,iron,5)
                L.block((0,side*2.56,7.74),(3.43,2.41,3.26),plastic,.41)
                L.block((0,side*3.71,7.93),(2.5,.87,2.12),'mold',.28)
                L.rod((0,side*3.82,7.86),(0,side*4.31,7.86),.47,iron,n=8)
    # Flexible boom offset on the left hand side of the face.
    path=[(2.24,-12.58,10.8),(4.41,-12.81,10.73),(6.39,-12.38,9.75),(10.67,-9.6,7.57),
          (13.19,-6.21,6.44),(13.83,-3.66,6.12),(13.61,-2.6,6.18)]
    L.tube(path,.25,rubber,n=L.lod(7,4),samples=L.lod(13,6))
    L.oval((13.67,-2.01,6.17),(1.45,2.19,1.35),mat('mesh',.69),n=L.lod(12,6),k=L.lod(8,4),shape=.69)
    if hi:
        L.rod((2.34,-11.8,10.51),(2.34,-13.93,10.51),1.01,plastic,10)
        L.rod((2.34,-13.71,10.51),(2.34,-14.12,10.51),.52,iron,8)
        L.rod(path[1],path[2],.41,plastic,n=7)

def head(low=False):
    L=Loom('ManHead',low)
    face(L);goggles(L);helmet(L);ears(L)
    return L

if __name__=='__main__':
    head().write()
    head(True).write()
