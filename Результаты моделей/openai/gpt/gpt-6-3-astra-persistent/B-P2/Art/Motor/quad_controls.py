"""Waterproof driving cluster and raked steering head, controls and levers."""
from quad_core import *

def lcd_frame(f):
    mat=LCD.uv('qlcd')
    def cover(left,right,bottom,top):
        pts=[V(-.071,y,z)for y,z in ((left,bottom),(right,bottom),(right,top),(left,top))]
        uv=[(sat(q.y/11.08+.5),sat(.5-q.z/12.28))for q in pts]
        face(pts,mat,-X,uv)
    box((8.96,.0,.08),(17.92,12.11,14.4),TRIM,.0,omit=(-1,))
    box((8.9,.0,.87),(14.6,11.4,17.74),CASE,.66,omit=(-1,))
    cover(-5.54,5.54,3.43,6.14)
    cover(-5.54,5.54,-6.14,-1.75)
    for s in S:
        lo,hi=(4.81,5.54)if s==1 else (-5.54,-4.81)
        cover(lo,hi,-1.75,3.43)
        box((-.01,5.86*s,.0),(.86,.61,12.94),GREY,.16 if f else .0)
        box((-.01,.0,6.58*s),(.86,12.27,.91),RUBBER,.23 if f else .0)
        box((-.01,4.87*s,.84),(.27,.12,5.27),INK)
        box((-.01,.0,.84+s*2.61),(.27,9.81,.16),INK)
        if f:
            box((.09,s*1.61,.84),(.25,.057,5.24),INK)
            for x in (2.,8.,12.):
                bar((x,5.8*s,-5.7),(x,5.8*s,6.4),.37,1.31,TRIM)
            for t in S:cap((-.418,5.87*s,5.76*t),-X,.23,ALU,True)
def meter(s,f):
    p=V(.0,11.66*s,.3)
    detail=32 if f else 11
    cylinder(p,p+X*11.,6.1,HARD,detail,4.69,bv=.47 if f else .0)
    ring(p-X*.23,X,6.07,4.91,.73,TRIM,detail)
    if s<0:disk(p-X*.11,-X,4.97,DIAL.uv('qtach'),detail,ref=Y)
    else:disk(p-X*.11,-X,4.97,INK,detail,ref=Y)
    if f:
        ring(p-X*.59,X,5.79,5.43,.31,CRANK,27)
        ring(p-X*.69,X,5.11,4.92,.17,STEEL,27)
        for k in range(6):
            a=k*60.+30.
            c=p+V(-.77,5.61*cosd(a),5.61*sind(a))
            cap(c,-X,.24,HARDWARE,False)
        if s>0:
            face([p+V(-.97,-.39,5.43),p+V(-.97,.39,5.43),p+V(-.97,.0,4.26)],AMBER,-X)
        for x in (3.,5.,7.):
            cylinder(p+X*x,p+X*(x+.47),6.1-x*.11,TRIM,18,cap=False)
        pipe0([p+V(7.,.0,-2.),p+V(6.,-s*1.,-5.),p+V(6.,-s*3.,-8.),
               p+V(3.,-s*4.,-10.),p+V(1.,-s*6.,-17.)],.66,CABLE,7)
def cluster(f=True):
    if not f:
        with frame(CLUSTER,Y,PANEL):
            box((5.,.0,.0),(11.,33.,13.),FENDER)
            panel((-.71,.0,.0),Y*11.,Z*12.,DIAL.uv('qlcd'),-X)
            for s in S:disk((-.61,11.*s,.0),-X,5.23,DIAL.uv('qtach'if s<0 else'qrose'),7,ref=Y)
        bar((50.,.0,88.),(54.,.0,123.),8.,9.,IRON)
        return
    # The visor is split at the two round pods. At the rear a black gasket
    # clips the ten-sided number drums to just one glyph at a time.
    with frame(CLUSTER,Y,PANEL):
        lcd_frame(f)
        for s in S:meter(s,f)
        box((.0,.0,6.89),(6.1,28.2,1.11),FENDER,.46 if f else .0)
        box((10.1,.0,-3.6),(11.81,25.,8.17),FENDER,1.63 if f else .0)
        box((8.43,.0,-7.),(8.7,21.,3.7),PINE,.77 if f else .0)
        for s in S:
            with frame(axes=sym(s)):
                bar((1.,13.3,6.84),(2.,17.3,5.01),5.13,1.31,TRIM,.36 if f else .0)
                bar((2.,17.3,5.01),(3.,18.1,1.43),4.61,.94,TRIM)
                if f:
                    strip((.17,6.7,6.41),(.17,13.2,6.41),.47,-Z,HARD)
                    bar((-2.84,.0,7.23),(-2.84,13.7,7.23),.47,.56,HARD)
                    for x in (2.,6.,11.):
                        bar((x,2.1,7.3),(x,9.76,6.3),.56,.63,PINE)
                    bar((2.,7.,-5.),(6.,7.,-16.),3.,3.4,IRON,.67)
                    cap((3.,7.,-9.17),-X,.53,STEEL)
    # Fixed steering column swept back into the casting.
    stem=V(49.,.0,86.)
    cylinder(stem,STEM,3.47,CRANK,11 if f else 7)
    cylinder(stem,STEM-Z*5.,5.1,DARK,13 if f else 7,4.27)
    for s in S:
        with frame(axes=sym(s)):
            bar((48.,4.,92.),(59.,8.,118.),3.8,4.37,PINE,.53 if f else .0)
            if f:
                cap((49.7,6.1,97.),Y,.89,ALU)
                pipe0([(39.,4.,97.),(43.,8.,102.),(49.,9.,108.),(51.,7.,112.),(52.,9.,119.)],.64,CABLE)
                bar((51.,3.,100.),(63.,12.,94.),2.77,1.98,IRON)
    if f:
        for i in range(6):
            p=mix(stem,STEM,.56+i*.051)
            cylinder(p,p+V(-.17,.0,.78),5.31-.04*i,TRIM,13,5.14)
        box((45.,.0,100.),(8.21,17.3,12.31),TRIM,1.6)
def digits():
    # The apothem keeps the lit face a fraction of a cm behind the bezel.
    for i in range(10):
        with frame(O,Y,36.*i):
            panel((-8.31,.0,.0),Y*3.21,Z*5.4,LCD.uv('q%d'%i),-X)
def needle():
    poly=[V(-.03,y,z)for y,z in ((-.23,-1.27),(.23,-1.27),(.17,1.86),
          (.067,4.21),(-.067,4.21),(-.17,1.86))]
    shell(poly,-X,.11,NEEDLE,.0)
    cylinder((.0,.0,.0),(-.23,.0,.0),.63,TRIM,11)
    cylinder((-.19,.0,.0),(-.28,.0,.0),.39,STEEL,9)
    cap((-.28,.0,.0),-X,.21,DARK,False)
def rose():
    disk(O,-X,4.96,DIAL.uv('qrose'),37,ref=Y)
    cylinder((.0,.0,.0),(-.17,.0,.0),.44,TRIM,10)
    cap((-.17,.0,.0),-X,.21,ALU,False)
def gear():
    panel(O,Y*1.26,Z*.26,GREEN,-X)
    face([Y*.31,Y*-.31,Z*.27],GREEN,-X)

def bar_end(s,f):
    with frame(grip(s),axes=bearing(s)):
        # Handlebar centerline runs along local Y. The left clutch/brake
        # and right throttle housings are fitted independently.
        with frame(axes=sym(s)):
            cylinder((.0,-12.,.0),(.0,7.67,.0),1.31,IRON,11 if f else 6)
            cylinder((.0,-6.71,.0),(.0,7.21,.0),1.82,RUBBER,13 if f else 7)
            cylinder((.0,7.,.0),(.0,8.11,.0),2.13,DARK,12 if f else 6)
            cylinder((.0,-7.14,.0),(.0,-6.41,.0),2.48,TRIM,12 if f else 6)
            box((.0,-10.07,.0),(6.8,5.79,7.41),DARK,.84 if f else .0)
            box((3.61,-9.41,.86),(5.31,4.73,5.13),TRIM,.73 if f else .0)
            # Forged brake levers and the outer protective knuckle shields.
            pipe0([(5.7,-10.,.0),(7.7,-8.7,.0),(7.7,-2.,-.41),(7.11,4.21,-.57),
                   (7.4,6.7,-.5)],.56,ALU,7 if f else 4)
            pipe0([(.0,7.,.0),(.0,10.4,.0),(3.1,11.3,.0),(9.71,9.1,.0),
                   (11.4,3.21,.0),(10.7,-6.7,.0),(5.1,-9.71,.0),(2.3,-11.71,.0)],.91,CAGE,8 if f else 5)
            path=[V(11.9,y,z)for y,z in ((-10.,-3.1),(2.11,-4.31),(7.71,-2.61),(8.1,1.13),
                    (5.71,3.3),(-3.1,4.7),(-10.,2.7))]
            shell(path,X,2.63,SHELL,.61 if f else .0)
            if not f:return
            cylinder((.0,-6.43,.0),(.0,6.91,.0),1.91,HARD.uv('qgrip'),14)
            for k in (-6.2,-5.76,5.91,6.36):
                cylinder((.0,k,.0),(.0,k+.21,.0),1.97,TAR,12,cap=False)
            cap((.0,10.7,.0),Y,.81,ALU)
            for u in (-1,1):
                bar((12.07,-8.,1.5*u),(12.07,3.,1.53*u),.47,.42,TRIM)
                cap((11.97,5.23*u,.0),X,.41,STEEL)
            strip((-.23,7.6,2.),(.17,7.6,2.),.89,Z,GOLD)
            sphere((7.4,6.7,-.51),(.77,.77,.77),ALU,9,5)
            cylinder((6.4,-9.41,-1.),(6.4,-9.41,2.3),1.17,IRON,9)
            cap((6.4,-9.41,2.36),Z,.61,ALU)
            box((3.61,-9.41,3.47),(5.79,4.91,.71),IRON,.21)
            sticker((3.61,-9.41,3.83),Z,3.67,3.21,'qwarn2')
            for i,j in corners:cap((3.61+i*2.37,-9.41+j*1.94,3.86),Z,.29,STEEL,False)
            box((.0,-10.07,3.81),(3.91,4.21,1.37),FIRE if s==1 else HARD,.47)
            label((.0,-10.07,4.51),Y*3.43,X*2.73,'qright'if s>0 else 'qleft',MARK,n=Z,offset=.031)
            with frame((-3.44,-10.07,.67),Y,13.):
                box(O,(1.83,4.41,3.27),GREY,.41)
                sticker((-.93,.0,.0),-X,3.77,2.61,'qboot'if s>0 else'qflash')
            lamp((-3.67,-10.1,-2.),-X,.84,NEEDLE if s==1 else GREEN,True)
            bar((-.51,-10.,-3.),(-3.4,-8.,-5.3),1.3,1.56,IRON,.26)
            box((-3.4,-7.41,-5.31),(1.4,4.77,1.81),TRIM,.39)
            for t in (-1,1):cap((-3.39,-12.1,t*2.81),-X,.31,HARDWARE,False)
def bars(f):
    cylinder((.0,.0,-4.),(.0,.0,1.43),3.7,IRON,13 if f else 7)
    pipe0([(0.,-13.,1.41),(.0,13.,1.41)],1.46,CAGE,11 if f else 6)
    box((-.83,.0,1.56),(5.87,14.2,5.31),TRIM,.84 if f else .0)
    badge((-3.81,.0,1.61),-X,7.93,3.36,'qtype',MARK,DARK,f)
    for s in S:
        with frame(axes=sym(s)):
            pipe0([(.0,9.,1.41),(.0,14.,1.41),(-.71,17.1,2.83),(-1.6,20.1,6.73),
                   (-2.43,22.9,7.81),(-3.69,27.,7.41)],1.41,CAGE,9 if f else 5)
            if f:
                box((.0,7.61,1.41),(5.43,3.67,4.11),IRON,.74)
                for t in S:cap((1.57*t,7.61,3.51),Z,.61,STEEL)
                cylinder((-.43,12.51,1.73),(-.43,14.21,1.73),1.77,CRANK,10)
                # Control wiring loops down below the crossbar.
                for i in range(3):
                    pipe0([(-2.51,23.,6.1-i),(-1.41-i*.63,18.,2.21-i*1.1),
                           (-2.-i*1.11,13.,-2.-i*.76),(-3.-i*.64,6.,-4.1-i*1.41),
                           (-2.13,3.,-8.31-i*1.07)],.47 if i==0 else .34,HOSE if i==0 else CABLE,6)
                for t in (-1,1):
                    pipe0([(1.,22.9,7.+t*.73),(.63,18.,4.7+t*.71),
                           (.0,13.,1.43+t),(.0,8.,-1.6+t*.83),(.0,2.,-5.7+t)],.39,CABLE,6)
                for y,z in ((13.,-2.8),(9.,-4.31)):
                    cylinder((-3.7,y-.47,z),(-3.7,y+.47,z),1.91,CASE,8)
        bar_end(s,f)
    if f:
        for s in S:
            sticker((-3.83,s*5.57,1.31),-X,1.67,2.13,'qdelta',MARK)
            cap((-3.9,s*6.11,2.81),-X,.24,STEEL,False)

def build():
    for tag,fn in (('Bars',lambda:bars(True)),('BarsLow',lambda:bars(False)),('Digit',digits),
                   ('Needle',needle),('Rose',rose),('Range',gear)):
        m=start(tag,37)
        fn()
        finish(m,31 if tag=='Bars' else 0,7.)
    if STAGE:
        m=start('Bench');cluster(True);finish(m,31,11.)
if __name__=='__main__':build()

