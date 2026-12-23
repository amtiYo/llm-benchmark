"""Small props for the two airdrop weapons. The origin of each spent casing is its center."""
from projectiles import casing,BRIGHT,DENT,BURN
from gear import *
from PIL import Image,ImageDraw
from atlas import CACHE,font

REDPOLY=M((167,45,28),.486,.109,'poly',.757,.108)
SHELL_BRASS=BRIGHT.tint(.862).smooth(.393)

def headstamp(g,x):
    glyphs={
        '1':(((-.06,.07),(0,.111),(0,-.116)),((-.062,-.116),(.059,-.116))),
        '2':(((-.072,.083),(-.038,.116),(.048,.116),(.074,.073),(.074,.019),(-.074,-.068),(-.074,-.116),(.074,-.116)),),
        'G':(((.073,.081),(.046,.116),(-.047,.116),(-.079,.077),(-.079,-.069),(-.045,-.116),(.069,-.116),(.069,-.016),(.011,-.016)),),
        'A':(((-.084,-.116),(-.016,.116),(.016,.116),(.084,-.116)),((-.05,-.041),(.05,-.041)))}
    for j in range(4):
        with g.group(rot=(0,0,90*j)):
            for k,ch in enumerate('12' if j%2==0 else 'GA'):
                with g.group(at=(x,0,0),rot=(0,0,(-1 if k==0 else 1)*9.25)):
                    for path in glyphs[ch]:
                        for (a,b),(c,d) in zip(path,path[1:]):
                            along=unit((0,c-a,d-b))
                            side=cross(along,NX)
                            mid=(0,(a+c)*.5,.703+(b+d)*.5)
                            width=math.hypot(c-a,d-b)+.019
                            patch(g,mid,along,side,width,.036,(.011,.011,.011,.011),DENT.tint(.626),normal=NX)
                            patch(g,mad(mid,side,.024),along,side,width,.012,(.011,.011,.011,.011),BRIGHT.tint(1.06),normal=NX)

def hull(g,spent=False):
    # A ribbed red hull with a stamped brass cup and a folded or scorched rolled edge.
    n=10 if spent or g.low else 22
    span=3.463 if spent else 3.018
    a=-span
    if g.low:
        cyl(g,'x',(a+.898,0,0),1.034,1.796,SHELL_BRASS,n=n)
        cyl(g,'x',(.894,0,0),.99,2*span-1.784,REDPOLY,n=n)
        return
    lathe(g,'x',O,[(a,0),(a,1.059),(a+.055,1.107),(a+.166,1.107),(a+.218,1.012),
                      (a+1.452,1.012),(a+1.536,1.033),(a+1.615,1.018),(a+1.669,.934)],
          SHELL_BRASS,n=n,bands={1:BRIGHT,3:DENT,5:BRIGHT})
    cyl(g,'x',(a-.008,0,0),.407,.042,DENT,n=n)
    cyl(g,'x',(a-.032,0,0),.31,.046,IRON,n=n)
    if spent:
        lathe(g,'x',O,[(a+1.605,.978),(span-.296,.985),(span,.999),(span,.876),(span-1.281,.839),(span-1.281,0)],
                REDPOLY,n=n,bands={1:REDPOLY.tint(.795),2:REDPOLY.tint(.679),3:BURN,4:SLOT})
        cyl(g,'x',(a-.066,0,0),.123,.023,BURN,n=6)
        return
    tube(g,'x',(a-.029,0,0),.932,.903,.072,DENT,b=.011,n=20)
    tube(g,'x',(a-.033,0,0),.52,.451,.071,DENT,b=.019,n=18)
    headstamp(g,a-.043)
    for k in range(4):
        with g.group(rot=(0,0,k*90+45)):
            cyl(g,'x',(a-.012,.712,0),.059,.063,DENT.tint(.735),n=7)
    for d in (1.944,2.053):
        cyl(g,'x',(a+d,0,0),.997,.047,REDPOLY.tint(.78),n=22)
    lathe(g,'x',O,[(a+1.534,.946),(a+1.688,.988),(span-.159,.988),(span,.917),(span,.847),(span-.081,.763),(span-.081,0)],REDPOLY,n=n,bands={3:REDPOLY.tint(.834),4:REDPOLY.tint(.58)})
    for k in range(8):
        with g.group(rot=(0,0,k*45)):
            box(g,(span-.077,0,.411),(.018,.048,.722),REDPOLY.tint(.542))
            box(g,(span-.067,-.047,.438),(.022,.035,.681),REDPOLY.tint(1.13))

def stores():
    for k in ['12','338']:
        g=Mesh('ArmAmmo'+k)
        ammo_case(g,k)
        if k=='12':
            for j in range(3):box(g,(-3.4+j*3.4,-5.187,4.677),(2.258,.336,.121),GOLD,b=.031)
        else:
            box(g,(9.619,0,4.419),(1.682,4.491,.129),TRIM,b=.039)
            mark(g,'mag05',(9.619,0,4.509),3.496,1.576,'top')
        d=g.data()
        bake([d],samples=52,strength=.39)
        write(g.name,d);print(g.name,len(d[1]),np.min(d[0]['p'],axis=0),np.max(d[0]['p'],axis=0))
        g=Mesh('ArmCase'+k)
        if k=='12':hull(g,True)
        else:casing(g,6.892,.738,True)
        d=g.data()
        bake([d],samples=24,radius=1.537,strength=.39)
        write(g.name,d);print(g.name,len(d[1]),np.min(d[0]['p'],axis=0),np.max(d[0]['p'],axis=0))
def previews():
    sheet=Image.new('RGB',(1260,642));dr=ImageDraw.Draw(sheet);f=font(18)
    for j,k in enumerate(['Ammo12','Case12','Ammo338','Case338']):
        d=read('Arm'+k);dist=max(np.ptp(d[0]['p'],axis=0))*(2.88 if j%2==0 else 2.339 if j==1 else 1.99)
        rot=(-27,114,11) if j%2 else (-24,68,0)
        out=product(d,'small',target=O,distance=dist,rot=rot,size=(630,321),aa=2)
        x,y=(j%2)*630,(j//2)*321
        sheet.paste(out,(x,y));dr.text((x+14,y+11),k,font=f,fill='white',stroke_width=1,stroke_fill='black')
    sheet.save(CACHE/'airdrop.jpg',quality=95)
if __name__=='__main__':stores();previews()
