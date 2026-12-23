"""Combat shirt, reinforced elbows, gloves and wrist computer."""
from tailor import *
from vest import pocket

def arm(side, low=False):
    L=Loom('ManArm'+('L' if side<0 else 'R'),low)
    hi=L.detailed
    levels=[(-36.61,1.81,1.91,-.6),(-34.78,4.52,4.67,-.47),(-32.8,5.51,5.71,-.43),
            (-29.45,5.51,5.31),(-26.09,5.9,5.64,.37),(-23.1,6.51,6.06,.56),
            (-19.6,6.78,6.22,.33),(-15.27,7.06,6.56,.32),(-11.12,7.15,6.61),
            (-7.58,7.73,6.82),(-4.76,8.29,7.41),(-2.01,8.11,7.76),(.61,7.52,7.5),
            (2.66,6.47,6.41),(4.78,4.78,4.83),(5.5,2.13,2.27)]
    def zone(z):return 1.17-.64*soft((z+29)/33)
    fabric=cloth(levels,seed=269+side,scale=.65,pitch=4.31,zone=zone)
    def drape(x,y,z,a):
        x,y,z=fabric(x,y,z,a)
        cap=soft((z+8)/12)
        # A sloping inset sleeve follows the outside of the shoulder.
        z=z-cap*(side*y*.32+.11*x-.34)
        y=y-side*cap*.78
        return x,y,z
    L.loft(levels if hi else levels[::2],'camo',n=L.lod(20,8),shape=.96,
           smooth=L.lod(30,0),deform=drape)
    if hi:
        q=[(-3.9,side*6.37,2),(-5.4,side*5.6,-4),(-6.14,side*4.12,-10.61),(-5.53,side*3.71,-17.9),
           (-5.11,side*3.24,-22.77),(-4.98,side*2.08,-27.21)]
        L.tube(q,.125,mat('jersey',.9),n=5)
        for t in (0,.51):
            L.tube([(-5.71,side*4.32,-1.47-t),(-3.81,side*6.44,-1.79-t),
                    (-.49,side*7.61,-2.61-t),(3.61,side*6.31,-2.86-t),
                    (6.34,side*4.61,-2.4-t)],.11,mat('band',1-.22*t),4)
        L.belt(-24.44,6.91,6.52,2.19,mat('band',.87),cx=.25,n=16)
        # Angled hook-and-loop field wraps the deltoid.
        with L.at((.31,side*5.62,-12.49),angles=(side*6,2,side*86)):
            pocket(L,11.06,16.29,2.81,mat('camo',.92),'none')
            L.block((2.72,.02,1.62),(.81,9.74,11.44),'velcro',.32)
            if side<0:
                L.patch((3.17,.01,3.54),(8.64,5.79),'flag')
                L.patch((3.18,.01,-1.47),(6.32,2.66),'id')
            else:L.patch((3.17,.01,1.72),(9.04,9.03),'unit')
            L.band([(2.56,-4.59,-5.27),(3.1,-.28,-5.23),(2.72,4.49,-5.18)],1.74,'band')
            L.block((2.83,-4.53,6.72),(.91,1.61,1.54),rubber,.29)
    else:
        L.block((0,side*6.49,-11.98),(10.61,3.1,14.67),mat('gear'),0)
        L.patch((0,side*8.09,-10.64),(8.87,7.8),'flag' if side<0 else 'unit',normal=(0,side,0))
    return L

def sleeve(side,low=False):
    L=Loom('ManSleeve'+('L' if side<0 else 'R'),low)
    hi=L.detailed
    levels=[(-27.67,3.03,3.06),(-25.73,3.77,3.81),(-22.16,4.56,4.31),(-20.03,4.58,4.69,.13),
            (-17.36,5.04,4.77,.24),(-13.92,5.44,5.38,.54),(-11.06,5.76,5.72,.76),
            (-7.23,6.13,6.04,.71),(-4.51,6.07,5.69,.42),(-2.17,5.58,5.6,.33),(.21,5.72,5.69,-.23),
            (2.15,5.23,4.78,-.31),(3.61,3.26,3.11,-.26),(4.61,.91,1.15)]
    L.loft(levels if hi else levels[::2],mat('camo',.96),n=L.lod(19,8),smooth=L.lod(25,0),
           deform=cloth(levels,seed=88+side,scale=.61,pitch=4.03))
    L.loft([(-28.36,3.46,3.47),(-27.63,3.89,3.78),(-25.62,4.43,4.36),(-23.98,4.41,4.37)],
           'jersey',n=L.lod(14,7))
    # Molded elbow cap over fabric gusset.
    with L.at((-4.93,0,-2.16),angles=(0,-6,180)):
        outline=[(-5.02,3.39),(-5.09,-2.31),(-3.11,-6.29),(-1.64,-7.2),(1.71,-7.27),
                 (3.33,-6.41),(5.16,-2.31),(4.97,3.38),(3.52,5.31),(-3.51,5.42)]
        L.plate(outline,-1.91,1.82,'pad',bevel=.43,bend=2.16)
        if hi:
            L.plate(v(outline)*.77,-.32,2.12,'mold',bevel=.34,bend=1.69)
            for s in (-1,1):
                for i in range(3):
                    L.block((1.91,s*1.83,.71-1.11*i),(.29,1.89,.38),plastic,0,angles=(s*9,0,s*21))
    if hi:
        L.belt(-24.19,4.81,4.73,3.01,'web',shape=.92,n=16)
        L.block((3,side*3.67,-24.19),(2.78,1.35,2.8),'gear',.25,angles=(0,0,-side*39))
        L.belt(-11.61,6.14,5.91,2.53,'band',cx=.46,n=16)
        if side<0:
            with L.at((0,0,-22.63),angles=(0,0,-36)):
                L.belt(0,5.13,5.03,3.3,rubber,shape=.88,n=17)
                L.rod((4.28,0,0),(6.29,0,0),3.12,plastic,n=19)
                L.rod((5.95,0,0),(6.48,0,0),2.71,iron,n=18)
                L.rod((6.31,0,0),(6.61,0,0),2.23,mat('354646',rough=.18,metal=.28),n=18)
                L.tube([(6.68,-1.68,.54),(6.71,0,0),(6.72,.72,1.32)],.11,bolt,n=5)
                for angle in np.linspace(0,2*pi,12,endpoint=False):
                    y,z=cos(angle),sin(angle)
                    L.rod((6.65,y*1.69,z*1.69),(6.65,y*2.14,z*2.14),.075,bolt,n=4)
                for s in (-1,1):
                    L.block((5.4,s*3.03,0),(1.06,1.06,1.53),iron,.17)
    return L

def finger(L,path,width=1,guard=True):
    hi=L.detailed
    r=v([1.13,1.12,1.07,1.01,.92,.75,.29] if hi else [1.12,1,.62])*width
    if hi:
        L.tube(path,r,mat('jersey',.85),n=7,samples=7,flatten=.92)
        if guard:
            p0,p1,p2=v(path[:3])
            L.tube([blend(p0,p1,.14),p1,blend(p1,p2,.63)],v([1.21,1.18,1.11])*width,mat('pad',.87),n=7)
            L.rod(blend(p1,p2,.43),blend(p1,p2,.55),1.136*width,rubber,n=6,caps=False)
    else:L.tube(path,r,'jersey',n=4,samples=3)
def glove(side,low=False,toss=False):
    L=Loom('ManTossR' if toss else 'ManGlove'+('L' if side<0 else 'R'),low)
    hi=L.detailed
    # Grip authored around the ArmCarbineLow transform. +X out through fingers.
    if side>0:
        L.oval((.85,-.55,-.33),(4.39,3.03,3.87),mat('jersey',.87),n=L.lod(13,7),k=L.lod(8,5),shape=.78,R=rot(0,9,0))
        L.oval((4.51,.01,-.14),(4.62,2.11,4.78),'jersey',n=L.lod(14,7),k=L.lod(9,5),shape=.69,R=rot(1,13,0))
        L.oval((4.27,1.76,.17),(3.6,.7,3.91),mat('boot',.78),n=L.lod(11,6),k=L.lod(7,4),shape=.6,R=rot(0,9,0))
        for j in range(4):
            z=3.12-j*2.01
            x=8.71+z*.26
            if toss:
                # Close over either hand-thrown canister. The wrist origin is
                # shared with the trigger hand and the first person item.
                x=8.92+.19*(2-j)
                curl=(0.,.31,.16,-.11)[j]
                path=[(6.88,.37,z),(x,.15,z+.21),(10.43+curl,-1.6,z+.21),
                      (10.51+curl,-4.43,z+.19),(9.42,-6.27,z+.21),(7.57,-6.84,z+.16)]
            elif j==0:
                path=[(6.91,.37,z),(9.54,.21,z+.49),(12.47,-.37,z+.91),(13.45,-1.53,z+.46),(12.48,-3.11,z+.23)]
            else:
                path=[(x-1.39,.42,z),(x+.46,.17,z+.1),(x+1.64,-1.4,z+.11),(x+1.57,-3.82,z+.24),(x+.29,-5.21,z+.24),(x-1.08,-5.41,z+.2)]
            finger(L,path,.92 if j==3 else .99)
            if hi:
                L.oval((x-2.33,1.84,z),(1.12,.84,.97),rubber,n=7,k=5,shape=.64)
        path=[(.79,-2.27,1.74),(2.11,-3.46,3.01),(3.82,-4.06,3.37),
              (5.71,-4.64,3.61),(7.88,-4.72,3.37)]
        if toss:
            path=[(.79,-2.27,1.74),(2.21,-4.46,3.01),(3.43,-5.64,3.37),
                  (5.31,-6.68,3.61),(6.86,-6.96,3.37)]
        finger(L,path,1.19,False)
        if hi:
            L.block((3.83,2.4,.34),(2.7,.74,4.41),'pad',.21,angles=(0,7,0))
            L.patch((3.83,2.84,.34),(2.29,2.29),'unit',normal=(0,1,0))
            L.rod((-.43,-.29,-.1),(1.74,-.29,-.1),3.82,'band',n=12,caps=False)
    else:
        L.oval((.46,1.12,.36),(4.03,3.87,3.42),mat('jersey',.91),n=L.lod(13,7),k=L.lod(8,5),shape=.84,R=rot(0,1,-17))
        L.oval((4.6,2.35,.96),(5.62,3.13,2.22),'jersey',n=L.lod(14,7),k=L.lod(8,5),shape=.68,R=rot(6,-6,2))
        L.oval((3.88,1.56,-.56),(4.2,3.22,.94),mat('boot',.78),n=L.lod(12,6),k=L.lod(7,4),shape=.69,R=rot(9,-9,4))
        for j in range(4):
            x=9.6-j*2.14
            path=[(x,2.91,1.41),(x+.04,5.31,1.35),(x+.18,7.53,1.79),
                  (x+.18,8.95,3.33),(x+.32,8.96,5.67-.28*j),(x+.28,8.49,6.59-.33*j)]
            finger(L,path,.92 if j==3 else .99)
            if hi:
                L.oval((x-.14,4.12,.48),(.99,1.17,.79),rubber,n=7,k=5,shape=.73)
        finger(L,[(.33,1.11,2.03),(2.19,1.77,3.97),(5.03,2.07,5.64),
                  (7.94,2.46,6.34),(9.88,2.63,6.78)],1.21,False)
        if hi:
            L.block((4.68,.57,-1.19),(4.8,2.8,.72),'pad',.25,angles=(11,-10,0))
            L.patch((4.69,.63,-1.64),(2.16,2.16),'unit',normal=(.17,-.17,-1),up=(1,0,0))
            L.rod((-.87,.16,.13),(.74,.37,.09),3.77,'band',n=12,caps=False)
    return L

if __name__=='__main__':
    for low in (False,True):
        for side in (-1,1):
            for fn in (arm,sleeve,glove):fn(side,low).write()
