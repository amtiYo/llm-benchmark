"""Small debris and flying payloads. Fictional exterior silhouettes in camera axes."""
from gear import *
from previews import render

BRIGHT=M((211,167,89),.303,.789,'steel',.41,.331)
DENT=M((128,86,47),.468,.643,'cast',.471,.258)
FLASH=M((247,155,73),.32,.19,None,.03,.0,8.7)
LIGHT=M((255,211,137),.26,.046,None,.0,.0,16.3)
BURN=M((51,41,33),.53,.39,'cast',.43,.16)
TAIL=M((107,109,96),.421,.466,'steel',.63,.32)
STRIPE=M((213,164,68),.529,.29,'paint',.544,.264)

def casing(g,span,r,taper=False):
    a=span*.5
    rim=.061*span
    tip=r*(.712 if taper else .938)
    # The bright metal edge, dark mouth and inset base are visible in motion.
    path=[(-a,0),(-a,r*.92),(-a+rim*.31,r),(-a+rim,r),(-a+rim*1.21,.838*r),
          (-a+rim*1.604,.839*r),(-a+rim*2.081,r)]
    bands={1:BRIGHT.tint(1.09),3:DENT,4:DENT.tint(.621)}
    if taper:path+=[(.492*a,.944*r),(.73*a,tip)]
    path+=[(a-.035,tip),(a,.952*tip),(a,0.)]
    bands[len(path)-3]=BRIGHT.tint(1.16)
    bands[len(path)-2]=BURN
    lathe(g,'x',O,path,BRIGHT,n=10,bands=bands,offset=.13)
    cyl(g,'x',(-a-.009,0,0),r*.48,.029,DENT,n=8)
    cyl(g,'x',(-a-.027,0,0),r*.329,.016,IRON,n=7)

def rocket(g):
    lathe(g,'x',O,[(-33.419,0),(-33.419,2.516),(-32.791,3.126),(-28.128,3.392),(-27.649,3.743),
                   (-7.452,3.737),(-3.288,4.119),(16.493,4.141),(20.341,3.892),(25.638,3.112),
                   (30.884,1.936),(33.172,.933),(33.451,0)],DRAB,n=14,
          bands={0:FLASH,1:BURN,2:GUN,3:TAIL,5:RIB,8:RIB,9:TRIM,10:GUN,11:STEEL})
    for x,r,w,m in ((-26.233,3.792,1.823,TRIM),(-9.387,3.787,.713,TAIL),(3.349,4.16,2.229,STRIPE),(15.132,4.172,1.006,STEEL)):
        lathe(g,'x',O,[(x-w*.5,r),(x+w*.5,r)],m,n=14)
    # Bold, readable fins visible against sky or terrain.
    for j in range(4):
        with g.group(rot=(0,0,45+j*90)):
            shape=[(-31.386,2.798),(-31.217,8.268),(-26.714,8.386),(-18.671,3.421)]
            profile(g,'y',shape,-.211,.211,TRIM,sides=TAIL)
            box(g,(-25.473,0,3.724),(11.679,.741,.752),GUN)
    cyl(g,'x',(-33.48,0,0),1.893,.217,LIGHT,n=12)
    mark(g,'calAT',(9.287,-4.169,0),7.813,2.417)

def shell(g):
    lathe(g,'x',O,[(-14.86,0),(-14.86,3.404),(-14.172,4.431),(-9.109,4.657),(-7.614,4.519),
                   (2.836,4.517),(8.731,3.813),(13.265,1.723),(14.734,.539),(14.872,0)],
          CASE,n=12,bands={0:FLASH,1:GUN,2:TAIL,3:BROWN,5:DRAB,6:STEEL,7:TRIM})
    lathe(g,'x',O,[(-3.669,4.586),(-1.591,4.586)],STRIPE,n=12)
    cyl(g,'x',(-14.904,0,0),1.53,.187,LIGHT,n=10)

def tank_shell(g):
    # A heavier visibly distinct teardrop and a warm tracer core, aligned with
    # the Cairn's bore axis. The projectile is centered between the nose and tail.
    olive=M((89,92,68),.592,.453,'paint',.79,.258)
    ochre=M((204,156,62),.503,.433,'paint',.627,.223)
    lathe(g,'x',O,[(-30.8,0),(-30.8,3.376),(-30.653,4.27),(-28.511,4.633),
                    (-24.182,5.721),(-23.813,6.037),(-20.037,6.059),(-19.523,5.781),
                    (-17.06,5.772),(-16.732,5.973),(6.261,5.979),(11.768,5.667),
                    (17.547,4.958),(22.594,3.884),(26.145,2.964),
                    (26.736,2.801),(29.877,1.521),(30.928,.578),(31.057,0)],
          olive,n=16,bands={0:FLASH,1:BURN,2:GUN,3:TRIM,4:STEEL,5:DENT,6:STEEL,7:TRIM,
                     8:RIB,11:DRAB,12:olive.tint(1.055),13:TRIM,14:IRON,15:GUN,16:STEEL,17:IRON})
    for x,w,r,m in [(-23.33,.391,6.097,BRASS),(-21.567,.811,6.099,BRASS),(-19.757,.274,6.021,BURN),
                     (-9.942,1.147,6.021,BLACK),(1.916,3.849,6.048,ochre),(5.317,.784,6.028,STRIPE)]:
        lathe(g,'x',O,[(x-.5*w,r),(x+.5*w,r)],m,n=16)
    for j in range(2):
        with g.group(rot=(0,0,180*j)):
            mark(g,'uid',(-5.123,-6.075,.011),6.541,1.369)
    cyl(g,'x',(-30.847,0,0),2.646,.217,LIGHT,n=14)
    cyl(g,'x',(-30.978,0,0),1.849,.158,LIGHT,n=14)

def released(g):
    # This version matches the thrown silhouette after the handle has fallen away.
    with g.group(at=(0,0,-.924)):
        lathe(g,'z',O,[(-3.376,0),(-3.376,.866),(-2.844,2.155),(-1.543,3.061),(-.727,3.239),(.014,3.253),
                       (.913,3.131),(1.664,2.86),(2.347,2.387),(2.915,1.697),(3.114,1.12),(3.114,0)],DRAB,n=14)
        lathe(g,'z',O,[(-.331,3.278),(-.161,3.284)],TRIM,n=14)
        lathe(g,'z',O,[(.751,3.218),(.896,3.182),(1.233,3.063)],GOLD,n=14)
        cyl(g,'z',(0,0,3.206),1.312,.586,TRIM,n=10,smooth=False)
        box(g,(0,0,3.967),(2.51,1.821,1.227),GUN,b=.121)
        cyl(g,'y',(-.766,0,4.031),.249,2.157,IRON,n=8)

pieces={
    'Case9':lambda g:casing(g,2.017,.481),
    'Case556':lambda g:casing(g,4.516,.532,True),
    'Case762':lambda g:casing(g,5.029,.609,True),
    'Rocket':rocket,'Shell':shell,'FragLow':released,'TankShell':tank_shell
}
def build(tags=None):
    for k,fn in pieces.items():
        if tags and k not in tags:continue
        g=Mesh('Arm'+k);fn(g)
        d=g.data()
        bake([d],samples=24,radius=1.537,strength=.39)
        write(g.name,d);print(g.name,len(d[1]),np.min(d[0]['p'],axis=0),np.max(d[0]['p'],axis=0))
def gallery():
    from PIL import Image,ImageDraw
    from atlas import CACHE,font
    sheet=Image.new('RGB',(1260,726));dr=ImageDraw.Draw(sheet);f=font(18)
    for j,k in enumerate([*pieces,'Case12','Case338']):
        d=read('Arm'+k)
        dist=max(np.ptp(d[0]['p'],axis=0))*2.57
        rot=(-16,127,11) if j<3 else (-18,73,3)
        if k=='FragLow':dist*=1.43
        out=product(d,'small',target=O,distance=dist,rot=rot,size=(420,242),aa=2)
        x,y=(j%3)*420,(j//3)*242
        sheet.paste(out,(x,y));dr.text((x+14,y+11),k,font=f,fill='white',stroke_width=1,stroke_fill='black')
    sheet.save(CACHE/'shot.jpg',quality=95)
if __name__=='__main__':
    import sys
    build(sys.argv[1:]);gallery()
