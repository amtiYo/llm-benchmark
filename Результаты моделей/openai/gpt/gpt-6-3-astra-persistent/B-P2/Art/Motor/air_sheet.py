"""Airlift-command livery and airframe panel trim."""
import numpy as np
import random
from PIL import Image,ImageDraw

def build_air(p):
    p.new('skin','#f0f0ee')
    w,h=p.w,p.h
    for y in (3,h-4):p.seam(0,y,w,y)
    for x in (4,w-5):p.seam(x,0,x,h)
    for x in range(10,w-8,11):
        for y in (9,h-10):
            p.line((x,y,x+1,y),'#878986')
            p.line((x,y+1,x+1,y+1),'#fffffe')
    for y in range(20,h-11,14):
        for x in (9,w-10):
            p.line((x,y,x+1,y),'#8d908b')
            p.line((x,y+1,x+1,y+1),'#fffffe')
    p.d.rounded_rectangle((w-74,h-58,w-22,h-19),radius=6,outline='#c0c1be',width=2)
    for xx in (w-68,w-29):
        for yy in (h-51,h-25):p.screw(xx,yy,2)
    p.mottle(.42,.14,.12,.6,.22)
    p.new('flight','#a1a39f')
    p.txt((9,10,360,37),'AIRLIFT   COMMAND','#262d2e',2,False,tracking=11)
    p.mottle(.72,.18,.11)
    p.new('vent','#262a2b')
    w,h=p.w,p.h
    for y in range(1,h,13):
        for j in range(8):
            c=137-j*11
            p.line((0,y+j,w,y+j),(c,c+3,c+3))
        p.line((0,y,w,y),'#bbbfbe')
    for x in (10,121,238):
        p.line((x,0,x,h),'#282b2b',8)
        p.line((x+1,0,x+1,h),'#848888',4)
        for y in (9,h-10):p.screw(x,y,3)
    p.mottle(1.05,.44,.61,.7,.76)
    p.new('glass','#8eaab7')
    x,y=p.grid()
    cm=y/p.h+.17*x/p.w
    t=142+np.maximum(0,(.58-cm))*137+27*np.sin(cm*4.38)
    t+=p.noise(32,13)*3.2+p.noise(23,11)*1.5
    p.pixels(np.stack((t*.78,t*.93,t),axis=2))
    p.mottle(.39,0,.52,.7,.52)
    p.new('roundel','#a9aeab')
    w,h=p.w,p.h
    for i,c in enumerate(('#1e292d','#b6bbb6','#293738')):
        m=3+6*i
        p.d.ellipse((m,m,w-m-1,h-m-1),fill=c)
    p.d.polygon([(17,62),(42,41),(94,40),(53,56),(81,66),(43,66)],fill='#b9bfb8')
    p.d.polygon([(88,63),(57,96),(55,73)],fill='#bf944a')
    p.mottle(.69,.33,.32)
    p.new('tail','#9fa4a2')
    w,h=p.w,p.h
    p.d.rectangle((0,0,w,26),fill='#222d2e')
    p.d.rectangle((0,29,w,39),fill='#c18d3f')
    p.txt((17,54,213,94),'D7','#253233',3,True)
    p.txt((19,158,209,29),'LIFT   WING','#273131',2)
    p.txt((21,196,205,29),'076 • 1417','#242c2c',1)
    p.mottle(.59,.43,.24)
    p.new('intake','#a23428')
    p.txt((6,6,p.w-12,18),'DANGER','#f4e3c3',3)
    p.txt((11,35,p.w-22,13),'INTAKE','#dfccad',2)
    p.mottle(.53,.43,.18)
    p.new('rescue','#d8b15d')
    p.txt((7,18,81,22),'RESCUE','#30312b',3)
    p.d.polygon([(91,6),(117,28),(91,51)],fill='#35362d')
    p.mottle(.73,.59,.19)
    p.new('step','#8e9694')
    p.txt((6,18,p.w-12,22),'NO STEP','#2a3334',2)
    p.mottle(.49,.24,.14)
    p.new('roundwarn','#303539')
    p.d.polygon([(5,6),(54,6),(29,52)],outline='#efa23a',width=4)
    p.txt((59,7,p.w-65,17),'AIR','#ccbfa7',3)
    p.rows(59,29,p.w-66,22,4,'#c7c6bb')
    p.mottle(.68,.27,.25)
    p.new('flap','#e4e6e5')
    w,h=p.w,p.h
    for y in (3,12,h-7,h-14):
        p.seam(0,y,w,y)
        for x in range(12,w-5,10):
            p.line((x,y+3,x+1,y+3),'#90918f')
    for x in (3,w//2,w-5):
        p.seam(x,0,x,h)
        for y in range(15,h-7,11):
            p.line((x+3,y,x+4,y),'#858981')
    for x in (32,88,157,210):
        p.d.rounded_rectangle((x,31,x+19,62),radius=4,outline='#a0a4a4')
    p.mottle(.65,.39,.39,.68,.94)
