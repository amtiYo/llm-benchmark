"""Desert-matte field paint and the light utility vehicle's fascia."""
from flight_sheet import *
def build_road(p):
    p.new('desert','#dfdbce')
    x,y=p.grid();w,h=p.w,p.h
    stains=p.noise(31)+p.noise(14)*.56+p.noise(5)*.24
    sand=np.clip(1.7*(y/h-.37)+stains*.13+p.noise(2)*.049,0,1)
    t=p.array()
    t+=p.noise(29,47)[:,:,None]*8+p.noise(8,28)[:,:,None]*4
    t-=np.maximum(stains-1,0)[:,:,None]*19.
    t=t*(1-sand[:,:,None]*.67)+np.array([155,143,125])*sand[:,:,None]*.67
    d=np.minimum.reduce((x,w-x,y,h-y))
    t-=np.exp(-d/11)[:,:,None]*27
    t[(d<3)&(p.noise(4)<.07)]+=48
    p.pixels(t);p.mottle(.84,1.73,.14,1.17,.77)
    p.new('carplate','#7c806a')
    w,h=p.w,p.h
    p.txt((12,12,126,h-22),'B4','#e7e2ca',0,True)
    p.txt((147,17,94,23),'04 / 28','#e6e1bf',1)
    p.txt((149,49,89,13),'SCOUT','#dddfbd',2)
    p.rows(148,77,91,30,6,'#cfceb1')
    p.mottle(.93,1.43,.34,1.18,.54)
    p.new('shift','#252c2e')
    p.txt((11,11,101,17),'RANGE','#ced3be',2)
    p.line((20,56,59,56,59,93,103,93),'#a4a996',4)
    for x,y,t in ((24,35,'L'),(61,35,'H'),(59,95,'N'),(100,67,'R')):
        p.txt((x-7,y,14,14),t,WHITE,1)
    p.mottle(.57,.4,.52)
    p.new('speed','#101719')
    w,h=p.w,p.h;cx=w//2;cy=h//2
    for r,c in ((121,'#737871'),(116,'#c6c8bd'),(112,'#161f21')):p.d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=c)
    for i in range(41):
        t=math.radians(138+i*6.6)
        r=86 if i%5==0 else 98
        p.line((cx+r*math.cos(t),cy+r*math.sin(t),cx+105*math.cos(t),cy+105*math.sin(t)),WHITE if i<36 else RED,3 if i%5==0 else 2)
        if i%5==0:
            x=cx+70*math.cos(t);y=cy+70*math.sin(t)
            p.txt((round(x)-12,round(y)-7,20 if i else 11,14),str(i*4),WHITE,2)
    p.txt((cx-29,81,58,14),'KM/H',WHITE,2)
    p.d.rectangle((cx-51,171,cx+51,201),fill=BLACK,outline='#688373',width=2)
    p.txt((cx-38,178,76,15),'016746',GREEN,4)
    p.d.ellipse((cx-9,cy-9,cx+9,cy+9),fill='#667272')
    p.mottle(.31,.03,.46)
    p.new('cluster','#11191a')
    w,h=p.w,p.h
    for j in range(4):
        x=63+123*(j%2);y=64+123*(j//2)
        for r,c in ((57,'#6a7470'),(54,'#313b3d'),(51,'#192224')):
            p.d.ellipse((x-r,y-r,x+r,y+r),fill=c)
        for i in range(13):
            t=math.radians(185+i*12.7)
            r=34 if i%3==0 else 41
            p.line((x+r*math.cos(t),y+r*math.sin(t),x+46*math.cos(t),y+46*math.sin(t)),WHITE if i<10 else RED,2)
        t=(3.9,4.7,5.1,4.2)[j]
        p.line((x,y,x+41*math.cos(t),y+41*math.sin(t)),RED,3)
        p.d.ellipse((x-5,y-5,x+5,y+5),fill='#909790')
        p.txt((x-24,y+16,48,13),['FUEL','OIL','VOLT','TEMP'][j],WHITE,2)
    p.mottle(.36,.04,.47)
    p.new('roadnav','#1d2827')
    w,h=p.w,p.h
    # Track up. The compass and steering cue are live pieces in MotorPose.
    d=p.d
    a=p.noise(46,45)*.7+p.noise(18,18)*.13+p.noise(6,7)*.035
    q=np.mod(a+.07,.25)<.027
    t=p.array()
    t[q]=[72,91,69]
    p.pixels(t);d=p.d
    for x in range(0,w,35):p.line((x,19,x,h-18),'#344a43')
    for y in range(16,h,35):p.line((3,y,w-5,y),'#344a43')
    d.ellipse((33,33,216,216),fill=BLACK,outline=DIMGREEN,width=2)
    d.rounded_rectangle((111,105,138,152),6,outline=GREEN,width=2)
    d.rectangle((115,111,134,119),fill=DIMGREEN,outline=GREEN,width=1)
    for x in (106,139):
        for y in (109,139):d.rounded_rectangle((x,y,x+4,y+11),2,fill=CYAN)
    for i in range(-3,4):
        t=math.radians(10*i)
        p.line((124+47*math.sin(t),124-47*math.cos(t),124+53*math.sin(t),124-53*math.cos(t)),GREEN,2)
    d.arc((76,76,172,172),238,302,fill=GREEN,width=2)
    p.line((125,155,125,175),DIMGREEN,2)
    d.rectangle((0,0,w,22),fill='#0e1a1b')
    d.rectangle((0,h-24,w,h),fill='#0e1a1b')
    heading_index(p)
    p.txt((8,5,111,12),'NAV • 4X4',GREEN,4)
    p.txt((162,5,73,12),'GNSS',CYAN,4)
    p.txt((7,h-17,71,11),'STEER',CYAN,4)
    p.txt((147,h-17,92,11),'TRUE HDG',GREEN,4)
    p.mottle(.26,.09,.43,.43)
    p.new('bank','#252d2f')
    for i,t in enumerate(('TIRE','AUTO','4 WD','LOCK','AUX')):
        y=5+48*i
        p.d.rounded_rectangle((7,y,p.w-8,y+42),radius=4,fill='#141b1c',outline='#626a69',width=2)
        p.txt((14,y+11,66,17),t,WHITE,2)
        p.d.ellipse((87,y+13,101,y+27),fill=GREEN if i in (0,1,2) else GRAY)
    p.mottle(.43,.18,.45,.73)
    p.new('drive','#32393a')
    for i,t in enumerate(('HAZ','ABS','AIR','LOCK','HEAT','AUX')):
        x=10+i*60
        p.d.rounded_rectangle((x,10,x+53,110),radius=4,fill='#1c2425',outline='#4c5758',width=3)
        p.txt((x+7,22,39,14),t,WHITE,2)
        p.d.rectangle((x+10,52,x+43,84),fill='#313c40',outline='#141c1a')
        p.line((x+14,60,x+40,60),'#70807e',4)
        p.line((x+13,99,x+40,99),RED if i==0 else GREEN if i<4 else GRAY,3)
    p.mottle(.58,.47,.45)
    p.new('roadid','#272e2e')
    p.d.rectangle((3,3,p.w-4,p.h-4),outline='#a7ac9a',width=2)
    p.txt((11,11,p.w-22,p.h-22),'07 / 1284','#e2dfc0',1)
    p.mottle(.93,1.23,.46)
    p.new('radio','#0e201f')
    p.txt((8,9,92,13),'FIELD NET',GREEN,4)
    p.txt((8,32,110,14),'SQ  12  ON',GREEN,4)
    p.txt((138,12,98,31),'CH 4',YELLOW,4)
    p.mottle(.27,.12,.43)
    p.new('jeepflag','#6b725b')
    p.d.polygon([(9,9),(111,9),(111,77),(61,111),(9,77)],outline='#d7d2b8',width=5)
    p.d.polygon([(20,66),(61,26),(102,66),(91,74),(61,45),(30,74)],fill='#d4cda9')
    p.d.polygon([(44,75),(61,60),(78,75),(61,89)],fill='#c88a37')
    p.mottle(1.17,1.43,.46,.95,.46)
