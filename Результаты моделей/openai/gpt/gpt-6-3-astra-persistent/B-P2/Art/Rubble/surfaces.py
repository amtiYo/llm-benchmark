"""Fresh fracture surfaces for Breakwater. All layout, gravel placement,
fractures, grain, ripples and paint wear are authored here. Source surface
grains use the project's CC0 texture library. UV0 starts at the top left.
"""
from pathlib import Path
import sys
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART.parent/'Props'))
import atlas
from atlas import *

LAYOUT={
    'grit':(0,0,1024,1024),'slab':(1024,0,512,512),'aggregate':(1536,0,512,512),
    'stone':(1024,512,512,512),'render':(1536,512,512,512),
    'timber':(0,1024,1024,256),'fiber':(0,1280,1024,256),
    'tile':(1024,1024,512,512),'brick':(1536,1024,512,512),
    'sheet':(0,1536,1024,512),'metal':(1024,1536,512,512),
    'twist':(1536,1536,256,512),'strip':(1792,1536,256,256),'char':(1792,1792,256,256),
}
def activate():
    atlas.TILES.clear();atlas.TILES.update(LAYOUT)
    atlas.RES=2048
    if 'fabric' in sys.modules:atlas.install()

class Breakage(Tile):
    def layer(self,name,amount=1):
        field=load(name,self.w,self.h)
        return (field-field.mean((0,1)))*amount
    def cracks(self,im,count=8,scale=1,light='c4b8a6',dark='5c554b'):
        d=ImageDraw.Draw(im);r=self.r
        for i in range(count):
            start=r.uniform(0,(self.w,self.h))
            head=r.uniform(0,tau)
            goal=round(r.uniform(5,12)*scale)
            points=[start]
            for j in range(goal):
                head+=r.normal(0,.35)
                pts=points[-1]+np.array([cos(head),sin(head)])*r.uniform(4.5,23)
                points.extend([points[-1]*.3+pts*.7+r.normal(0,1.5,2),pts])
            p=np.array(points)
            line(d,[tuple(pt) for pt in p+[1,1]],light,1)
            line(d,[tuple(pt) for pt in p],dark,1)
            if goal<3:continue
            for j in range(2):
                k=r.integers(1,len(points)-1)
                a=p[k];b=p[k+1]
                ax=np.arctan2(*(b-a)[::-1])+r.choice([-1,1])*r.uniform(.47,1.2)
                c=a+np.array([cos(ax),sin(ax)])*r.uniform(7,29)
                line(d,[tuple(a),tuple(a*.33+c*.67+r.normal(0,1.4,2)),tuple(c)],dark,1)
        return im
    def chips(self,im,n,scale,low,high):
        # Angular rock faces and darker recesses fill the interstices between
        # the individual chunks modeled in 3D. A shallow relief is baked in.
        d=ImageDraw.Draw(im)
        r=self.r
        for j in range(n):
            x,y=r.uniform((0,0),(self.w,self.h))
            ca=r.uniform(0,pi)
            w=min(4,r.gamma(1.34,.73)+.21)*scale
            h=w*r.uniform(.29,.92)
            m=r.integers(4,8)
            offset=r.uniform(-.29,.29,m)
            a=tau*(np.arange(m)+offset)/m
            t=r.uniform(.73,1.21,m)
            X=np.cos(a)*w*t;Y=np.sin(a)*h*t
            p=np.c_[x+X*cos(ca)-Y*sin(ca),y+X*sin(ca)+Y*cos(ca)]
            c=color(low)+(color(high)-color(low))*r.random()
            relief=max(.61,scale*.18)
            d.polygon([tuple(pt) for pt in p+relief],fill=col(c*.62))
            d.polygon([tuple(pt) for pt in p],fill=col(c))
            if w>3:
                d.polygon([tuple(q) for q in p[:m//2+1]],fill=col(c*r.uniform(.77,.94)))
        return im
    def ground(self):
        fine=self.key=='aggregate'
        col0='aaa396' if fine else '8e8477'
        bg=color(col0)+self.layer('Chalk',.57)+self.layer('Cement',.73)
        bg+=self.fbm(51)[...,None]*19
        if not fine:bg+=self.layer('Earth',.57)
        im=rgb(bg)
        if fine:
            self.chips(im,3430,2.1,'6f6556','dbd2bd')
            self.chips(im,3514,.86,'756a5e','c6b598')
        else:
            self.chips(im,7814,5.1,'655e55','d9cebb')
            self.chips(im,16872,2.8,'635c51','cdc4b1')
            self.chips(im,15940,1.47,'665551','b7a785')
        p=array(im)*.69+bg*.31
        n=self.n
        p*=1+(.081*n(1)+.06*self.fbm(14))[...,None]
        return rgb(p)
    def masonry(self):
        k=self.key
        n=self.n
        rough=self.fbm(46)+n(1)*.34+self.stain()*.18+n(3,28)*.18
        chalk='e5dbc6'
        if k=='slab':
            p=color('acaaa0')+self.layer('Cement',1.18)+self.layer('Slab',.61)
            p+=11*n(7,97)[...,None]
            p=mix(p,'71503e',sat((rough-1.11)*2)*.57)
            p=mix(p,'6a5e51',sat((n(1)+.41*n(4)-2)*1.57)*.9)
            p=mix(p,'978b7d',sat((n(1.2,54)+.31*n(7,127)-1.21))*.51)
        elif k=='render':
            p=color('d2c8b3')+self.layer('Render',1.06)
            raw=color('9c8b75')+self.layer('Lime',.84)+self.layer('Brick',.75)
            flake=sat((rough-.79)*4.8)
            p=mix(p,raw,flake)
            p*=1+(.14*(np.roll(flake,2,axis=0)-flake))[...,None]
        elif k=='stone':
            p=color('c9b698')+self.layer('Slab',1.15)+self.layer('Karst',.36)
            p=mix(p,'706451',sat((rough-1.1)*1.53)*.39)
            p=mix(p,'978973',sat((n(1)+.31*n(7)-1.52)))
        elif k=='tile':
            p=color('b46643')+self.layer('Cement',.94)+self.layer('Lime',.33)
            p=mix(p,'82472e',sat(self.fbm(125)+.43)*.45)
            p=mix(p, 'c99a71',sat((rough-.47)*2.1))
            p=mix(p,'64664f',sat((rough-1.1)*3))
            chalk='d59664'
        elif k=='brick':
            p=color('af6346')+self.layer('Cement',1.19)+self.layer('Brick',.81)
            stain=sat((rough+n(73)*.19-.86)*2.47)
            p=mix(p,'d0b28f',stain*.83)
            p=mix(p,'894b35',sat(-rough-.77)*.51)
            chalk='d48e65'
        p*=1+(.071*self.fbm(33)+.052*n(1))[...,None]
        im=self.cracks(rgb(p),7 if k in ('render','slab') else 4,.74,light=chalk,dark='706054')
        return im
    def lumber(self):
        fresh=self.key=='fiber'
        n=self.n
        x=self.x
        y=self.y+2.7*n(143,43)+.55*n(72,21)+.36*n(1)
        # Growth rings stretch toward one edge of the split.
        for _ in range(4):
            cx,cy=self.r.uniform(0,(self.w,self.h))
            wx,wy=self.r.uniform(31,93),self.r.uniform(9,24)
            y+=np.exp(-(((x-cx)/wx)**2+((y-cy)/wy)**2))*(cy-y)*.68
        field=n(156,1)*.52+n(83,3)*.33+n(30,1)*.17
        grain=.17*np.sin(y*.95)+.19*np.sin(y*2.7)+field
        split=sat((n(153,1.6)+.33*n(37,1)-1.49)*1.11)
        tone='cda16f' if fresh else '82654c'
        p=color(tone)+self.layer('Board',.68)
        p*=1+(.18*grain+.064*n(1)-.37*split-.12*sat(self.fbm(83)))[...,None]
        im=rgb(p);d=ImageDraw.Draw(im)
        for i in range(117):
            x,y=self.r.uniform(0,(self.w,self.h));w=self.r.uniform(6,119)
            pts=[(x,y),(x+.39*w,y+self.r.normal(0,.92)),(x+w,y+self.r.normal(0,1.2))]
            line(d,pts,'573d30' if i%3==0 else ('c39661' if fresh else '9e7b5d'),1)
        return im
    def steel(self):
        rusty=self.key in ('twist','char')
        n=self.n
        x=self.x;y=self.y
        rough=self.fbm(87)+.27*n(3,43)+.22*n(1)+.32*self.stain()
        corrosion=sat((rough+(.45 if rusty else -.46))*1.91)
        corrosion=sat(corrosion+.65*np.exp(-self.edge/9))
        patina=self.layer('Patina',.94)
        if self.key=='sheet':
            p=color('9eaaa9')+patina
            p=mix(p,'666e69',sat((rough-.13)*5)*.51)
        elif self.key=='strip':
            p=mix('333331','e3ad52',((self.u*2+self.v)%1>.49).astype(np.float32))
            p+=patina
        elif self.key=='char':
            p=color('655e54')+patina
        elif self.key=='twist':
            p=color('716156')+patina
        else:p=color('c4c0b4')+patina
        rust=mix('774331','a96641',sat(.5+.47*self.fbm(31)))
        if self.key=='char':rust=mix('332e29','574639',sat(.51+.43*n(11)))
        p=mix(p,rust,corrosion)
        if self.key=='twist':
            ribs=np.sin(y*.35+.48*np.cos(x*.033)+2.3*np.abs(np.sin(x*pi/128)))
            p*=1+(.18*ribs+.09*np.sin(x*.31))[...,None]
        p*=1+(.079*n(1)+.053*n(7,57))[...,None]
        return self.scuff(rgb(p),int(self.w*self.h/1480),'c2b9a2','60564d')
    def build(self):
        if self.key in ('grit','aggregate'):return self.ground()
        if self.key in ('slab','stone','render','tile','brick'):return self.masonry()
        if self.key in ('timber','fiber'):return self.lumber()
        return self.steel()

def generate():
    activate()
    image=Image.new('RGB',(2048,2048),'#948c7b')
    for key,(x,y,w,h) in LAYOUT.items():
        tile=Breakage(key).build()
        assert tile.size==(w,h)
        image.paste(tile,(x,y))
        print(key,flush=True)
    file=ART/'Rubble.stage.png'
    image.save(file,compress_level=4)
    os.replace(file,OUT/'Rubble.png')
    image.resize((1024,1024),Image.Resampling.LANCZOS).save(ART/'materials.jpg',quality=95)
if __name__=='__main__':generate()
