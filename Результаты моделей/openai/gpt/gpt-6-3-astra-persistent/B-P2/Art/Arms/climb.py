"""Overhand ladder grip and matching articulated combat sleeve."""
from action_hands import *

WRIST_R=(-8.87,.751,1.391)
ELBOW_R=(-36.4,6.8,-14.5)

def side(v,left):
    x,y,z=v
    return (x,-y if left else y,z)

def hook(g,left,rail=False):
    # The origin sits in the rung. The fingers hook over the far edge while
    # the thumb bears against the near face. The same grip can roll onto a rail.
    with g.group(axes=REFLECT if left else I):
        palm=Skin(
            [(-10.211,1.111,.604,2.788,2.078),WRIST_R+(3.371,2.431),
             (-6.931,.56,2.696,3.988,2.507),(-5.362,.347,3.797,4.478,2.344),
             (-3.333,.226,4.366,4.668,1.961),(-1.252,.148,4.297,4.247,1.563),
             (.061,.122,4.074,3.831,1.192),(.573,.111,4.012,3.427,.873)],
            widths=[(.04,.973,-.167),(.052,.98,-.123),(.091,.991,-.074),
                    (.074,.994,-.054),(.016,.999,-.032),(.039,.999,-.012),
                    (.061,.997,.036),(.018,.997,.066)],steps=3,seed=12 if left else 16)
        if rail:
            palm=Skin(
                [(-10.211,1.111,.604,2.788,2.078),WRIST_R+(3.371,2.431),
                 (-7.15,.643,2.991,3.911,2.511),(-5.773,.451,4.632,4.417,2.296),
                 (-4.238,.38,5.541,4.661,2.173),(-2.436,.283,6.372,4.517,1.912),
                 (-.819,.201,6.564,4.283,1.663),(.398,.113,6.527,3.51,1.113)],
                widths=[(.04,.973,-.167),(.052,.98,-.123),(.091,.991,-.074),
                        (.074,.994,-.054),(.016,.999,-.032),(.039,.999,-.012),
                        (.061,.997,.036),(.018,.997,.066)],steps=3,seed=12 if left else 16)
        hand_panel(g,palm,1)
        # Opposed thumb. Skin thickness and a gently flexed lower joint
        # keep the webbing clear of the horizontal bar.
        thumb=[(-8.617,-.66,1.447,1.844,1.466),(-7.396,-1.827,1.447,2.121,1.838),
               (-6.27,-3.464,1.118,2.018,1.688),(-5.126,-4.519,.54,1.702,1.476),
               (-4.362,-5.27,-.613,1.394,1.284),(-3.592,-5.691,-1.823,1.261,1.144),
               (-2.464,-5.742,-2.843,1.154,1.028),(-1.259,-5.661,-3.417,1.04,.887),
               (-.62,-5.577,-3.528,.689,.618),(-.384,-5.521,-3.551,.153,.127)]
        if rail:
            thumb=[(-8.617,-.66,1.447,1.844,1.466),(-7.296,-1.946,1.687,2.13,1.909),
                   (-6.22,-3.33,1.027,2.113,1.89),(-5.437,-4.592,.139,1.841,1.589),
                   (-4.907,-5.238,-1.446,1.384,1.299),(-4.123,-5.786,-2.863,1.303,1.207),
                   (-3.238,-5.914,-4.174,1.214,1.07),(-2.164,-5.724,-4.957,1.08,.96),
                   (-1.463,-5.604,-5.256,.719,.681),(-1.171,-5.426,-5.342,.169,.145)]
        finger(g,thumb,(-.106,-.809,.574),19 if left else 29,accent=True)
        for j,(y,top,rad,reach,tip) in enumerate((
            (-3.161,4.157,1.084,4.32,-2.49),(-1.027,4.173,1.101,4.39,-3.082),
            (1.092,4.132,1.03,4.28,-2.514),(3.069,4.016,.944,3.879,-.786))):
            if left:
                reach+=.062*sin(j*.92)
                tip-=.073*cos(j*.94)
            start=(-1.081,-.867,-1.116,-1.587)[j]
            p=[(start-.804,y*.914,top+.193,rad*1.147,rad*1.117),
               (start,y,top+.026,rad*1.087,rad*1.063),
               (.638,y+.015,top-.179,rad,rad*.984),
               (2.574,y-.024,top-.482,rad*.993,rad*.953),
               (reach-.461,y-.031,top-1.471,rad*.981,rad*.939),
               (reach,y-.068,top-2.848,rad*.952,rad*.896),
               (reach-.074,y-.135,mix(top-2.88,tip,.447),rad*.914,rad*.846),
               (reach-.414,y-.234,tip+.649,rad*.868,rad*.813),
               (reach-.859,y-.327,tip+.173,rad*.572,rad*.617),
               (reach-1.173,y-.391,tip,rad*.143,rad*.137)]
            if rail:
                depth=(6.528,6.99,6.638,5.731)[j]
                hook_end=(-.982,-1.867,-1.161,.49)[j]
                p=[(-2.378,y*.889,6.066,rad*1.164,rad*1.22),
                   (-.797,y*.993,6.358,rad*1.123,rad*1.119),
                   (1.219,y+.013,6.117,rad,rad*.979),
                   (3.374,y+.046,5.614,rad*.99,rad*.941),
                   (depth-1.327,y+.067,4.693,rad*.97,rad*.926),
                   (depth-.483,y+.128,3.477,rad*.953,rad*.902),
                   (depth,y+.166,mix(3.43,hook_end,.393),rad*.916,rad*.858),
                   (depth+.28,y+.211,hook_end+.814,rad*.872,rad*.794),
                   (depth+.21,y+.277,hook_end+.239,rad*.614,rad*.579),
                   (depth+.146,y+.38,hook_end,rad*.153,rad*.151)]
            finger(g,p,(.12,-.072,.983),seed=j+(37 if left else 44),index=j==0)
    w=side(WRIST_R,left);e=side(ELBOW_R,left)
    sleeve(g,w,e,left,left,37 if left else 41,roll=3 if left else -2)
    # Padded elbow cap and stitched border. The inner end lies inside the
    # articulated upper sleeve at every flex angle.
    with g.group(at=e,axes=orient(sub(w,e))):
        ellipse(g,[(-7.046,1.93,2.494),(-6.29,5.384,5.531),
                   (-4.862,7.199,6.748),(-3.464,7.421,7.023),(-1.021,7.191,7.164),
                   (1.446,7.041,6.824),(3.141,6.612,6.731),(4.681,6.373,6.286)],
                   SLEEVE.tint(.949),n=26,wrinkle=.058,warp=.217,seed=12 if left else 16,caps=True)
        ellipse(g,[(-2.163,7.039,6.876),(-1.607,7.51,7.339),(-.449,7.524,7.397),
                   (.022,7.061,6.936)],TAPE,n=24,wrinkle=.037,warp=.118,seed=8)
        ellipse(g,[(-1.241,7.472,7.379),(-1.179,7.631,7.461),(-1.083,7.571,7.476)],
                SEAM,n=24,wrinkle=.033,warp=.103,seed=8)

def upper(g,left):
    # Separate upper sleeve with an overlapping rolled elbow and rounded
    # shoulder. Forearm and upper sleeve use the same local elbow origin.
    seed=59 if left else 71
    s=-1. if left else 1.
    rings=[];tint=[];uvs=[]
    n=27
    folds=[]
    rng=random.Random(seed)
    for j in range(13):
        folds.append((-2.16-2.48*j+rng.uniform(-.6,.6),rng.uniform(.393,1.01),
                      rng.uniform(1.13,3.21),rng.uniform(0,tau),rng.uniform(.77,1.47)))
    profile=[(-40.837,6.117,5.997),(-40.31,7.421,7.113),
             (-37.941,8.973,8.614),(-35.371,9.273,9.006)]
    for j in range(44):
        x=mix(-34.633,.107,j/43.)
        profile.append((x,7.104-2.1*x/34.,6.884-2.19*x/34.))
    profile+= [(1.74,6.354,6.666),(3.84,5.731,5.489),(5.13,3.917,3.806),(5.537,1.046,1.114)]
    for x,w,h in profile:
        pts=[];sha=[];tex=[]
        for i in range(n+1):
            a=tau*i/n
            q=-x/37.
            v=.227*cos(4*a+x*.48+seed)+.261*sin(6*a+x*.224+seed)
            for x0,d,k,bias,wide in folds:
                f=(x-x0+k*sin(a+bias)+.63*cos(2*a-bias))/wide
                if abs(f)<4.:
                    v+=d*(.74*math.exp(-f*f)-.88*math.exp(-1.87*(f+.931)**2))*(.67+.34*cos(a+bias))
            if i<n:
                pts.append((x+.139*cos(4*a+.042*x)+.118*v,(w+v)*cos(a)+s*.31*q,(h+v)*sin(a)+.21*q))
                sha.append(clamp(1+.153*v,.711,1.103))
            tex.append(uv(SLEEVE,x+19.,(a-pi)*7.42))
        rings.append(pts);tint.append(sha);uvs.append(tex)
    ribbon(g,rings,SLEEVE,tex=uvs,shade=tint,caps=True)
    box(g,(-39.744,0.,0.),(3.636,14.396,14.171),SLEEVE.tint(.891),b=1.469,r=5.986,axis='x',steps=6)
    ellipse(g,[(-40.74,7.06,6.921),(-40.26,7.63,7.654),(-39.963,7.822,7.83)],
            TAPE.tint(.881),n=25,wrinkle=.024,seed=seed,warp=.133)
    for k in (3,17):
        path=[row[k] for row in rings[3:-3]]
        hose(g,path,.114,TAPE,n=6)
        thread(g,[lerp(row[k],row[k+1],.168) for row in rings[3:-3]],STITCH,r=.042,step=.716)
    # Outer shoulder patch and pocket flap.
    with g.group(rot=(0,0,-13.*s)):
        box(g,(-23.571,s*8.191,.481),(14.713,2.191,10.414),SLEEVE.tint(.895),axis='y',b=.338,r=1.38,steps=3)
        box(g,(-27.809,s*9.34,.529),(5.597,.899,10.76),TAPE,axis='y',b=.171,r=.919,steps=3)
        box(g,(-21.416,s*9.36,.553),(6.089,.518,7.899),CUFF,axis='y',b=.148,r=.821,steps=3)
        for z in (-2.789,3.799):
            thread(g,[(-24.13,s*9.657,z),(-18.617,s*9.657,z)],r=.041,step=.44)

def carrier(g):
    """Top of the load-bearing vest seen when looking down the ladder."""
    from gear import MOSS,FOAM
    sling=M((104,103,79),.89,.01,'cord',.93,.074)
    dark=M((65,66,54),.83,.014,'nylon',.88,.06)
    # Gathered shoulders beneath the webbing.
    for sign in (-1,1):
        with g.group(at=(-5.8,14.7*sign,141.2),rot=(5,-5.*sign,0)):
            ellipse(g,[(-15.,2.317,4.817),(-13.47,6.574,8.514),(-11.48,8.437,9.411),
                       (-7.68,9.518,10.36),(-4.78,10.237,10.319),(.792,10.648,10.167),
                       (4.363,10.155,9.441),(7.463,9.115,8.711),(10.713,6.377,6.711),
                       (12.945,3.187,3.714)],SLEEVE.tint(.88),n=25,wrinkle=.05,
                    warp=.311,seed=12+sign,caps=True)
    box(g,(-9.61,0,124.47),(23.829,36.191,42.84),SLEEVE.tint(.723),b=2.74,r=6.639,axis='z',steps=4)
    # Padded ballistic collar.
    with g.group(at=(-9.26,0,146.011),rot=(90,0,0)):
        ellipse(g,[(-6.117,12.673,9.526),(-2.772,11.488,9.253),(-.388,10.714,8.717),
                   (1.413,9.821,8.318),(2.719,9.337,7.372),(3.537,8.771,6.964)],
                dark,n=26,wrinkle=.042,seed=13,caps=True)
        ellipse(g,[(1.783,9.819,8.063),(2.237,10.17,8.09),(3.911,9.733,7.981),
                   (4.238,9.42,7.74),(4.343,8.421,7.11)],MOSS,n=26,wrinkle=.039,
                warp=.341,seed=14,caps=True)
    outline=[(-15.27,108.7),(15.27,108.7),(15.27,132.14),(10.237,140.7),
             (-10.237,140.7),(-15.27,132.14)]
    profile(g,'x',outline,-1.62,5.437,MOSS,b=.67,r=1.44,steps=4)
    hem=[(4.874,-15.08,125.14),(4.874,-15.08,131.37),(4.874,-13.68,134.11),
         (4.874,-10.07,140.26),(4.874,-8.411,140.58),(4.874,0.,140.58),
         (4.874,8.41,140.58),(4.874,10.07,140.26),(4.874,13.68,134.11),
         (4.874,15.08,131.37),(4.874,15.08,125.14)]
    hose(g,hem,.397,sling,n=8,steps=2)
    thread(g,[(x+.244,y,z+.291) for x,y,z in hem],STITCH,r=.043,step=.547)
    for sign in (-1,1):
        s=float(sign)
        # Curved strap axes run over the shoulder and turn down onto the vest.
        path=[(-21.,s*15.3,143.82,3.919,.791),(-17.88,s*15.41,149.11,4.593,.983),
              (-13.82,s*15.239,152.31,4.871,1.07),(-8.14,s*14.438,153.24,4.686,1.26),
              (-3.82,s*13.87,152.49,4.383,1.34),(.51,s*13.05,150.77,3.991,1.21),
              (3.49,s*12.23,148.01,3.768,1.17),(5.173,s*11.52,144.63,3.668,1.127),
              (5.841,s*10.47,140.42,3.592,.926),(5.711,s*10.16,135.37,3.47,.84),
              (5.382,s*9.71,129.22,3.416,.37)]
        strap=Skin(path,widths=[Y]*len(path),steps=3,seed=37+sign)
        strap.panel(g,sling,n=22,caps=True)
        strap.pad(g,dark,.24,.658,.146,3.008,h=.213,n=12,nr=11,base=.047)
        strap.pad(g,MOSS,.263,.645,.352,2.794,h=.16,n=12,nr=10,base=.178)
        for t in (.478,2.689):
            strap.line(g,STITCH,.29,.631,t,t,h=.345,r=.045,n=16,stitches=True)
        for k in range(3):
            tr=.291+.117*k
            strap.pad(g,COVER,tr,tr+.077,.391,2.752,h=.168,n=9,nr=4,base=.277)
        # Two-piece quick release with a soft loop and a reinforced bridge.
        with g.group(at=(5.034,s*11.712,145.391),rot=(-63,-5.7*s,0)):
            box(g,(0,0,.733),(4.383,5.373,1.487),FOAM,axis='z',b=.231,r=.668,steps=3)
            box(g,(.391,0,1.549),(2.397,4.78,.417),SEAL,axis='z',b=.127,r=.414,steps=2)
            frame(g,'z',(2.969,0,.697),2.134,5.257,.861,.593,.664,BLACK,GUN,b=.096)
            for j in (-1,1):box(g,(.251,j*1.742,1.761),(1.817,.311,.177),BLACK,b=.057)
            box(g,(-.27,0,1.814),(.491,1.9,.237),GUN,b=.067)
            box(g,(3.479,0,.893),(2.863,3.763,.681),TAPE,b=.11,r=.277)
            thread(g,[(4.041,-1.671,1.247),(4.041,1.671,1.247)],r=.041,step=.373)
        for j in range(3):
            box(g,(5.823,s*(2.37+3.47*j),136.99),(1.361,3.361,2.301),dark,b=.194,r=.53,axis='x')
            box(g,(6.481,s*(2.37+3.47*j),136.99),(.519,2.617,2.7),sling,b=.137,r=.241,axis='x')
    # Radio lead, snag keeper and the back of a shoulder microphone.
    tube_path=[(-15.34,-15.74,146.84),(-14.63,-15.58,152.38),(-13.83,-15.34,154.6),
               (-9.94,-14.53,155.48),(-5.177,-13.826,154.47),(-1.18,-13.42,153.38),
               (1.841,-12.643,151.72),(3.037,-11.759,150.11),(4.26,-9.147,148.681),
               (5.817,-6.385,145.71),(6.31,-5.741,142.577),(7.72,-5.62,139.871)]
    hose(g,tube_path,.377,RUBBER,n=10,steps=3)
    with g.group(at=(6.92,-5.186,136.826),rot=(-4,12,11)):
        box(g,(0,0,0),(3.182,5.483,6.324),DARK,axis='x',b=.306,r=.833,steps=4)
        box(g,(.389,0,0),(2.894,5.64,5.621),RUBBER,axis='x',b=.231,r=.713)
        cyl(g,'z',(.356,-.49,3.481),.721,1.434,GUN,b=.093,n=11)
        cyl(g,'z',(.356,-.49,4.237),.543,1.107,RUBBER,b=.057,n=11)
        for j in range(5):box(g,(1.857,0,(j-2)*.533),(.214,3.426,.289),BLACK,b=.073)
        box(g,(-.06,2.767,.273),(1.991,.733,2.991),GUN,b=.122,r=.346,axis='y')
    # Tops of the elastic equipment pockets at the edge of a steep view.
    for k in (-1,0,1):
        with g.group(at=(6.391,k*8.533,118.478),rot=(1.61,-k*7.9,-k*2.71)):
            box(g,(1.917,0,-1.881),(5.318,8.322,17.33),MOSS,axis='z',b=.44,r=.937,steps=4)
            box(g,(2.021,0,6.437),(4.871,7.763,4.411),dark,axis='z',b=.303,r=.691,steps=3)
            box(g,(2.059,0,8.341),(4.729,7.417,1.14),sling,axis='z',b=.286,r=.657,steps=3)
            for j in (-1,1):
                hose(g,[(-.22,j*1.674,6.417),(.071,j*1.726,8.721),(1.441,j*.983,9.071),
                        (3.821,j*.54,9.022),(4.591,j*.41,8.341),(4.841,j*.368,5.624)],.15,dark,n=6,steps=2)
            box(g,(3.446,.021,9.114),(2.431,2.281,.456),TAPE,b=.083,r=.314,axis='z')

def generate_climb(ao,chest_only=False):
    vest=Mesh('ArmClimbChest')
    carrier(vest)
    d=vest.data()
    if ao:bake([d],samples=ao,radius=4.27,strength=.511)
    write(vest.name,d)
    print(vest.name,len(d[0]),len(d[1]),flush=True)
    if chest_only:return
    for left in (True,False):
        for prefix,fn in [('Climb',hook),('ClimbUpper',upper),('ClimbRail',lambda g,l:hook(g,l,True))]:
            k='Arm'+prefix+('L' if left else 'R')
            g=Mesh(k);fn(g,left)
            d=g.data()
            if ao:bake([d],samples=ao,radius=3.67,strength=.417)
            write(k,d)
            print(k,len(d[0]),len(d[1]),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--ao',type=int,default=72)
    p.add_argument('--chest-only',action='store_true')
    args=p.parse_args()
    generate_climb(args.ao,args.chest_only)
