"""Folded wing, inner flight panel, outer primaries and sculpted coverts."""
from anatomy import *
def folded(low=False):
    L=Bird('Fold',low)
    rows=[(-34.3,.32,3.54,.41,.13,.71),(-30.1,1.34,3.31,.91,.57,1.82),
          (-25.1,1.92,3.1,1.31,.87,2.77),(-20.67,2.4,2.91,1.64,1.24,3.79),
          (-16.4,2.87,2.73,2.07,1.72,4.36),(-12.2,3.51,2.43,2.63,2.41,4.69),
          (-7.81,3.79,2.37,3.31,3.16,4.9),(-3.64,3.9,2.19,3.93,3.64,4.97),
          (1.41,3.41,2.34,3.78,3.47,5.49),(5.63,2.52,2.37,3.17,2.91,5.53),
          (7.94,1.63,2.61,2.21,2.15,5.41),(9.,.31,2.87,.56,.63,5.06)]
    for s in (-1,1):
        def bend(p,u,d):
            p[:,:,1]=s*(p[:,:,1]-(.71*d+.94*d**2)*soft((p[:,:,0]+32)/19.))
            p[:,:,2]-=u*.68
            p[:,:,2]+=(s+1)*.243*soft((-p[:,:,0]-19.)/12.)
            return p
        def uv(x,u,d):return coords(.5-.5*d,(9.-x)/43.3)
        p,N=L.shell(rows if not low else rows[::3]+[rows[-1]],surface('rest'),n=L.lod(13,5),fun=bend,uvfn=uv,caps=False)
        if s<0:L.records[-1]['normal']*=-1
        if not low:
            L.disk(p[-1],X,slate)
            L.disk(p[0],-X,cream)
            for k in range(3):
                # Alternating long quills taper over the folded wing tips.
                ax=v([-14.7,5.37*s,2.38+.63*k])
                b=v([-22.1,5.81*s,2.13+.64*k])
                c=v([-30.1-1.74*k,(3.54-k*.76)*s,2.51+.32*k+.21*s])
                normal=unit([0,s,.24+k*.21])
                L.feather(ax,b,c,1.17,surface('mirror' if k==2 else 'primaries'),aim=normal,
                          back=dark,rank=.081,curve=.081)
    return L

def airfoil(L,rows):
    # Spanwise stations define the leading and trailing edges of the
    # coverts. The upper and lower layers meet on the leading tangent.
    D=v(rows)
    y,lead,rear,mid,depth,fall=[x[:,None] for x in D.T]
    if L.low:
        chord=np.array([0,.42,1.])[None,:]
    else:chord=np.array([0,.043,.19,.43,.72,.92,1])[None,:]
    shell=[]
    for s in [1,-1]:
        t=chord
        section=np.maximum(0,(np.sin(t*pi)))**.59*(1-.46*t)
        camber=depth*(.41+.89*s)*section
        x=lead+(rear-lead)*t
        z=mid+camber-fall*t+.137*np.cos(2.91*y)*t**3
        p=coords(x,y,z)
        shell.append(p)
        uv=coords((y-y.min())/(y.max()-y.min()),t)
        m=mantle if s>0 else down
        L.sheet(p,m,Z*s,uv,shine=.9+.1*soft(t/.34)+0*y)
    for k,n in [(0,-Y),(-1,Y)]:
        edge=np.concatenate((shell[0][k],shell[1][k,-2:0:-1]))
        L.disk(edge,n,down)
    # A narrow piece of gray-blue leading trim wraps over the pale underside.
    if not L.low:
        p=coords(lead-.19,y,mid)[:,0]
        L.tube(p,np.clip(depth[:,0]*.15,.09,.3),slate,4,caps=False)
def panel(low=False,side=1):
    L=Bird('Arm'+('R' if side>0 else 'L'),low)
    if low:
        D=v([[2.7,7.4,-16.31,3.3,1.7,1.1],[12.,8.09,-16.18,3.,1.4,1.3],
             [24.,9.67,-13.6,2.71,1.34,1.3],[35.,11.6,-10.9,2.36,1.1,1.]])
        airfoil(L,D)
    else:
        D=v([[2.31,8.71,-10.,3.97,1.64,1.81],[5.3,9.12,-10.81,3.71,1.93,1.7],
             [9.47,8.69,-9.47,3.44,2.1,1.42],[13.2,8.07,-8.71,3.04,1.91,1.28],
             [18.4,8.34,-7.53,2.82,1.69,1.23],[24.3,9.74,-6.41,2.73,1.51,1.27],
             [29.7,11.31,-5.24,2.66,1.36,1.43],[34.8,11.75,-4.43,2.57,1.1,1.]])
        airfoil(L,D)
        for i,k in enumerate(seq(12)):
            y=4.74+k*28.3
            root=v([2.37+3.1*k,y,3.4-k])
            mid=v([-8.1+3.9*k,y-.45,2.04-.67*k])
            tip=v([-16.5+5.74*k**1.67,y-1.62+k*.72,1.24-.41*k])
            tip[0]+=.17*cos(i*2.7)
            L.feather(root,mid,tip,3.71-.38*k,surface('secondaries'),back=tail,rank=.143,curve=.143)
    L.move(-SHOULDER)
    if side<0:L.reflect()
    return L

def outer(low=False,side=1):
    L=Bird('Hand'+('R' if side>0 else 'L'),low)
    if low:
        D=v([[30.31,11.4,-11.7,2.7,1.3,1.53],[40.31,11.74,-10.91,2.31,1.,1.23],
             [51.6,8.12,-12.4,1.63,.93,.91]])
        airfoil(L,D)
        p=v([[[-12.47,50.31,.63],[8.47,50.31,1.93]],[[-13.13,58.4,.51],[4.51,58.4,1.33]],
             [[-9.17,66.4,.31],[-1.81,66.4,.97]],[[-6.3,72.7,.28],[-5.7,72.7,.33]]])
        L.sheet(p,dark,Z,back=dark)
        L.sheet([p[-2],p[-1]+Z*.19],cream,Z)
    else:
        D=v([[29.42,11.21,-4.66,2.59,1.14,1.21],[32.6,12.34,-4.73,2.61,1.31,1.18],
             [36.4,12.28,-4.09,2.73,1.24,1.14],[40.43,11.64,-3.76,2.44,1.12,1.12],
             [44.8,10.36,-2.61,2.23,.99,.97],[48.3,9.07,-1.62,2.13,.77,.84],
             [51.4,7.72,.87,1.92,.59,.65],[54.1,6.81,5.7,1.71,.31,.32]])
        airfoil(L,D)
        # Swept primaries share a tapered root and fan out to form the
        # asymmetric hooked planform. The two outer mirrors are conspicuous.
        ends=[(-11.12,34.87),(-10.93,38.63),(-11.21,42.84),(-11.88,47.11),(-12.55,51.57),
              (-12.63,56.31),(-12.01,60.89),(-10.73,65.34),(-8.33,69.61),(-5.84,72.93)]
        mids=[(-7.,32.9),(-6.43,35.9),(-5.88,39.1),(-4.33,42.8),(-3.63,45.2),
              (-1.88,48.5),(.48,50.83),(2.09,53.01),(4.19,55.55),(6.13,57.64)]
        for i,(x,y) in enumerate(ends):
            k=i/9.
            root=v([-.3+10.2*k,30.23+7.86*k,2.05+.71*k])
            mid=v([*mids[i],1.43+.71*k])
            tip=v([x,y,.83-.55*k])
            m=surface('mirror' if i>7 else 'primaries' if i>4 else 'secondaries')
            width=[4.1,4.71,5.12,5.48,5.94,6.61,6.21,5.91,5.25,4.21][i]
            L.feather(root,mid,tip,width,m,back=m if i>4 else tail,rank=.116,curve=.111)
    L.move(-WRIST)
    if side<0:L.reflect()
    return L
