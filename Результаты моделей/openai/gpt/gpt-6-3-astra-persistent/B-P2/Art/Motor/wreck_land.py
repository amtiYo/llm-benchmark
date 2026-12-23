"""Lancer and Jackal wrecks on failed suspension. Local tyre contact datum stays Z=0."""
from wreck_core import *
import apc,jeep,mount,logistics,fleet

def tyre(w,x,y,z,camber=0,turn=0,rim=False,small=False):
    s=1 if y>0 else -1
    r=48./63. if small else 1.
    def squash(p):
        a,b,c=p.T
        low=ramp(c,17.,-11.)
        # Flatten the contact patch. A collapsed sidewall spreads under the rim.
        return vec(a+(a-x)*low*.036,b+(b-y)*low*.22,
                   2.98*np.logaddexp(c/2.98,0)-.5)
    with w.part(warp=squash,bend=False,heat=.11):
        with frame((x,y,z),axes=axes(camber,rnd(-9,12),turn+(180 if s<0 else 0))):
            with frame(axes=(X*r,Y*r,Z*r)):
                if rim and w.full and y>0:
                    logistics.hub(False)
                    for j in range(8):
                        p=V(cosd(j*45),0,sind(j*45))
                        disk(p*20+Y*17.27,Y,3.8,SLAG,7)
                        bolt(p*10+Y*22.9,Y,1.67,STEEL,6)
                elif rim:logistics.hub(w.full)
                elif w.full:logistics.field_tire()
                else:fleet.wheel(False)

def broken_halfshaft(c,s,full,r=1.):
    with frame(c,axes=(X*r,Y*(s*r),Z*r)):
        cylinder((0,-28,1),(0,15,0),17.7,SCAR,12 if full else 8)
        cylinder((0,11,0),(0,21,0),24.7,SLAG,16 if full else 8)
        ring((0,20,0),Y,23.8,15.2,5.1,SHORN,17 if full else 8)
        cylinder((-1,16,0),(3,31,-3),9.2,HOT,9)
        if full:
            for i in range(10):
                a=tau*i/10
                bolt((19.5*cos(a),22.48,19.5*sin(a)),Y,1.87,STEEL,5)
            bar((-24,-23,18),(-6,13,9),9,7,SCAR,1.1)
            bar((29,-34,27),(15,29,2),8,5,DARKPLATE,1.2)
            for x in (-19,21):
                pipe([(x,-11,48),(x+8,17,29),(x+12,21,17),(x+15,14,6)],1.86,LOOM,6)
            # Torn spring and lower trailing link.
            curve=[V(31+cos(.78*i)*5.7,7+sin(.78*i)*6,54-i*.77)for i in range(51)]
            pipe(curve,1.36,REBAR,5)
            cylinder((31,7,57),(31,7,21),3.49,SCAR,8)

def wheel_piece():
    w=Wreck('Wheel',True,627,centers=[((-43,22,-29),(88,72,76))],debris=True)
    with w.part(heat=.12),frame(O,Z,180):
        fleet.wheel(True)
        ring((0,-21.6,0),Y,33.6,21.44,4.7,SCAR,17)
        cylinder((0,-25,0),(0,-20,0),22,HOT,13)
        for k in range(8):
            c=V(15*cos(tau*k/8),-25,15*sin(tau*k/8))
            disk(c-Y*.24,-Y,2.1,VOID,7)
        wires((-4,-24,-4),(5,-24,7),-Y,3,9,7,.71)
    w.save()

def shock(p):
    x,y,z=p.T
    force=between(p,(29,-152,178),(149,63,61))
    aft=between(p,(-277,97,190),(139,91,65))
    bow=between(p,(380,-89,137),(76,68,71))
    dent=force*(1+.19*np.sin(.07*x+.042*z)+.27*np.cos(.17*x-.063*z))
    # Twisted hull hanging on a broken front axle.
    dx=-22*bow+5*force*np.sin(z*.067)
    dy=23*dent-.054*(z-121)-11*aft-7*bow
    dz=-21.+.063*y-.024*x-12*bow+17*dent-8*aft
    return vec(x+dx,y+dy,z+dz)

def apc_crash(full):
    w=Wreck('APC',full,362,shock,[((41,-114,144),(239,136,135)),
             ((-267,74,182),(176,127,99)),((63,-16,255),(191,141,100))])
    with w.part(split=119):
        apc.lower_hull(False)
        for s in S:
            for x in apc.AXLES:
                cylinder((x,78*s,63),(x,122*s,63),17.8,SLAG,8 if full else 5)
        if full:
            for s in S:
                for x in apc.AXLES:
                    bar((x-11,87*s,58),(x+18,108*s,62),12,8,SCAR)
                    bar((x+19,91*s,111),(x+24,110*s,61),7,8,HOT)
                for x in (-333,-166,0,166,327):box((x,111*s,109),(9,34,49),SLAG)
                with frame((-335,121*s,73),Y,9*s):
                    box(O,(4,57,108),RUBBER,.91)
                    for yy in (-19,0,19):box((-2.5,yy,0),(1.6,2.9,103),SLAG)
    def flank_damage(p,n):
        x,y,z=p.T
        return (y<-116)&(x>-63)&(x<87)&(z>124)&(z<209)
    with w.part(cut=flank_damage,split=78):
        apc.upper_hull(full)
    def hatch(p):
        x,y,z=p.T
        d=np.maximum(z-78,0.)*(1-ramp(np.abs(y),71,92))
        return vec(x-d*.48,y+.036*d,z-.13*d)
    with w.part(warp=hatch,split=83):
        apc.stern(full)
    with w.part(split=68):
        apc.nose(full)
    def rigging(p):
        x,y,z=p.T
        d=np.maximum(z-236.,0)*ramp(-x,315.,352.)
        return vec(x-.58*d,y+np.sign(y)*d*.19,z-.75*d)
    with w.part(warp=rigging,split=89):
        apc.deck(full)
    with w.part(heat=-2):
        # The rear ramp has slipped off the upper latch.
        panel((-392.3,0,142),Y*154,Z*122,VOID,-X)
        for s in S:
            bar((-394,65*s,176),(-446,68*s,171),3.7,3.8,SLAG)
            if full:pipe([(-392,57*s,194),(-421,57*s,183),(-446,47*s,163)],1.29,HOT,5)
        # Scalded cavity behind the port ceramic armour pack.
        quad((-72,-119,117),(91,-119,117),(91,-112,210),(-72,-112,210),VOID,-Y)
        box((9,-118,161),(151,18,87),SLAG,1.61 if full else 0)
        shards((6,-143,167),X,Z,-Y,(64,34),19 if full else 9,25,SCAR,full,True)
        for i,k in enumerate((-1,1)):
            with frame((8+62*k,-151,168),axes=axes(k*32,12*k,24*k)):
                box(O,(29,9,62),DARKPLATE,1.7 if full else 0)
                if full:
                    panel((0,-4.73,0),-X*26,Z*59,SCAR,-Y)
                    for b in (-19,8,24):bolt((7,-4.81,b),-Y,1.5,SHORN)
                    bar((-12,-5.1,-28),(13,-5.1,-22),3.14,2.,REBAR)
        with frame((32,-145,123),axes=axes(-37,14,10)):
            box(O,(63,8.7,36),SCAR,1.61 if full else 0)
            if full:
                bar((-29,-5.1,-13),(29,-5.1,-13),3,3,REBAR)
                for x in S:bolt((24*x,-4.41,12),-Y,1.6,STEEL)
        if full:
            wires((-41,-141,159),(51,-140,132),-Y,10,39,13,1.25)
            pipe([(-85,-156,162),(-61,-171,144),(-38,-169,117),(-45,-162,94),(-61,-142,76)],2,LOOM,7)
            shards((267,-153,147),X,Z,-Y,(23,16),12,12,SCALD)
            shards((-195,152,152),X,Z,Y,(37,16),13,10,DARKPLATE)
            with frame((192,61,211),Y,18.7):
                shards(O,X,Y,Z,(31,35),14,9,SLAG)
            looseplates((-209,56,229),57,13)
            looseplates((253,-45,208),34,8)
            wires((-378,46,203),(-367,85,200),-X,5,21)
            for x in (-34,-15,5,27):
                bar((x,-137,186),(x+7,-151,212+rnd(-14,15)),5.4,2.9,HOT)
    # Ring skew and torsion leave the damaged barrel draped over the port flank.
    base=V(-41,-18,235)
    turret_axes=axes(8.7,5.7,-62.)
    R=np.array(turret_axes)
    def mashed(p):
        x,y,z=p.T
        d=np.maximum(z-90,0)*ramp(-x,62,69)
        h=between(p,(9,84,29),(71,44,54))
        return np.array(base)+vec(x-.17*d,y-.7*d-16*h,z-.69*d+14*h)@R
    with w.part(warp=mashed,split=115):
        apc.turret(full)
    with w.part(heat=-1.87):
        cylinder((-24,0,216),(-24,0,229),94,SLAG,26 if full else 11)
        ring((-24,0,224),Z,101,93,4.3,HOT,23 if full else 11)
        cylinder((-24,0,216),base+Z*6,56,BURNT,14 if full else 7)
        with frame(base,axes=turret_axes):
            ring((0,0,-4),Z,79,71,10,SLAG,18 if full else 9)
        if full:
            with frame(base,axes=turret_axes):
                shards((-19,96,39),X,Z,Y,(31,18),14,12,SCAR)
                shards((-98,-12,74),X,Y,Z,(23,35),14,9,SCALD)
                bar((26,-2,76),(-13,-3,98),3.7,2.4,SLAG)
                wires((49,12,43),(65,9,43),X,4,43)
            wires((-94,91,228),(6,108,224),Y,7,31)
    def tube(p):
        x,y,z=p.T
        dist=np.maximum(x-97.,0)
        alpha=radians(36.)
        bent=vec(x+dist*(cos(alpha)-1.),y+dist*.145,z-dist*sin(alpha))
        return np.array(base)+(np.array(apc.PIVOT)+bent@np.array(axes(1.7,24.,1.4)))@R
    with w.part(warp=tube,split=47):
        apc.gun(full)
    if full:
        with w.part(warp=tube,heat=-2):
            ring((101,0,1.5),X,10.7,7.3,4.2,SCALD,10)
            wires((89,4,0),(99,7,0),Y,5,19,7,.61)
    for s in S:
        for i,x in enumerate(apc.AXLES):
            if s<0 and i==3:continue
            if s<0:
                spec=[(-245,-128,44,-4,7,False),(-77,-121,36,7,-4,True),
                      (91,-131,35,-22,13,True)][i]
            else:
                spec=[(-253,122,56,-4,6,False),(-85,122,50,5,2,False),
                      (84,129,44,4,-7,False),(246,126,37,11,25,True)][i]
            tyre(w,*spec)
    with w.part(bend=False,heat=.03):
        broken_halfshaft((244,-124,32),-1,full)
        if full:
            bar((273,-102,56),(293,-151,5),10,8,HOT,1.17)
            bar((293,-151,5),(279,-175,3),6.1,7.5,SLAG,.88)
            pipe([(217,-118,72),(212,-151,38),(218,-162,14),(231,-172,4)],3.32,LOOM,7)
            looseplates((218,-123,4),33,5)
    w.save()

def inspect_apc():
    specimen('APC',(856,-1138,513),(-1024,1142,510),(3,-18,121),41,details=[
             ('apcside',(41,-801,271),(47,-109,130),47),
             ('apctop',(-748,-788,909),(-68,-41,153),46)])

def door_piece():
    # The loose driver's door keeps the same orientation as at the moment of impact.
    w=Wreck('Door',True,921,centers=[((25,-5,-34),(56,29,69))],debris=True)
    def twist(p):
        x,y,z=p.T
        d=between(p,(19,-6,-17),(24,17,18))
        return vec(x+.02*z,y+7.7*d+.00193*x*z,z-.09*x+.61*np.sin(.27*x))
    with w.part(warp=twist,split=47):
        box((0,0,-29),(108,10,77),jeep.PLATE,2.4)
        panel((0,-5.24,-29),-X*97,Z*64,jeep.PLATE,-Y)
        for z in (-59,-1):box((0,-6,z),(94,3.3,5.7),jeep.FRESH,1.12)
        for k in S:
            box((41,-6.3,-29+k*22),(14,6,12),jeep.LOW,.88)
            cylinder((46,-9,-34+k*22),(46,-9,-24+k*22),1.75,STEEL,8)
            for z in (-53,-5):bolt((40*k,-6.18,z),-Y,1.42,SCAR)
        box((-29,-7,-8),(20,4.1,9),SLAG,.94)
        handle((-37,-8,-9),(-21,-8,-9),-Y,4.7,1.54,DARK,7)
        label((0,-5.49,-32),-X*32,Z*33,'jeepflag',WHITE*.87)
        window=[V(54,0,9),V(25,4,70),V(-49,4,70),V(-49,0,9)]
        for a,b in run(window):
            bar(a,b,7.1,8.2,jeep.LOW,1.1,up=Y)
            bar(a+Y*2.7,b+Y*2.7,8.3,3.8,SLAG,.65,up=Y)
        box((-2,5,-29),(96,4.8,67),jeep.TRIM,1.5)
        panel((-6,7.57,-29),X*88,Z*54,SLAG,Y)
        handle((-20,7,-14),(16,7,-14),Y,7.31,1.86,SCAR)
        box((17,8,-45),(37,2,12),SLAG,1.4)
        panel((17,9.12,-45),X*34,Z*11,SCAR.uv('vent'),Y)
        box((-29,7.67,-12),(11,4.2,5.8),REBAR,.71)
        for dx in S:
            for dz in S:bolt((41*dx,7.5,-29+dz*26),Y,1.26,STEEL)
    with w.part(warp=twist,heat=-2):
        shardglass((-46,1,11),(51,1,11),-Y,Z*15,14)
        shardglass((-45,3,68),(26,3,68),-Y,-Z*12,8)
        shards((16,-6.3,-26),X,Z,-Y,(18,12),13,5,SLAG)
        wires((41,3,-24),(47,5,-31),X,4,26,6,.71)
    w.save()

def jeep_shape(p):
    x,y,z=p.T
    force=between(p,(30,-66,211),(107,92,55))
    cab=between(p,(-33,-56,225),(141,119,78))
    bow=between(p,(238,65,112),(63,112,58))
    skirt=between(p,(157,-96,82),(61,48,61))
    hood=between(p,(148,2,143),(42,71,29))
    rear=between(p,(-208,-87,147),(52,82,63))
    ripple=.56*np.cos(x*.139+y*.039)+.42*np.sin(.074*x-.131*y+.0091*z)
    dx=-22*bow-19*force+13*rear+9*hood
    dy=7*force+8*cab+7*skirt+6*bow-9*rear
    dz=-14.+.056*y-.028*x-26*force-16*cab-(13.-5*ripple)*skirt
    dz+=hood*(41.+13*ripple)-12*bow+rear*(11*ripple-15)
    return vec(x+dx,y+dy,z+dz)

def jeep_crash(full):
    jeep.FULL=full
    w=Wreck('Jeep',full,332,jeep_shape,[((41,-51,146),(157,140,126)),
             ((147,19,121),(143,113,102)),((-171,28,119),(106,92,81))])
    with w.part(split=118):
        jeep.lower()
    with w.part(split=57,heat=.11):
        jeep.nose()
    def blastback(p):
        x,y,z=p.T
        d=np.maximum(z-174.,0.)*ramp(-x,178.,192.)
        return vec(x-.54*d,y+.36*d,z-.73*d)
    with w.part(warp=blastback,split=118):
        jeep.rear()
    def wipe(p,m):
        x,y,z=p
        if m is jeep.GLAZE:return True
        if y<-106 and x>50 and z>138:return True
        if y<-86 and -12<x<97 and 66<z<149:return True
        if y<-87 and -7<x<90 and 149<=z<201 and m in (jeep.TRIM,jeep.LOW):return True
        return False
    with w.part(split=85),w.omit(wipe):
        jeep.cabin()
    # Scorched passenger space seen through the blown driver's door.
    with w.part(split=103,heat=.31):
        box((0,0,82),(201,186,8),SLAG,1.61 if full else 0)
        box((76,0,116),(32,187,59),SCAR,3.6 if full else 0)
        box((79,0,148),(31,190,8),SLAG,1.1 if full else 0)
        box((-93,0,105),(61,172,46),BURNT,4.1 if full else 0)
        box((-107,0,144),(21,161,66),SLAG,3.7 if full else 0)
        for s in S:
            box((-1,46*s,99),(57,48,18),BURNT,3.2 if full else 0)
            with frame((-28,46*s,146),Y,-11 if s>0 else 21):
                box(O,(15,46,74),SLAG,3.3 if full else 0)
                box((0,0,34),(14,35,23),SLAG,3.7 if full else 0)
                if full:
                    box((9,0,3),(6,32,55),BURNT,2.2)
                    for z in (-12,3,17):
                        bar((11,-14,z),(11,14,z),3.7,5.1,SCAR,.48)
                    if s<0:shards((12.5,-4,13),Y,Z,X,(11,18),11,7,SLAG)
        box((12,0,108),(61,23,37),SCAR,2.47 if full else 0)
        if full:
            with frame((58,-43,139),Y,29):
                torus(O,X,17.4,1.81,SLAG,24,7)
                for i in range(3):
                    a=tau*i/3
                    bar(O,V(0,16.9*cos(a),16.9*sin(a)),3.6,2.17,HOT,.45)
                cylinder((-3,0,0),(26,0,0),4.8,SCAR,9)
            panel((59.78,-43,136),Y*49,Z*19,SCAR.uv('cluster'),-X)
            panel((59.78,31,126),Y*33,Z*26,SLAG.uv('vent'),-X)
            for y in (-37,-17,13,39):
                box((58,y,119),(7,7,9),HOT,.67)
            wires((64,-54,130),(65,-17,136),-X,8,31,11,.83)
            wires((69,29,122),(73,78,132),-X,5,21)
            for k in range(5):
                bar((-44,-48-k*5,98),(-31,-41-k*5,116),1.8,2.2,SCAR)
            looseplates((23,-49,110),33,8)
    with w.part(heat=-2,split=75):
        if full:
            for s in S:
                shardglass((100,5*s,149),(100,87*s,149),V(61,0,30),V(-8,0,16),11)
                shardglass((73,4*s,204),(73,87*s,204),V(61,0,30),V(6,0,-12),14)
                shardglass((-119,95*s,148),(-25,95*s,148),Y*s,Z*17,11)
                shardglass((-114,91*s,206),(-26,91*s,206),Y*s,-Z*13,8)
            shardglass((-5,95,148),(93,95,148),Y,Z*17,12)
            shardglass((2,90,207),(67,90,207),Y,-Z*13,11)
            for z in (89,127):
                box((93,-101,z),(8,9.1,11),SCAR,.87)
                cylinder((92,-106,z-8),(92,-106,z+7),1.6,SHORN,8)
            bar((78,-95,144),(81,-117,137),3.31,3.8,REBAR,.59)
            bar((81,-117,137),(75,-124,112),4.3,4.8,SCAR,.61)
            with frame((75,-126,109),axes=axes(37,13,23)):
                box(O,(8,20,29),SCAR,1.71)
                label((-4.03,0,0),Y*16,Z*24,'glass',GLINT)
                shards((-4.4,4,3),Y,Z,-X,(6,5),9,2,SLAG)
            wires((85,-104,96),(76,-106,114),-Y,4,23,7)
            wires((31,-82,205),(-28,-89,204),-Y,5,42,19)
            pipe([(91,-98,144),(74,-98,149),(71,-116,122),(81,-109,99),(72,-109,81)],2.1,LOOM,6)
            # Buckled grille guard, broken air intake and a torn sealed headlamp.
            with frame((165,-14,138),Y,8.5):
                shards(O,X,Y,Z,(37,25),17,10,SLAG)
            shards((238,74,99),Y,Z,X,(19,15),11,9,SLAG)
            wires((236,68,99),(243,87,111),X,6,27,6,.86)
            shards((-65,108,113),X,Z,Y,(37,21),14,11,SCAR)
            shards((-140,-107,142),X,Z,-Y,(21,12),13,8,SCAR)
            shards((-24,23,220),X,Y,Z,(31,37),14,9,SLAG)
            looseplates((-178,14,198),17,4)
            pipe([(-3,-102,72),(23,-107,65),(32,-114,39),(19,-117,26),(12,-114,37)],1.89,HOT,6)
    # Partially unseated roof station, with its shield pushed across the right rail.
    base=np.array([-56.,8.,222.])
    R=np.array(axes(-15.,12.,94.))
    def ring(p):
        x,y,z=p.T
        d=between(p,(51,31,38),(31,33,39))
        return base+vec(x+9*d,y-11*d,z-17*d)@R
    with w.part(warp=ring,split=44):
        mount.cradle(True,full)
    def droop(p):
        x,y,z=p.T
        d=np.maximum(x-65.,0.)
        local=vec(x-.21*d,y-.15*d,z-.51*d)@np.array(axes(0,6.,0))
        return base+(local+np.array((24,0,29)))@R
    def torn_grips(p,m):
        x,y,z=p
        return x<-26 or (x>8 and x<55 and z>11.1 and y<-9)
    with w.part(warp=droop,split=85,heat=.3),w.omit(torn_grips):
        mount.weapon(True,full)
    tyre(w,-157,91,43,3,-4,False,True)
    tyre(w,-157,-94,32,-13,-5,True,True)
    tyre(w,159,97,30,19,-23,True,True)
    tyre(w,142,-108,24,-47,22,True,True)
    with w.part(bend=False,heat=.14):
        bar((151,-65,28),(142,-104,15),9.2,11.,SCAR)
        if full:
            pipe([(175,-82,43),(183,-97,38),(197,-112,23),(200,-115,5),(191,-121,3)],1.82,LOOM,6)
            looseplates((98,-108,3.7),47,7)
            looseplates((191,89,4.4),35,6)
    w.save()

def inspect_jeep():
    specimen('Jeep',(618,-858,422),(-748,717,354),(2,0,103),39,details=[
             ('jeepcab',(177,-486,191),(8,-76,126),53),
             ('jeeparch',(448,513,698),(17,0,129),48)])
