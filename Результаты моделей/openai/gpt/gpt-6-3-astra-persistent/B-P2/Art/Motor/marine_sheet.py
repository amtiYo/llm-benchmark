"""Charcoal inflatable fabric, deck nonskid and patrol boat instruments."""
from flight_sheet import *
def build_marine(p):
    p.new('hypalon','#d4d0c6')
    x,y=p.grid()
    t=212+p.noise(41,36)*7+p.noise(4,26)*3+p.noise(4,2)*5
    t+=np.sin(2.6*x)*3+np.cos(2.1*y)*4
    t-=((x%77)<4)*12
    t+=np.clip(1-y/p.h,0,1)*18
    p.pixels(np.repeat(t[:,:,None],3,axis=2))
    p.mottle(.98,.61,.19,1.3,.24)
    p.new('salt','#b4b2a8')
    x,y=p.grid();w,h=p.w,p.h
    t=137+p.noise(24)*4+p.noise(7,25)*6+p.noise(2)*7
    t+=np.clip((1-y/p.h+.05),0,1)*82
    t+=np.clip((y/p.h-.75)*5.5+p.noise(23,9)*.32+p.noise()*0.14,0,1)*30
    p.pixels(np.stack((t*.96,t*.99,t),axis=2))
    p.mottle(1.02,1.05,.26,1.18,.53)
    p.new('marine','#b8bbb6')
    w,h=p.w,p.h
    for i in range(-h,w+1,19):
        for j in range(-h,w+1,19):
            if 0<=i+j<2*w and 0<=i-j<2*h:
                x=(i+j)//2;y=(i-j)//2
                p.line((x-4,y,x,y-4,x+4,y),'#e9e9df',2)
                p.line((x-4,y,x,y+4,x+4,y),'#737571',2)
    for x in (9,w-9):
        for y in (10,h-10):p.screw(x,y,5,True)
    p.mottle(.86,.95,.42,1.4,.4)
    p.new('trim','#1b2428')
    w,h=p.w,p.h
    for i,t in enumerate(('AUTO','TRIM','PORT','STBD')):
        x=11;y=12+i*59
        p.d.rounded_rectangle((x,y,x+98,y+49),radius=6,fill=BLACK,outline='#5f6b6d',width=2)
        p.txt((x+10,y+8,78,15),t,GREEN if i<2 else WHITE,4)
        for j in range(6):p.d.rectangle((x+9+14*j,y+31,x+19+14*j,y+40),fill=CYAN if j<4-i//2 else '#555950')
    p.mottle(.37,.1,.36)
    p.new('ribnumber','#353c3d')
    w,h=p.w,p.h
    p.txt((10,13,170,90),'R-14','#dbdfd1',0,True,tracking=8)
    p.txt((195,15,168,28),'LITTORAL','#c2c8b7',2,False,tracking=12)
    p.line((195,49,362,49),'#c57f39',5)
    p.txt((196,59,164,18),'GROUP  /  04','#b9bdad',1)
    p.rows(194,86,170,24,4,'#959e90')
    p.mottle(1.21,1.83,.43,1.24,.5)
    p.new('outboard','#2d3335')
    p.txt((10,11,166,73),'290','#e2dfd1',3,True)
    p.txt((188,15,52,49),'V6','#c3c4b8',1)
    p.txt((186,71,55,14),'TURBO','#d6d4c9',2)
    p.d.rectangle((9,90,p.w-9,94),fill='#cf5434')
    p.txt((9,99,p.w-18,14),'MARINE   DRIVE','#c3c9c4',2,False,tracking=15)
    p.mottle(.77,.56,.63,.89,.53)
    p.new('marineflag','#3e4543')
    p.d.polygon([(7,6),(p.w-7,6),(p.w-8,68),(61,115),(8,68)],outline='#cdcab4',width=5)
    p.d.ellipse((50,17,71,37),outline='#e3dec8',width=5)
    p.line((61,36,61,83),'#d0d5c6',8)
    p.line((37,45,84,45),'#d0d5c6',6)
    p.line((29,64,61,84,94,64),'#d0d5c6',7)
    p.d.polygon([(27,72),(23,53),(41,59)],fill='#ce7540')
    p.d.polygon([(96,72),(99,53),(82,59)],fill='#ce7540')
    p.mottle(.98,.77,.39,.94,.33)
    p.new('rpms','#13191c')
    w,h=p.w,p.h;cx=w//2;cy=h//2
    for r,col in ((119,'#545d60'),(112,'#c6c6ba'),(109,'#1b2427')):
        p.d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=col)
    for j in range(41):
        t=math.radians(130+j*6.5)
        r=81 if j%5==0 else 94
        p.line((cx+r*math.cos(t),cy+r*math.sin(t),cx+105*math.cos(t),cy+105*math.sin(t)),WHITE if j<32 else RED,3 if j%5==0 else 2)
        if j%5==0:
            x=cx+70*math.cos(t);y=cy+70*math.sin(t)
            p.txt((round(x)-5,round(y)-8,11,16),str(j//5),WHITE if j<32 else RED,1)
    p.txt((cx-28,81,56,13),'RPM',WHITE,2)
    p.txt((cx-29,99,58,8),'x1000',GRAY,4)
    p.txt((cx-21,151,42,12),'V 6',CYAN,3)
    p.d.rounded_rectangle((cx-43,182,cx+43,209),radius=4,fill='#0e1c20',outline='#687778')
    p.txt((cx-33,189,66,13),'48.2 H',CYAN,4)
    p.d.ellipse((cx-9,cy-9,cx+9,cy+9),fill='#879292')
    p.mottle(.34,.08,.53)
    p.new('sonar','#0e2228')
    w,h=p.w,p.h
    for x in range(12,w-3,23):p.line((x,32,x,h-32),'#24464c',1)
    for y in range(37,h-32,21):p.line((8,y,w-12,y),'#24464c',1)
    # Bow-station training arc, with moving bearing mark and compass card.
    p.d.ellipse((33,33,216,216),fill=BLACK,outline=DIMGREEN,width=2)
    p.d.arc((74,74,175,175),190,350,fill=CYAN,width=2)
    for i in range(-4,5):
        t=math.radians(20*i)
        p.line((124+42*math.sin(t),124-42*math.cos(t),124+52*math.sin(t),124-52*math.cos(t)),CYAN,2)
    p.line([(125,99),(113,113),(113,150),(136,150),(136,113),(125,99)],GREEN,2)
    p.d.ellipse((118,110,131,123),outline=CYAN,width=2)
    p.d.rectangle((118,129,130,142),fill=DIMGREEN)
    p.line((124,154,124,175),DIMGREEN,2)
    p.txt((11,6,97,13),'RWS • NAV',CYAN,4)
    p.txt((163,6,75,13),'TRUE',GREEN,4)
    p.line((10,23,w-10,23),CYAN,2)
    p.line((10,221,w-10,221),CYAN,2)
    p.txt((11,228,87,13),'BEARING',WHITE,4)
    p.txt((135,228,99,13),'BOW / ON',CYAN,4)
    heading_index(p)
    p.mottle(.23,.04,.47,.44)
    p.new('mil','#535c53')
    p.txt((5,7,111,25),'M-45','#dbdac3',1,True)
    p.rows(8,38,103,13,3,'#b3b69e')
    p.mottle(1.11,1.23,.42)
    p.new('oils','#be743a')
    p.txt((7,6,109,17),'CAUTION','#262826',3)
    p.rows(8,31,104,19,4,'#30332c')
    p.mottle(.85,.96,.46)
    p.new('boxplate','#535b47')
    p.txt((6,11,108,27),'17 / 81','#dfcc78',1,True)
    p.txt((8,49,105,14),'LINKED','#dbc774',2,False,tracking=5)
    p.rows(9,72,103,32,5,'#c8b766')
    p.mottle(1.2,1.3,.34)
