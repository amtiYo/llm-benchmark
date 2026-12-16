"""Public buildings of the Atlantic villages and the citrus belt.

The two civic halls and the packing shed keep the full inherited apertures.
The wing carrying an exit always has the same part ID as on the older plot.
"""
from quarter import *

PLOTS={'library':[12,16,6.5],'ferry':[12,16,6.5],'citrus':[13,17,8]}
REPLACE={'library':'clinic','ferry':'clinic','citrus':'depot'}
SITE={
    'clinic':((11.632,15.224),
              ((-3.161,-3.958,.188),(2.686,-4.399,.188),(3.326,1.995,.188),(-2.806,2.426,.188),(.104,-3.392,.188))),
    'depot':((12.436,16.158),
             ((-3.559,-5.371,.183),(-2.801,2.651,.183),(3.794,4.019,.183),(3.295,-4.754,.183),(.157,-1.587,.183))),
}
PUBLIC=(10.14,14.707,.254,.312,0.)
SHED=(11.806,15.804,.221,0.,0.)
FRONT=(-1.419,2.633,FLOOR,3.167)
REAR=(1.419,2.244,FLOOR,2.915)
SIDE=(.031,2.104,FLOOR,2.96)
LOAD_IN=(-1.767,4.946,FLOOR,4.501)
LOAD_OUT=(1.767,4.946,FLOOR,4.501)
PACKERS=(4.516,2.088,FLOOR,2.911)
GROWERS=(0.,2.217,FLOOR,3.119)

VOLCANIC=rock('544945')
HAZE=plaster('ddb992')
MARL=plaster('99755a')
LIME=plaster('f5e5c6')
RUMPLE=aged('5f563e')
LACQUER=Mat('75412c',.476,.057,0.,2,.847)
POLISHED=Mat('ba7d44',.392,.164,.0,2,.831)
CAST=Mat('463b32',.427,.638,.0,4,.842)
WARM_BULB=lamp('ffdd96',2.68)
FROST=Mat('82a6a6',.211,.582,0.,5)
LUSTRE=Mat('efe0b5',.327,.149,0.,1,.735)
BLUE_TILE=Mat('376780',.272,.134,0.,1,.815)
OAT=plaster('c6ab90')


def paving(g,key,col,edge_col,tile=.0):
    """Thin skylit walking surface on a stone plinth with a perimeter string."""
    (d,w),locations=SITE[REPLACE[key]]
    g.part('base','base')
    volume(g,-d*.5,d*.5,-w*.5,w*.5,-1.24,FLOOR)
    g.box((0.,0.,-.542),(d,w,1.396),edge_col,.012,grid=2.183,skip=(NZ,))
    if g.near and tile:
        nx,ny=round(d/tile),round(w/tile)
        for i,j in product(range(nx),range(ny)):
            x,y=((i+.5)/nx-.5)*d,((j+.5)/ny-.5)*w
            tint=col.vary(i*ny+j,.068)
            g.face((x,y,FLOOR),(d/nx-.005,0.,0.),(0.,w/ny-.005,0.),tint,Z)
    else:
        g.face((0.,0.,FLOOR),(d,0.,0.),(0.,w,0.),col,Z,grid=1.169)
    if g.mid:
        for s in BOTH:
            g.box((s*d*.5,0,.088),(.039,w-.039,.082),edge_col.tint(.837),skip=(NZ,mul(X,-s)))
            g.box((0,s*w*.5,.087),(d-.044,.046,.086),edge_col.tint(.814),skip=(NZ,mul(Y,-s)))
    for p in locations:g.spot(p)


def line_floor(g,x0,x1,y,w,col,z=FLOOR+.003):
    g.face(((x0+x1)*.5,y,z),(x1-x0,0.,0.),(0.,w,0.),col,Z,grid=1.315)


def diamond_floor(g,p,d,w,col):
    x,y,z=p
    g.poly([(x+d*.5,y,z),(x,y+w*.5,z),(x-d*.5,y,z),(x,y-w*.5,z)],col,Z)


def glazed(g,hole,t,col,panels,frame,bar=.071,closed=True):
    """Clear central opening or cool enamelled glass with a painted return."""
    y,w,a,b=hole
    h=b-a
    z=.5*(a+b)
    if closed:
        g.solid((t*.5,y,z),(.047,w,h))
        g.box((t*.5,y,z),(.047,w+.008,h+.011),col,skip=(Y,NY,Z,NZ))
    if not g.mid:return
    for i in range(1,panels):
        v=y+(i/panels-.5)*w
        g.box((t*.5,v,z),(.113,bar,h+.04),frame,skip=(Z,NZ))
    if g.near:
        for s in BOTH:
            g.box((t*.5,y,z+.5*(h-.078)*s),(.132,w+.046,.082),frame,skip=(Y,NY))
        for i in range(panels):
            v=y+((i+.5)/panels-.5)*w
            if closed:
                m=col.vary(i+h,.181)
                g.sign(t*.5-.026,v,z,w/panels-.063,h-.091,m)
                g.face((t*.5+.026,v,z),(0,w/panels-.071,0.),(0.,0.,h-.073),m.tint(.748),X)


def fan_bracket(g,p,painted,detail,drop=.815,reach=.737):
    """Tapered cantilever with inset fret and a turned brass end."""
    with g.frame(p):
        for s in BOTH:
            x,y=-reach,s*.064
            g.poly([(x,y,0),(.05,y,0),(.05,y,-drop)],painted,mul(Y,s))
        g.beam((.051,0.,-.041),(x-.094,0.,-.041),.181,.123,detail)
        g.beam((.031,0.,-drop),(x,0.,0.),.171,.119,detail)
        if g.near:
            for s in BOTH:
                g.cyl((-.203,s*.035,-.191),(-.203,s*.076,-.191),.084,BRASS,8,caps=True)


def profile_z(points,y):
    for (a,b),(c,d) in zip(points,points[1:]):
        if a-.00001<=y<=c+.00001:
            return b+(d-b)*(y-a)/(c-a)
    raise ValueError(f'No roof profile at y = {y}')


def bar(g,x,a,b,w,h,col,first=False,last=False):
    """Plumb-cut mullion with mitred joints in the YZ plane."""
    y,z=a
    v,p=b
    if first:y-=.009
    if last:v+=.009
    d=(0.,v-y,p-z)
    cy,cz=(y+v)*.5,(z+p)*.5
    for s in BOTH:
        g.face((x+s*.5*w,cy,cz),d,(0.,0.,h),col,mul(X,s))
        g.face((x,cy,cz+s*.5*h),(w,0.,0.),d,col,mul(Z,s))
    if first:g.face((x,y,z),(w,0.,0.),(0.,0.,h),col,NY)
    if last:g.face((x,v,p),(w,0.,0.),(0.,0.,h),col,Y)


def rake(g,x0,x1,y0,y1,points,base,outside,inside,structure=None,slats=0,solid=True):
    """Close a planar or arched gable over a straight wall.

    x0 is the visible facade. The parameter order may be reversed for
    the opposite face. Start and end are cut to the host masonry.
    """
    s=1. if x1>x0 else -1.
    cut=[y0]+[v for v,z in points if y0+.0001<v<y1-.0001]+[y1]
    for a,b in zip(cut,cut[1:]):
        za,zb=profile_z(points,a),profile_z(points,b)
        assert min(za,zb)>base
        for x,m,normal in ((x0,outside,mul(X,-s)),(x1,inside,mul(X,s))):
            g.poly([(x,a,base),(x,b,base),(x,b,zb),(x,a,za)],m,normal,
                   [(a,base),(b,base),(b,zb),(a,za)])
        if structure and g.mid:
            bar(g,x0-.058*s,(a,za-.017),(b,zb-.017),.213,.137,structure,a==y0,b==y1)
    for v,normal in ((y0,NY),(y1,Y)):
        z=profile_z(points,v)
        g.face(((x0+x1)*.5,v,(base+z)*.5),(x1-x0,0.,0.),(0.,0.,z-base),outside,normal)
    if slats and g.mid:
        count=slats if g.near else max(3,round(slats*.334))
        for i in range(count):
            v=y0+(i+.5)*(y1-y0)/count
            h=profile_z(points,v)-base
            if h<.136:continue
            g.box((x0-.046*s,v,base+.5*h),(.124,.063 if g.near else .122,h-.018),structure.vary(i,.117),skip=(Z,NZ,mul(X,s)))
            if g.near and h>.62:
                g.box((x1+.061*s,v,base+.5*h),(.183,.059,h-.03),structure.tint(.776),skip=(Z,NZ,mul(X,-s)))
    # Seal the high gables to the roof without a separate collider
    # for every framing member. The shell catches the upper edge.
    if solid and g.near:
        for a,b,z in levels([(y,profile_z(points,y)) for y in cut],.644):
            volume(g,min(x0,x1),max(x0,x1),a,b,base,z)


def levels(points,step):
    """Split a curved roof by equal changes in height.

    Work from the actual piecewise profile so collision cost depends on
    pitch and rise instead of the tessellation used to smooth the curve.
    """
    runs=[]
    for a,b in zip(points,points[1:]):
        dz=b[1]-a[1]
        sign=0 if abs(dz)<.00001 else 1 if dz>0 else -1
        if not runs or runs[-1][0]!=sign:runs.append((sign,[a]))
        runs[-1][1].append(b)
    for sign,points in runs:
        first,lo=points[0]
        last,hi=points[-1]
        if sign==0:
            yield first,last,lo
            continue
        n=ceil(abs(hi-lo)/step)
        for i in range(n):
            z=lo+(hi-lo)*(i+1)/n
            for (a,p),(b,q) in zip(points,points[1:]):
                if sign*(q-z)>=-.000001:break
            y=a+(b-a)*(z-p)/(q-p)
            yield first,y,z-(hi-lo)/(2*n)
            first=y


def deck_steps(g,x0,x1,points,d):
    """Small risers approximate a pitched metal shell from both sides."""
    if g.near:
        for a,b,h in levels(points,.326):
            volume(g,x0,x1,a,b,h-.059,h+d)


def folded(g,x0,x1,points,d,m,ceiling,trim,cap,pitch=.692,weather=.8,fascia=True):
    """A standing seam roof with full eave depth and ribbed edge flashing.

    x is the continuous length of sheet, y-z pairs define the soffit.
    Fine roof patches and mineral runs are deliberately aligned to the fall.
    """
    deck_steps(g,x0,x1,points,d)
    n=round((x1-x0)/pitch)
    pitch=(x1-x0)/n
    cx=.5*(x0+x1)
    for k,((u,p),(v,q)) in enumerate(zip(points,points[1:])):
        center=(cx,(u+v)*.5,(p+q)*.5)
        du=(x1-x0,0.,0.)
        dv=(0.,v-u,q-p)
        g.face(center,du,dv,ceiling,NZ,grid=1.53)
        g.face(add(center,(0.,0.,d)),du,dv,m.vary(k,.052),Z,grid=1.381)
        for s,x in ((-1,x0),(1,x1)):
            g.face((x,center[1],center[2]+.5*d),dv,(0.,0.,d),trim,mul(X,s))
            if g.mid and fascia:
                x+=s*.039
                bar(g,x,(u,p+d*.922),(v,q+d*.922),.119,.081,cap,k==0,k==len(points)-2)
                if g.near:
                    x+=s*.002
                    bar(g,x,(u,p+.008),(v,q+.008),.134,.064,cap,k==0,k==len(points)-2)
        for i in range(n):
            x=x0+(i+.5)*pitch
            if g.near:
                # Broad panels stop short of one another at the standing seams.
                metal=m.vary(i+k*n,.128*weather)
                g.face((x,center[1],center[2]+d+.002),(pitch-.022,0.,0.),dv,metal,Z,grid=2.431)
                if noise(i,k,3)<weather*.596:
                    t=.11+.812*noise(i,k,32)
                    w=.028+.074*noise(i,k,83)
                    length=min(t,1.-t)*(.38+noise(i,k,29))
                    g.face((x+pitch*.319,u+(v-u)*t,p+(q-p)*t+d+.005),(w,0.,0.),mul(dv,length),
                           metal.tint(.794),Z)
            if i and (g.near or g.mid and i%3==0):
                x-=pitch*.5
                bar(g,x,(u,p+d+.015),(v,q+d+.015),.043 if g.near else .068,.063,cap,k==0,k==len(points)-2)
    for s,(y,z) in ((-1,points[0]),(1,points[-1])):
        g.face((cx,y,z+d*.5),(x1-x0,0,0),(0,0,d),trim,mul(Y,s))
        if g.mid:
            g.box((cx,y,z+d*.949),(x1-x0+.139,.118,.074),cap)
            if g.near:
                g.box((cx,y,z+.054),(x1-x0+.197,.102,.069),cap.tint(.864))
