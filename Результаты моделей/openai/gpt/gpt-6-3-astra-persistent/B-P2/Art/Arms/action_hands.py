"""Loose, gripping and equipment poses. Arms share their fabric construction with weapon poses."""
from hands import *
from gear import ORANGE,GOLD,COVER,SEAL,DRAB
from previews import bake,product
import argparse

REFLECT=(X,NY,Z)
WRIST=(-6.83,3.54,-1.23)

def hand_panel(g,palm,handstyle=0):
    palm.panel(g,LEATHER,n=26,caps=True)
    palm.pad(g,PALM,.176,.867,3.269,6.037,h=.123,n=13,nr=12)
    palm.pad(g,REAR,.188,.671,.135,3.046,h=.167,n=16,nr=11)
    palm.pad(g,GRIP,.542,.916,.172,3.053,h=.192,n=18,nr=9,base=.07)
    for j in range(4):
        a0=.311+j*.671
        palm.pad(g,PLATE,.568,.883,a0,a0+.614,h=.246,n=6,nr=6,base=.166)
    palm.line(g,STITCH,.221,.728,.173,.147,h=.159,r=.034,stitches=True)
    palm.line(g,STITCH,.243,.772,2.973,3.041,h=.171,r=.034,stitches=True)
    if handstyle==1:
        palm.pad(g,TWILL,.14,.578,.239,2.842,h=.143,n=13,nr=8,base=.134)
        for k in range(3):
            a=.797+k*.767
            palm.line(g,SEAM,.19,.503,a,a+.036,h=.264,r=.073,n=9)
            palm.line(g,STITCH,.226,.488,a+.094,a+.137,h=.302,r=.036,n=8,stitches=True)

def spread(g,left,measure=False):
    with g.group(axes=I if left else REFLECT):
        palm=Skin(
            [(-1.591,.176,.048,2.871,2.264),(.288,.146,.039,3.382,2.401),(2.391,.321,.037,4.173,2.286),(4.631,.301,-.182,4.564,2.057),(6.691,.158,-.203,4.617,1.941),(8.319,.024,-.301,4.421,1.479),(9.673,.164,-.386,3.976,.913)],
            widths=[Y,(.011,1,.038),(.083,.993,.067),(.072,.996,.087),(.048,.998,.044),(.017,.999,.093),(.039,.999,.038)],steps=3,seed=5 if left else 16)
        hand_panel(g,palm,1)
        # Natural finger fan. The outer digits have greater relaxed flexion.
        tips=[(18.053,4.832,-1.688,1.052),(19.083,1.116,-1.939,1.102),(18.114,-2.524,-2.39,1.018),(15.927,-5.443,-2.987,.916)]
        for j,(x,y,z,r) in enumerate(tips):
            base=(3.153,1.019,-1.061,-3.076)[j]
            start=(8.621,8.802,8.583,8.021)[j]
            if not left:
                z-=.245+.193*j
                y+=.142*(j-1)
            p=[(start-1.773,base*.872,-.172,r*1.193,r*1.167),(start,base,-.211,r*1.122,r*1.092),
               (mix(start,x,.217),mix(base,y,.192),.004,r,.921*r),(mix(start,x,.424),mix(base,y,.438),z*.092,r*1.018,.944*r),
               (mix(start,x,.646),mix(base,y,.684),z*.271,.956*r,.914*r),(mix(start,x,.787),mix(base,y,.808),z*.488,.91*r,.871*r),
               (mix(start,x,.912),mix(base,y,.914),z*.788,.887*r,.834*r),(x-.258,y-.064,z+.161,.631*r,.569*r),(x,y,z,.191,.144)]
            if measure:
                # The support hand frames the line of sight. Bend the three
                # trailing fingers at the knuckles while retaining joint lengths.
                angles=((-1.,1.,7.,13.,18.,21.,21.),(11.,16.,39.,68.,88.,99.,102.),
                        (18.,23.,56.,86.,114.,127.,128.),(24.,30.,69.,98.,122.,143.,148.))[j]
                revised=p[:2]
                for n,a in enumerate(angles,2):
                    a=math.radians(a)
                    u,v=p[n-1],p[n]
                    at=revised[-1]
                    extent=length(sub(v[:3],u[:3]))
                    side=(v[1]-u[1])*(.632,.773,.456,.194)[j]
                    dist=math.sqrt(max(.0,extent*extent-side*side))
                    revised.append((at[0]+dist*cos(a),at[1]+side,at[2]-dist*sin(a),*v[3:]))
                p=revised
            finger(g,p,(0.,0.,1.),7+j,index=(j==0))
        thumb=[(1.217,1.627,-.417,2.146,1.789),(2.989,3.108,-.511,2.156,1.947),(4.378,4.736,-.909,1.939,1.539),(5.722,6.173,-1.489,1.641,1.296),(7.212,7.131,-1.661,1.246,1.157),(8.723,7.858,-1.757,1.142,1.093),(10.012,8.324,-1.906,1.044,.941),(10.781,8.543,-2.044,.641,.566),(11.041,8.626,-2.067,.151,.117)]
        if measure:
            thumb=thumb[:4]+[(7.107,6.937,-2.015,1.251,1.174),(8.398,7.371,-2.863,1.166,1.119),
             (9.303,7.562,-3.921,1.085,.955),(9.782,7.548,-4.593,.673,.581),(9.928,7.51,-4.846,.161,.129)]
        finger(g,thumb,(-.089,.332,.944),19,accent=True)
    sleeve(g,O,(-34.684,-3.768 if left else 3.768,-4.681),left,left,3 if left else 5)

def clenched(g,tight=False,release=False):
    # Right-hand neutral grasp about a vertical handle. Left uses a mirrored construction.
    palm=Skin(
        [(-8.172,4.265,-1.744,2.917,2.254),WRIST+(3.371,2.408),(-5.011,2.801,-1.088,4.128,2.549),(-3.137,2.937,-.841,4.536,2.221),(-.859,3.299,-1.028,4.544,1.762),(1.041,3.132,-1.099,4.061,1.729),(2.021,2.573,-1.112,3.599,1.141)],
        widths=[(.23,-.212,-.948),(.23,-.204,-.937),(.019,-.176,-.982),(-.132,-.064,-.951),(-.068,-.117,-.993),(-.033,.042,-.966),(-.024,.022,-.996)],steps=3,seed=28)
    hand_panel(g,palm)
    heel=Skin([(-7.277,3.302,-1.163,2.417,1.833),(-6.029,1.833,-1.317,3.024,2.205),(-5.242,.233,-1.409,3.257,1.843),(-4.772,-1.197,-1.374,2.651,1.764),(-3.652,-1.772,-1.321,1.848,1.211)],
              widths=[(.131,-.109,.975),(.113,-.061,.958),(.195,.019,.981),(.153,.119,.967),(.207,.036,.983)],steps=3,seed=22)
    heel.panel(g,LEATHER,n=23,caps=True)
    heel.pad(g,PALM,.192,.832,.138,2.978,h=.171,n=10,nr=8)
    heel.line(g,STITCH,.241,.782,.249,.324,h=.2,r=.035,n=10,stitches=True)
    for j,(z,r,maxx,lasty) in enumerate(((1.983,1.031,3.753,-2.66),(.028,1.093,4.268,-3.121),(-2.024,1.026,4.181,-2.925),(-3.984,.929,3.188,-2.621))):
        x=maxx-(.761 if tight else 0.)
        scale=.831 if tight else 1.
        p=[(-.257,3.501,z-.152,r*1.169,r*1.104),(1.257,3.367*scale,z+.051,r*1.114,r*1.081),(x-.673,2.591*scale,z+.091,r,.993*r),(x,.869*scale,z+.098,r,.946*r),(x-.097,-.823*scale,z+.142,.954*r,.937*r),(x-.921,-2.052*scale,z+.126,.881*r,.893*r),(x-2.071,lasty*scale,z+.058,.768*r,.737*r),(x-2.831,lasty*scale-.061,z+.021,.546*r,.538*r),(x-3.177,lasty*scale+.04,z-.019,.14,.166)]
        if release:
            endx=(10.429,11.337,10.447,8.243)[j]; endy=(.012,.227,.681,.935)[j]
            ext=(2.146,.529,-.826,-1.966)[j]
            p=p[:2]
            for f,m in [(.21,1.),(.417,.992),(.654,.942),(.808,.932),(.921,.878),(.968,.692),(1.,.181)]:
                p.append((mix(1.257,endx,f),mix(3.367,endy,f*f),z+f*ext,r*m,r*m*.967))
        finger(g,p,(.247,.904,.164),seed=43+j,index=(j==0))
    yend=-2.925 if tight else -3.711
    p=[(-6.731,2.728,-.307,1.463,1.117),(-5.416,.643,.916,1.884,1.632),(-4.472,-1.091,1.347,1.862,1.577),(-3.211,-2.46,1.363,1.523,1.322),(-1.592,yend+.271,1.219,1.341,1.248),(-.109,yend-.128,.862,1.236,1.178),(1.022,yend-.013,.478,1.12,.919),(1.656,yend+.145,.141,.624,.556),(1.979,yend+.263,.036,.162,.135)]
    if release:
        p=p[:3]+[(-3.348,-2.131,2.14,1.561,1.459),(-2.342,-3.092,2.864,1.313,1.26),(-1.232,-3.873,3.719,1.136,1.069),(.113,-4.631,4.459,1.137,.998),(.635,-4.918,4.798,.72,.694),(.938,-5.052,4.951,.163,.136)]
    finger(g,p,(-.418,-.472,.799),18,accent=True)

def throwing(g,release=False):
    clenched(g,release=release)
    sleeve(g,WRIST,(-32.321,19.437,-14.421),False,False,11)
def med_hand(g):
    # The dressing packet sits in the support channel of a gloved right palm.
    a=Mesh('hold')
    lhand(a)
    for p,n,uv0,c,prop in a.verts:
        q=(p[0]-29.5,-p[1]*1.403,p[2]+.382)
        m=unit((n[0],-n[1]/1.403,n[2]))
        g.verts.append((q,m,uv0,c,prop))
    g.tris.extend(a.tris)
    sleeve(g,(-6.3,8.264,-5.358),(-28.511,26.922,-15.31),False,False,9)
def plate_hand(g,left):
    with g.group(axes=I if left else REFLECT):
        palm=Skin(
            [(-8.481,-15.972,4.189,2.732,2.13),(-7.168,-15.126,3.377,3.461,2.522),(-5.234,-14.989,2.873,4.017,2.411),(-3.128,-14.447,2.137,4.417,2.258),(-1.223,-14.192,1.041,4.533,1.931),(-.288,-13.953,-.445,4.472,1.616),(.097,-13.484,-1.727,3.928,1.109)],
            widths=[(.513,-.138,.846),(.556,-.139,.819),(.711,-.104,.686),(.823,-.096,.586),(.929,-.036,.376),(.989,-.046,.211),(.993,-.051,.109)],steps=3,seed=13)
        hand_panel(g,palm)
        finger(g,[(-7.069,-14.871,3.449,1.892,1.556),(-5.479,-13.867,4.319,2.067,1.733),(-3.177,-12.409,4.047,1.891,1.51),(-1.446,-10.984,3.55,1.534,1.327),(.167,-9.613,3.139,1.31,1.163),(1.926,-8.332,2.844,1.16,1.04),(3.362,-7.326,2.633,1.043,.911),(4.081,-6.874,2.581,.652,.58),(4.338,-6.718,2.526,.151,.133)],(-.158,-.322,.914),seed=26,accent=True)
        for j,(x,r,tip) in enumerate(((3.277,1.013,-7.334),(1.116,1.084,-6.94),(-1.036,1.014,-7.252),(-3.037,.944,-8.336))):
            p=[(x-.318,-14.13,.321,r*1.091,r*1.143),(x,-14.194,-1.309,r*1.066,r),(x+.109,-13.531,-2.371,r,r),(x+.048,-12.087,-2.914,.966*r,.942*r),(x-.013,-10.646,-2.704,.922*r,.911*r),(x+.041,tip-1.031,-2.408,.872*r,.842*r),(x+.088,tip-.444,-2.137,.722*r,.691*r),(x+.22,tip,-2.01,.176,.191)]
            finger(g,p,(.089,-.955,-.21),seed=24+j,index=(j==0))
    sleeve(g,(-7.168,-15.126 if left else 15.126,3.377),(-31.394,-25.936 if left else 25.936,20.729),left,left,4 if left else 13)

def riser(g,left):
    s=-1 if left else 1
    with g.group(axes=REFLECT if left else I):clenched(g,tight=True)
    sleeve(g,(-6.83,3.54*s,-1.23),(-23.733,7.676*s,-24.532),left,left,8 if left else 14)
    # Padded steering toggle, yellow grab loop, double webbing and metal joiners.
    box(g,(-.198,0,-.061),(4.583,3.971,11.154),COVER,b=.392,r=1.242,axis='z')
    box(g,(-.186,0,4.981),(4.836,4.163,2.082),GOLD,b=.235,r=1.075,axis='z')
    box(g,(-.186,0,-5.041),(4.726,4.273,2.184),GOLD,b=.238,r=1.125,axis='z')
    hose(g,[(-1.324,.213*s,-5.692),(-3.23,.624*s,-7.624),(-4.481,.177*s,-8.931),(-3.497,-1.951*s,-9.812),(-1.244,-1.118*s,-8.897),(1.177,0,-5.324)],.472,ORANGE,n=8,steps=2)
    box(g,(-.153,.016,8.071),(2.733,2.917,5.227),GOLD,b=.198,r=.481,axis='z')
    frame(g,'x',(.012,0,11.518),4.353,5.486,.879,.917,.621,IRON,STEEL,b=.137,steps=4)
    for j in range(3):
        box(g,(-1.521,.046,6.722+j*.818),(.164,2.273,.437),BROWN,b=.059)
    mark(g,'jump',(-1.563,.036,8.701),2.321,.718,'back')
    # Main lift risers continue below the lower screen edge into the harness.
    for j in range(2):
        a=(1.833+j*2.091,(5.794+j*.573)*s,-49.866)
        b=(4.446+j*1.047,(2.436+j*2.063)*s,25.126)
        d=length(sub(b,a));q=lerp(a,b,.5)
        front=unit(sub(b,a));axis2=unit(cross(front,X));axis0=unit(cross(axis2,front))
        with g.group(at=q,axes=(axis0,axis2,front)):
            box(g,O,(.753,3.219,d),SEAL if j else COVER,b=.164,r=.314,axis='z')
            if not j:
                for k in (-1,1):
                    thread(g,[(-.383,k*1.244,-d*.224),(-.383,k*1.244,d*.496)],STITCH,r=.053,step=.694)
                box(g,(-.088,0,d*.383),(1.598,3.681,6.963),MOSS_R,b=.233)
                for k in range(4):box(g,(-.924,0,d*.383-2.433+k*1.48),(.171,3.199,.391),BLACK,b=.038)
                mark(g,'tow' if left else 'towR',(-.991,.038,d*.385),2.923,.924,'back')
        frame(g,'x',b,4.133,5.291,.961,.887,.593,STEEL,IRON,b=.113,steps=3)
        for k in (-1,1):
            beam(g,add(b,(0,k*.973,2.11)),(-10.426+8.572*k,(-11.821+j*24.548+7.385*k)*s,125.441),.118 if j else .151,TAPE,n=7)
    for k in (-1,1):
        a=(.012,.794*k,13.778)
        b=(2.111*k,(5.713+1.09*k)*s,73.677)
        beam(g,a,b,.149,COVER,n=7)
    hose(g,[(-.105,0,13.753),(-.267,.186*s,15.123),(.24,.383*s,16.923),(.627,.664*s,18.632)],.341,ORANGE,n=8,steps=2)

GAUZE=M((222,219,202),.93,.0,'cord',.973,.145)
ELASTIC=GAUZE._replace(c=(191,181,148),tile='nylon')
def wrap_left(g):
    spread(g,True)
    with g.group(axes=orient((34.684,3.768,4.681),(-.39,-.122,.927))):
        # Compression sleeve and softly overlapping turns of gauze over the cloth.
        ellipse(g,[(-22.473,5.691,5.684),(-22.166,6.261,6.174),(-20.095,6.264,6.141),(-17.271,6.032,5.986),(-14.131,5.642,5.429),(-12.979,5.393,5.176),(-12.669,4.531,4.281)],ELASTIC,n=36,wrinkle=.029,seed=13,warp=.266,bias=17.64,uf=.573)
        for j in range(3):
            c=-20.42+j*2.589
            w=6.606-.273*j
            with g.group(at=(c,0,0),rot=((-3.75,4.61,-2.45)[j],(2.837,-7.413,1.133)[j],j*3.1)):
                ellipse(g,[(-2.141,w-.361,w-.252),(-1.989,w+.012,w-.069),(-1.715,w+.133,w+.017),(-1.512,w+.052,w-.041),(-.874,w-.114,w-.132),(.171,w+.022,w-.136),(1.543,w-.089,w-.193),(1.852,w-.066,w-.156),(1.996,w-.103,w-.201),(2.123,w-.781,w-.746)],GAUZE.tint(1-.046*(2-j)),n=48,wrinkle=.012,seed=4+j,warp=.136,bias=0.,uf=.413)
                for k in (-1,1):
                    ellipse(g,[(1.773*k-.13,w-.18,w-.249),(1.773*k-.06,w+.109-.101*k,w+.011-.101*k),(1.773*k+.012,w+.103-.099*k,w+.006-.099*k),(1.773*k+.061,w-.181,w-.278)],ELASTIC,n=40,wrinkle=.012,seed=4+j,warp=.136,bias=0.,uf=.445)
        with g.group(at=(-17.814,0,0),rot=(8,-2,7)):
            ellipse(g,[(-1.138,6.635,6.629),(-.977,6.867,6.834),(.977,6.806,6.779),(1.069,6.482,6.383)],TAPE,n=36,wrinkle=.013,warp=.115,seed=12,uf=.539)
            box(g,(-.029,-.372,6.907),(2.416,3.398,.467),SEAL,b=.145)
            box(g,(-.013,-.378,7.144),(2.113,3.016,.231),BROWN,b=.102)
            box(g,(.041,-.389,7.281),(.584,2.583,.188),ELASTIC,b=.077)
def wrap_right(g):
    throwing(g)
    tube(g,'z',(0,0,-.441),3.238,.812,10.718,GAUZE,b=.183,n=32,inside=ELASTIC)
    for k in (-1,1):
        for j in range(5):
            r=1.092+j*.458
            tube(g,'z',(0,0,-.441+5.366*k),r,r-.071,.047,ELASTIC.tint(.857),n=32,b=.013)
        tube(g,'z',(0,0,-.441+5.119*k),3.293,2.691,.268,ELASTIC.tint(.967),n=32,b=.084)
    tube(g,'z',(0,0,-.322),3.263,3.147,2.011,TAPE,n=32,b=.041)
MOSS_R=M((97,91,66),.804,.035,'cord',.872,.135)
models={
    'FallL':lambda g:spread(g,True),
    'FallR':lambda g:spread(g,False),
    'ChuteL':lambda g:riser(g,True),
    'ChuteR':lambda g:riser(g,False),
    'ThrowL':lambda g:spread(g,True,True),
    'ThrowR':throwing,
    'ReleaseR':lambda g:throwing(g,True),
    'WrapL':wrap_left,
    'WrapR':wrap_right,
    'MedR':med_hand,
    'PlateL':lambda g:plate_hand(g,True),
    'PlateR':lambda g:plate_hand(g,False),
}
def generate(keys,ao=36):
    for k in keys:
        g=Mesh('Arm'+k);models[k](g)
        d=g.data()
        if ao:bake([d],samples=ao,radius=3.67,strength=.417)
        write(g.name,d);print(g.name,len(d[0]),len(d[1]),flush=True)
def preview_actions():
    for key,parts,center,dist,rot in [
        ('spread',['FallL'],(6,0,-1),48.,(-63,41,0)),
        ('riser',['ChuteL'],(0,0,3.7),74.,(-7,12,0)),
        ('throw',['ThrowR','Frag'],(-.45,0,0),37.,(-9,33,0)),
        ('dress',['MedR','Med'],(0,0,0),49.,(-42,51,0)),
        ('armor',['PlateL','PlateR','Plate'],(-.6,0,0),83.,(-63,13,0))
    ]:
        d=merge([read('Arm'+p) for p in parts])
        product(d,key,target=center,distance=dist,rot=rot,size=(820,517),aa=2)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--ao',type=int,default=48)
    p.add_argument('--preview',action='store_true')
    p.add_argument('keys',nargs='*')
    args=p.parse_args()
    generate(args.keys or models.keys(),args.ao)
    if args.preview:preview_actions()
