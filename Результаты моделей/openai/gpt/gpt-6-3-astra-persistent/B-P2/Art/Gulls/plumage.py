"""Paint a 1024 square plumage sheet without photographs or borrowed models."""
from pathlib import Path
import sys
import os
from math import *
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=ROOT/'Content'/'Models'
sys.path.insert(0,str(HERE.parent/'People'))
import fabric
from fabric import c as rgb,norm,sat,mix
TILES={
    'down': (0,0,512,512),
    'coverts': (0,512,512,512),
    'mirror': (512,0,128,512),
    'primaries': (640,0,128,512),
    'secondaries': (768,0,128,512),
    'tail': (896,0,128,512),
    'rest': (512,512,256,512),
    'bill': (768,512,256,128),
    'chin': (768,640,256,128),
    'eye': (768,768,128,128),
    'legs': (896,768,128,128),
    'face': (768,896,128,128),
    'plain': (896,896,128,128),
}
def activate():
    fabric.TILES.clear()
    fabric.TILES.update(TILES)
    fabric.RES=1024
def ramp(x):
    x=sat(x)
    return x*x*(3-2*x)
class Plume:
    def __init__(self,key):
        x,y,w,h=TILES[key]
        self.w=w;self.h=h
        self.key=key
        self.r=np.random.default_rng(4139+7*x+y)
        y,x=np.mgrid[0:h,0:w].astype(np.float32)
        self.x=x;self.y=y
        self.u=(x-5.5)/(w-12);self.v=(y-5.5)/(h-12)
    def noise(self,w=1,h=None):
        h=h or w
        if w==h==1:return self.r.standard_normal((self.h,self.w))
        grid=self.r.standard_normal((max(2,round(self.h/h)),max(2,round(self.w/w))))
        return norm(nd.zoom(grid,(self.h/grid.shape[0],self.w/grid.shape[1]),order=2,mode='grid-wrap'))
    def contour(self):
        # A field of overlapping, tapered contour feathers. Their broad
        # vanes share a tip line and run in the same direction as the UVs.
        u,v=self.u,self.v
        pale=self.key in ('face','down')
        x=self.x+.52*self.noise(4)+1.4*self.noise(25)
        y=self.y+.93*self.noise(3)+1.8*self.noise(32)
        depth=self.noise(6,29)*.016+self.noise(26)*.021+self.noise()*.016
        fraction=.012
        if pale:
            color='f3f2ed' if self.key=='down' else 'fbf9f4'
            layers=[(21,46,.051),(11,24,.024)]
        else:
            color='c7cdd0'
            layers=[(36,52,.106),(17,32,.048)]
        for w,h,strength in layers:
            # Fold in two staggered rows to cover the scalloped ends.
            section=0.
            for j in (0,1):
                column=(x/w-j*.5+.059*np.cos(y*.087))
                dx=(column-np.floor(column)-.5)*2
                t=y/h+j*.5+.07*np.cos(column*.39)+.052*np.sin(column*1.71)
                t=t+.28*dx**2
                v0=t-np.floor(t)
                edge=np.exp(-((v0-.926)/.043)**2)
                shadow=.78*np.exp(-((v0-.039)/.145)**2)
                shaft=np.exp(-(dx/.051)**2)
                barbs=.21*np.sin((abs(dx)*9+v0*29+1.41*self.noise(2,9))*2.7)
                tilt=np.cos(np.floor(column)*4.123+np.floor(t)*1.85)
                section+=(.32*tilt+.23*shaft+edge*.69-shadow+barbs)*(1-.66*dx**4)
            depth+=strength*section
        depth+=fraction*self.noise(1,8)
        return rgb(color)*(1+depth)[...,None]
    def long(self):
        x=self.u;t=self.v
        axis=.47+.091*np.sin(2.84*t+.49)
        dx=x-axis
        bend=np.abs(dx)
        a=self.noise(8,27)*.017+self.noise()*.019
        a+=.023*np.sin(6.283*(107*t-10*bend-11*t*bend+.193*self.noise(4,17)))
        a+=.018*self.noise(2,19)
        shaft=np.exp(-(dx/(.012+.019*sat(1-t)))**2)
        ridge=.077*shaft-.054*np.exp(-((dx-.03)/.027)**2)
        shadow=.128*np.exp(-((x-.07)/.096)**2)*sat(1.7-t)
        a+=ridge-shadow+.03*(x-.3)
        layer=self.key
        if layer=='tail':
            color=mix('dadfdf','faf9f2',ramp(.3+t))
        elif layer=='secondaries':
            color=mix('a7b2b9','c3cdd0',ramp(t*1.71))
            color=mix(color,'f3f2ed',ramp((t-.815-.046*dx**2)*47))
        else:
            color=mix('a1aeb7','303942',ramp((t-.238+.146*dx+.19*dx**2)*4.21))
            color=mix(color,'232c33',ramp((t-.71+.21*dx)*3.94))
            color=mix(color,'f8f6f0',ramp((t-.924+.046*dx+.076*dx**2)*100))
            if layer=='mirror':
                oval=((x-.47)/.431)**2+((t-.808-.027*dx)/.081)**2
                color=mix(color,'f4f3ef',ramp((1.1-oval)*9))
        return color*(1+a)[...,None]
    def folded(self):
        x,t=self.u,self.v
        # A stack of six dark primaries sits behind white-edged secondaries.
        n=x*5+1.86*t+.62*t**2
        i=np.floor(n)
        side=n-i
        rim=np.exp(-((side-.94)/.051)**2)
        d=np.exp(-((side-.04)/.091)**2)
        grain=self.noise(4,16)*.031+self.noise()*.029
        edge=t+.052*(side-.5)**2+.057*(i-5)
        dark=mix('24303b','404553',ramp((side-.42)*2.21))
        dark=mix(dark,'edeeea',ramp((edge-.937)*171))
        spot=((side-.56)/.47)**2+((edge-.867)/.038)**2
        dark=mix(dark,'f9f8ef',ramp((1.06-spot)*10)*ramp(5.-i))
        dark*=1+(grain*.81+.29*rim-.31*d)[...,None]
        base=self.contour()
        line=.722-.272*(x-.28)**2-.032*np.cos(5.2*x)
        line+=.013*np.sin(29*x+t)+.052*x
        base=mix(base,'eef0e9',ramp((t-line+.04)*73))
        base=mix(base,dark,ramp((t-line)*146))
        base=mix(base,'f5f4ed',ramp((x-.916-.04*t)*49))
        return base
    def eyes(self):
        a,b=self.u-.5,self.v-.5
        r=np.hypot(a,b)
        theta=np.arctan2(b,a)
        streaks=np.sin(theta*46+7*r+1.5*np.sin(theta*7))*.073+np.cos(theta*127)*.072
        grain=.044*self.noise(2)
        c=mix('a66f27','e5c365',ramp((r-.089)*6))*(1+streaks+grain)[...,None]
        c=mix(c,'171821',ramp((.178-r)*120))
        c=mix(c,'353431',ramp((r-.311)*109))
        c=mix(c,'c65127',ramp((r-.374)*116))
        c=mix(c,'d87741',ramp((r-.435)*84))
        c=mix(c,'9a7863',ramp((r-.467)*87))
        c=mix(c,'fffffb',ramp((.043-np.hypot(a+.104,b+.107))*130))
        return c
    def hard(self):
        u,t=self.u,self.v
        a=.031*self.noise()+.047*self.noise(3,14)
        if self.key=='legs':
            c=mix('c57437','eeab46',.67+.12*self.noise(17))
            d=t*13+.073*np.sin(u*19)
            a+=.079*np.exp(-((d%1-.34)/.19)**2)-.133*np.exp(-((d%1-.48)/.091)**2)
        elif self.key=='bill':
            c=mix('e79a28','ffe675',ramp(u*1.4+.22-.27*t))
            c=mix(c,'cd7631',ramp((t-.73)*4))
            d=((u-.37)/.085)**2+((t-.519+.21*u)/.084)**2
            c=mix(c,'654226',ramp((1.18-d)*3))
            c=mix(c,'ffe2a4',ramp((u-.92)*17))
            a+=.021*np.sin(u*69+t*2)
        else:
            c=mix('c57330','efb839',ramp(.19+u*1.3))
            d=((u-.68+.083*t)/.124)**2+((t-.74)/.363)**2
            c=mix(c,'cc3722',ramp((1.13-d)*4))
            c=mix(c,'edd077',ramp((u-.83)*9.67))
        return c*(1+a)[...,None]
    def build(self):
        if self.key=='plain':return Image.new('RGB',(self.w,self.h),'#ffffff')
        if self.key in ('face','coverts','down'):a=self.contour()
        elif self.key=='rest':a=self.folded()
        elif self.key in ('bill','chin','legs'):a=self.hard()
        elif self.key=='eye':a=self.eyes()
        else:a=self.long()
        return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def make():
    activate()
    page=Image.new('RGB',(1024,1024))
    for k,(x,y,w,h) in TILES.items():
        tile=Plume(k).build()
        assert tile.size==(w,h)
        page.paste(tile,(x,y))
    temp=HERE/'plumes.png'
    page.save(temp,compress_level=5)
    os.replace(temp,OUT/'Gull.png')
if __name__=='__main__':make()
