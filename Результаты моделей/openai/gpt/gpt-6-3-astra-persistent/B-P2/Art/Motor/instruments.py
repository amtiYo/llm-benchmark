"""Flight, helm and road controls. Local panel normals point aft (-X)."""
from forge import *
from fleet import disk,handle
PANEL=paint('343b3e',.59,.18,0,.68)
COAL=paint('21272a',.67,.09,0,.88)
COVER=paint('292d30',.77,.06,0,.95,'sill')
BUTTON=paint('494f4f',.57,.14,0,.78)
PRINT=paint('e3dbc4',.66,.08,.11,.44)
SCREEN=paint('f3f8f2',.28,.09,2.1,.09)
AMBERLED=paint('ffab3a',.37,.04,3.8,.12)
MINTLED=paint('63fca2',.31,.05,2.2,.08)
REDLED=paint('ed3c23',.32,.06,2.6,.12)
def keypad(c,w,h,key,tilt=0,glow=1.5,case=COAL):
    with frame(c,Y,tilt):
        box((1.1,0,0),(2.3,w,h),case,.39)
        label((-.051,0,0),Y*(w-.92),Z*(h-.93),key,SCREEN.m(glow=glow),offset=.058)
def screen(c,w,h,key,tilt=0,glow=2.1,hood=True):
    with frame(c,Y,tilt):
        box((2.3,0,0),(5,w,h),PANEL,.87)
        box((-.4,0,0),(1.2,w-1.6,h-1.6),COAL,.31)
        ww=w-5.7;hh=h-5.7
        box((-1.16,0,0),(.66,ww+1.12,hh+1.12),RUBBER,.23)
        label((-1.49,0,0),Y*ww,Z*hh,key,SCREEN.m(glow=glow),offset=.037)
        for s in S:
            for t in S:bolt((-.29,s*(w*.5-.98),t*(h*.5-.98)),-X,.37,STEEL,6)
            for i in range(-2,3):
                y=i*ww*.199
                z=i*hh*.199
                box((-1.21,y,s*(h*.5-1.9)),(.81,ww*.134,.99),BUTTON,.143)
                box((-1.21,s*(w*.5-1.9),z),(.81,.99,hh*.124),BUTTON,.143)
                if i%2==0:
                    box((-1.67,y,s*(h*.5-1.9)),(.08,.7,.14),PRINT,omit=(1,-2,2,-3,3))
            cylinder((-1.1,s*(w*.5-1.97),-h*.5+2.01),(-2.31,s*(w*.5-1.97),-h*.5+2.01),.68,COAL,8)
            box((-2.36,s*(w*.5-1.97),-h*.5+2.2),(.07,.18,.39),PRINT)
        if hood:
            box((-2.5,0,h*.5+.15),(6.1,w+.19,.79),COVER,.28)
            for s in S:box((-1.7,(w*.5-.14)*s,h*.29),(3.8,.48,h*.44),COAL,.16)
def gauge(c,r,key,tilt=0,glow=.67):
    with frame(c,Y,tilt):
        cylinder((.66,0,0),(-.49,0,0),r*1.17,PANEL,20)
        ring((-.56,0,0),X,r*1.083,r*.938,.59,BLACK,24)
        disk((-.641,0,0),-X,r*.94,SCREEN.uv(key).m(glow=glow),24,ref=Y)
        for j in range(4):
            t=tau*(j+.5)/4
            bolt((-.487,cos(t)*r*1.06,sin(t)*r*1.06),-X,.34,STEEL,6)
def switches(c,w,h,key,tilt=0):
    with frame(c,Y,tilt):
        keypad(O,w,h,key,0,.07)
        for j in range(7):
            y=(j-3)*w*.132
            cylinder((0,y,0),(-.39,y,0),w*.023,STEEL,8,flat=True)
            z=.6 if (j%3) else -.6
            cylinder((-.37,y,0),(-1.64,y,z),.19,STEEL,7,r2=.29)
            cylinder((-1.35,y,z*.76),(-1.94,y,z),.31,WHITE*.66 if j else RED,7,r2=.27)
def lever(c,travel=15,angle=0,steer=False):
    with frame(c,Y,angle):
        cylinder((0,0,0),(0,0,travel),.88,STEEL,10)
        lathe(O,Z,[(.7,3.96),(2.14,3.91),(2.7,2.7),(3.39,3.18),
                   (4.11,2.39),(4.81,2.9),(5.5,1.93),(6.1,2.16),(6.84,1.14)],RUBBER,12)
        cylinder((0,0,6.12),(0,0,7.27),1.27,DARK,10)
        grip=paint('2c3334',.71,.08,.04,.89,'hypalon')
        lathe((0,0,travel),Z,[(-3.94,1.29),(-3.27,1.36),(-2.39,2.28),
                   (-1.84,2.39),(1.4,2.37),(2.19,2.11),(2.66,1.78)],grip,14)
        for z in (-2.72,1.73):torus((0,0,travel+z),Z,2.14,.167,DARK,13,6)
        cylinder((0,0,travel+2.63),(0,0,travel+2.85),1.68,BUTTON,13)
        disk((0,0,travel+2.89),Z,1.46,WHITE.uv('shift' if steer else 'jeepflag')*.82,14,ref=Y)
        if steer:
            box((-2.34,0,travel+.13),(.67,2.19,2.73),BUTTON,.28)
            box((-2.66,0,travel+.46),(.35,1.72,1.14),RED,.14)
        else:
            for y in S:bolt((0,y*2.35,travel),Y*y,.33,DARK,6)
def wheel(boat=False):
    # Local +X is the steering shaft. Rotated about X by the vehicle pose.
    r=17.6 if boat else 18.3
    radius=1.9 if boat else 2.12
    torus(O,X,r,radius,paint('222525',.74,.01,0,1,'sill'),42,9)
    cylinder((-1.9,0,0),(4,0,0),4.6 if boat else 5.2,COAL,16)
    cylinder((-2.37,0,0),(-1.7,0,0),4,STEEL if boat else BUTTON,15)
    disk((-2.44,0,0),-X,3.66,WHITE.uv('flag'),18,ref=Y)
    for i in range(3):
        with frame(O,X,120*i-(0 if boat else 6)):
            bar((1.6,0,-3),(0,0,-r),3.7 if boat else 4.7,1.3,STEEL if boat else BUTTON,.32,up=X)
            box((.09,0,-r+1.2),(3,4.1,2.9),RUBBER,.49)
            cylinder((-.42,0,-5),(-1.04,0,-5),.67,DARK,7)
            for z in (-8,-11.2,-14.4):
                stamp((-.37,0,z),-X,.82 if boat else .58,BLACK,7)
    for side in S:
        for i in range(4):
            with frame(O,X,side*(49+8.5*i)):
                box((0,0,r),(3.8,4,2),DARK,.65)
    if boat:box((0,0,r),(4.1,1.38,4.3),AMBER*.89,.41)
    else:
        # A continuous painted band over the whole grip, including its crown.
        with frame((0,0,r),X,90):
            cylinder((0,0,-.8),(0,0,.8),2.235,AMBER*.89,12,phase=15)
