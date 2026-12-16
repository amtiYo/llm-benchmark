"""Formwork, torn reinforcement, faded livery and access cage for Solfatara 07."""
from volta import *
from stencil import filled_glyph,halfplane,turn

LOWER=8.193
JOINT=26.714
CROWN=52.738
FORM=plaster('c7c0ad')
HOT=plaster('cc502e')
DUST=plaster('876951')
MARSH=plaster('506458')
PAINTED=plaster('286665')
BRICK=plaster('ae4127')
FRESCO=plaster('213e42')
WHITEWASH=plaster('f5efd4')

def belly(z):
    """External radius. Round off the broad seat, kick the rim out at the top."""
    d=z-34.4
    return 7.881+.00463*d*d+.0076*max(0.,z-46.)**2

def radial(z,inner=False):
    return belly(z)-(.43+.118*(max(0.,21.-z)/13.)**2 if inner else 0.)

def incline(z):
    return .00926*(z-34.4)+.0152*max(0.,z-46.)

def crown(t):
    """Cascading damage. Broad open V facing the quay, one smaller rear scar."""
    i=round((t%tau)*192/tau)%192
    f=360*i/192
    if 108.1<f<219.301:
        profile=[(108,0),(118,3),(126,2.4),(133,9),(146,11),(151,16.3),
                 (162,17.42),(171,22.07),(176,21.13),(181,14.),(184,13.775),
                 (189,14.52),(198,8.7),(207,10.64),(213,4.91),(222,0)]
        a,b=next((a,b) for a,b in zip(profile,profile[1:]) if b[0]>=f)
        drop=a[1]+(b[1]-a[1])*(f-a[0])/(b[0]-a[0])
        return CROWN-drop-.317-2.861*noise(i,942)
    if 285.9<f<323.01:
        return CROWN-max(0.,4.51-abs(f-305.47)*.204)-noise(i,23)*1.577
    return CROWN

def levels(g,upper):
    """Heights of the major pour lines, including beacon stripes."""
    if upper:
        return ([JOINT,29.3,31.48,33.75,35.81,37.31,39.86,40.31,42.57,44.68,47.112,49.12,51.58,CROWN+.02]
                if g.near else [JOINT,31.48,35.81,39.86,44.68,49.12,CROWN+.02])
    return ([LOWER,8.96,9.34,10.41,12.77,14.23,14.42,16.1,18.3,20.56,22.84,25.,JOINT]
            if g.near else [LOWER,10.41,14.23,16.1,20.56,25.,JOINT] if g.mid else [LOWER,10.41,14.23,20.56,JOINT])

def stain(t,z,inner):
    """Runoff, old rain channels, warm leaching from the open spring."""
    stripe=round((t%tau)*96/tau)%96
    rain=noise(stripe,249)
    patch=sin(t*3.1+z*.3)*sin(t*5.73-z*.27)*.121
    grit=noise(stripe,z,143)
    if inner:
        value=.647+.21*rain+.14*grit+.379*max(0.,1.-z/17.)+patch
    else:
        value=.836+.251*grit+.151*rain-.281*max(0.,1.-(z-LOWER)*.69)+patch
    if rain<.144:
        value*=.73
    if abs(z-JOINT)<.01:
        value*=.873
    return value

def coats(z,inner):
    if inner:
        return DUST if z<14.23 else BLISTER
    if z<8.96:
        return MOSS
    if z<9.34:
        return MARSH
    if z<10.41:
        return CRETE
    if z<14.23:
        return PAINTED
    if z<14.42:
        return SCALE
    if z<JOINT:
        return LIME
    if 31.48<=z<35.81 or 39.86<=z<44.68 or z>49.12:
        return HOT
    return FORM

def clipped_panels(a,b,za,zb,rows):
    """Clip the shell on horizontal formwork courses. The scar cuts each one
    independently so the hazard paint remains level right up to a fracture.
    """
    top=max(za,zb)
    base=[(a,rows[0]),(b,rows[0]),(b,zb),(a,za)]
    for j,(lo,hi) in enumerate(zip(rows,rows[1:])):
        if lo>=top:break
        poly=halfplane(halfplane(base,(0,lo),(1,lo),1),(0,hi),(1,hi),-1)
        if len(poly)>2:
            yield j,lo,hi,poly

def new_skin(g,upper):
    n=choose(g,96,48,24)
    rows=levels(g,upper)
    step=tau/n
    for i in range(n):
        a,b=i*step,(i+1)*step
        za,zb=(crown(a),crown(b)) if upper else (JOINT,JOINT)
        for j,lo,hi,poly in clipped_panels(a,b,za,zb,rows):
            for inner in (False,True):
                paint=coats((lo+hi)*.5,inner)
                if g.near:
                    paint=paint.vary(i*134+j,.097 if inner else .076)
                q=[polar(radial(z,inner),t,z) for t,z in poly]
                uv=[(t*9.137,z) for t,z in poly]
                norms=[mul(unit(polar(1.,t,-incline(z))),-1 if inner else 1) for t,z in poly]
                tones=[stain(t,z,inner) for t,z in poly]
                # All uncut rows are a single frustum. The uppermost clipped
                # polygon can have a kink where the tear crosses the throat.
                for k in range(1,len(q)-1):
                    ids=(0,k,k+1)
                    if abs(turn(poly[0],poly[k],poly[k+1]))<.00000074:continue
                    g.poly([q[h] for h in ids],paint,norms[0],[uv[h] for h in ids],
                           [norms[h] for h in ids],[tones[h] for h in ids])
        if upper:
            close_tear(g,rows,i,a,b,za,zb)
        elif g.near:
            # Close the lower wall so the ledge still reads after the crown falls.
            g.poly([polar(belly(JOINT),a,JOINT),polar(belly(JOINT),b,JOINT),
                    polar(radial(JOINT,True),b,JOINT),polar(radial(JOINT,True),a,JOINT)],
                   CRETE,Z)
    if g.near:
        shell_solids(g,upper)


def close_tear(g,rows,i,a,b,za,zb):
    """Match the exact panel clipping intervals on both sides of the break.
    Tip each shard around its own sloping edge, exposing a darker aggregate
    core and distorted horizontals between the two hoops of vertical rebar.
    """
    cut=za<CROWN or zb<CROWN
    stops=[0.,1.]
    if cut and abs(zb-za)>.0001:
        stops=sorted(stops+[(h-za)/(zb-za) for h in rows if min(za,zb)<h<max(za,zb)])
    def corner(f,inner):
        z=za+f*(zb-za)
        return polar(radial(z,inner),a+(b-a)*f,z)
    for j,(u,v) in enumerate(zip(stops,stops[1:])):
        p,q=corner(u,False),corner(v,False)
        r,s=corner(v,True),corner(u,True)
        d=length(sub(q,p))
        col=VERMILION if not cut else BLISTER
        if not cut or not g.near or d<.124:
            g.poly([p,q,r,s],col,Z,uv=[(0,0),(d,0),(d,.43),(0,.43)])
            continue
        t=a+(u+v)*.5*(b-a)
        radial_norm=polar(1,t)
        along=unit(sub(q,p))
        broken=unit(cross(radial_norm,along))
        count=max(1,math.ceil(d/.469))
        for k in range(count):
            def border(m):
                if m==0 or m==count:return m/count
                return (m+.735*(noise(i,j,m,234)-.5))/count
            x0,x1=border(k),border(k+1)
            p0,p1=lerp(p,q,x0),lerp(p,q,x1)
            r0,r1=lerp(s,r,x0),lerp(s,r,x1)
            def f(seed):return noise(i,j,k,seed)
            middle=lerp(lerp(p0,p1,.27+.36*f(1)),lerp(r0,r1,.27+.39*f(7)),.34+.31*f(18))
            apex=add(middle,mul(broken,.022+f(2)**2*.311))
            for e,(left,right) in enumerate(((p0,p1),(p1,r1),(r1,r0),(r0,p0))):
                coat=(BLISTER,TARNISH,SHALE,SLUDGE)[int(f(33+e)*3.999)]
                g.poly([left,right,apex],coat,broken)
            # Uneven flaked edge on each face. Project down the shell,
            # following the fall-away of the actual wall underneath.
            for inner,row in enumerate(((p0,p1),(r0,r1))):
                target=mul(radial_norm,1.-inner*2.)
                v0,v1=[add(q,mul(target,.023)) for q in row]
                length0=.279+1.318*f(44+inner)**2
                m=lerp(v0,v1,.176+.638*f(74+inner))
                a0=math.atan2(m[1],m[0])
                n=polar(radial(m[2]-length0,bool(inner))+.062*(1.-2*inner),a0,m[2]-length0)
                color=(BLISTER,SLUDGE,QUARRY,CRETE)[int(f(57+inner)*3.999)]
                g.poly([v0,v1,n],color,target)
        if d>.426 and j%2==0:
            anchor=add(lerp(p,s,.284),mul(along,.451*d))
            bend=add(anchor,add(mul(broken,.399+.226*noise(i,j,517)),mul(radial_norm,.231)))
            twist=add(bend,mul(along,.253+noise(i,j,508)*.42))
            g.cable([anchor,bend,twist],.035,CORROSION,4)
    if cut and g.mid:
        t=a*.593+b*.407
        z=za*.593+zb*.407
        p=polar(belly(z)-.244,t,z)
        d=(-sin(t),cos(t),0.)
        m=mul(d,noise(i,34)-.53)
        h=.271+noise(i,72)*1.817
        k=polar(.071+.371*noise(i,63),t,h)
        if g.near:
            g.cable([p,add(p,mul(k,.801)),add(add(p,k),m)],.038,TARNISH,4)
            if i%4!=3:
                start=lerp(corner(0,False),corner(0,True),.413)
                end=lerp(corner(1,False),corner(1,True),.271)
                g.cable([add(start,(0,0,.138)),add(p,(0,0,.291)),add(end,(0,0,.148))],
                        .031,TARNISH,4)
        elif not i%2:
            g.cyl(p,add(p,k),.061,TARNISH,4,caps=False)


def shell_solids(g,upper):
    n=16 if not upper else 20
    step=tau/n
    for i in range(n):
        t=(i+.5)*step
        if not upper:
            rows=(TRANSFER,12.697,18.103,JOINT)
        else:
            samples=[crown((i+j*.25)*step) for j in range(5)]
            top=(sum(samples)/len(samples)+min(samples))*.5
            rows=tuple(v for v in (JOINT,41.728,49.147) if v<top-.031)+(top,)
        for z0,z1 in zip(rows,rows[1:]):
            inner=min(radial(v,True) for v in (z0,z1,(z0+z1)*.5))*cos(step*.5)
            outer=max(belly(z0),belly(z1))
            span=2.*outer*sin(step*.5)
            with g.frame(yaw=math.degrees(t)):
                volume(g,inner,outer-.023,-.5*span,.5*span,z0,z1)


def imprint(g,angle,word,z,h,m,weight,tracking,stretch=1.):
    """Project angular coordinates onto the actual wall's chordal frusta.
    Shared edges are bisected recursively, keeping the lettering close to
    the wall even through the concave part of the hyperboloid.
    """
    r0=belly(z)
    rows=levels(g,False)
    n=choose(g,96,48,24)
    step=tau/n
    delta=choose(g,.041,.087,.168)
    stride=6+tracking
    left=-.5*(len(word)*stride-tracking)
    def surface(y,z):
        t=angle-y/r0
        lo,hi=next((a,b) for a,b in zip(rows,rows[1:]) if z<=b)
        frustum=belly(lo)+(z-lo)/(hi-lo)*(belly(hi)-belly(lo))
        r=frustum*cos(.5*step)/cos(t%step-.5*step)
        return polar(r+delta,t,z)
    def patch(tri):
        d,j=max((math.hypot((b[0]-a[0])/.926,(b[1]-a[1])/2.338),j)
                for j,(a,b) in enumerate(zip(tri,tri[1:]+tri[:1])))
        if d>choose(g,1.,1.61,2.38):
            a,b,c=tri[j:]+tri[:j]
            center=(.5*(a[0]+b[0]),.5*(a[1]+b[1]))
            patch([a,center,c])
            patch([center,b,c])
        else:
            points=[surface(*p) for p in tri]
            t=angle-tri[0][0]/r0
            g.poly(points,m,polar(1,t),tri)
    for i,letter in enumerate(word):
        for tri in filled_glyph(letter,weight):
            patch([(h*.1*(u+stride*i+left)*stretch,z+(v-5.)*h*.1) for u,v in tri])


def lettering(g):
    for t in (pi,0.) if g.mid else (pi,):
        imprint(g,t,'07',20.548,7.416,FRESCO,1.947,3.717,.829)
        imprint(g,t,'THE WORKS',12.192,1.987,WHITEWASH,1.932,3.478,.969)
    if g.mid:
        for t in (pi*.5,pi*1.5):
            imprint(g,t,'07',12.117,2.31,WHITEWASH,2.111,3.446,.874)
            if g.near:
                for k in range(3):
                    a=t-.133+.131*k
                    lo,hi=18.375,22.716
                    def p(y,z):
                        return polar(belly(z)+.055,a-y/8.743,z)
                    u=[(-.671,lo),(.011,lo),(.75,hi),(.088,hi)]
                    g.poly([p(y,z) for y,z in u],CINNABAR,polar(1,a),u)
                imprint(g,t,'VAPOR',16.714,1.267,PAINTED,1.974,3.74)


def channels(g,upper):
    """Shallow horizontal tie plates, rain lines and mineral streaks."""
    n=choose(g,96,48,24)
    for z,col,h in ([(31.47,BRICK,.208),(39.873,MACHINERY,.257),(49.18,BRICK,.374)] if upper else
                    [(10.42,MACHINERY,.166),(14.29,MARKER,.193),(25.91,MOSS,.161)]):
        if not g.near:continue
        arcs=[(0,tau)] if not upper else [(0,math.radians(143 if z<34. else 122 if z<44. else 109)),
                                            (math.radians(186 if z<34. else 211 if z<44. else 221),
                                             math.radians(286 if z>45 else 360))]
        for a,b in arcs:
            count=round(n*(b-a)/tau)
            track=circular(0.,0.,belly(z),a,b,count)
            edge(g,track,z-h*.5,z+h*.5,.063,col)
    if not g.near:return
    heights=(JOINT+1.23,35.81,44.698,51.526) if upper else (10.13,14.522,25.494)
    # Rain streaks in thin layers of varying porosity. Keep lower markings clear.
    for i in range(96):
        a=i*tau/96
        for j,z in enumerate(heights):
            f=lambda n:noise(i,j,n)
            if f(17)>.48 or upper and min(crown(a),crown(a+tau/96))<z+.24:continue
            if not upper and z>14.3 and abs(sin(a*2.))<.98:continue
            mat=BLISTER if z>20 else MOSS
            if upper:
                mat=(BRICK if f(33)<.62 else SCALE) if j in (1,2,3) else SODA
            w=.067+.134*f(29)
            u=a+.027
            h=.222+(3.524 if upper else 1.097)*f(607)**2
            old=None
            for k in range(4):
                t=u+k*w*.034
                zz=z-h*(.377+.689*noise(i,k,87))
                p=polar(belly(z)+.021,t,z)
                q=polar(belly(zz)+.019,t,zz)
                if old:
                    g.poly([old[0],old[1],q,p],mat,polar(1.,t),tints=(.733,1.278,1.138,.803))
                old=(p,q)
    z=26.43 if not upper else 30.87
    for i in range(24):
        t=tau*(i+.411)/24.
        if upper and crown(t)<z+.517:continue
        with g.frame(polar(belly(z)+.049,t,z),yaw=math.degrees(t)):
            g.box((0.,0.,0.),(.178,.302,.711),CAST)
            g.box((.083,0.,0.),(.047,.2,.458),TARNISH)


def lip(g):
    n=choose(g,96,48,24)
    spans=[]
    for i in range(n):
        start,end=tau*i/n,tau*(i+1)/n
        if min(crown(start),crown(end))<CROWN:continue
        if spans and spans[-1][1]==i:
            spans[-1][1]=i+1
        else:
            spans.append([i,i+1])
    for first,last in spans:
        count=last-first
        a,b=tau*first/n,tau*last/n
        lo=radial(CROWN,True)-.144
        hi=belly(CROWN)+.163
        if not g.near:
            edge(g,circular(0.,0.,hi,a,b,count),CROWN-.134,CROWN+.172,0,BRICK)
            continue
        sector(g,lo,hi,CROWN-.131,CROWN+.169,a,b,BRICK,count,top=CORROSION)
        if g.mid:
            track=circular(0,0,hi,a,b,count)
            edge(g,track,CROWN-.082,CROWN+.046,.011,WASH)
    for angle in (30,98,244,338):
        if not g.mid:continue
        if not g.near:
            p=polar(belly(CROWN)-.167,math.radians(angle),CROWN)
            g.box(add(p,(0.,0.,.42)),(.271,.267,.773),RUBY)
            continue
        with g.frame(polar(belly(CROWN)-.167,math.radians(angle),CROWN+.149)):
            g.box((0.,0.,.096),(.447,.454,.26),DUSK)
            cylinder(g,0,0,.192,.541,.134,IRON,8)
            cylinder(g,0,0,.51,.786,.179,RUBY,8)
            if g.near:
                cylinder(g,0,0,.777,.838,.191,CAST,10)


def cage(g,upper):
    """Ladder restrained to the tower with hoops. A maintenance detail,
    backed by a continuous wall and kept away from the running surface.
    """
    with g.frame(yaw=223.):
        levels=[9.47,11.,14.,17.5,20.5,23.,JOINT,30.,33.,36.,39.,42.,45.,48.,50.,51.5,CROWN+.434]
        index=levels.index(JOINT)
        heights=levels[index:] if upper else levels[:index+1]
        for s in BOTH:
            for a,b in zip(heights,heights[1:]):
                g.beam((belly(a)+.343,.281*s,a),(belly(b)+.343,.281*s,b),
                       .076,.063,MARKER)
        if not g.mid:return
        if g.near:
            count=math.ceil((heights[-1]-heights[0])/.363)
            for i in range(count):
                z=heights[0]+(heights[-1]-heights[0])*(i+.5)/count
                r=belly(z)+.35
                g.box((r,0,z),(.054,.532,.045),CAST,skip=(Y,NY))
        for i,z in enumerate(heights[:-1]):
            r=belly(z)+.34
            for s in BOTH:
                g.box((r-.156,.281*s,z),(.4,.062,.141),CAST)
            if not i and not upper:continue
            if g.near:
                t=circular(r+.227,0,.462,-pi*.632,pi*.632,7)
                ribbon(g,t,z,z+.079,-.027,.023,MARKER)
                if i+1<len(heights):
                    for a in (-1.1,0.,1.1):
                        z1=heights[i+1]
                        x=.567+.462*cos(a)
                        y=.462*sin(a)
                        g.beam((belly(z)+x,y,z+.04),(belly(z1)+x,y,z1+.04),.024,.03,CAST)
            elif i%2==0:
                g.box((r-.034,0,z),(.057,.654,.119),CAST)


def shell(g,upper=False):
    new_skin(g,upper)
    if not upper:lettering(g)
    channels(g,upper)
    if upper:lip(g)
    if g.near:cage(g,upper)
