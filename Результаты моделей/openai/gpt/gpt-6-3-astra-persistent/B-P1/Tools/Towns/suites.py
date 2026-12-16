"""Miraluz salons, upper guest suites and shaded roof gardens."""
from gardens import *
from hotel import LEVELS
from common import ceiling_fan,slatted_vent
from roofs import rooftop_hvac,vane


def salon(g,s):
    z=FLOOR
    # Ground floor lounges open to both the beach entrance and the garden.
    banquette(g,(-2.914,14.31,z),-90,3.669,MINT if s<0 else BISCUIT)
    banquette(g,(2.846,18.447,z),90,3.656,COBALT)
    for x,y in ((-3.816,15.731),(-1.986,15.731),(3.13,17.274)):
        pedestal(g,(x,y,z),.379,.524)
    for x,y in ((-1.719,17.773),(4.482,16.788),(-5.136,15.318)):
        ottoman(g,(x,y,z),RED_FABRIC if x<0 else MINT)
    if g.mid:
        urn(g,(-6.631,16.986,z),83 if s<0 else 178,1.533,.41)
        for t in BOTH:
            ceiling_fan(g,(3.118*t,16.224,z+3.951))
        # A compact library and a display of travel maps.
        p=(6.967,16.216,z)
        with g.frame(p,yaw=32):
            g.box((0,0,.842),(.673,2.139,1.694),MARQUETRY,.043,solid=True)
            g.sign(-.349,0,.866,1.967,1.478,WALNUT)
            for i in range(3):
                g.box((-.382,0,.189+.459*i),(.163,1.959,.044),JASMINE)
                if g.near:
                    for k in range(13):
                        y=(k-6)*.136
                        height=.187+.203*noise(i,k,s)
                        col=(SAGE,RED_FABRIC,JASMINE,BISCUIT,PATINA)[(k+i)%5]
                        g.box((-.386,y,.217+height*.5+.459*i),(.122,.116,height),col)
                        if k%2==0:
                            g.sign(-.449,y,.286+.459*i,.113,.031,GOLD)
            g.box((-.061,0,1.694),(.819,2.237,.081),SALT,.018)


def suite(g,k,s):
    """Two connected rooms on each side of the guest galleries."""
    z=LEVELS[k]
    for t in BOTH:
        x=t*3.614
        throw=MINT if t*s<0 else RED_FABRIC
        bed(g,(x,14.867,z),-90,TOWEL,throw)
        if not g.mid:
            continue
        for sign in BOTH:
            px=x+1.529*sign
            g.box((px,13.971,z+.304),(.681,.742,.613),WALNUT,.031,solid=True)
            g.box((px,13.971,z+.631),(.692,.76,.063),MARBLE,.014)
            if g.near:
                for j in range(2):
                    g.box((px,14.341,z+.172+.252*j),(.581,.047,.208),IPE,.009)
                    g.box((px,14.378,z+.191+.252*j),(.117,.033,.031),GOLD,.008)
                g.cyl((px,14.018,z+.664),(px,14.018,z+.947),.038,GOLD,8)
                g.cyl((px,14.018,z+.906),(px,14.018,z+1.213),.152,PALE_GLOW,10,.126)
        ceiling_fan(g,(x,15.371,z+3.946))
        if g.near:
            for j in (-1,1):
                g.face((x+j*1.173,15.061,z+.012),(.38,0,0),(0,1.873,0),BISCUIT,Z)
            # A carry-on waiting for collection at the foot of the bed.
            if t*s<0:
                case(g,(x+.312,16.535,z+.006),44+k*11,HIDE)
        if t==s:
            ottoman(g,(x-.221,17.406,z),MINT)
        else:
            pedestal(g,(x-.119,17.476,z),.318,.584)
        # One shirt cupboard per bay, inboard of the curved window wall.
        with g.frame((6.848*t,15.261,z),yaw=0 if t>0 else 180):
            g.box((0,0,1.031),(.589,1.048,2.077),IPE,.028,solid=True)
            if g.near:
                g.box((0,0,2.078),(.678,1.148,.079),MARQUETRY,.013)
                for j in BOTH:
                    g.sign(-.302,j*.254,1.106,.478,1.76,WALNUT)
                    for i in range(14):
                        g.box((-.304,j*.256,.343+i*.117),(.063,.415,.088),IPE)
                    g.box((-.352,j*.073,.924),(.077,.031,.286),GOLD,.009)
    if g.mid:
        hanging_lamp(g,(0,14.466,z+3.954),.586,.997)


def suite_art(g,k,s):
    """Pictures belong to the independently breakable wall carrying them."""
    if not g.mid:
        return
    z=LEVELS[k]
    with g.frame((0,13.572,z+2.271),yaw=-90):
        for t in BOTH:
            wall_picture(g,0,3.549*t,0,2.361 if k else 2.933,1.196 if k else 1.642,k+t+s)
        if not k:
            fluted(g,(0,0,-.413),2.743,3.34,.101,SUNWOOD,.141)
            g.sign(-.098,0,.034,1.471,1.571,DEEP_BLUE)
            shell_mark(g,-.101,0,.043,1.166,GOLD)


def promenade(g):
    """Balcony furniture stays at the sides of the through route."""
    z=LEVELS[1]
    if g.mid:
        for x,y,seed in ((-8.781,4.619,517),(7.941,-4.119,488)):
            urn(g,(x,y,z),seed,1.488,.364)
        case(g,(-8.144,3.012,z+.017),-31,SAGE)


def sky_lounge(g):
    z=LEVELS[2]
    banquette(g,(1.242,5.364,z),90,3.284,MINT)
    banquette(g,(1.488,-5.491,z),-90,3.737,BISCUIT)
    for x,y in ((.918,-4.196),(1.134,4.159)):
        pedestal(g,(x,y,z))
    for x,y,m in ((4.573,4.812,RED_FABRIC),(-3.946,-5.371,MINT),(4.436,-4.964,COBALT)):
        ottoman(g,(x,y,z),m)
    if g.mid:
        urn(g,(-4.726,4.813,z),39,1.411,.347)
        for x in (-5.172,4.865):
            for s in BOTH:
                hanging_lamp(g,(x,2.941*s,z+3.954),.824,.962)


def roof_core(g):
    z=LEVELS[3]
    for s in BOTH:
        planter(g,(-.753,5.299*s,z),90*s,4.382,137+s*53,.827,.946)
        rooftop_hvac(g,(5.349,s*3.653,z),SALT)
        if g.mid:
            g.box((5.332,s*2.169,z+.396),(1.193,.579,.746),DARK,.019)
            g.box((5.327,s*2.166,z+.777),(1.227,.633,.041),IRON)
            g.cyl((5.339,s*2.119,z+.833),(5.338,s*2.134,z+1.44),.063,DARK,8)
        if g.near:
            with g.frame((5.349,s*3.653,z),yaw=90):
                for i in range(4):
                    g.box(((i-1.5)*.212,0,.994),(.022,1.536,.033),ZINC)
    if g.mid:
        vane(g,(5.349,2.061,z+.774),1.713)
        # Warm practical markers at the two turns near the beacon court.
        for s in BOTH:
            g.box((-7.199,s*4.344,z+.549),(.397,.493,1.121),COTTA,.044)
            cylinder(g,-7.199,s*4.344,z+1.086,z+1.317,.193,PALE_GLOW,9)
            cylinder(g,-7.199,s*4.344,z+1.301,z+1.374,.223,BRASS,9)


def roof_garden(g,s):
    z=LEVELS[3]
    pergola(g,(0,15.099,z),7.548,4.937,2.873,9 if s>0 else 4,True)
    lounge(g,(-1.842,14.283,z),-9,MINT)
    lounge(g,(-1.924,16.293,z),8,BEACH)
    banquette(g,(3.042,15.344,z),0,3.291,COBALT)
    pedestal(g,(-1.529,15.322,z),.319,.404)
    if g.mid:
        urn(g,(4.271,13.038,z),118+s,1.681,.473)
        urn(g,(-4.426,16.952,z),213+s,1.791,.446)
        hanging_lamp(g,(-1.109,15.151,z+2.581),.617,1.333)
        hanging_lamp(g,(1.169,15.147,z+2.538),.491,1.216)
    planter(g,(-8.468,9.862,z),0,3.774,74+s*43,.889,1.064)
    planter(g,(7.234,15.416,z),0,3.261,88+s*36,.678,.917)
    if g.near:
        # Painted floor border marking the shaded terrace.
        for i in range(19):
            u=(i-9)*.376
            g.face((u,12.338,z+.017),(.363,0,0),(0,.164,0),ROSE if i%2 else MARBLE,Z)
            g.face((u,17.805,z+.017),(.358,0,0),(0,.118,0),SOAPSTONE,Z)
