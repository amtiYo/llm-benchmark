"""Soft armor shell, split plate carrier, webbing, pouches, pack and belt."""
from tailor import *

def carrier(L):
    hi=L.detailed
    shirt=[(-7,9.3,12.6),(-2,10.6,14.25),(3,11.23,14.36),(9,10.62,14.28),(15,10.76,14.88),
           (22,11.4,16.03),(28,12.2,17.33),(34,12.18,18.55),(39,11.86,19.93),
           (43,10.02,21.25),(45,8.2,20.18),(46.72,7.64,16.04),(49,7.09,10.32),(51,6.12,6.21)]
    L.loft(shirt if hi else shirt[::2],'jersey',n=L.lod(24,10),smooth=L.lod(21,0),
           deform=cloth(shirt,scale=.35,pitch=5),shape=.81)
    # Sloped shoulder yokes continue into the mobile sleeve cap.
    for side in (-1,1):
        yoke=[(32.16,5.31,4.61,-.34,side*15.1),(36.41,7.41,5.91,-.18,side*16.36),
              (41.81,8.31,7.31,.69,side*15.31),(44.17,8.11,7.56,.74,side*14.13),
              (46.41,7.61,7.21,.67,side*12.84),(47.61,6.61,6.41,.4,side*11.87),
              (48.71,4.87,4.91,.27,side*10.91)]
        L.loft(yoke if hi else yoke[::2],mat('camo',.91),n=L.lod(14,6),shape=.82,
               caps=(False,True),deform=cloth(yoke,seed=231+side,scale=.24,pitch=2.7))
        if hi:
            L.tube([(-6.31,17.31*side,44.17),(-3.1,18.36*side,46.21),(1.17,18.61*side,46.71),
                    (5.61,17.61*side,45.71),(7.71,16.31*side,42.14)],.19,mat('band',.8),4)
    # Compressed collar and overlapping gaiter, protective chin guard.
    collar=[(40.9,8.81,10.22),(43.48,9.19,10.83),(44.5,9.61,10.66),
            (45.72,9.33,10.15),(46.2,8.65,10.07),(48,9.34,9.43),
            (49.3,8.01,8.85),(50.5,8.8,8.76),(51.64,7.4,7.59),(52.5,7.72,7.81)]
    def fold(x,y,z,a):
        p=.57*np.sin(.22*y+.25*z+np.sin(2*a))+.26*np.cos(5*a-.37*z)
        return x+p*np.cos(a)+1.4,y+p*np.sin(a),z+.34*np.sin(3*a+.26*z)-1.04*np.cos(a)
    L.loft(collar if hi else collar[::3],mat('jersey',.88),n=L.lod(23,9),deform=fold)
    if hi:
        L.loft([(46,8.8,9.31,1.1),(47.3,9.1,9.8,1.1),(48.1,8.4,9.38,1.1),
                (49.4,8.2,8.79,1.2),(51.8,7.82,8.28,1.1)],mat('mesh',.91),n=22,
                deform=cloth(collar,seed=26,scale=.53,pitch=2.3))
    # Broadband cummerbund wraps completely around the lower plate.
    core=[(4.5,11,15.2),(5.5,12.4,16.4),(9,13.2,17.6),(14,13.4,18.4),(19,13.7,18.9),
          (23,13.7,18.6),(26,12.59,17.84),(27,11.66,17.4)]
    L.loft(core if hi else core[::2],'gear',n=L.lod(24,11),shape=.66)
    if hi:
        for j in range(4):
            L.belt(8.15+j*4.86,13.32+min(j,.8)*.6,17.64+min(j,1.8)*.79,2.95,'molle',shape=.66,n=28)
        for side in [-1,1]:
            for dx in [-9.2,-4.5,.4,5.3,9.6]:
                L.block((dx,side*(18.74-.0174*abs(dx)**2.12),16.7),(1.2,.69,15.8),mat('web',.93),0,
                        angles=(side*-3,0,-side*dx*2.35))
    # Anatomical plate follows the ribs. Chamfer upper edges to clear stock.
    shell=[(3.2,1.55,11.47,11.9,0,.62),(4.1,2.52,13.89,11.97,0,.57),
           (8.5,2.7,14.95,12.13,0,.49),(19.3,2.89,15.16,12.44,0,.5),
           (25.1,3.2,15,12.43,0,.49),(28.7,3.24,14.16,12.44,0,.49),
           (35.2,3.02,10.27,12.35,0,.54),(38.72,2.79,9.59,11.89,0,.54),
           (39.65,2.12,8.62,11.74,0,.74)]
    for sign in (-1,1):
        with L.at(angles=(0,0,180 if sign<0 else 0)):
            style='gear' if sign==1 else mat('gear',.8)
            L.loft(shell if hi else shell[::2],style,n=L.lod(24,9))
            if hi:
                q=[(x+rx*.31,ry*.96,z) for z,rx,ry,x,_,_ in shell]
                for side in (-1,1):
                    L.tube(v(q)*v((1,side,1)),.31,'band',n=5)
                for z in [6.43,10.92,15.41,19.9,24.39,28.88,33.37]:
                    r=14.09-max(0,z-26)*.53
                    y=np.linspace(-r,r,11)
                    x=15.74-.77*np.maximum(0,(22-z)/17) - .86*(y/r)**4
                    L.band(np.c_[x,y,np.full_like(x,z)],2.98,'molle',thick=.22)
                L.block((15.46,0,32.51),(.77,20.15,7.26),mat('velcro',.9),.29)
            if sign>0:
                L.patch((15.96,2.83,33.56),(13.14,3.33),'name')
                L.patch((15.99,-6.69,33.55),(5.23,2.75),'id')
                if hi:
                    L.patch((15.99,-1.2,30.29),(5.12,1.72),'serial')
                    L.block((15.54,-8.76,26.28),(1.12,6.7,5.52),'mold',.28)
                    L.patch((16.15,-8.76,26.32),(5.44,4.4),'flag')
    # Padded shoulder straps sit high and wrap over both plates.
    for side in [-1,1]:
        path=[(13.45,side*8.01,34.4),(13.83,side*8.6,38.94),(11.3,side*9.67,43.72),
              (8,side*10.67,47.41),(3.25,side*11.41,49.29),(-2.54,side*11.25,49.46),
              (-7.82,side*10.67,47.03),(-11.1,side*9.77,42.3),(-13.36,side*8.78,37.25),
              (-13.9,side*8.31,31.12)]
        L.band(path,[5,6.1,7.5,7.9,7.9,7.9,7.8,7.2,6,5.7],'gear',cross=(0,-1,0),thick=2,hem=.18)
        if hi:
            q=v(path)
            q[:,0]+=.35*np.sign(q[:,0])
            q[:,2]+=.34
            L.band(q,3.39,'band',cross=(0,-1,0),thick=.38)
            for x,y,z,a in [(6.92,11.01,48.36,24),(-4.52,11.16,49.22,-16)]:
                L.block((x,side*y,z),(3.11,8.38,1.54),mat('gear',.87),.47,angles=(0,a,0))
            with L.at((13.39,side*9.86,40.93),angles=(0,-27,0)):
                L.block((0,0,0),(2.03,5.67,4.31),plastic,.35)
                L.block((1.04,0,0),(.71,4.44,2.8),'mold',.24)
                L.patch((1.48,0,0),(3.57,1.91),'buckle')

def magazines(L):
    hi=L.detailed
    # Elastic magazine shingles with retainer pulls.
    for j in range(3):
        y=(j-1)*8.55
        with L.at((15.56-.95*abs(j-1),y,4.78),angles=(0,0,(j-1)*9.7)):
            case=[(.4,2.05,3.24,1.7),(.94,2.73,3.98,2.1),(2.91,2.88,4.08,2.36),
                  (9.1,2.81,4.12,2.25),(12.48,2.72,4.11,2.24),(13.32,2.69,3.96,2.18)]
            L.loft(case if hi else case[::2],mat('camo',.92),n=L.lod(15,8),shape=.44)
            L.block((2.3,0,13.76),(3.31,6.31,7.02),plastic,.35,angles=(1+1.5*j,1.7,0))
            if hi:
                L.block((2.42,0,17.16),(3.68,6.72,.83),iron,.17,angles=(1+1.5*j,1.7,0))
                for k in range(3):
                    L.belt(3.4+3.99*k,2.98,4.27,2.41,mat('band',1 if k!=1 else .91),cx=2.27,shape=.55,n=13)
                L.belt(13.06,2.87,4.17,1.33,'web',cx=2.18,shape=.51,n=12)
                for side in [-1,1]:
                    L.block((5.21,side*2.67,6.26),(.31,.69,10.43),mat('web',.8),0)
                    L.tube([(5.12,side*1.27,9.64),(5.17,side*1.35,12.55),(4.03,side*1.6,17.4),
                            (2.86,side*1.59,17.98),(1.01,side*1.57,17.87),(-.21,side*1.78,16.22)],.154,rubber,5)
                    L.rod((4.92,side*1.41,9.16),(5.53,side*1.41,9.16),.32,iron,7)
                L.block((4.48,0,16.64),(1.09,4,2.38),'band',.21,angles=(0,-13,0))
                L.patch((5.08,0,16.62),(3.6,1.57),'pull',normal=(.98,0,.23))

def pocket(L,width,height,depth,clothmat='gear',style='flat'):
    # Local origin = attachment face center, opening upward.
    hi=L.detailed
    w=width*.5; h=height*.5; r=depth*.5
    shells=[(-h,r*.63,w*.77,r*.83),(-h+.67,r*.92,w*.93,r*.97),
            (-h+1.61,r,w,r),(.12*h,r*1.065,w,r),(h-1.11,r,w*.98,r),(h-.33,r*.89,w*.89,r*.91),
            (h,r*.62,w*.73,r*.9)]
    L.loft(shells if hi else shells[::2],clothmat,n=L.lod(15,7),shape=.48)
    if hi:
        path=[(r,-w,-h*.53),(r,-w,h-1.55),(r,-w+.81,h-.15),(r,-w+1.63,h+.18),
              (r,w-1.63,h+.18),(r,w-.81,h-.15),(r,w,h-1.55),(r,w,-h*.53)]
        L.band(path,1.97,'zipper',cross=(-1,0,0),thick=.32)
        L.tube([(r,-w-.24,h-.82),(r+1,-w-.46,h-2.42),(r+1.19,-w-.12,h-4.43),
                (r+.42,-w-.24,h-3.23),(r,-w-.21,h-1.2)],.121,rubber,4)
        L.block((r+.99,-w-.51,h-3.75),(.7,.74,2.63),mat('band',.76),.18)
    if style=='medic':
        L.block((depth,0,0),(.88,width*.67,height*.68),'velcro',.25)
        L.patch((depth+.48,0,0),(min(width*.55,height*.56),)*2,'medic')
    if style=='web' and hi:
        for k in (-1,0,1):
            L.band([(depth*.8,-w*.94,k*h*.57),(depth*.99,-w*.71,k*h*.57),(depth*1.06,0,k*h*.57),
                    (depth*.99,w*.71,k*h*.57),(depth*.8,w*.94,k*h*.57)],
                   height*.159,'molle')
    if style=='flat' and hi:
        path=[(depth-.15,-w*.71,h*.32),(depth+.27,0,h*.32),(depth-.15,w*.71,h*.32)]
        L.band(path,h*.95,'web',thick=.3)
        L.block((depth+.34,0,-h*.17),(.64,w*.78,h*.47),plastic,.17)
        L.patch((depth+.7,0,-h*.17),(w*.66,h*.41),'buckle')

def backpack(L):
    hi=L.detailed
    # Keep pack depth below 26cm from root so seated soldiers fit the bay.
    with L.at((-12.8,0,24),angles=(0,0,180)):
        pocket(L,24.22,34.7,11.49,mat('camo',.87),'web')
        with L.at((9.57,0,-4.42)): pocket(L,20.69,20.73,5.53,'gear','web')
        with L.at((9.33,0,9.8)):
            pocket(L,20.74,8.6,4.72,'gear','none')
            L.patch((5.22,0,-.27),(10.81,3.04),'name')
        if hi:
            for side in [-1,1]:
                with L.at((3.45,side*11.11,-4.72),angles=(0,-8,side*26)):
                    pocket(L,6.78,22.64,7.11,'gear','flat')
                L.band([(12.99,side*8.15,10.74),(14.89,side*8.41,4.01),(15.46,side*8.32,-7.41),
                        (15.25,side*8.22,-13.02),(13.32,side*8.18,-15.08),(9.08,side*8.06,-15.89)],
                       2.74,'band',cross=(0,1,0),thick=.46)
                L.block((15.61,side*8.32,-4.49),(1.35,3.49,4.3),plastic,.22)
                L.patch((16.36,side*8.32,-4.42),(2.83,2.43),'buckle')
            L.band([(-1.6,-6.71,18.2),(1.43,-6.79,19.3),(2.74,-5.06,21.24),
                    (2.87,5.06,21.24),(1.42,6.61,19.3),(-1.62,6.8,18.2)],
                   2.52,mat('band',.78),cross=(1,0,0),thick=.69)
            L.rod((4.1,-11.2,15.57),(4.1,11.2,15.57),2.71,mat('jersey',.73),n=11)
            for side in [-1,1]:
                L.rod((4.1,side*6.4,15.57),(4.1,side*8.57,15.57),2.92,'band',n=10,caps=False)

def radio(L):
    hi=L.detailed
    with L.at((5.71,-16.46,11.23),angles=(0,0,-48)):
        L.block((2.39,0,11.54),(5.48,7.32,21.69),rubber,.43)
        L.patch((5.21,0,18.52),(6.1,6.72),'radio')
        L.loft([(0,2.58,3.8,2.2),(1,3.54,4.32,2.18),(10,3.57,4.43,2.21),(14.2,3.41,4.47,2.18)],
               'gear',n=L.lod(15,8),shape=.45)
        if hi:
            for j in range(3):L.belt(3.1+4.3*j,3.81,4.59,2.33,'band',cx=2.14,shape=.48,n=13)
            L.rod((2,1.8,21.51),(2,1.8,24.04),1.02,plastic,n=8)
        L.rod((2,-1.75,21.34),(2,-1.76,25.9),.92,iron,n=L.lod(9,5))
        L.rod((2,-1.75,25.19),(2,-1.75,26.67),.62,rubber,L.lod(7,4))
    # Antenna reroutes to a rear mount, clear of the mobile shoulder.
    L.rod((-18.16,-8.81,38.52),(-18.91,-8.81,44.17),.84,iron,n=L.lod(8,5))
    L.tube([(-18.91,-8.81,43.73),(-19.33,-8.97,49.12),(-20.42,-9.41,58.47),
            (-21.31,-9.52,65.11)],.33,rubber,L.lod(7,4))
    if hi:
        L.tube([(-18.21,-8.93,43.01),(-14.86,-10.07,42.47),(-12.28,-12.1,40.86),
                (-10.43,-13.1,36.73)],.25,rubber,5)
        # Comms lead and remote push switch.
        L.block((15.01,9.23,26.82),(3.68,5.06,6.12),plastic,.67,angles=(-3,7,9))
        L.rod((16.91,9.3,27.56),(17.36,9.32,27.6),1.68,rubber,n=13)
        L.patch((17.47,9.33,27.62),(2.12,.84),'serial')
        L.tube([(15.69,9.31,29.03),(16.64,7.62,32.61),(16.19,6.63,38.21),
                (11.62,6.86,44.1),(7.13,7.63,48.1),(1.59,8.42,48.72)],.205,ebony,n=5,samples=15)
        L.tube([(16.29,9.34,23.53),(16.93,6.34,21.91),(16.97,-7.23,22.41),
                (15.05,-13.63,24.22),(11.28,-17.81,28.91)],.244,rubber,n=6,samples=15)
        # Hydration hose clipped into right strap.
        L.tube([(-14.97,10.81,35.42),(-11.86,13.16,44.8),(-7.77,14.71,49.11),(-1.27,14.82,50.13),
                (6.51,13.31,48.71),(13.61,12.16,40.36),(15.2,11.73,35.44)],.523,'mold',7,samples=22)
        L.rod((15.2,11.73,35.8),(15.61,11.68,32.89),.81,rubber,8)
        L.rod((15.61,11.68,32.89),(15.67,11.88,31.96),.96,plastic,8)

def vest(low=False):
    L=Loom('ManVest',low)
    carrier(L);magazines(L);backpack(L);radio(L)
    return L

def pelvis(low=False):
    L=Loom('ManPelvis',low)
    hi=L.detailed
    # Thigh overlaps begin inside the seat. The bulk below the hip must
    # remain soft to allow a deep crouch or seated transition.
    levels=[(-12.2,5.12,8.44,-1.09),(-10.51,9.01,14.09,-1.16),(-7.55,11.79,16.47,-1.1),
            (-2.82,12.31,17.72,-.74),(1.63,12.68,17.69,-.46),(4.49,12.61,16.57),
            (9.85,11.81,15.81),(12.31,10.97,15.16),(13.71,9.73,14.93)]
    L.loft(levels if hi else levels[::2],'camo',n=L.lod(23,10),shape=.79,
           deform=cloth(levels,seed=418,scale=.42,pitch=4.26),smooth=L.lod(14,0))
    L.belt(7.36,13.66,17.82,6.58,mat('gear',.83),shape=.79,n=L.lod(25,11),thick=1.69)
    L.block((13.22,0,7.32),(2.74,9.98,5.43),plastic,.53)
    if hi:
        L.belt(7.31,14.07,18.21,4.09,'web',shape=.79,n=27)
        L.block((14.61,0,7.38),(1.18,7.88,4.86),iron,.24)
        L.patch((15.26,0,7.47),(6.96,3.89),'buckle')
        for side in [-1,1]:
            for x,y,a in [(12.61,8.91,25),(8.92,14.96,45),(1.61,18.16,84),(-8.81,15.06,127),(-12.51,9.99,152)]:
                L.block((x,side*y,7.34),(1.06,2.42,7.52),'gear',.17,angles=(0,0,side*a))
        L.block((11.68,-.46,-.11),(1.31,3.44,10.06),'jersey',.22)
        L.patch((12.4,-.23,-.83),(1.31,6.56),'zipper')
    with L.at((-10.88,-9.41,3.97),angles=(0,-8,-140)):
        pocket(L,14.78,12.53,7.26,'gear','medic')
    with L.at((-11.92,9.78,4.68),angles=(0,-8,140)):
        pocket(L,14.94,10.2,6.91,mat('camo',.87),'flat')
    with L.at((-.64,-16.95,3.44),angles=(0,2,-86)):
        pocket(L,9.47,10.81,6.23,'jersey','flat')
    if hi:
        # Sidearm holster retention strap.
        L.band([(3.1,17.71,9.34),(2.86,19.47,6.27),(2.35,20.05,-2.62),(.68,19.71,-6.14)],
               4.77,'web',cross=(-1,0,0))
        L.block((2.43,19.71,5.98),(4.61,2.16,4.14),rubber,.47)
        L.patch((2.49,20.83,5.91),(3.99,2.28),'buckle',normal=(0,1,0))
        # Cord loops and snap hook.
        L.tube([(10.62,-12.24,7.89),(12.87,-14.26,5.52),(13.24,-14.98,1.24),
                (12.78,-14.88,-.36),(9.91,-14.74,-1.22),(8.89,-14.19,1),(9.94,-13.74,5.4)],.33,iron,6,closed=True)
        L.rod((12.87,-14.26,5.52),(13.24,-14.98,1.24),.56,bolt,7)
    return L

if __name__=='__main__':
    for low in (False,True):vest(low).write();pelvis(low).write()
