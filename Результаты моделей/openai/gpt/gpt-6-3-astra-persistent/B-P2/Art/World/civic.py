"""Destructible district architecture. All pieces share an atlas.
One bay is 340 cm long and 315 cm floor to floor, +X faces outdoors."""
from mesh import *
warm=(210,201,181)
chalk=(224,218,191)
shadow=(84,79,73)
limestone=(201,193,174)
sand=(183,173,149)
gray=(151,151,145)
slate=(111,117,118)
iron=(63,70,69)
steel=(99,110,111)
alloy=(159,163,164)
seam=(48,47,44)
black=(32,33,34)
oak=(111,85,61)
brick=(197,159,136)
def mat(key=0,rough=.77,metal=0,wear=.64): return (key,rough,metal,wear)
stucco=mat(0,.8,0,.57)
rock=mat(3,.81,0,.57)
concrete=mat(10,.82,0,.76)
tile=mat(7,.71,0,.76)
wood=mat(8,.74,0,.64)
metal=mat(6,.52,.52,.37)
rust=mat(9,.68,.44,.88)
slab=mat(4,.85,0,.6)
paint=mat(0,.58,.21,.38)
plastic=mat(0,.58,.06,.22)
grit=mat(6,.91,.01,.94)
tilecolor=(201,198,193)
# outer skin, shutters, trim, base stone, surface
styles=[
    ((200,197,173),(57,107,103),(198,189,164),(143,142,128),stucco),
    ((220,184,121),(80,93,61),(219,214,188),(165,153,132),mat(1)),
    ((218,148,121),(74,83,92),(233,204,174),(162,144,131),mat(1)),
    ((197,194,179),(92,118,112),(185,176,158),(137,131,119),rock),
    ((157,164,154),(77,86,74),(129,139,138),(101,111,102),mat(11)),
    ((177,178,164),(62,83,85),(162,149,136),(105,104,97),stucco)
]

class Builder(Mesh):
    def __init__(self,lod):
        super().__init__()
        self.lod=lod
        self.close=(lod==0)
        self.mid=(lod<=1)
    def beam(self,a,b,w,h,c=steel,f=metal,tile=240):
        a,b=vec(a),vec(b)
        along=unit(b-a)
        u,v=basis(along)
        self.box((a+b)*.5,(np.linalg.norm(b-a),w,h),c,f,np.stack((along,u,v)).T,tile)
    def disc(self,p,r,h,c=steel,f=metal,n=12):
        self.rod(vec(p)-Z*(h*.5),vec(p)+Z*(h*.5),r,c,f,n)
    def pipe(self,pts,r,c=steel,f=metal,sides=8):
        self.tube(pts,[r]*len(pts),c,f,sides)
    def bevel(self,p,size,radius,c,f,tiling=214):
        if not self.close:
            return self.box(p,size,c,f,tiling=tiling)
        p=vec(p);size=vec(size)
        half=size*.5
        R=np.minimum(half*.78,radius)
        for k in range(3):
            n,u,v=np.roll(np.eye(3),-k,axis=0)
            for s in [-1,1]:
                org=p+n*(s*half[k])
                du=u*(half-R);dv=v*(half-R)
                pts=[org+du*a+dv*b for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                tex=[(q@u/tiling,-q@v/tiling) for q in pts]
                self.face(pts,tint(c,.87+.08*(1+s*n[2])),f,tex,n*s)
                for z in (-1,1):
                    edge=p+(u*z+n*s)*(half-R)
                    pts=[edge+v*(half-R)*t+U*R for U,t in [(s*n,1),(u*z,1),(u*z,-1),(s*n,-1)]]
                    self.face(pts,c,f,n=unit(s*n+z*u),tiling=tiling)
        for a in [-1,1]:
            for b in [-1,1]:
                for d in [-1,1]:
                    n=V(a,b,d)
                    center=p+(half-R)*n
                    self.face([center+i*n*R for i in [X,Y,Z]],c,f,n=unit(n),tiling=tiling)
    def contact(self,pos=(0,0,0),zmin=0,h=80,k=.46,top=0):
        for i in range(len(self.v)):
            p,n,uv,c,f=self.v[i]
            w=min(1.,max(0.,(p[2]-zmin)/h))
            v=1.-k*(1.-w)**1.8
            if top:v*=1-.31*max(0.,(p[2]-top+32)/32)**2
            self.v[i]=(p,n,uv,(*c[:3],min(255,max(0,int(v*255)))),f)
    def wall(self,style,kind):
        # The depth of each window reveal, its sill and the door jamb are real.
        color,shutter,trim,base,finish=styles[style]
        door=kind=='Entry'; win=kind=='View'; inside=style==5; service=style==4
        low=0 if door else 86
        high=236
        r=72 if door else 78
        t=8 if inside else 13
        def bay(lo,hi,bt,tp):
            if hi-lo<.1 or tp-bt<.1:return
            pts=[V(t,y,z) for y,z in [(lo,bt),(hi,bt),(hi,tp),(lo,tp)]]
            tex=[((q[1]+170)/340,-q[2]/335) for q in pts]
            self.face(pts,color,finish,tex,X)
            c=tint(warm,.81) if not service else tint(slate,1.18)
            self.face([q-X*(2*t) for q in pts],c,stucco,tex,-X)
            for y,s in [(lo,-1),(hi,1)]:
                self.face([V(x,y,z) for x,z in [(-t,bt),(t,bt),(t,tp),(-t,tp)]],tint(trim,.84),slab,n=s*Y)
            for z,s in [(bt,-1),(tp,1)]:
                self.face([V(x,y,z) for x,y in [(-t,lo),(t,lo),(t,hi),(-t,hi)]],base,slab,n=s*Z)
            if bt==0 and self.mid:
                w=hi-lo;y=(hi+lo)/2.
                if not inside:
                    self.box((t+1.6,y,16),(3.3,w,32),base,grit)
                    self.box((t+2,y,33.4),(4.5,w,3.8),trim,slab)
                self.box((-t-1,y,5.1),(2.2,w,10.2),tint(base,.68),wood)
        if win or door:
            bay(-170,-r,0,315);bay(r,170,0,315)
            if win:bay(-r,r,0,low)
            bay(-r,r,high,315)
        else:bay(-170,170,0,315)
        if not inside and self.mid:
            self.box((t+1.9,0,306),(4.5,340,18),trim,slab)
            if self.close:
                self.box((t+3.1,0,295),(6.7,340,4),tint(trim,.77),slab)
                self.box((t+3.1,0,298.3),(7.2,340,3.4),tint(trim,.98),slab)
        if not win and not door:
            self.contact(top=315)
            return
        if not self.mid and door:return
        if self.mid:
            for y in (-1,1):
                self.box((t+1.55,y*(r+6),(low+high)*.5),(5.5,12,high-low),trim,slab)
                self.box((.75,(r-3.1)*y,(low+high)*.5),(10,6.2,high-low),tint(iron,1.14) if service else tint(shutter,.8),wood)
                if self.close:
                    self.box((-t-.8,(r+3.5)*y,(low+high)*.5),(2.2,7,high-low),tint(trim,.71),wood)
                    self.box((t+4.4,(r+11.)*y,(low+high)*.5),(1.2,1.5,high-low),tint(trim,.79),slab)
                    for z in (low+10,high-10):
                        self.box((t+2,(r+6)*y,z),(7.2,15,20),tint(trim,.95),concrete)
            self.bevel((t+1,0,high+7),(8,2*r+29,14),1,trim,slab)
            self.box((1,0,high-3),(10,2*r,6),tint(shutter,.89),wood)
            if self.close:
                self.box((-t-1,0,high+3),(2.2,r*2+14,6),tint(trim,.71),wood)
                self.box((t+3,0,high+15),(12,r*2+35,5),trim,concrete)
                self.box((t+4,0,high+8),(8,20,20),tint(trim,1.05),slab)
            if win:
                self.bevel((4.1,0,low+1),(38,r*2+29,8),1.2,trim,slab)
                self.box((1,0,low+7),(10,2*r,6),shutter,wood)
                self.box((0,0,high-26),(6,2*r,5),shutter,wood)
                if self.close:
                    for k in [-49,0,49]:
                        self.box((0,k,high-15),(4.5,4,22),shutter,wood)
            else:
                self.box((2,0,2),(34,2*r,4),trim,slab)
        if win and not inside and not service:
            for s in (-1,1):
                angle=(.03+.11*(style%2)+(.24 if s<0 and style==2 else 0))*-s
                rot=rotz(angle)
                p=V(20.,(r+5)*s,(high+low)*.5)+rot@V(0,37*s,0)
                c=tint(shutter,.91 if s<0 else 1.)
                self.box(p,(4,73,148),tint(c,.72),mat(15,.76,.14),rot,165)
                if self.mid:
                    for j in [-1,1]:
                        self.box(p+rot@V(1.9,33*j,0),(6,7,148),c,wood,rot)
                    for h in [-69,0,69]:self.box(p+V(2,0,h),(6,62,9),c,wood,rot)
                if self.close:
                    for j in range(20):
                        k=(j-9.5)*6.66+(2 if j>=10 else -2)
                        self.box(p+rot@V(3,0,k),(3,59,6.1),tint(c,.93+.065*(j%3)),wood,rot@roty(-.63),120)
                    for h in (-52,52):
                        hinge=V(20,s*(r+4),161+h)
                        self.rod(hinge-Z*5.2,hinge+Z*5.2,1.7,iron,metal)
                        self.box(hinge+rot@V(4,8*s,0),(1.6,17,4.4),iron,metal,rot)
        elif win and service and self.mid:
            for k in (-1,1):
                self.box((16,k*94,159),(5,5,170),iron,metal)
                for z in [79,237]: self.box((25,k*94,z),(23,4,5),slate,metal)
            for z in [92,106,120]:
                self.box((34,0,z),(4,191,4),steel,metal)
        if door and not inside and self.mid:
            # Door is propped against the inner wall.
            hinge=V(-9,r-6.5,114)
            rot=rotz(-.47*pi)
            origin=hinge+rot@V(0,-62,0)
            self.box(origin,(5.4,124,224),tint(shutter,1.24),mat(11 if service else 8,.71,.21),rot)
            if self.close:
                for s in [-1,1]:
                    for y in [-54,54]:
                        self.box(origin+rot@V(2.85*s,y,0),(2.1,12,220),tint(shutter,1.03),wood,rot)
                    for z in [-99,0,99]:
                        self.box(origin+rot@V(2.9*s,0,z),(2,99,15),shutter,wood,rot)
                    p=origin+rot@V(7*s,-51,-7)
                    self.box(p,(9,3,3),alloy,metal,rot)
                    self.box(p+rot@V(4*s,5,0),(2.8,12,2.4),alloy,metal,rot)
                for z in [-85,0,85]:
                    self.rod(hinge+Z*(z-7),hinge+Z*(z+7),1.7,iron,metal)
                # Enamel number plaque and light
                self.bevel((t+3,-106,161),(6,15,23),1.7,slate,paint)
                self.box((t+6.6,-106,162),(2.5,5,9),warm,plastic)
                self.box((t+4,0,271),(8,38,12),iron,metal)
                self.bevel((t+9,0,271),(5,30,8),1.6,(220,215,180),plastic)
                for j in [-13,-7,0,7,13]: self.box((t+12,j,271),(1,1.25,10),steel,metal)
        self.contact(top=315)
    def landing(self,style):
        if style==0: c,f=(179,158,129),wood
        elif style==1: c,f=(201,191,168),mat(13,.59,0,.58)
        elif style==2: c,f=(174,177,170),mat(5,.78,0,.62)
        elif style==3: c,f=(139,138,130),mat(6,.72,0,.79)
        # Horizontal surfaces share UVs across the whole floor.
        self.box((0,0,-9),(340,340,18),tint(limestone,.73),slab)
        pts=[V(170*x,170*y,.6) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        self.face(pts,c,f,[(x,y) for x,y in [(0,0),(1,0),(1,1),(0,1)]],Z)
    def balcony(self,kind):
        self.box((80,0,-9),(154,319,17),limestone,slab)
        self.box((153,0,-14),(13,324,20),warm,concrete)
        if self.mid:
            for y in (-100,100): self.beam((10,y,-109),(120,y,-19),16,21,sand,slab)
            for y in (-155,155): self.box((84,y,-14),(146,13,20),warm,slab)
        c=(58,72,69) if kind==0 else slate
        for y in [-145,145]:
            for x in [28,147]:self.box((x,y,48),(4.5,4.5,95),c,metal)
            for z in (14,96): self.box((82,y,z),(136,5,5),c,metal)
        for z in (14,76,96):self.box((148,0,z),(6,295,5),c,metal)
        if self.mid:
            for y in range(-132,138,12 if self.close else 24):
                self.box((148,y,53),(2.3,2.3,82),c,metal)
            for y in [-145,145]:
                for x in range(41,145,13 if self.close else 26): self.box((x,y,53),(2.3,2.3,82),c,metal)
        if self.close:
            for y in range(-120,134,48):
                for i in (-1,1):
                    self.beam((148,y+12*i,76),(148,y,92),1.8,1.8,c,metal)
            self.box((148,0,100),(7.5,298,3.5),oak,wood)
            self.contact()
    def stair(self,exterior=False):
        # Ascend +X for 476 at a rise of 315, then walk onto the next floor.
        color=gray if exterior else (155,128,100)
        f=concrete if exterior else wood
        run=476;rise=315;width=151
        count=18 if self.mid else 1
        for i in range(count):
            if not self.mid:break
            x=-238+(i+.5)*(run/count)
            z=(i+1)*(rise/count)
            self.box((x,0,z-rise/count*.5),(run/count+.1,width,rise/count),tint(color,.76),f)
            if self.close:self.box((x-1,0,z-.9),(run/count+2,width+2,2.2),color,f)
        for y in (-width*.5+3,width*.5-3):
            for i in range(6):
                t=i/5
                self.box((-238+run*t,y,48+rise*t),(5,5,94),steel,metal)
            for z in [40,96]:
                self.beam((-243,y,z),(243,y,rise+z),6,5,iron if exterior else oak,metal if exterior else wood)
            self.beam((-238,y,0),(238,y,rise),8,20,slate if exterior else oak,f)
        self.beam((-238,0,-4),(238,0,rise-4),width,15,limestone if exterior else oak,f)
        if not exterior:
            for x in [-289,289]:
                self.box((x,-7,306),(102,340,18),(176,150,129),f,tiling=340)
            for s in [-1,1]:
                y=121*s-7
                self.box((0,y,306),(476,93,18),(169,144,122),f,tiling=340)
            if self.mid:
                for s in [-1,1]:
                    y=94*s-7
                    for x in [-230,-115,0,115,230]:
                        self.box((x,y,361),(4,4,94),steel,metal)
                    for z in [341,401,409]:
                        self.box((0,y,z),(467,5,5),oak,wood)
    def drain(self):
        if not self.mid:return
        self.pipe([V(24,0,-6),V(24,0,289),V(29,0,307),V(29,0,324)],4.6,steel,metal)
        for z in [17,224,297]:
            self.disc((24,0,z),5.9,4.1,slate,metal)
            self.box((19,0,z),(14,3,4),iron,metal)
    def roof(self,depth):
        edge=depth*170+45
        rise=.395*edge
        for s in (-1,1):
            # Clay pantiles, ridge caps and outboard rainwater channel.
            angle=math.atan2(.395,1.)*s
            rot=roty(angle)
            length=math.hypot(edge,rise)
            self.box((s*edge*.5,0,rise*.5-11),(length+2,340,17),tint(oak,.83),wood,rot)
            pts=[V(x*s*edge,y*170,(1-x)*rise) for x,y in [(0,-1),(0,1),(1,1),(1,-1)]]
            uv=[((p[1]+170)/340,abs(p[0])/340) for p in pts]
            self.face(pts,tilecolor,tile,uv,rot@Z)
            if self.mid:
                self.beam((s*(edge-6),-170,-14),(s*(edge-6),170,-14),15,21,oak,wood)
                self.rod((s*(edge+5),-170,-9),(s*(edge+5),170,-9),7,steel,metal,7)
                for y in [-155,-105,-53,0,53,105,155]:
                    self.beam((0,y,rise-17),(s*edge,y,-17),10,16,tint(oak,.73),wood)
            if self.close:
                for j in range(17):
                    y=-160+j*20
                    self.rod((s*(edge-32),y,8),(s*(edge+4),y,-5),6.4,(180,111,74),mat(6),8)
                for y in [-136,0,136]:
                    self.box((s*(edge+1),y,-15),(25,4,5),steel,metal)
        if self.mid:
            self.rod((0,-170,rise),(0,170,rise),12,(195,119,78),grit,10)
            if self.close:
                for j in range(8):
                    y=-170+j*42.5
                    self.rod((0,y,rise),(0,y+3,rise),12.8,(168,99,67),grit,10)
    def gable(self,depth):
        edge=170*depth
        rise=.395*(edge+45)
        for s in [-1,1]:
            pts=[V(13*s,-edge,-4),V(13*s,edge,-4),V(13*s,0,rise-10)]
            self.face(pts,warm,stucco,n=X*s)
            if self.mid:
                self.beam((11,0,rise-6),(11,edge*s,2),19,11,oak,wood)
        if self.mid:
            self.box((14,0,44),(3,56,48),iron,metal)
            self.box((16,0,45),(4,48,42),steel,mat(15,.7,.21),tiling=110)
            if self.close:
                for z in (19,69):self.box((17,0,z),(6,64,7),limestone,slab)
    def chimney(self):
        self.box((0,0,109),(58,48,151),sand,mat(2),tiling=235)
        self.box((0,0,181),(70,60,11),limestone,slab)
        for x in [-15,15]:
            self.disc((x,0,202),12,33,(162,95,58),grit)
            self.disc((x,0,215),14,6,(166,92,55),grit)
            self.disc((x,0,219),10,1,black,grit)
        if self.close:
            self.box((33,0,130),(9,9,180),iron,metal)
            self.disc((33,0,290),2.6,185,steel,metal)
            self.rod((-71,0,361),(129,0,373),1.8,steel,metal,5)
            for j in range(10):
                x=-60+j*19
                self.rod((x,-62+3*j,361+.06*(x+71)),(x,62-j*3,361+.06*(x+71)),1.4,alloy,metal,5)
    def edge(self,style):
        color=styles[style][2]
        self.box((0,0,156.5),(31,31,317),color,slab)
        if self.mid:
            for i in range(7):
                self.box((0,0,24+44*i),(34,34,41),color,slab)
            self.box((0,0,306),(38,38,18),color,concrete)
    def parapet(self,high):
        self.box((0,0,high*.5),(23,340,high),sand,concrete)
        self.box((0,0,high),(31,340,8),limestone,slab)
        if self.mid:self.box((0,0,high-6),(27,340,6),tint(sand,.76),concrete)
        self.contact(h=40,k=.32)
    def start(self):
        self.box((0,0,-65),(340,340,130),tint(sand,.87),rock)
        if self.mid:self.box((0,0,-9),(341,341,17),limestone,slab)
        self.contact(zmin=-55,h=54,k=.59)
    def load(self,name,func,*args):
        getattr(self,func)(*args)
        if self.v:self.save(name,self.lod)

def build():
    for k in range(3):
        for i in range(6):
            for kind in ['Wall','Entry','View']:
                if i==5 and kind=='View':continue
                Builder(k).load('Casa'+kind+str(i),'wall',i,kind)
        for i in range(4):Builder(k).load('CasaFloor'+str(i),'landing',i)
        for i in (0,1):
            Builder(k).load('CasaStair'+str(i),'stair',i==1)
            Builder(k).load('CasaBalcony'+str(i),'balcony',i)
        for i in [2,3]:
            Builder(k).load('CasaRoof'+str(i),'roof',i)
            Builder(k).load('CasaGable'+str(i),'gable',i)
        for i in range(5): Builder(k).load('CasaPost'+str(i),'edge',i)
        for h in [42,98]: Builder(k).load('CasaEdge'+str(h),'parapet',h)
        for mesh,func in [('Flue','chimney'),('Drain','drain'),('Base','start')]:
            Builder(k).load('Casa'+mesh,func)
if __name__=='__main__':build()
