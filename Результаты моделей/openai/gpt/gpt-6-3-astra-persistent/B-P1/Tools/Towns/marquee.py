"""Miraluz. The seafront portico, two-storey entrance and rooftop beacon."""
from deco import *
from hotel import LEVELS,CENTRE


def main_portico(g):
    # Tapered bands of cream and coral sweep around the projection.
    rounded(g,-12.811,-9.991,-5.362,5.362,3.384,4.329,1.243,SHELL,9,True)
    rounded(g,-12.638,-10.397,-5.214,5.214,3.249,3.408,.951,COTTA,7)
    if g.mid:
        rounded(g,-12.92,-10.162,-5.461,5.461,3.441,3.534,1.262,BRASS,9)
        rounded(g,-12.891,-10.438,-5.435,5.435,4.181,4.267,1.173,LOTUS,9)
        rounded(g,-12.816,-10.353,-5.376,5.376,4.315,4.431,1.097,SALT,8)
        rounded(g,-12.479,-10.291,-4.951,4.951,3.212,3.274,.959,MARQUETRY,8)
        if g.near:
            for k in range(26):
                y=(k-12.5)*.303
                g.face((-11.544,y,3.205),(1.777,0,0),(0,.021,0),GOLD,NZ)
            for s in BOTH:
                for i in range(6):
                    x=-10.784-.979*(i%2)
                    y=s*(.812+1.197*(i//2))
                    g.cyl((x,y,3.205),(x,y,3.146),.174,GOLD,12)
                    g.cyl((x,y,3.151),(x,y,3.127),.118,PALE_GLOW,12)
    g.sign(-12.818,0,3.864,7.94,.633,DEEP_BLUE)
    text(g,-12.842,0,3.858,'HOTEL',.432,GOLD_GLOW,1.255,5.361,1.172)
    for s in BOTH:
        with mirror(g,s):
            # Fluted fins form the gateway but leave almost six metres clear.
            rounded(g,-12.291,-11.407,3.703,4.354,-.31,3.331,.278,SALT,6,True)
            if g.mid:
                rounded(g,-12.369,-11.318,3.611,4.453,-.08,.626,.298,LOUVRE,5)
                for k in (-1,0,1):
                    g.box((-12.297,4.031+.138*k,1.978),(.069,.052,2.677),GOLD)
                sconce(g,(-12.341,4.032,2.031),.993)
                shell_mark(g,-12.859,2.109,3.882,.484,GOLD_GLOW)
                for i in range(3):
                    g.sign(-12.847,3.137,3.974-.106*i,1.174+.221*i,.045,GOLD)
            g.box((-10.456,5.694,2.114),(.588,.769,4.173),COTTA,.067,solid=True)
            if g.near:
                for k in range(4):
                    g.box((-10.761,5.394+.199*k,2.163),(.177,.083,3.743),SHELL,.019)
                g.box((-10.864,5.693,1.307),(.019,.824,.502),MARQUETRY)
                shell_mark(g,-10.879,5.696,1.316,.391,GOLD)


def split_entry(g,location,yaw=0,front=True):
    with g.frame(location,yaw=yaw):
        door=2.842 if front else 2.393
        for s in BOTH:
            with mirror(g,s):
                stepped_glass(g,line((0,door),(0,6.273)),FLOOR,3.948,WINDOW,True,True)
                g.box((.013,door,2.109),(.336,.277,3.881),DEEP_BLUE,.026,solid=True)
                if g.mid:
                    g.box((-.152,door,2.022),(.117,.181,3.671),BRASS,.014)
                    # Brass framed doors have been folded back against the jambs.
                    with g.frame((.773,door-.168,.183),yaw=-90):
                        g.box((0,0,1.259),(.083,1.486,2.525),DARK_GLASS,.021,solid=True)
                        for t in BOTH:
                            g.box((0,t*.73,1.266),(.133,.078,2.583),GOLD)
                            g.box((0,0,1.274+1.212*t),(.133,1.377,.103),GOLD)
                        if g.near:
                            g.box((0,0,.319),(.112,1.404,.371),MARQUETRY,.014)
                            for t in BOTH:
                                g.cyl((t*.118,-.544,.789),(t*.118,-.544,1.419),.031,GOLD,8)
                                for z in (.841,1.366):
                                    g.cyl((0,-.544,z),(t*.123,-.544,z),.023,BRASS,6)
                            g.sign(-.051,0,1.268,.816,.047,BRASS)
                            shell_mark(g,-.055,0,1.639,.368,GOLD)
        g.box((.021,0,3.481),(.289,door*2,1.296),SHELL,.039,solid=True)
        if g.mid:
            fanlight(g,(-.136,0,3.367),door*1.942,.848)
            with g.frame((.196,0,3.41),yaw=180):
                fanlight(g,(0,0,0),door*1.942,.921)
    # Cover all four sides of the masonry where the upper doorway turns out.
    if not front:
        return
    for s in BOTH:
        with mirror(g,s):
            pillar(g,-9.577,3.716,LEVELS[1],LEVELS[2]-.447,.261,True)
            stepped_glass(g,line((-9.468,3.711),(-9.468,6.254)),LEVELS[1],3.951,WINDOW)
            if g.mid:
                hanging_lamp(g,(-9.671,2.224,8.498),1.121,1.313)
    arch_spandrel(g,-9.79,-9.334,0,7.223,8.554,3.571,MILK)
    fanlight(g,(-9.812,0,8.407),2.537,.231)


def rear_gate(g):
    split_entry(g,(9.599,0,0),180,False)
    with g.frame((9.64,0,0),yaw=180):
        g.box((-.486,0,3.762),(1.866,7.713,.459),SALT,.116,solid=True)
        if g.mid:
            g.sign(-1.424,0,3.748,7.14,.323,LOUVRE)
            text(g,-1.429,0,3.749,'MIRALUZ',.196,GOLD_GLOW,1.322,4.134,1.047)
        for s in BOTH:
            with mirror(g,s):
                g.box((-.949,3.491,1.627),(.329,.404,4.164),COTTA,.033,solid=True)
                if g.mid:
                    g.box((-1.117,3.499,1.611),(.097,.284,3.512),BRASS,.014)
                    sconce(g,(-1.176,3.496,2.219))
                stepped_glass(g,line((.912,2.213),(.912,6.244)),LEVELS[1],3.962,DARK_GLASS)
                g.box((.871,2.227,6.562),(.433,.373,4.037),LOTUS,.039,solid=True)
        arch_spandrel(g,.729,1.136,0,7.014,8.532,2.077,SHELL)


def nameplate(g):
    # Letters sit on a flanked band, spaced to read across the inlet.
    z=11.814
    rounded(g,-10.836,-9.477,-5.947,5.947,10.578,13.01,.5,SHELL,7,True)
    g.box((-10.85,0,z),(.124,10.734,2.049),DEEP_BLUE,.041)
    hotel_name(g,-10.932,0,z+.086,1.386)
    for s in BOTH:
        with mirror(g,s):
            g.box((-10.723,5.454,11.799),(.373,.396,2.323),COTTA,.063)
            for i in range(3):
                w=1.924-.287*i
                g.box((-10.628,5.863+w*.5,12.137-i*.341),(.339,w,.131),SHELL,.045)
            g.box((-10.813,5.582,11.861),(.219,.086,2.479),BRASS,.024)
            if g.mid:
                g.box((-10.932,5.592,11.775),(.042,.046,2.117),GOLD_GLOW)
                g.sign(-10.925,2.699,10.917,5.269,.054,GOLD)
    if g.near:
        for i in range(7):
            y=(i-3)*1.487
            g.cyl((-10.917,y,10.858),(-11.107,y,10.758),.031,BRASS,6)
            g.cyl((-11.125,y,10.753),(-11.088,y,10.847),.089,INK,9,.123)
            g.cyl((-11.088,y,10.846),(-11.078,y,10.881),.102,PALE_GLOW,9)


def beacon(g):
    z=LEVELS[3]
    # The taper is built from actual overlapping fins, a glazed beacon drum
    # and a brass crest. The stepped silhouette reads from sea and from above.
    profile=rounded(g,-9.626,-4.512,-3.457,3.457,z-.173,16.254,.847,SHELL,8,True)
    rounded(g,-9.302,-4.796,-2.841,2.841,16.215,17.716,.757,COTTA,8,True)
    rounded(g,-8.77,-5.113,-2.072,2.072,17.697,18.792,.819,MILK,7,True)
    rounded(g,-8.336,-5.623,-1.576,1.576,18.782,19.438,.663,DARK_GLASS,7,True)
    rounded(g,-8.522,-5.434,-1.734,1.734,19.397,19.641,.682,SHELL,7)
    # Tall cream streamline ribs thin towards the outer shoulders.
    for i in range(-3,4):
        x=-9.901+abs(i)*.041
        top=20.604-abs(i)*.662
        y=i*.423
        mat=SHELL if i%2 else MILK
        rounded(g,x,-6.587,y-.148,y+.148,16.849,top,.111,mat,4)
        if g.mid:
            g.box((x-.013,y,.5*(top+17.117)),(.062,.066,top-17.132),GOLD)
    for s in BOTH:
        with mirror(g,s):
            y=2.677
            g.box((-9.963,y,14.861),(.742,.383,4.664),LOTUS,.121,solid=True)
            for i in range(3):
                g.box((-10.334,y-.133+i*.136,15.147),(.171,.068,3.794-.144*i),SHELL,.017)
            g.box((-9.852,3.683,14.029),(.574,1.184,2.854),SALT,.084,solid=True)
            g.box((-10.138,3.697,14.204),(.143,1.042,2.682),COTTA,.039)
            if g.mid:
                for i in range(3):
                    g.box((-10.221,3.687,14.212+.271*i),(.106,1.376,.116),SHELL,.027)
                # Tall slit windows and caps beside the rooftop access door.
                for i in range(3):
                    g.box((-6.077-.839*i,3.448,14.897),(.564,.128,1.909),WINDOW)
                    g.box((-6.077-.839*i,3.524,15.166),(.611,.082,.046),GOLD)
                with g.frame((-5.041,2.332,13.638),yaw=180):
                    fluted(g,(-.501,0,1.166),.789,2.464,.093,IPE,.109)
                    sconce(g,(-.576,0,1.603))
    # Raised illuminated fan-shell within a series of bronze sun rings.
    g.box((-9.742,0,15.135),(.316,4.941,4.377),DEEP_BLUE,.163,solid=True)
    cylinder(g,-7.12,0,19.558,20.291,.229,BRASS,11)
    cylinder(g,-7.12,0,20.271,20.539,.254,CORAL_GLOW,11)
    with g.frame((-9.923,0,15.391),pitch=90):
        annulus(g,0,0,.021,1.608,1.794,BRASS,48 if g.mid else 18)
        if g.mid:
            annulus(g,0,0,.024,1.437,1.491,GOLD_GLOW,54)
            annulus(g,0,0,.025,1.878,1.917,GOLD,54)
    # The inset faces towards the beach at local -X.
    shell_mark(g,-9.972,0,15.364,1.872,GOLD_GLOW)
    with g.frame((-4.511,0,z),yaw=180):
        g.box((-.024,0,1.189),(.107,2.488,2.557),DEEP_BLUE,.046)
        for s in BOTH:
            g.box((-.079,s*.553,1.185),(.074,1.052,2.331),WALNUT,.022)
        if g.mid:
            for s in BOTH:
                g.cyl((-.179,s*.163,.76),(-.179,s*.163,1.378),.029,GOLD,7)
            g.sign(-.125,0,1.833,1.228,.363,BRASS)
            text(g,-.129,0,1.829,'STAFF',.174,NIGHT,1.167)
    if g.mid:
        ribbon(g,profile,16.084,16.244,-.073,.144,SALT)
        ribbon(g,profile,15.987,16.031,-.066,.084,BRASS)


def crown(g):
    z=LEVELS[2]
    for s in BOTH:
        with mirror(g,s):
            stepped_glass(g,line((-8.731,2.417),(-8.731,6.254)),z,3.956,WINDOW)
            stepped_glass(g,line((8.689,6.253),(8.689,2.271)),z,3.958,WINDOW)
            g.box((-8.994,2.531,10.981),(.468,.436,4.11),SHELL,.036,solid=True)
            g.box((8.644,2.294,10.971),(.468,.477,4.092),SHELL,.071,solid=True)
            # Outboard brackets hold the suspended sign above the viewing deck.
            g.beam((-8.951,5.261,12.618),(-10.504,5.261,12.718),.266,.244,COTTA,.038)
            g.beam((-8.943,5.261,11.117),(-10.379,5.261,12.717),.193,.202,BRASS,.011)
    arch_spandrel(g,-9.137,-8.779,0,11.274,12.977,2.433,SALT)
    arch_spandrel(g,8.388,8.856,0,11.424,12.977,2.291,SHELL)
    with g.frame((0,0,.342)):
        nameplate(g)
    beacon(g)


def front(g):
    g.part('entry','wall')
    main_portico(g)
    split_entry(g,(-10.323,0,0))
    g.part('rear','wall')
    rear_gate(g)
    g.part('crown','wall')
    crown(g)
