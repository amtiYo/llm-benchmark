"""Vehicle-specific paint, inspection stencils and glass."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np
import random,math
from pathlib import Path
from scipy.ndimage import gaussian_filter

def build_land(p):
    p.new('camo')
    def form(f):
        return p.noise(62*f,49*f)*1.2+p.noise(26*f,21*f)*.54+p.noise(13*f,10*f)*.24+p.noise(5*f)*.073+p.noise(2.2*f)*.044
    x,y=p.grid()
    a,b,c=form(.86),form(.61),form(1.05)
    t=np.zeros((p.h,p.w,3))
    t[:]=(183,188,171)
    t[a>.57]=(229,216,195)
    t[(b>.69)&(a<.83)]=(133,140,132)
    t[(a<-.83)&(c>-.4)]=(101,108,106)
    t[(c<-1.12)&(b<-.34)]=(210,200,170)
    t=gaussian_filter(t,(.69,.69,0))
    m=np.clip((y/p.h-.63)*2.8+form(.65)*.027,0,1)[:,:,None]
    t=t*(1-m*.57)+np.array([142,128,115])*m*.57
    p.pixels(t)
    p.mottle(.94,.48,0,.7,.42)
    p.new('dust')
    x,y=p.grid()
    t=np.zeros((p.h,p.w,3))
    t[:]=(237,236,230)
    m=np.clip((y/p.h-.42)*2.2+p.noise(34,12)*.15+p.noise(5,3)*.06+p.noise()*.069,0,1)[:,:,None]
    t=t*(1-.89*m)+np.array([154,135,116])*.89*m
    p.pixels(t)
    p.mottle(1.27,1.31,.59,1.3,1)
    p.new('tire','#b4b1a7')
    d=p.d;w,h=p.w,p.h;cx=w*.5;cy=h*.5
    def rim(r,c,width=1):d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=c,width=width)
    for r in (120,114,92,87,76,68):
        rim(r,'#7c7b74',2);rim(r-2,'#d7d4cb')
    for j in range(50):
        a=j*math.tau/50
        p.line((cx+76*math.cos(a),cy+76*math.sin(a),cx+84*math.cos(a),cy+84*math.sin(a)),'#85827d',3)
    font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Black.ttf',13)
    for text,theta in [('G R I F F I N',-90),('R 2 0   •   3 6 5 / 8 5',90),('R T • 8',180),('M + S',0)]:
        for i,ch in enumerate(text):
            ang=theta+(i-.5*(len(text)-1))*6.5
            cx0=cx+104*math.cos(math.radians(ang));cy0=cy+104*math.sin(math.radians(ang))
            img=Image.new('L',(21,21));q=ImageDraw.Draw(img);q.text((10,10),ch,font=font,fill=255,anchor='mm')
            img=img.rotate(-ang-90,Image.Resampling.BICUBIC)
            p.image.paste('#77736c',(round(cx0)-10,round(cy0)-9,round(cx0)+11,round(cy0)+12),img)
            p.image.paste('#dcd6c7',(round(cx0)-10,round(cy0)-10,round(cx0)+11,round(cy0)+11),img)
    p.mottle(.97,.54,.75,1.32,.42)
    p.new('perforate','#bfc1ba')
    for y in range(-2,p.h+5,9):
        for x in range(-8,p.w+5,11):
            a=x+(5 if (y+2)%18==0 else 0)
            p.d.ellipse((a-4,y-4,a+4,y+4),fill='#e8e5db')
            p.d.ellipse((a-4,y-5,a+4,y+3),fill='#2d302f')
            p.d.ellipse((a-3,y-4,a+3,y+1),fill='#171a1b')
    p.mottle(.79,.3,.67,1,.41)
    p.new('lens')
    x,y=p.grid();r=np.sqrt((x-61)**2+(y-61)**2)
    a=np.arctan2(y-61,x-61)
    q=128+55*np.cos(a*6.0)+24*np.sin(a*21)+21*np.cos((x-61)*.93)+20*np.sin((y-61)*.7)+38*np.sin(r*.37)
    q[r>54]=q[r>54]*.36+96
    q[r<16]=206;q[r<10]=129;q[r<4]=251
    p.pixels(np.repeat(q[:,:,None],3,axis=2))
    p.mottle(.42,.3,.26)
    p.new('infra')
    x,y=p.grid();r=np.sqrt((x-61)**2+(y-61)**2)
    t=57+10*np.cos(r*.71)+29*np.maximum(0,(67-y)/62)+23*np.maximum(0,(r-34)/23)
    t+=np.exp(-((x-40)**2+(y-27)**2)/220)*106
    t+=np.exp(-((x-47)**2+(y-37)**2)/23)*114
    t+=np.exp(-((x-71)**2+(y-91)**2)/41)*66
    p.pixels(np.stack((t*.67,t*.97,t),axis=2))
    p.mottle(.22,.04,.58)
    p.new('armor','#e2e1d7')
    w,h=p.w,p.h
    for i in range(4):
        col=['#929386','#dfdfd5','#fafaf2','#cdcdc4'][i]
        p.d.rounded_rectangle((i,i,w-1-i,h-1-i),radius=7,outline=col,width=1)
    for x in (11,w-11):
        for y in (11,h//2,h-11):
            p.screw(x,y,5,True)
    p.mottle(.88,1.23,.54,1.18,.68)
    p.new('mark','#555f53')
    p.txt((9,10,106,99),'17','#e2dfc3',0,True)
    p.txt((123,20,110,24),'A  •  28','#e0dcc3',1)
    p.txt((124,56,110,17),'LANCER','#dedac0',2)
    p.rows(123,81,109,26,4,'#afb09a')
    p.mottle(1.05,1.8,.46)
    p.new('chevron','#555d51')
    d=p.d
    d.polygon([(7,88),(61,28),(114,88),(114,115),(61,56),(7,115)],fill='#d3ceac')
    p.txt((39,5,45,17),'A7','#e4dfc0',2)
    p.mottle(1.11,1.56,.6)
    p.new('bridge','#494d40')
    p.d.ellipse((1,1,p.w-2,p.h-2),fill='#cb9d43',outline='#2d302a',width=4)
    p.d.ellipse((7,7,p.w-8,p.h-8),outline='#33342c',width=2)
    p.txt((23,32,77,59),'28','#272922',1)
    p.mottle(.89,.97,.5)
    p.new('warningplate','#ede1bd')
    w,h=p.w,p.h
    p.d.rectangle((1,1,w-2,h-2),outline='#242c29',width=3)
    p.d.rectangle((8,7,w-9,35),fill='#ac3b24')
    p.txt((14,12,w-28,19),'WARNING','#f7edd1',2)
    p.rows(10,44,w-20,48,8,'#393c34')
    p.code(12,94,w-24,16,'#282e2b')
    p.mottle(.96,.54,.32)
    p.new('tag','#292e2d')
    w,h=p.w,p.h
    p.d.rectangle((3,3,w-4,h-4),outline='#c2baa7',width=2)
    p.txt((13,12,w-26,28),'28 / A7','#e0d9bd',1)
    p.txt((12,49,w-24,10),'TECH. INSPECTION','#d5d3ba',2)
    p.rows(13,66,w-26,39,7,'#b8b59f')
    p.mottle(.87,.41,.42)
    p.new('license','#252d2b')
    w,h=p.w,p.h
    p.d.rectangle((3,3,w-4,h-4),outline='#c9c4aa',width=2)
    p.txt((11,9,w-22,h-18),'04 • 6281','#e6e2c7',1)
    p.mottle(.84,.72,.44)
    p.new('code','#585f52')
    p.txt((7,9,p.w-14,p.h-18),'04-6281','#d9d4bb',2,True)
    p.mottle(.9,.89,.34)
    p.new('initial','#e9c03f')
    p.txt((8,8,p.w-16,p.h-16),'LIFT','#2e342e',3)
    p.mottle(1.3,1.12,.39)
