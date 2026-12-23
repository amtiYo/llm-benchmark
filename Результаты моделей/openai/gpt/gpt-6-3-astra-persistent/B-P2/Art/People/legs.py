"""Combat pants, knee inserts, utility pockets and stitched field boots."""
from tailor import *
from vest import pocket

def thigh(side,low=False):
    L=Loom('ManThigh'+('L' if side<0 else 'R'),low);hi=L.detailed
    levels=[(-46.43,3.54,3.6),(-44.21,6.17,5.87),(-41.58,6.73,6.6),
            (-38.3,6.89,6.71,.19),(-35.42,7.36,6.87,.55),(-32.8,7.67,7.18,.83),
            (-28.1,8.52,7.47,1.11),(-24.13,8.78,7.9,1.19),(-20.48,9.21,8.13,1.09),
            (-16.71,10.06,8.77,.67),(-13.24,10.72,9.21,.38),(-8.04,11.44,9.48,.21),
            (-3.81,11.56,9.59,-.34),(.38,10.97,9.11,-.62),(3.8,8.34,7.97,-.43),(5.18,6.62,6.72)]
    L.loft(levels if hi else levels[::2],'camo',n=L.lod(20,8),smooth=L.lod(38,0),
           deform=cloth(levels,seed=1009+side,scale=.73,pitch=5.1,zone=lambda z:.48+.69*soft((-z-14)/27)))
    if hi:
        q=[(-3.41,side*9.41,-5.7),(-3.38,side*9.14,-11.64),(-3.16,side*8.46,-18.68),
           (-2.47,side*7.52,-25.03),(-1.77,side*7.23,-30.41),(-1.46,side*6.92,-37.72)]
        L.tube(q,.17,mat('jersey',.9),4)
        L.tube([(8.28,side*6.82,-5.32),(5.13,side*8.97,-8.32),(.6,side*9.68,-12.1),
                (-.27,side*9.59,-14.5)],.35,'band',n=5)
        L.belt(-34.81,7.71,7.62,2.4,mat('band',.87),cx=.63,n=17)
        L.block((-.68,side*7.55,-34.85),(5.61,.91,2.62),'jersey',.19)
        with L.at((7.93,side*4.43,-26.92),angles=(0,-6,side*34)):
            L.block((0,0,0),(2.48,7.33,10.51),'camo',.66)
            L.block((.81,0,3.72),(1.54,7.21,3.34),'gear',.42)
            L.patch((1.62,0,3.98),(3.66,1.37),'serial')
    if side<0:
        with L.at((.73,-7.36,-21.2),angles=(1,3,-98)):
            pocket(L,14.31,18.43,4.7,mat('camo',.92),'flat')
            if hi:
                for i in [-1,1]:
                    L.block((4.73,i*4.29,-3.87),(.58,2.16,6.47),'gear',.17)
                L.patch((5.26,-2.14,-2.43),(5.9,2.9),'id')
    else:
        L.belt(-20.42,10.12,8.94,4.28,'band',cx=.82,n=L.lod(16,8),thick=.29)
        with L.at((.36,8.61,-16.03),angles=(2,-9,91)):
            L.block((1.27,0,0),(3.87,10.21,17.92),'pad',.95)
            L.block((3,1.01,-.54),(4.73,6.52,15.38),'mold',.92)
            if hi:
                L.block((2.72,-2.19,7.57),(3.84,10.68,4.37),plastic,.64,angles=(12,0,0))
                L.block((2.64,-5.61,8.02),(4.01,2.11,4.91),rubber,.29,angles=(14,0,0))
                L.band([(4.6,-4.24,5.71),(5.67,0,5.71),(5.61,3.11,5.72),(3.11,4.17,5.73)],
                       2.71,mat('band',.79))
                L.rod((5.31,1.56,5.71),(5.92,1.56,5.71),.61,iron,n=7)
                L.block((5.44,.72,-.47),(.75,3.22,5.91),rubber,.24)
                L.patch((5.89,.71,.12),(2.55,1.1),'serial')
                for i in range(3):L.block((5.26,1,-4.28-.9*i),(.41,4.71,.4),plastic,0)
    return L

def calf(side,low=False):
    L=Loom('ManCalf'+('L' if side<0 else 'R'),low);hi=L.detailed
    levels=[(-42.11,2.52,2.68),(-39.56,3.38,3.16),(-35.72,3.93,3.78),(-33.67,4.77,4.4),
            (-30.59,6.32,6.18,-.21),(-27.51,6.16,6.37,-.36),(-24.18,6.6,6.47,-.61),
            (-21.41,6.88,6.38,-.88),(-17.54,7.12,6.77,-1.14),(-13.91,7.57,6.85,-1.15),
            (-11.53,7.42,6.87,-1.02),(-8.67,7.06,6.44,-.64),(-5.84,6.82,6.53,-.42),
            (-1.84,6.77,6.53),(.47,6.79,6.26),(3.84,5.7,5.32),(5.37,3.59,3.27)]
    L.loft(levels if hi else levels[::2],mat('camo',.96),n=L.lod(20,8),smooth=L.lod(34,0),
           deform=cloth(levels,seed=758+side,scale=.73,pitch=4.46,zone=lambda z:.43+.88*soft((-z-7)/24)))
    if hi:
        L.belt(-8.73,7.38,7.03,3.17,mat('band',.88),cx=-.69,n=17)
        L.belt(-30.8,6.78,6.36,2.04,'gear',n=16)
        with L.at((-1.51,side*6.13,-21.81),angles=(-side*4,4,side*97)):
            pocket(L,9.14,15.04,2.81,'camo','flat')
    # Articulated anatomical knee. Faceted hard cap is proud of the recessed
    # elastic around it, and narrower at the shin than the top of the knee.
    outline=[(-6.43,3.84),(-6.64,-1.82),(-5.72,-5.68),(-4.33,-8.71),(-2.51,-9.41),
             (2.51,-9.41),(4.33,-8.71),(5.72,-5.68),(6.64,-1.82),(6.43,3.84),
             (4.72,6.31),(1.47,7.11),(-1.47,7.11),(-4.72,6.31)]
    L.plate(outline,3.79,7.96,'pad',bevel=.81,bend=3.14)
    if hi:
        L.plate(v(outline)*.82,5.16,8.79,mat('mold',.88),bevel=.59,bend=2.61)
        q=[(-3.19,2.86),(-3.67,-.51),(-2.17,-4.04),(2.17,-4.04),(3.67,-.51),(3.19,2.86)]
        L.plate(q,7.41,9.18,mat('mold',.96),bevel=.41,bend=1.28)
        for s in (-1,1):
            for i in range(3):
                L.block((8.01,s*3.59,.66-1.22*i),(.19,1.88,.5),rubber,.05,angles=(-s*17,0,s*27))
            L.rod((7.56,s*3.03,3.66),(8.26,s*3.03,3.66),.42,iron,n=7)
        L.patch((9.21,0,.32),(2.58,1.14),'serial')
    return L

def boot(side,low=False):
    L=Loom('ManBoot'+('L' if side<0 else 'R'),low);hi=L.detailed
    # Foot outline is asymmetric, fuller under the big toe.
    outline=v([(-8,0),(-7.66,-3.25),(-6.04,-4.77),(-3.31,-5.21),(.39,-5.13),
               (4.87,-4.83),(8.41,-5.22),(11.64,-5.86),(15.12,-6.03),(17.96,-5.61),
               (20.36,-4.21),(21.64,-2.06),(21.68,.64),(20.36,3.14),(18.13,4.74),(14.6,5.85),
               (10.46,6.05),(6.62,5.41),(2.31,5.18),(-1.42,5.54),(-5.18,4.93),(-7.02,3.66),(-8,0)])
    if side<0:
        outline=outline[::-1]*v((1,-1))
    if not hi:outline=outline[::2]
    def shell(levels,m):
        rows=[]
        for z,rx,ry,cx,spring in levels:
            x=(outline[:,0]-6.6)*rx+cx
            y=outline[:,1]*ry
            h=z+spring*soft((outline[:,0]-13)/9)
            rows.append(np.c_[x,y,h])
        L.grid(rows,m,wrap=True)
        L.disk(rows[0],(0,0,-1),m)
        L.disk(rows[-1],(0,0,1),m)
        return rows
    shell([(-9.46 if hi else -9.98,.97,.99,6.71,1.56),(-8.81,1.02,1.03,6.69,1.41),(-7.42,1.02,1.03,6.69,1.6)],
          'sole')
    base=shell([(-7.71,1.019,1.018,6.71,1.61),(-6.76,1,1,6.74,1.51),(-6.18,.958,.94,6.69,1.61)],
               mat('boot',.85))
    upper=shell([(-6.43,.97,.94,6.69,1.48),(-5.71,.96,.93,6.63,1.34),(-4.04,.94,.92,6.58,1.22),
                 (-2.23,.84,.83,6.12,.74),(-1.31,.69,.78,5.18,.47),(-.28,.47,.74,3.41,.2),(.76,.38,.7,1.39,.1)],
                'boot')
    ankle=[(-5.84,7.26,5.37,.71),(-1.71,7.39,5.33,.16),(2.16,6.74,5.34,-.25),
           (5.71,6.94,5.26,-.21),(8.91,6.69,5.08,-.29),(11.12,6.32,4.91,-.36),
           (11.93,5.72,4.74,-.31)]
    L.loft(ankle if hi else ankle[::2],'boot',n=L.lod(16,8),shape=.79)
    if not hi:return L
    L.tube(base[-1],.19,'sole',n=4,closed=True)
    # Molded toe cap follows the rising front of the outsole. Welds finish
    # beneath the quarters rather than ending on the visible vamp.
    cap=np.array(upper[:4])[:,7:17]
    cap=cap.copy()
    cap[...,0]+=.16
    cap[...,1]*=1.029
    cap[...,2]+=.08
    L.grid(cap,mat('boot',.74))
    L.tube(cap[-1],.119,mat('gear',.91),4)
    L.tube(v([(13.37,-4.13,-2.36),(13.81,-3.18,-1.47),(14.16,-1.74,-1.23),
              (14.21,0,-1.04),(14.16,1.74,-1.23),(13.81,3.18,-1.47),(13.37,4.13,-2.36)]),.093,mat('boot',.79),4)
    # Molded rugged tread and individually spaced sole lugs.
    for sign in (-1,1):
        for j,x in enumerate([-5.85,-2.39,1.51,5.72,9.45,13.07,16.71,19.5]):
            y=(3.53 if j!=7 else 2.71)*sign
            z=-9.37+soft((x-13)/8.8)*1.46
            L.block((x,y,z),(2.44,3.05,1.31),'sole',0,angles=(0,-8*(j>5),-sign*16))
            if j<7:
                L.block((x+.41,sign*1.16,z+.14),(2.21,2.21,1.27),rubber,0,angles=(0,-8*(j>5),sign*26))
    # Composite toe bumper and woven side overlays.
    for i,sgn in enumerate((-1,1)):
        line=[(18.47,sgn*4.37,-4.33),(14.36,sgn*5.23,-4.21),(10.36,sgn*5.41,-4.16),
              (7.21,sgn*4.78,-3.82),(3.06,sgn*5.23,-1.83),(1.01,sgn*5.12,.23),(-3.07,sgn*4.96,-.76),
              (-5.53,sgn*4.01,-2.41)]
        L.band(line,1.92,mat('boot',.78),cross=(0,0,1),flip=sgn==1,thick=.23)
        L.tube(v(line)+v((0,.13*sgn,.67)),.081,mat('gear'),4)
        L.oval((-1.26,sgn*4.97,2.28),(3.53,.61,3.21),mat('boot',.89),n=10,k=6,shape=.7)
        L.block((-.13,sgn*5.31,1.79),(3.64,.74,2.91),mat('pad',.93),.26,angles=(0,12,0))
        L.patch((.03,sgn*5.76,1.7),(2.49,.89),'serial',normal=(0,sgn,0))
    L.belt(8.76,7.02,5.34,2.75,mat('pad',.91),cx=-.29,shape=.74,n=17)
    L.belt(10.47,6.52,5.32,1.72,'boot',cx=-.3,shape=.75,n=17)
    L.band([(-6.98,0,8.21),(-7.67,0,11.65),(-7.21,0,13.51),(-5.23,0,13.42),(-5.03,0,9.41)],2.61,'band',cross=(0,1,0))
    # Lace panels climb the tongue from the vamp to the ankle.
    centers=[(11.87,-1.42,3.63),(9.72,-.65,3.57),(7.7,.14,3.32),
             (6.41,1.44,2.92),(6.29,3.34,2.78),(6.2,5.26,2.68),(6.31,7.36,2.68),(6.12,9.06,2.37)]
    L.band([(x+.11,0,z+.41) for x,z,_ in centers],5.78,mat('jersey',.67),cross=(0,-1,0),thick=.57)
    for sign in (-1,1):
        points=[(x,sign*w,z) for x,z,w in centers]
        L.band(points,1.76,'boot',cross=(0,-1,0),thick=.5)
        for j,(x,y,z) in enumerate(points):
            d=v((.1+.89*soft(j/4),0,1-.94*soft(j/4)))
            pt=v((x,y,z))
            L.rod(pt-.22*d,pt+.36*d,.51,iron,n=6)
            if j<len(points)-1:
                pn=v(points[j+1])*v((1,-1,1))
                mid=(pt+pn)*.5
                L.tube([pt+d*.43,mid+d*(1+.21*sign),pn+d*.43],.179,rubber,n=5)
    return L

if __name__=='__main__':
    for low in (False,True):
        for side in (-1,1):
            for fn in (thigh,calf,boot):fn(side,low).write()
