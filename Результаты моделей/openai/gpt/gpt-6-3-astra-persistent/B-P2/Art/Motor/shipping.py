"""Five original machine-built distant hulls for the Breakwater shipping lane.
Call this module directly to rebuild the whole fleet, its table and previews.
"""
from marine import *
import struct,sys

GREENTEAL=paint('356062',.66,.15,0,.92)
SAGE=paint('64776b',.72,.13,0,.95)
TEALDECK=paint('64887b',.77,.04,0,.96,'nonskid')
SLATEDECK=paint('56686a',.78,.07,0,.92,'nonskid')
TANNIN=paint('a46d52',.74,.07,0,.84,'rib')
SCOW=paint('8e4533',.73,.09,0,1,'plate')

def pedestal(c,length,color=HEAVE,reversed=False,lift=.0,angle=0,base=575,height=640,rig=True):
    """Fixed cargo crane with a two-sheave tip and a parked hook."""
    with frame(c,Z,angle+(180 if reversed else 0)):
        cylinder(O,Z*base,145,color.uv('plate'),7,118)
        cylinder(Z*(base-30),Z*(base+55),157,CHAR,7)
        with frame((0,0,base)):
            form([(-198,173,165,24,52),(-198,173,165,218,58),(-141,39,86,height,31)],color)
            wall((-53,0,height+18),(198,194,41),color*.94)
            wall((-17,-176,212),(181,136,155),BONE)
            panel((-17,-246,238),X*126,Z*61,PANE,-Y)
            panel((76,-181,237),Y*107,Z*67,PANE,X)
            label((-200,0,126),Y*190,Z*122,'shutter',WHITE)
            hub=V(118,0,125);end=V(length,0,125+length*lift)
            bar(hub,end,135,118,color)
            bar(hub,mix(hub,end,.18),172,172,color*.94)
            bar(end-X*99,end+X*57,146,153,color)
            hook=end-Z*(105+min(430,length*lift*.74+114))
            for s in S:
                line((-87,s*87,height+34),end+Y*s*60+Z*71,9.5,CHAR)
                line(end+Y*s*42,hook,7.3,CHAR)
                if rig:
                    line(hub+Y*s*76+Z*36,mix(hub,end,.36)+Y*s*65+Z*81,31,color)
                    line((-167,s*148,168),(-138,s*87,height),16,color*.77)
                    line((-87,s*89,height-11),(-175,s*163,206),14,color*.78)
                    cylinder(end+Y*73*s,end+Y*89*s,64,CHAR,6)
                    wall((64,s*221,57),(103,121,29),TRIM)
            wall(hook,(93,64,101),CHAR)
            label(hook-Y*34,X*73,Z*79,'caut',WHITE,n=-Y)
            q=end-Z*(125+length*lift)
            if lift<.15:
                for s in S:line(q+Y*s*126-Z*base,end-Z*59,31,color)
                wall(end-Z*73,(132,153,42),color*.71)
            if rig:
                cylinder((-43,-115,height+8),(-43,115,height+8),47,CHAR,6)
                line((-176,0,height+44),(-176,0,height+166),15,TRIM)
                wall((-176,0,height+164),(32,32,31),NAV_L)
def hatch(x,z,length,w,mat,spines=7,height=117):
    wall((x,0,z+height*.48),(length,2*w,height),mat*.79)
    wall((x,0,z+height),(length+31,2*w+24,39),mat)
    for i in range(spines):
        q=x-length*.5+(i+.5)*length/spines
        wall((q,0,z+height+23),(33,2*w-56,24),mat*1.12)
    for s in S:
        panel((x,s*(w+3),z+height*.44),X*length*.93,Z*height*.61,mat.uv('corr')*.82,Y*s)
def parcels(x,y,z,length,w,h,coat):
    # Partly sheeted break-bulk cargo, tied down with straps.
    with frame((x,y,z)):
        wall((0,0,h*.53),(length,2*w,h),TANNIN)
        wall((0,0,h*.83),(length+13,2*w+12,h*.43),coat.uv('tarpaulin'))
        for s in S:
            u=length*s*.27
            wall((u,0,h*.55),(23,2*w+21,h*1.02),CHAR)
            panel((0,(w+1)*s,h*.27),X*length*.96,Z*h*.49,FADE.uv('rib'),Y*s)

def coaster():
    # 88 m coastal general freighter, spare cargo boom parked over timber.
    h=Hull([(-4400,578,375),(-4220,653,375),(-3810,727,375),(-2920,776,375),
        (-1720,790,375),(-440,790,375),(690,790,375),(1750,778,375),
        (2540,712,375),(3160,573,410),(3610,445,521),(3970,287,578),
        (4230,159,621),(4360,62,644),(4400,18,651)],375,506,345)
    h.build(GREENTEAL,SLATEDECK,BONE*.8,boot=CHAR)
    h.curbs(-4400,-2920,64,BONE*.8)
    h.curbs(3160,4400,74,BONE*.8)
    h.deckgear(3780,-4180,750)
    stack=house(-3180,h.z,1118,475,3,736,PILOT,pitch=251,trim=TRIM)
    for i,(cx,ln) in enumerate(((-1328,1470),(323,1340),(2011,1413))):
        hatch(cx,h.z,ln,591,SCOW,4,125)
        for s in S:
            if i==1 and s==1:continue
            y=s*271
            parcels(cx,y,h.z+149,ln-76,244,197+42*i, (BONE,GREY,SAGE)[i] if s<0 else RUST)
            if i in (0,2):
                parcels(cx+110,y,h.z+351+42*i,ln-379,232,153+24*i, FADE if i==0 else SAGE)
        for s in S:
            wall((cx,675*s,h.z+42),(ln+69,38,78),TRIM)
            for x in (cx-ln*.38,cx,cx+ln*.38):
                line((x,660*s,h.z+40),(x,660*s,h.z+359),22,SCOW)
    pedestal((-471,0,h.z),1397,FADE,True,.085,base=552,height=415)
    pedestal((1141,0,h.z),1526,FADE,False,.022,base=611,height=454)
    # Aft storage lockers, stern rail and a short radio post.
    wall((-4122,252,486),(318,217,234),SAGE.uv('corr'))
    wall((-4116,-253,446),(274,216,143),SCOW)
    bar((-4370,-571,431),(-4370,571,431),29,97,TRIM)
    line((-4130,-202,491),(-4130,-202,990),22,TRIM)
    return h,stack

def bulker():
    # 154 m geared handysize carrier with four deep, ribbed hold covers.
    h=Hull([(-7700,865,598),(-7530,971,598),(-7110,1073,598),(-6040,1192,598),
        (-4540,1240,598),(-3090,1240,598),(-1300,1240,598),(550,1240,598),
        (2070,1240,598),(3820,1231,598),(5120,1153,598),(5930,1017,598),
        (6510,831,661),(7030,559,754),(7370,346,816),(7630,102,848),(7700,20,855)],598,784,404,.235,.096,65)
    h.build(paint('514c47',.69,.13,0,.92),SCOW.uv('nonskid'),RUST,boot=CHAR,underline=RUST)
    h.curbs(5930,7700,92,RUST)
    h.curbs(-7700,-7110,74,TRIM)
    h.deckgear(6960,-7480,1038)
    stack=house(-5890,h.z,1567,762,5,1162,SLATE,deck=SAGE,trim=BONE*.88)
    for i,x in enumerate((-3525,-856,1814,4485)):
        hatch(x,h.z,2112,922,SCOW*(.97+.052*(i%2)),11,182)
        for s in S:
            wall((x,s*950,h.z+121),(2071,64,164),RUST)
            for j in S:
                wall((x+j*777,s*972,h.z+149),(344,52,118),HEAVE*.71)
            line((x-1196,1024*s,h.z+34),(x+1196,1024*s,h.z+34),28,TRIM)
    pedestal((-2187,0,h.z),1955,HEAVE,True,.141,base=699,height=787)
    pedestal((487,0,h.z),2092,HEAVE,False,.122,base=739,height=792,angle=-2)
    pedestal((3154,0,h.z),2047,HEAVE,False,.072,base=682,height=791)
    for s in S:
        for x in (-7010,5626):
            wall((x,s*598,h.z+118),(334,391,241),RUST.uv('corr'))
            wall((x,s*598,h.z+244),(354,415,19),HEAVE*.88)
        for x in (-4819,-2180,477,3145,5788):
            wall((x,s*973,h.z+149),(206,152,301),BONE*.89)
            wall((x,s*973,h.z+311),(224,166,43),RUST)
    wall((-7150,0,h.z+124),(701,337,237),RUST)
    bar((-7640,-839,h.z+61),(-7640,839,h.z+61),27,115,BONE)
    return h,stack

def launch(c):
    with frame(c):
        body=[]
        for x,w,z in ((-375,95,14),(-233,118,11),(97,122,16),(256,87,46),(364,14,87)):
            body.append([V(x,0,z),V(x,w,z+64),V(x,w,z+102),V(x,-w,z+102),V(x,-w,z+64)])
        skin(body,lambda i,j: CHAR if j in (1,3) else SAGE,False)
        for s in S:
            pipe([row[2 if s>0 else 3] for row in body],23,BUOY,5)
            wall((-376,63*s,116),(89,64,114),CHAR)
        wall((28,0,151),(193,129,111),TRIM)
        wall((78,0,218),(59,130,52),PANE)
        with frame((-158,0,77)):
            for s in S:
                line((0,79*s,12),(0,79*s,171),14,CHAR)
            line((0,-81,171),(0,81,171),14,CHAR)
        for x in (-202,164):
            for s in S:line((x,96*s,0),(x,0,71),31,TRIM)
def patrol():
    # High endurance 64 m coast patrol cutter. Its flight deck carries a
    # rescue launch and stern winch instead of a helicopter landing spot.
    h=Hull([(-3200,451,296),(-3030,495,296),(-2510,536,296),(-1740,569,296),
        (-1200,580,314),(-466,580,349),(322,580,349),(1213,580,349),
        (1654,546,376),(2010,481,414),(2496,363,451),(2810,224,489),
        (3040,114,511),(3150,47,520),(3200,11,536)],349,334,286,.19,.068,27)
    cladding=paint('c8d0cf',.62,.12,0,.93)
    h.build(paint('8a9ba5',.68,.09,0,.94),SLATEDECK,BONE,boot=SLATE,underline=DARKWATER,patrol=True)
    h.curbs(-3200,-1740,73,MARINE)
    h.curbs(1213,3200,54,cladding*.83)
    for s in S:
        # Painted rescue recognition stripe following the hull plating.
        for a,b,col in ((412,492,SLATE),(528,858,PILOT),(858,895,BONE)):
            strip(h.side(a,s,.06,2.4),h.side(b,s,.06,2.4),h.side(b+259,s,1.,2.4),
                  h.side(a+259,s,1.,2.4),col.uv('weather'),Y*s)
        for x in (-2470,-2120,-1690,-1360):
            p=h.side(x,s,.72,6)
            panel(p,X*132,Z*46,CHAR,Y*s)
    # Cabin runs forward under the high observation bridge.
    form([(-1395,1587,491,318,132),(-1064,1511,469,482,152),(-875,1449,432,630,166)],cladding.uv('plate'),MARINE)
    form([(-891,1288,381,619,154),(-773,1174,361,873,162)],cladding.uv('plate'),SLATEDECK)
    for s in S:
        with frame((0,0,0),axes=(X,Y*s,Z)):
            for x in (-571,-299,18,379,707,917):
                strip(V(x-54,380,712),V(x+54,380,712),V(x+54,371,814),V(x-54,371,814),TINT,Y)
            for x in (-612,175,485,1020):
                strip(V(x-54,487,399),V(x+54,487,399),V(x+54,448,583),V(x-54,448,583),
                      WHITE.uv('hatch'),Y)
            for x in (-112,814):
                wall((x,461,558),(408,98,93),MARINE)
                panel((x,512,558),X*324,Z*67,WHITE.uv('shutter'),Y)
            line((-1065,505,594),(1292,503,594),22,cladding)
            line((-1065,505,467),(1292,503,467),12,cladding)
            for x in (-1019,-461,135,737,1285):
                line((x,503,348),(x,505,592),16,cladding)
            for x in (-1413,-1222):
                cylinder((x,489,488),(x+123,489,488),55,cladding,6)
                wall((x+61,489,392),(83,58,139),MARINE)
            # Deck winches and the engine-room access at the after end.
            strip(V(-1053,49,498),V(-1053,234,498),V(-921,234,602),V(-921,49,602),
                  WHITE.uv('shutter'),-X)
            wall((-1340,103,371),(176,183,104),TRIM)
            for x in (-3063,-2732,-2350,-1948,-1642):
                p=h.top(x)
                line(p-Y*17,p+Z*97-Y*17,13,TRIM)
            for a,b in ((-3063,-2732),(-2732,-2350),(-2350,-1948),(-1948,-1642)):
                line(h.top(a)+Z*97-Y*17,h.top(b)+Z*97-Y*17,15,TRIM)
    gallery((752,0,869),679,384,534,cladding,SLATEDECK,314)
    # Raked sensor tower with an open, elevated radar reflector.
    form([(-215,395,228,864,71),(-263,258,143,1227,53),
          (-269,144,122,1473,51)],MARINE.uv('plate'),cladding)
    for s in S:
        with frame((0,0,0),axes=(X,Y*s,Z)):
            wall((-96,176,1458),(407,211,52),GREY)
            globe((-61,207,1476),91,cladding)
            line((-214,146,1214),(-271,288,1344),27,TRIM)
            line((-271,287,1344),(-271,287,1656),13,CHAR)
            line((636,273,1176),(636,273,1514+s*81),12,CHAR)
            wall((534,217,1221),(115,179,93),cladding)
    wall((-72,0,1492),(257,294,57),STEELGREY)
    cylinder((-72,0,1497),(-72,0,1655),69,TRIM,7)
    with frame((-72,0,1654),Z,32):
        wall(O,(81,431,114),cladding)
        label((42,0,0),-Y*399,Z*76,'scan',WHITE)
    mast((-217,0,1488),674,MARINE,CHAR,True)
    # Twin, slightly separated uptakes immediately behind the bridge.
    for s in S:
        stack=exhaust((-604,s*178,868),117,142,344,MARINE,GREY,127)
    # Foredeck watch mount, bellmouth and two low fairleads.
    with frame((1906,0,390)):
        cylinder((0,0,-41),(0,0,57),159,GREY,10)
        cylinder((0,0,55),(0,0,86),143,CHAR,9)
        form([(-129,146,125,83,41),(-129,146,125,163,41),(-82,64,87,254,36)],cladding)
        cylinder((82,0,161),(279,0,189),34,MARINE,7,24)
        cylinder((274,0,189),(473,0,218),14,CHAR,6,9)
        wall((-41,31,264),(83,76,45),CHAR)
        line((-112,-62,204),(-179,-62,295),9,TRIM)
    for s in S:
        wall((2567,123*s,503),(174,137,94),STEELGREY)
        wall((2630,123*s,567),(58,67,58),CHAR)
    navpost((2885,0,492),424,TRIM)
    # Working stern, with a large rescue launch, service derrick and lockers.
    launch((-2045,273,302))
    with frame((-1473,-242,305)):
        cylinder((0,0,-6),(0,0,314),126,MARINE,7,103)
        cylinder((0,0,289),(0,0,366),122,CHAR,7)
        bar((0,0,338),(-318,0,644),138,132,HEAVE)
        bar((-318,0,644),(-1116,0,462),102,94,HEAVE)
        line((-283.0,0,656),(-286,0,779),24,CHAR)
        line((-281,0,776),(-1099,0,516),11,CHAR)
        line((-1115,0,463),(-1115,0,177),11,CHAR)
        wall((-1115,0,177),(63,46,74),HEAVE)
        line((-195,0,435),(-783,0,534),35,STEELGREY)
        label((0,-130,148),-X*138,Z*134,'caut',WHITE)
    for x in (-2003,-2365):
        wall((x,-267,387),(325,319,183),MARINE.uv('corr'))
        wall((x,-267,479),(344,337,23),GREY)
    for s in S:
        p=V(-2945,418*s,307)
        cylinder(p,p+Z*134,57,MARINE,6)
        line(p+Z*56,p+Z*396,18,TRIM)
        line(p+Z*391,p-X*83+Z*421,31,CHAR)
    wall((-2943,0,359),(210,438,125),TRIM)
    cylinder((-2943,-181,452),(-2943,181,452),102,CHAR,8)
    for s in S:
        cylinder((-2943,s*144,452),(-2943,s*188,452),126,BUOY,8)
    return h,V(stack.x,0,stack.z)

PALETTE=[paint(hexcode,.69,.1,0,.92) for hexcode in (
    'b96343','9f4d36','b65b44','a7482f','bc663d','ba794a','854d42','a08b69',
    'b69e68','546e79','487889','648b99','364f64','435966','9dafaa','ddd9bd',
    '4f786f','386e65','6f8566','566c66','c1c3b9','c3b6a2','b57645','8e5648')]
def box_bays(a,z,manifest):
    # A cargo cell is an occupied slot. Cull faces hidden against the next
    # slot. Leave a narrow shaded strip between adjacent longitudinal bays.
    dx=1249;dy=246;dz=273
    loads={};tints={}
    for i,(across,height,step) in enumerate(manifest):
        half=across//2
        x=a+(i+.5)*dx
        wall((x,0,z+61),(dx-14,across*dy+51,124),SCOW*.75)
        for j in range(-half,half+1):
            floor=height-(1 if abs(j)>=half-1 and step else 0)
            if j in (-half,half) and rnd()<.56:floor-=1
            if abs(j)<=2 and step==2:floor+=1
            loads[i,j]=floor
            for k in range(floor):
                colour=random.choice(PALETTE)
                if (i,j-1,k) in tints and rnd()<.46:colour=tints[i,j-1,k]
                if (i,j,k-1) in tints and rnd()<.31:colour=tints[i,j,k-1]
                tints[i,j,k]=colour*rnd(.89,1.08)
    for (i,j),levels in loads.items():
        x=a+(i+.5)*dx
        y=j*dy
        base=z+121
        p=V(x,y,base)
        width=dx-30
        panel(p+Z*levels*dz,Y*dy,X*width,tints[i,j,levels-1].uv('rib')*1.12,Z)
        for sign in S:
            dy_height=loads.get((i,j+sign),0)
            for k in range(dy_height,levels):
                m=tints[i,j,k]
                u=p+Z*(k+.5)*dz+Y*sign*dy*.5
                for piece in S:
                    panel(u+X*(width*.25*piece),X*width*.5,Z*dz,m.uv('corr'),
                          Y*sign,tone=(.77,.76,1.03,1.))
                # Occasional contrasting ownership panels survive magnification.
                if (i*7+j*3+k*5)%4==0:
                    panel(u+X*(322*sign)+Y*3*sign+Z*23,X*216,Z*76,BONE.uv('stow'),Y*sign)
            dx_height=min(levels,loads.get((i+sign,j),0))
            u=p+X*(width*.5*sign)
            if dx_height:
                panel(u+Z*(dx_height*dz*.5),Y*dy,Z*dx_height*dz,CHAR,X*sign)
            for k in range(dx_height,levels):
                v=u+Z*((k+.5)*dz)
                m=tints[i,j,k]
                panel(v,Y*dy,Z*dz,m.uv('rib')*1.09,X*sign,tone=(.79,.78,.99,1.))
def boxship():
    # 247 m cellular container ship with a stepped forward load plan.
    h=Hull([(-12350,1151,946),(-11920,1280,946),(-11043,1483,946),
        (-9430,1683,946),(-7870,1758,946),(-6130,1760,946),(-4280,1760,946),
        (-2230,1760,946),(-452,1760,946),(1300,1760,946),(3260,1760,946),
        (4970,1741,946),(6620,1670,946),(7700,1554,946),(8740,1371,946),
        (9390,1221,985),(10250,992,1064),(11020,738,1143),(11770,428,1214),
        (12160,165,1244),(12350,27,1256)],946,1177,785,.275,.127,117)
    blue=paint('324957',.63,.19,0,.92)
    h.build(blue,SCOW.uv('nonskid'),RUST,boot=CHAR,underline=PILOT*.88)
    h.curbs(9390,12350,84,RUST)
    h.deckgear(11130,-12122,1643)
    for s in S:
        # Painted fleet emblem cut from two offset chevrons.
        with frame((-1162,s*1767,557),axes=(X,Y*s,Z)):
            for shift,colour in ((-434,HEAVE),(23,BONE)):
                a=V(shift-214,0,243);b=V(shift+78,0,243)
                c=V(shift+491,0,11);d=V(shift+221,0,11)
                quad(a,b,c,d,colour.uv('plate'),Y)
                quad(d,c,b-Z*467,a-Z*467,colour.uv('plate'),Y)
        for x in (-8950,9170):
            wall((x,s*934,h.z+142),(467,211,334),RUST.uv('corr'))
            wall((x,s*934,h.z+312),(501,248,37),BONE*.82)
    stack=house(-7696,h.z,1640,977,8,1663,PILOT,pitch=274,trim=BONE*.84,
                detail=False,wallmat=paint('e1ded1',.64,.1,0,.9))
    for s in S:
        # Liferaft davits and the elevator trunk behind the signal deck.
        with frame((-8270,969*s,h.z),axes=(X,Y*s,Z)):
            wall((0,0,1086),(247,298,2184),BONE.uv('plate')*.92)
            for floor in range(8):
                panel((0,151,floor*274+135),X*122,Z*112,PANE,Y)
            wall((0,0,2212),(266,321,58),GREY)
            wall((341,-328,2315),(372,401,239),TRIM)
            panel((341,-124,2315),X*314,Z*174,WHITE.uv('shutter'),Y)
            line((344,-338,2371),(344,-338,2564),46,CHAR)
            line((921,-119,1910),(1088,564,2189),53,TRIM)
            wall((1039,602,2253),(281,126,126),BONE)
            for x in (-527,-382,-237):
                cylinder((x,222,107),(x,459,107),67,TRIM,6)
            wall((-397,339,52),(521,302,103),HEAVE*.65)
            for floor in range(3,8):
                base=274*floor
                bar((164,109,base),(403,109,base+274),131,49,BONE)
                wall((311,84,base),(353,189,29),TRIM)
    box_bays(-12048,h.z,[(9,3,1),(11,5,1)])
    box_bays(-6257,h.z,[(13,6,0),(13,6,1),(13,6,1),(13,5,1),
                         (13,6,1),(13,6,2),(13,6,0),(13,5,1),(13,5,1),
                         (13,5,0),(11,4,1),(9,4,1)])
    wall((9330,0,1108),(782,821,283),RUST.uv('plate'))
    wall((9330,0,1263),(826,854,43),SCOW)
    wall((9512,0,1331),(389,538,139),TRIM)
    for s in S:
        wall((9423,s*486,1219),(203,141,468),BONE)
        line((9423,s*486,1454),(9423,s*486,1718),36,CHAR)
        wall((9423,s*486,1752),(71,72,81),RUST)
    return h,stack

def hose_davit(c,a,mat):
    with frame(c,Z,a):
        cylinder((0,0,-12),(0,0,637),113,mat,7,92)
        cylinder((0,0,594),(0,0,699),132,CHAR,7)
        wall((-41,0,753),(264,227,152),mat)
        wall((-41,0,861),(168,189,86),TRIM)
        bar((0,0,717),(1357,0,964),84,92,mat)
        line((0,0,414),(847,0,853),47,PIPE)
        line((-42,0,896),(-39,0,1088),52,mat)
        line((-39,0,1082),(1329,0,1009),9,CHAR)
        line((1343,0,976),(1343,0,666),11,CHAR)
        wall((1343,0,686),(76,73,71),HEAVE)
        cylinder((1346,-57,955),(1346,57,955),66,CHAR,6)
        wall((0,0,1094),(37,38,51),LIT)
def pipe_run(a,b,y,z,width,mat):
    pipe([(a,y,-12),(a,y,z-55),(a+63,y,z),(b-59,y,z),(b,y,z-64),(b,y,-12)],
         width*.5,mat,5)
def manifold(c):
    # Flanged loading lines emerge from a drip tray under the working crane.
    with frame(c):
        wall((0,99,57),(818,802,119),SAGE)
        wall((0,384,146),(889,131,102),PILOT)
        wall((0,-144,198),(873,96,183),MARINE)
        for i in range(-2,3):
            x=i*157
            cylinder((x,-101,256),(x,436,256),51,PIPE,6)
            cylinder((x,412,256),(x,483,256),69,CHAR,6)
            cylinder((x,480,256),(x,505,256),61,HEAVE,5)
            line((x,128,298),(x,128,379),27,STEELGREY)
            wall((x,128,394),(89,73,43),PILOT)
def tanker():
    # 184 m laden products carrier with twin hose derricks and raised gangway.
    h=Hull([(-9200,1007,476),(-8988,1154,476),(-8590,1263,476),(-7650,1378,476),
        (-6110,1463,476),(-4744,1475,476),(-2670,1475,476),(-1050,1475,476),
        (1040,1475,476),(3150,1475,476),(4815,1475,476),(5930,1452,476),
        (6620,1408,476),(7305,1277,476),(7820,1123,639),(8190,936,736),
        (8674,657,774),(8990,376,791),(9151,143,797),(9200,24,803)],476,1107,386,.25,.115,33)
    tank_green=paint('356457',.71,.12,0,.94)
    h.build(paint('ac503a',.67,.11,0,.97),TEALDECK,FADE,boot=None,underline=CHAR)
    h.curbs(-9200,-8590,118,BONE*.83)
    h.curbs(7305,9200,92,BONE*.89)
    h.deckgear(8602,-8977,1122,TRIM)
    # A full-beam upper working platform wraps around the narrower stack.
    wall((-7113,0,614),(2587,2254,284),tank_green.uv('plate'))
    wall((-7113,0,751),(2594,2295,33),TRIM)
    for s in S:
        for x in (-8015,-7495,-6929,-6373,-6046):
            panel((x,s*1134,616),X*237,Z*157,WHITE.uv('shutter'),s*Y)
    stack=house(-6872,758,1592,874,5,1319,tank_green,deck=SAGE,trim=TRIM,detail=False)
    for s in S:
        for x in (-8052,-7537):
            wall((x,s*668,932),(377,431,378),TRIM.uv('corr'))
            wall((x,s*668,1132),(392,452,42),PILOT)
        line((-8078,s*936,756),(-8078,s*936,1842),21,BONE)
        bar((-8076,s*936,1833),(-7355,s*936,1833),41,33,BONE)
        line((-8078,s*936,1571),(-7740,s*936,1833),31,BONE)
        wall((-8962,s*331,569),(321,504,198),SAGE.uv('plate'))
        cylinder((-8962,s*148,684),(-8962,s*516,684),99,PIPE,7)
        for y in (172,488):
            cylinder((-8962,s*(y-21),684),(-8962,s*(y+21),684),113,CHAR,6)
        wall((-7430,681*s,2204),(292,335,253),BONE.uv('plate'))
        globe((-7430,681*s,2322),88)
    with frame((0,0,h.z)):
        # Centerline circulation and cargo trunks.
        for i,y in enumerate((-384,-243,-107,43,189,318)):
            pipe_run(-5400+i*116,6805-i*112,y,(143,125,157,113,139,112)[i],92,
                     (PIPE,TRIM,HEAVE,PIPE,PIPE,TRIM)[i])
        wall((644,0,288),(12608,237,53),STEELGREY.uv('grate'))
        for s in S:
            line((-5659,116*s,406),(6940,116*s,406),15,TRIM)
            for x in range(-5599,6872,591):
                line((x,s*97,12),(x,s*97,401),26,TRIM)
            bar((-5809,s*129,187),(-5416,s*129,298),78,46,STEELGREY)
            for x in (-5377,-1603,2270,6112):
                wall((x,1193*s,86),(211,166,178),TRIM)
                wall((x,1193*s,182),(229,175,48),SAGE)
            for x in (-4415,-2530,2960,5224):
                y=871*s
                cylinder((x,y,-1),(x,y,111),178,tank_green,8)
                cylinder((x,y,101),(x,y,155),141,TRIM,8)
                wall((x,y,176),(119,162,63),RUST)
                line((x,y,149),(x,127*s,149),59,PIPE)
                line((x-316,1024*s,-12),(x-316,1024*s,349),52,TRIM)
                wall((x-316,1024*s,337),(107,92,77),RUST)
                for d in (-333,23):
                    wall((x+d,s*495,53),(217,133,117),SAGE)
            with frame((296,893*s,0),axes=(X,Y*s,Z)):manifold(O)
        hose_davit((-1332,756,0),179,BONE)
        hose_davit((1644,-756,0),-2,BONE)
        wall((6835,0,115),(778,1339,231),tank_green.uv('plate'))
        wall((6835,0,237),(808,1368,37),BONE)
        # Tall vent riser adjacent to the forecastle and lookout access.
        cylinder((6712,0,257),(6712,0,1385),65,SLATE,7,55)
        cylinder((6712,0,1356),(6712,0,1464),77,CHAR,7)
        for s in S:
            line((6455,365*s,255),(6712,0,1177),12,CHAR)
            wall((6868,s*537,277),(284,133,103),TRIM)
        bar((6522,83,918),(6522,83,1444),24,32,BONE)
        bar((6522,83,987),(6712,0,987),16,21,BONE)
        bar((6522,83,1331),(6712,0,1331),16,21,BONE)
    return h,stack

BUILDERS={'Coaster':coaster,'Bulk':bulker,'Patrol':patrol,'Boxship':boxship,'Tanker':tanker}
def inspect(tag,h):
    from look import view
    m=begin('ShippingSurface')
    panel(O,X*1300000,Y*1300000,paint('405f68',.72,.03),Z)
    sheet=WORK/'water.bwm'
    m.save(sheet)
    items=[tag,(sheet,O)]
    size=h.x*2
    top=h.z+1220
    args=dict(atlas='MotFleet',samples=2,bg=(.52,.62,.73),exposure=1.02)
    view('ship'+tag.lower(),items,(size*.72,size*.89,size*.31+top),(size*.066,0,top*.63),51,
         size=(1216,580),dir=(.69,.95,.74),**args)
    view('lane'+tag.lower(),items,(-size*.25,-size*4.5,top*1.12),(0,0,top*.66),14,
         size=(1376,459),dir=(-.6,-.71,.89),**args)
    view('astern'+tag.lower(),items,(-size*.96,-size*.57,size*.44+top),(-size*.155,0,top*.59),55,
         size=(1124,684),dir=(-.72,-.75,.78),**args)
def build(targets):
    for tag in targets or BUILDERS:
        m=begin(tag,271+list(BUILDERS).index(tag))
        h,p=BUILDERS[tag]()
        assert 2000<=len(m.i)//3<=6000,(tag,len(m.i)//3)
        if 'look' not in sys.argv:save(22,366.,.53)
        print(tag,h.x*2,h.y*2,h.wake,h.bow,p,max(struct.unpack_from('<f',v,8)[0] for v in m.v))
        if 'save' not in sys.argv:inspect(tag,h)
if __name__=='__main__':build([arg for arg in sys.argv[1:] if arg not in ('look','save')])
