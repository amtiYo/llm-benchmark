"""Glove animation parts in the local coordinates of the Carrick game props."""
from hands import *
from action_hands import REFLECT
from instruments import tactile,side_wrap

PACK_WRIST=(-10.316,10.614,-2.674)
PACK_ELBOW=(-32.952,22.663,-19.719)
THUMB=(-8.987,9.997,-1.207)
PACK_PIVOT=(-2.178,9.971,.023)
CLICK_WRIST=(-6.719,5.317,-6.282)
CLICK_ELBOW=(-22.019,15.224,-32.427)
CLICK_PIVOT=(-5.976,4.423,-4.491)


def fingertip(g,path,normal,seed,index):
    # A trim over the folded leather seam keeps the rounded tips continuous
    # when the gripping pads are seen from both palm and knuckle sides.
    sk=Skin(path,normal,steps=3,seed=seed,wrinkle=.024)
    trim=GRIP if index else PALM.tint(.937)
    rings=[];tex=[];shade=[]
    for j in range(10):
        row=[];u=[];tint=[];t=mix(.861,1.,j/9)
        for k in range(19):
            a=tau*k/18.
            d=.036+.062*(j in (1,2))+.127*clamp((.947-t)*51.)*clamp((sin(a)+.11)*8.)
            if k<18:
                p=sk.eval(t,a,d)
                if j==9:
                    p=lerp(p,path[-1],.896)
                    p=mad(p,unit(sub(path[-1],path[-2])),.073)
                row.append(p)
                tint.append(.813 if j==0 else .914+sin(k*1.72+j)*.037)
            u.append(uv(trim,(t-.873)*6.231,a*.722))
        rings.append(row);tex.append(u);shade.append(tint)
    ribbon(g,rings,trim,tex=tex,shade=shade,caps=True)
    hose(g,rings[1]+rings[1][:1],.031,SEAM,n=5)


def carrying(g,left=False):
    side=REFLECT if left else I
    with g.group(axes=side):
        palm=Skin([(-11.677,10.992,-3.277,2.489,1.974),PACK_WRIST+(3.113,2.251),
              (-8.749,10.393,-2.01,3.911,2.419),(-6.748,10.223,-1.198,4.332,2.327),
              (-4.835,10.405,-.592,4.652,1.976),(-3.188,10.117,-.173,4.524,1.712),
              (-1.936,9.964,.066,4.237,1.441)],
              widths=[(.469,.102,-.879),(.431,.107,-.893),(.372,.113,-.921),
                      (.338,.094,-.941),(.293,.078,-.953),(.217,.068,-.974),(.154,.052,-.987)],
              steps=3,seed=17 if left else 16)
        side_wrap(g,palm)
    steady(g,left)
    sleeve(g,matvec(side,PACK_WRIST),matvec(side,PACK_ELBOW),left,left,18 if left else 27,-11. if left else 8.)


def curl(g,left=False):
    where=.147 if left else -.127
    with g.group(axes=REFLECT if left else I):
        for j,(z,r,yend,turn) in enumerate(((3.246,1.022,6.738,.368),(1.077,1.093,5.826,.149),
                (-1.197,1.027,6.126,-.08),(-3.217,.934,7.064,-.227))):
            a=.124*j+where
            z+=where
            path=[(-4.672+a,10.451,z-.866,1.261*r,1.266*r),
                  (-3.287+a,10.303,z-.413,1.172*r,1.221*r),
                  (-2.003+a,9.922,z-.033,1.152*r,1.084*r),
                  (-.593+a,9.664,z+.124,1.079*r,1.067*r),
                  (1.061,9.437,z+.278,1.023*r,1.038*r),
                  (2.05,9.017,z+.357,.957*r,.966*r),
                  (2.491,8.134,z+.369,.935*r,.911*r),
                  (2.537,mix(8.082,yend,.491),z+.271+turn*.344,.891*r,.91*r),
                  (2.384,mix(8.087,yend,.761),z+.26+turn*.671,.815*r,.806*r),
                  (2.188,mix(8.087,yend,.933),z+.275+turn*.836,.546*r,.537*r),
                  (2.048,yend,z+.287+turn,.156,.141)]
            tactile(g,path,(-.107,.988,.084),19+j+(7 if left else 0),index=(j==0))
            fingertip(g,path,(-.107,.988,.084),19+j+(7 if left else 0),j==0)


def steady(g,left=False):
    with g.group(axes=REFLECT if left else I):
        h=.223 if left else -.194
        path=[THUMB+(2.126,1.911),(-8.317,9.146,-.728,2.152,1.991),
              (-7.264,8.436,.027,2.009,1.857),(-6.408,7.595,.664+h*.41,1.761,1.628),
              (-5.691,6.568,1.182+h*.767,1.551,1.466),(-5.327,5.707,1.464+h,1.377,1.419),
              (-5.053,4.858,1.626+h,1.238,1.269),(-4.897,4.148,1.767+h,1.161,1.173),
              (-4.686,3.678,1.956+h,.978,.944),(-4.391,3.367,2.057+h,.735,.692),
              (-4.142,3.137,2.11+h,.421,.419),(-3.998,3.079,2.141+h,.137,.134)]
        tactile(g,path,(-.77,-.601,.171),27 if left else 15,True)


def holding(g):
    palm=Skin([(-7.614,5.674,-6.652,2.541,2.117),CLICK_WRIST+(3.248,2.353),
              (-5.314,5.16,-5.301,3.974,2.472),(-3.721,5.112,-4.087,4.346,2.13),
              (-1.614,4.983,-2.945,4.582,1.997),(.397,4.887,-2.142,4.574,1.828),
              (1.689,4.263,-1.606,4.087,1.337)],
              widths=[(.631,.121,-.768),(.582,.103,-.807),(.549,.08,-.831),(.478,.073,-.876),
                      (.37,.084,-.921),(.237,.093,-.966),(.176,.081,-.979)],steps=3,seed=7)
    side_wrap(g,palm)
    for j,(z,r,xend,v) in enumerate(((1.584,1.031,.076,.133),(-.519,1.079,-.712,.171),
                                     (-2.642,1.013,-.639,.094),(-4.571,.923,.441,-.381))):
        x=2.561-.016*j
        p=[(-1.641+.28*j,5.213,z-1.177,1.241*r,1.212*r),
           (.203+.234*j,4.786,z-.421,1.123*r,1.155*r),
           (1.575+.171*j,4.262,z+.047,1.087*r,1.107*r),
           (2.368,3.128,z+.241,1.039*r,1.012*r),
           (x,1.707,z+.472,1.019*r,1.027*r),
           (x+.113,.209,z+.51,.984*r,.966*r),
           (x+.081,-1.219,z+.434,.962*r,.967*r),
           (x-.064,-2.336+v,z+.342,.921*r,.936*r),
           (1.909,-3.155+v,z+.155,.862*r,.862*r),
           (xend+.969,-3.473+v,z+.081,.871*r,.842*r),
           (xend+.453,-3.52+v,z-.013,.696*r,.703*r),
           (xend+.193,-3.483+v,z-.024,.441*r,.426*r),
           (xend,-3.401+v,z-.074,.132,.149)]
        tactile(g,p,(.326,.914,.194),22+j,index=(j==0))
        fingertip(g,p,(.326,.914,.194),22+j,j==0)
    sleeve(g,CLICK_WRIST,CLICK_ELBOW,False,False,11,9.)


def clicking(g):
    path=[CLICK_PIVOT+(1.953,1.771),(-5.437,3.626,-4.143,2.071,1.898),
          (-4.648,2.596,-3.853,1.796,1.644),(-4.152,1.672,-3.297,1.579,1.494),
          (-3.892,1.051,-2.596,1.393,1.342),(-3.706,.625,-1.851,1.341,1.298),
          (-3.534,.308,-1.075,1.301,1.286),(-3.39,.132,-.393,1.183,1.136),
          (-3.297,-.016,.161,1.084,.997),(-3.117,-.102,.589,.834,.864),
          (-2.868,-.17,.837,.597,.594),(-2.691,-.19,.964,.161,.136)]
    tactile(g,path,(-.927,-.156,.335),29,True)
