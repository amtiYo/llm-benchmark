"""Five twisted scimitar blades, spinner and swept propeller arcs."""
from wing_core import *

BLADE=paint('ededdf',.49,.21,.0,.76,'rotor')
LEAD=paint('8e948c',.48,.43,.0,.89,'grit')
CONE=paint('434e54',.48,.28,.0,.73,'grit')
BLUR=paint('5c686c',.41,.2,0.,.39)
TRACE=paint('8c9491',.37,.23,.09,.19)
GHOST=paint('c8aa79',.39,.14,.12,.17)

def spinner(full):
    n=27 if full else 13
    lathe(O,X,[(-13.7,33.3),(-11.,35.2),(-9.,35.9),(-5.4,36.1),(8.,35.6),
               (16.,33.61),(29.,28.4),(41.,21.2),(50.,13.4),(55.,7.7),
               (56.2,5.1),(57.,1.61)],CONE,n)
    cylinder((-13.2,0,0),(-10.2,0,0),36.21,TEAL,n)
    lathe(O,X,[(25.1,30.52),(28.7,29.03),(30.31,28.09)],TRIM,n,False)
    if full:
        lathe(O,X,[(31.1,27.56),(32.11,26.99)],STRIPE,n,False)
        cylinder((-6.88,0,0),(-4.3,0,0),36.23,EDGE,n,cap=False)
        ring((-6.7,0.,0.),X,36.72,35.,.93,LEAD,n)
        for i in range(10):
            with frame(O,X,36.*i+18.):
                stamp((2.,.0,35.9),Z,.82,LIP,6)
                stamp((11.3,.0,35.29),Z,.74,EDGE,6)
        cylinder((54.7,0.,0.),(57.16,0.,0.),3.8,EDGE,13)
        disk((57.21,0.,0.),X,2.13,INK,11,ref=-Y)

def blade(full):
    # Radial station, centre offset, half chord, half thickness, blade angle.
    profile=[(30.8,.0,5.9,4.7,48.),(37.,.31,6.1,4.74,46.),(45.2,1.8,8.2,3.8,41.),
             (59.,3.91,12.41,2.77,34.),(83.,5.72,13.16,2.11,29.),
             (110.,3.14,12.37,1.62,24.5),(126.,-2.42,10.94,1.26,22.17),
             (137.,-9.09,8.54,.99,20.2),(141.74,-14.2,6.42,.84,19.5),
             (RADIUS,-14.94,5.12,.62,19.1)]
    if not full:profile=[profile[i] for i in (0,2,4,6,9)]
    rows=[];uv=[];centers=[]
    n=14 if full else 8
    for radius,y0,chord,thick,angle in profile:
        pts=[];coord=[]
        for i in range(n+1):
            t=tau*i/n
            u=-cos(t)
            v=sin(t)
            xlocal=(v*thick+.42*thick*(1-u*u))*(1.-.41*u)
            vec=rot(V(xlocal,u*chord,.0),Z,angle)
            y=y0+vec.y
            pts.append(V(vec.x,y,sqrt(radius*radius-y*y)))
            coord.append((sat((u+1)*.5),sat((RADIUS-radius)/(RADIUS-30.8))))
        centers.append(sum(pts[:n],O)/n)
        rows.append(pts);uv.append(coord)
    m=n//2
    front=[[(1.-u,v) for u,v in row[:m+1]] for row in uv]
    patch([row[:m+1]for row in rows],front,BLADE,lambda i,j,p:p-centers[i])
    patch([row[m:]for row in rows],[row[m:]for row in uv],BLADE,lambda i,j,p:p-centers[i])
    face(rows[-1][:-1],STRIPE,Z)
    if full:
        cylinder((0.,.0,31.),(0.,.0,38.2),7.52,EDGE,13,bv=.62)
        cylinder((0.,.0,37.74),(0.,.0,41.41),6.04,PIPE,12,bv=.39)
        label((7.74,.0,37.),Y*6.,Z*1.57,'tape',MARK,n=X,offset=.13)

def arc(radius,width,a,b,tone,count=5,x=0.,front_only=False):
    def p(i,s):
        u=i/count
        r=radius+s*width*(.23+.77*sin(pi*u))
        t=radians(mix(a,b,u))
        return V(x,-r*sin(t),r*cos(t))
    for j in range(count):
        v=[p(j,1),p(j+1,1),p(j+1,-1),p(j,-1)]
        quad(*v,tone,X)
        if not front_only:quad(*reversed(v),tone,-X)

def blur(full):
    # Opaque materials only. Short, narrow highlights preserve the swept
    # footprint without filling the pilot's line of sight with a solid disc.
    if full:
        cylinder((.0,.0,30.),(.0,.0,40.8),6.41,EDGE,9)
        for i in range(4):
            t=3.1+11.4*i
            arc(37.8+i*5.,2.7,-23.+t,11.+t,BLUR,4,.02*i)
        for r,a,b,w,m in ((48.,-32.,-11.,1.33,BLUR),(59.2,-4.,48.,1.24,BLUR),
              (71.7,21.,58.,.91,TRACE),(123.9,-41.,-16.,.48,BLUR),
              (132.1,-15.,22.,.68,GHOST),(136.1,-39.,3.,.81,GHOST),
              (141.8,-19.,32.,.58,TRACE)):
            arc(r,w,a,b,m,6)
        for i in range(7):
            r=79.+6.2*i
            arc(r,.52-.036*i,14.-6.*i,49.-7.9*i,TRACE*.84,4,.03*i,front_only=True)
    else:
        arc(41.,4.7,-22.,17.,BLUR,3)
        arc(137.,1.51,-18.,16.,GHOST,4)
        arc(141.,.94,-42.,34.,TRACE,5)

def build(full,spinning):
    m=start(('Blur' if spinning else 'Prop')+('' if full else 'Low'))
    spinner(full)
    for i in range(5):
        with frame(O,X,72.*i):
            if spinning:blur(full)
            else:blade(full)
    correct(m)
    finish(m,14 if full else 8,14.,.28)
def pilot():
    # From the pilot's seat only glancing traces of tip paint are visible.
    # The sight is kept free of high-contrast rotational aliasing.
    m=start('Spin')
    spinner(False)
    for i in range(5):
        with frame(O,X,72.*i):
            arc(39.,4.1,-19.,24.,BLUR,4)
            arc(139.4,.121,-9.,12.,GHOST,7)
            arc(141.4,.081,-11.,5.,TRACE,5)
    finish(m,0)
if __name__=='__main__':
    for full in (True,False):
        for spinning in (False,True):build(full,spinning)
    pilot()
