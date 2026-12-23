"""Original display faces, cockpit instruments and rotary-wing markings."""
import math,random
import numpy as np
GREEN='#75eca3'
LIME='#86ffd0'
DIMGREEN='#357353'
BLACK='#0d1516'
COAL='#171e21'
WHITE='#dbdfda'
YELLOW='#ffb749'
RED='#fd4832'
GRAY='#7c8380'
CYAN='#82d5de'
def heading_card(p):
    """Rotating compass annulus shared by all four instrument panels."""
    from PIL import Image,ImageDraw,ImageFont
    from atlas import FONT,FONTS
    p.new('compass',BLACK)
    a=p.w*.5-.5
    p.d.ellipse((a-120,a-120,a+120,a+120),outline=DIMGREEN,width=2)
    p.d.ellipse((a-81,a-81,a+81,a+81),outline=DIMGREEN,width=1)
    labels=('N','03','06','E','12','15','S','21','24','W','30','33')
    for i in range(72):
        x=math.sin(i*math.tau/72);y=-math.cos(i*math.tau/72)
        major=i%6==0
        r=105 if major else 110 if i%2==0 else 114
        p.line((a+r*x,a+r*y,a+119*x,a+119*y),LIME if major else GREEN,3 if major else 2)
        if not major:continue
        # Place each numeral tangentially. It reads upright under the index
        # mark as the vehicle reaches the corresponding heading.
        text=labels[i//6]
        f=ImageFont.truetype(str(FONT/FONTS[1]),74)
        bb=f.getbbox(text);mask=Image.new('L',(bb[2]-bb[0],bb[3]-bb[1]))
        ImageDraw.Draw(mask).text((-bb[0],-bb[1]),text,255,f)
        size=(25,16) if len(text)==2 else (16,17)
        mask=mask.resize(size,Image.Resampling.LANCZOS)
        mask=mask.rotate(-i*5,Image.Resampling.BICUBIC,expand=True)
        col=YELLOW if i==0 else (CYAN if i%18==0 else LIME)
        origin=(round(a+93*x-mask.width*.5),round(a+93*y-mask.height*.5))
        p.image.paste(Image.new('RGB',mask.size,col),origin,mask)
    p.mottle(.15,.01,.09,.19)

def heading_index(p,cy=124):
    # The card radius occupies 89 atlas pixels on the two smaller displays.
    x=p.w//2
    p.d.polygon([(x-9,cy-99),(x+9,cy-99),(x,cy-88)],fill=YELLOW)
    for s in (-1,1):
        p.line((x+s*91,cy,x+s*102,cy),GREEN,2)
        p.line((x+44*s,cy-45,x+39*s,cy-40),DIMGREEN,2)

def display(p):
    p.new('radar',BLACK)
    d=p.d;w,h=p.w,p.h
    cx=w//2;cy=h//2
    for i,r in enumerate((41,76,151)):
        d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=DIMGREEN,width=1 if i<2 else 2)
    for i in range(8):
        t=i*math.tau/8
        p.line((cx+20*math.cos(t),cy+20*math.sin(t),cx+78*math.cos(t),cy+78*math.sin(t)),DIMGREEN,2)
    for s in (-1,1):
        p.line((cx,cy-16,cx+3*s,cy,cx+15*s,cy+6,cx+3*s,cy+4,cx,cy+15),LIME,2)
        p.line((cx,cy+9,cx+8*s,cy+13),LIME,2)
        p.line((cx+16*s,cy-19,cx+52*s,cy-77),DIMGREEN)
        p.line((cx+155*s,cy,cx+166*s,cy),GREEN,2)
        d.arc((cx-88,cy-88,cx+88,cy+88),200,339,fill=GREEN,width=2)
    p.line((cx,cy-22,cx,cy-86),GREEN,3)
    p.line((cx-10,cy-68,cx,cy-87,cx+10,cy-68),GREEN,3)
    p.line((cx-13,cy-157,cx,cy-146,cx+13,cy-157),YELLOW,4)
    for i,t in enumerate(('NAV','BRT','GRID','RNG','SYS')):
        x=15+i*72
        if not i:d.rectangle((x-3,6,x+55,29),outline=LIME,width=2)
        p.txt((x,11,52,13),t,GREEN,4)
    for i,t in enumerate(('PLAN','TSD','ACQ','HDG','RDR')):
        x=15+i*72
        p.txt((x,h-24,50,13),t,GREEN,4)
        if i==3:d.rectangle((x-4,h-29,x+55,h-6),outline=GREEN,width=2)
    for i,t in enumerate(('A','U','T','O')):
        p.txt((9,129+29*i,14,16),t,CYAN,4)
    for i,t in enumerate(('V','T','S')):
        p.txt((w-23,147+29*i,14,16),t,GREEN,4)
    p.txt((16,42,45,13),'TRUE',YELLOW,4)
    p.txt((304,42,56,13),'TAC 2',GREEN,4)
    p.txt((13,319,56,13),'LINK',CYAN,4)
    p.txt((301,319,61,13),'SAFE',GREEN,4)
    p.mottle(.19,.012,.27,.25)
    p.new('engines',BLACK)
    w,h=p.w,p.h;d=p.d
    for i,t in enumerate(('FLT','ENG','FUEL','UTIL','DATA')):
        x=17+i*72
        p.txt((x,11,49,13),t,GREEN,4)
        if i==1:d.rectangle((x-4,5,x+53,29),outline=LIME,width=2)
    p.line((10,37,w-10,37),DIMGREEN,2)
    for g,name in enumerate(('TRQ','TGT','RPM')):
        x=64+123*g
        p.txt((x-26,54,52,14),name,CYAN,4)
        for t in range(11):
            y=92+int(14.5*t)
            for s in (-1,1):p.line((x+10*s,y,x+((17 if t%2==0 else 13)*s),y),GREEN,2)
        for k,s in enumerate((-1,1)):
            xc=x+s*27
            d.rectangle((xc-8,90,xc+8,236),outline=GREEN,width=2)
            d.rectangle((xc-7,91,xc+7,105),fill=RED)
            d.rectangle((xc-7,105,xc+7,114),fill=YELLOW)
            if g==2:
                yy=118+k*3
                d.rectangle((xc-5,yy,xc+5,232),fill=GREEN)
                p.line((xc-12,yy,xc+12,yy),WHITE,2)
                p.txt((xc-20,250,41,17),'99',GREEN,4)
            else:
                # The TRQ and TGT indicators move along these fixed tapes.
                for y in range(123,234,11):
                    d.rectangle((xc-5,y,xc+5,y+6),fill=DIMGREEN)
                p.txt((xc-12,250,24,17),str(k+1),GREEN,4)
        p.line((x-51,282,x+51,282),DIMGREEN,2)
    for j,t in enumerate(('OIL  71','HYD  1','AUX GEN')):
        x=13+j*121
        d.rectangle((x,298,x+106,328),outline=DIMGREEN,width=2)
        p.txt((x+9,306,89,13),t,LIME,4)
    p.txt((12,350,137,12),'STATUS  NORM',GREEN,4)
    p.txt((245,350,112,12),'PWR  28.1V',GREEN,4)
    p.mottle(.21,.02,.31,.31)
    p.new('alerts',COAL)
    d=p.d;w,h=p.w,p.h
    values=['FLT DIR','FUEL','ALT','RPM','HYD','INV','FIRE','GEAR','MAIN','BUS','TEMP','GEN','EXT','OIL','NAV','WARN','RDR','COMM']
    for i,t in enumerate(values):
        x=6+61*(i%6);y=5+37*(i//6)
        c=('#69726f' if i not in (0,7,10,14,16,17) else GREEN if i!=10 else YELLOW)
        d.rounded_rectangle((x,y,x+55,y+34),radius=3,fill='#0a1113',outline='#3a4143',width=2)
        p.txt((x+6,y+11,43,12),t,c,2)
    p.mottle(.31,.06,.37)
    p.new('radios','#131b1c')
    d=p.d;w,h=p.w,p.h
    for i,(tag,freq,c) in enumerate((('COM 1','124.950',GREEN),('COM 2','132.275',YELLOW))):
        x=11+i*183
        d.rectangle((x,10,x+170,110),outline='#424d4d',width=3)
        p.txt((x+10,20,74,14),tag,c,4)
        p.txt((x+10,46,149,35),freq,c,4)
        for j in range(11):d.rectangle((x+11+j*14,94,x+19+j*14,101),fill=c if j<8 else DIMGREEN)
    p.mottle(.28,.11,.44,.53)
    for key,labels in [('breaker',['MASTER','BATT','BUS A','BUS B','AUX','GEN 1','GEN 2']),('autopilot',['ALT','HDG','SAS','ATT','RALT','TAC','NAV'])]:
        p.new(key,'#32393c')
        d=p.d;w,h=p.w,p.h
        for x in (9,w-10):
            for y in (10,h-11):p.screw(x,y,5,True)
        for i,t in enumerate(labels):
            x=38+50*i
            p.txt((x-20,17,40,11),t,WHITE,2)
            d.ellipse((x-15,47,x+15,77),outline='#14181a',width=6)
            d.ellipse((x-12,49,x+12,74),outline=GRAY,width=2)
            p.txt((x-14,91,30,10),'ON' if i%2 else 'AUTO',WHITE,2)
        p.line((18,35,w-18,35),GRAY,2)
        p.mottle(.58,.42,.71,.72)
    p.new('attitude','#10171b')
    d=p.d;w=p.w//2
    for r,col in ((121,'#7f8788'),(114,'#1c282f'),(97,'#5189ac')):
        d.ellipse((w-r,w-r,w+r,w+r),fill=col)
    d.pieslice((w-97,w-97,w+97,w+97),0,180,fill='#966440')
    for i in range(24):
        t=i*math.tau/24
        r=98 if i%2==0 else 103
        p.line((w+r*math.cos(t),w+r*math.sin(t),w+111*math.cos(t),w+111*math.sin(t)),WHITE,3)
    p.line((28,w,221,w),WHITE,4)
    for i in (-3,-2,-1,1,2,3):
        q=w+i*21
        for s in (-1,1):
            p.line((w+5*s,q,w+27*s,q),WHITE,2)
            p.txt((w+s*42-7,q-4,14,9),str(abs(i)*10),WHITE,2)
    p.mottle(.23,.05,.6)
    p.new('dial','#151d20')
    d=p.d;w=p.w//2
    for i in range(3):d.ellipse((3+i*5,3+i*5,p.w-4-i*5,p.h-4-i*5),outline=['#666b6b','#252728','#353f42'][i],width=4)
    for i in range(51):
        t=math.radians(137+5.25*i)
        r=82 if i%5==0 else 98
        p.line((w+r*math.cos(t),w+r*math.sin(t),w+107*math.cos(t),w+107*math.sin(t)),WHITE if i<43 else RED,3 if i%5==0 else 2)
        if i%5==0:
            x=w+70*math.cos(t);y=w+70*math.sin(t)
            p.txt((round(x)-9,round(y)-7,17,13),str(2*i),WHITE,2)
    p.txt((96,79,57,12),'SPEED',WHITE,2)
    p.txt((97,158,56,11),'KTS',WHITE,1)
    p.txt((98,193,54,12),'BW 041',GRAY,4)
    d.ellipse((w-9,w-9,w+9,w+9),fill='#585b57')
    p.mottle(.35,.03,.5)
    heading_card(p)
    p.new('status','#1e282a')
    for i,t in enumerate(('PWR','MAIN','AUX','SYS','ARM','BRT')):
        y=9+i*39
        p.d.rectangle((10,y,111,y+31),fill=BLACK,outline='#454a48',width=2)
        p.txt((22,y+7,76,15),t,GREEN if i not in (4,5) else YELLOW,4)
    p.mottle(.3,.16,.4,.73)
    p.new('sill','#b9b9b0')
    x,y=p.grid()
    t=np.zeros((p.h,p.w,3))+182
    t+=p.noise(4,21)[:,:,None]*8+p.noise(2,7)[:,:,None]*3
    t-=((x%4==0)|(y%4==0))[:,:,None]*24
    p.pixels(t);p.mottle(.8,.19,.56,1.3,.24)
    p.new('strike','#45504b')
    p.txt((8,8,90,104),'38','#c2c8a9',0,True)
    p.txt((109,13,129,20),'STRIKE','#c5c6ae',2,False,tracking=8)
    p.txt((109,47,128,14),'AVN  /  04','#bfc4a9',1)
    p.line((110,68,237,68),'#b2b59b',2)
    p.rows(110,77,122,31,6,'#a4aa96')
    p.mottle(1.11,1.21,.38,.9,.4)
    p.new('pilot','#292f2f')
    p.txt((8,8,p.w-16,15),'EMERGENCY EXIT','#f7b041',2)
    p.txt((11,32,p.w-22,14),'RELEASE / PULL','#e7e2c9',2)
    p.mottle(.7,.47,.42)
    p.new('rotor','#aa3428')
    p.d.rectangle((3,3,p.w-4,p.h-4),outline='#dbcbb1',width=2)
    p.txt((10,13,p.w-20,31),'DANGER   ROTOR','#e9dfc9',2)
    p.mottle(.91,.42,.32)
    p.new('heli','#ededde')
    d=p.d
    for x in (7,p.w-9):
        for y in range(8,p.h-7,18):p.screw(x,y,2,True)
    for y in (7,p.h-9):
        for x in range(15,p.w-13,17):p.screw(x,y,2,True)
    d.rounded_rectangle((21,16,p.w-22,p.h-16),radius=16,outline='#b7bcb5',width=2)
    for x in (39,p.w-39):
        for y in (42,p.h-44):
            d.rectangle((x-9,y-6,x+9,y+6),fill='#c0c6c1',outline='#787d72')
            p.screw(x,y,4,True)
    p.mottle(.97,1.03,.22,1.1,.58)
    p.new('equipment','#3c4243')
    d=p.d;w,h=p.w,p.h
    d.rounded_rectangle((5,4,w-6,h-6),radius=17,outline='#1e2526',width=4)
    p.txt((32,17,w-64,21),'FLIGHT CONTROL','#cbcdbd',2)
    p.line((25,47,w-25,47),'#a6ab9f',2)
    for i,t in enumerate(('TEST','SYS','GAIN','BRT','VOL','ACK','AIR','NAV','AUX')):
        x=53+(i%3)*70;y=75+(i//3)*61
        p.txt((x-18,y-18,36,9),t,WHITE,2)
        d.rounded_rectangle((x-15,y-3,x+15,y+25),radius=5,fill='#1d2626',outline='#a3a99b')
        p.line((x-8,y+5,x+8,y+5),'#768179',2)
    for x in (18,w-19):
        for y in (18,h-20):p.screw(x,y,5)
    p.mottle(.5,.31,.68,.86,.37)
    p.new('flare','#4f564a')
    for i in range(4):
        for j in range(5):
            x=i*27+8;y=j*22+7
            p.d.rounded_rectangle((x,y,x+23,y+18),radius=3,fill='#191d1b',outline='#71796a',width=2)
            p.d.ellipse((x+7,y+6,x+16,y+14),fill='#0e1111')
    p.mottle(.7,.54,.42)
    p.new('beam','#cc9d32')
    p.stripe(p.w,p.h,pitch=44)
    p.mottle(1.21,1.3,.44)
