"""Soft layers for the Riptide operator's pressure suit.

Millimetre-scale folded cloth is built from a tapered superellipse. The
centreline of each crease is oblique to the wrist. Its amplitude fades at
the stitched edges so neighbouring panels pull against each other.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator,CubicSpline
from model import Surface,unit,orbit

SUTURE=Surface('93866a',.67,.04,tex=3,scale=1.96)
STITCH=Surface('6c7875',.62,.06,tex=3,scale=1.62)
RIB=Surface('1b272c',.66,.08,tex=3,scale=1.24)
INLAY=Surface('35444b',.65,.03,tex=3,scale=1.39)
GUSSET=Surface('1f3440',.62,.05,tex=3,scale=1.3)
STRIP=Surface('294349',.68,.04,tex=3,scale=1.62)
KELP=Surface('33666b',.59,.08,tex=3,scale=1.64)
SCUFF=Surface('9e967c',.59,.06,tex=3,scale=1.91)
MESH=Surface('353f47',.69,.06,tex=3,scale=1.76)


def sleeve(m,rings,mat,steps,outer=False,side=1.):
    profile=np.array(rings,float)
    if not outer:
        # The elbow cap stays round when a vehicle turn bends the joint.
        # Its contact centre is at -451 to -466 across the three cockpits.
        profile=np.vstack((np.array([[-527.,4.,4.],[-524.,18.,18.],[-518.,34.,32.],
                                    [-506.,54.,52.],[-494.,65.,62.]]),
                           [[-482.,74.,71.],[-468.,80.,75.]],profile[1:]))
    start,stop=profile[[0,-1],0]
    x=np.linspace(start,stop,steps*2+2)
    if not outer:
        x=np.unique(np.r_[x,[-525.,-524.,-523.,-521.,-519.,-517.,-514.]])
    n=36
    a=np.linspace(0.,2.*np.pi,n,endpoint=False)
    radii=PchipInterpolator(profile[:,0],profile[:,1:])(x)
    u=orbit(1.,1.,n,power=.873)
    x0=x[:,None]
    aa=a[None,:]
    if outer:
        folds=((-392., 21., 4.1, 8.6),(-368.,-12.,3.3,10.1),(-345., 24.,2.8,8.4),
               (-313., 19.,4.8,9.3),(-287.,-15.,3.3,7.2),(-258.,-24.,3.1,7.4),
               (-233., 11.,2.4,6.6),(-217., 9.,2.2,5.3))
    else:
        folds=((-481.,8.,1.4,8.),(-459.,17.,2.5,8.1),(-435.,11.,3.6,8.2),
               (-420.,-19.,2.2,6.9),(-404.,6.,2.5,8.1),(-385.,10.,2.1,8.),
               (-203.,13.,2.2,5.1),(-186., 8.,1.9,5.9),(-154.,-15.,2.3,7.2),
               (-129.,13.,2.6,5.5),(-111.,-13.,1.8,5.5),(-47.,8.,2.,4.4),
               (-23.,-6.,1.36,3.98),(-14.,3.,1.,3.8))
    # Compression has a deep shadow and two broad, unequal raised edges.
    curve=0.
    trough=0.
    for j,(center,slope,height,width) in enumerate(folds):
        ph=(.64+.96*j+side*.27)%6.28
        drift=(slope*np.sin(aa+ph)*side+3.1*np.sin(2.*aa+ph*.41))
        skew=(x0-center+drift)/width
        tension=.47+.35*np.sin(aa+ph*.74)+.18*np.cos(2.*aa+ph)
        narrow=np.exp(-skew**2*1.25)
        crest=1.36*np.exp(-.59*(skew-.92)**2)+.55*np.exp(-1.07*(skew+1.31)**2)
        curve+=height*tension*(crest-.67*narrow)
        trough+=tension*narrow
    weight=np.clip((x0-start)/16.,0.,1.)*np.clip((stop-x0)/12.,0.,1.)
    cone=(.69*np.sin(.153*x0+1.64*np.sin(aa+.0183*x0)+.72*np.sin(2.*aa))+
          .47*np.sin(.208*x0-3.1*np.cos(aa-.81)+.62*np.cos(4.*aa+.033*x0)))
    # Damp near the seams and exaggerate the slight flattening at the crook.
    seam=1.-.38*np.abs(np.sin(aa+.91))**12
    offset=(curve+.73*cone)*weight*seam
    sections=np.zeros((len(x),n,3))
    sections[:,:,0]=x0
    sections[:,:,1:]=u[None,:,:]*(radii[:,None,:]+offset[:,:,None])
    shade=.956+weight*(.032*cone-.095*trough+.015*curve)
    m.sweep(sections,mat,shade=np.concatenate((shade,shade[:,:1]),axis=1))
    # A broad, darker strip pulls the drysuit tight along the outside arm.
    # Every row samples the final folded surface rather than a straight tube.
    if outer:
        i=np.arange(1,len(x)-1)
        for k in (3,15):
            normal=np.column_stack((np.zeros(len(i)),np.tile(u[k],(len(i),1))))
            path=sections[i,k]+normal*.53
            m.pipe(path,1.29,RIB,7)
            edge=path+normal*.97
            m.pipe(edge,.48,KELP,5)
            if (k==3) != (side>0): continue
            for j in range(1,len(edge)-2,2):
                m.rod(edge[j],edge[j+1],.54,STITCH,5)
        for angle in (0,np.pi):
            # A small dart ends the reinforced strip under its elastic binding.
            with m.at((-226.,0.,0.),(angle*180./np.pi,0.,0.)):
                m.body([(-7.,.83,1.1,62.,4.),(-2.,1.1,2.1,62.9,4.),(3.,.62,1.3,62.6,4.)],GUSSET,8)
    else:
        for i in (0,18):
            visible=(x>=-493.)&(x<=-380.)
            normal=np.r_[0.,u[i]]
            path=sections[visible,i]+normal*.24
            m.pipe(path,1.17,RIB,6)
            m.pipe(path+normal*.92,.47,INLAY,5)


def skin(m,p,radii,inside,span,idx,mat,thumb):
    """High-density fingertips with fabric tension and joint compression."""
    # Blend complete rings between known pad anchors so all stitch points
    # continue to coincide with the finished contour on the curled hand.
    count=len(p)
    n=18 if thumb else 16
    angles=np.linspace(0.,2.*np.pi,n,endpoint=False)
    ring=orbit(1.,.945,n,power=.85)
    points=p[:,None,:]+(inside[:,None,:]*ring[None,:,:1]+span[:,None,:]*ring[None,:,1:])*radii[:,None,None]
    samples=np.linspace(0.,1.,2*count-1)
    t=np.linspace(0.,1.,count)
    grid=CubicSpline(t,points,bc_type='natural')(samples)
    center=CubicSpline(t,p,bc_type='natural')(samples)
    direction=unit(grid-center[:,None,:])
    a=angles[None,:]
    u=samples[:,None]
    ridges=0.
    creases=0.
    for joint in ((.364,.44,.705,.779) if thumb else (.291,.351,.59,.664)):
        fold=(u-joint+.021*np.sin(a+joint)+.013*np.sin(2.*a))/ .032
        ridges+=np.exp(-(fold-.8)**2)
        creases+=np.exp(-(fold+.21)**2)
    tension=(.5-.5*np.cos(a))**.81
    knots=np.sin(82.*u+idx+1.89*np.sin(2.*a))+np.sin(53.*u+idx*1.3+1.46*np.cos(3.*a))
    force=np.clip(u*9.,0.,1.)*np.clip((1.-u)*8.,0.,1.)*(.44+.56*tension)
    relief=force*(.34*ridges-.57*creases+.072*knots)
    grid+=relief[:,:,None]*direction
    shade=.96+force*(.047*ridges-.11*creases+.015*knots)+.041*np.cos(5.5*u)
    m.sweep(grid,mat,shade=np.concatenate((shade,shade[:,:1]),axis=1))
    palm_pad(m,grid,direction,idx,thumb)


def seam(m,centers,inside,span,radii,thumb,idx):
    # Cobbling beside the visible welt. Broken topstitching catches one
    # highlight per span, while the actual strip is dark elastomer.
    loose=centers+span*radii[:,None]*.78-inside*radii[:,None]*.789
    for j in range(1+(idx%2),len(loose)-3,2):
        a,b=loose[j],loose[j+1]
        m.rod(.91*a+.09*b,.12*a+.88*b,.39 if thumb else .33,STITCH,5)


def palm_pad(m,grid,direction,idx,thumb):
    """Press three leather plackets into the inside of a curled finger.

    Their hems come back to the suit shell. A shallow rib inside each pad
    picks up the light without changing the bearing radius of the fingers.
    """
    top=Surface('505751',.58,.045,tex=3,scale=1.28)
    sole=Surface('344243',.61,.062,tex=3,scale=1.74)
    n=grid.shape[1]
    h=grid.shape[0]
    sections=((.11,.315),(.392,.65),(.737,.963)) if thumb else ((.059,.267),(.345,.563),(.641,.963))
    half=4 if thumb or idx==0 else 3
    for j,(aa,bb) in enumerate(sections):
        i0,i1=round(aa*(h-1)),round(bb*(h-1))
        rows=i1-i0+1
        ii=np.arange(i0,i1+1)[:,None]
        jj=np.arange(-half,half+1)[None,:]%n
        across=np.linspace(-1.,1.,2*half+1)[None,:]
        axial=np.linspace(0.,1.,rows)[:,None]
        height=(1.-np.abs(across)**4.)*np.sin(np.pi*axial)**.45
        rib=(.62+.2*np.sin(axial*np.pi*7.54+across*1.41))
        p=grid[ii,jj]+direction[ii,jj]*(.12+height*rib)[:,:,None]
        normal=direction[ii,jj]
        uv=np.c_[np.broadcast_to(axial,height.shape).ravel()*22.,
                 np.broadcast_to(across,height.shape).ravel()*13.]
        stride=2*half+1
        lo=np.arange(rows-1)[:,None]*stride+np.arange(stride-1)[None,:]
        faces=np.stack((lo,lo+1,lo+stride,lo+1,lo+stride+1,lo+stride),axis=-1).reshape(-1,3)
        # A fully compressed joint buries its contact patch in the
        # crease. Omit that patch if the inside of the fold is closing.
        faces_xyz=p.reshape((-1,3))[faces]
        gradient=np.cross(faces_xyz[:,1]-faces_xyz[:,0],faces_xyz[:,2]-faces_xyz[:,0])
        base=normal.reshape((-1,3))[faces].mean(1)
        if np.min(np.sum(gradient*base,axis=1))<.021:continue
        tone=.693+.317*height+.049*np.cos(across*2.83+axial*5.31)
        mat=top if thumb or (idx==0 and j==2) else sole
        m.add(p.reshape((-1,3)),faces,mat,normal.reshape((-1,3)),uv,tone.ravel())
        if j==2:
            for q in (-2,1):
                line=p[q,1:-1]
                m.pipe(line,.57,RIB,5)
            if idx<2 or thumb:
                line=p[rows//2,1:-1]
                m.pipe(line,.44,STITCH,5)


def bound_cuff(m):
    """Double topstitching and a piping seam over the curved guard."""
    # The stations sit directly over the skin of the dorsal shell.
    anchors=np.array([(-201,29,10,49),(-191,32,13,48),(-169,37,12,46),
                      (-124,25,11,40),(-112,22,9,37)],float)
    station=PchipInterpolator(anchors[:,0],anchors[:,1:])
    x=np.linspace(-197.,-115.,29)
    y,r,z=station(x).T
    for sign in (-1.,1.):
        def path(fraction):
            return np.column_stack((x,sign*y*fraction,z+r*(1.-fraction**3.22)**.31))
        edge=path(.811)
        m.pipe(edge,1.43,RIB,6)
        inner=path(.728)
        for i in range(len(x)-1):
            if i%2==0:m.rod(inner[i],inner[i+1],.57,SUTURE,5)
        for i in (0,-1):
            m.rod(edge[i],inner[i],.82,STITCH,6)


def stitching(m,w,h,depth,tone=STITCH):
    """A continuous bound edge with alternating, embedded threads."""
    for side in (-1.,1.):
        for a,b,vertical in ((w,h,True),(h,w,False)):
            t=np.linspace(-b*.5+2.3,b*.5-2.3,max(4,round(b/2.63)))
            for i in range(0,len(t)-1,2):
                start=(depth,side*a*.5,t[i])
                end=(depth+.05,side*a*.5,t[i+1])
                if not vertical:start,end=(depth,t[i],side*a*.5),(depth+.05,t[i+1],side*a*.5)
                m.rod(start,end,.44,tone,5)
