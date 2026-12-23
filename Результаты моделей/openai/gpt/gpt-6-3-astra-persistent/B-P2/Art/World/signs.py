"""Enamel district panels, road markers and hazard signs for the island.
All profiles and artwork are built at their physical size in centimetres."""
from mesh import *
from PIL import Image,ImageFont,ImageDraw
N=2048
tile=Image.new('RGB',(N,N),(235,237,233))
draw=ImageDraw.Draw(tile)
white=(243,238,218)
dark=(20,28,30)
red=(185,47,38)
blue=(24,77,115)
yellow=(238,174,42)
towns=['NAVAL YARD','SAN VERO','OIL TERMINAL','CAPE LUCIA','FORT IRIS','QUARRY','BARO','RELAY','ESTATE','VEGA FIELD','FIELD HOSPITAL','PORTO ALBA','SCOGLIO ALTO','MIRALBA']
font=lambda name,size:ImageFont.truetype(str(root/'Content/Fonts'/('%s.ttf'%name)),int(size))
title='BarlowCondensed-SemiBold'
numbers='BarlowCondensed-Bold'
def string(x,y,txt,k,col,f=title,limit=900):
    while font(f,k).getlength(txt)>limit:k-=1
    face=font(f,k)
    a,b,c,d=draw.textbbox((0,0),txt,font=face)
    draw.text((x-(a+c)*.5,y-(b+d)*.5),txt,col,font=face)
def rect(x,y,u,v,r,c):
    draw.rounded_rectangle((x,y,u,v),r,c)
def paint(x,y,w,h,t):
    ground=blue
    warning=t in (0,2,4,7,9,12)
    if warning:ground=(48,68,58)
    if t==10:ground=(31,90,121)
    rect(x,y,x+w,y+h,12,dark)
    rect(x+5,y+5,x+w-5,y+h-5,10,white)
    rect(x+15,y+15,x+w-15,y+h-15,7,ground)
    if t==10:
        rect(x+30,y+39,x+148,y+157,7,white)
        string(x+89,y+98,"H",116,blue,numbers)
    else:
        rect(x+28,y+58,x+151,y+138,13,yellow, )
        string(x+90,y+98,"A "+str(1+t),67,dark,numbers,113)
    string(x+482,y+98,towns[t],120,white,title,576)
    draw.line((x+170,y+42,x+170,y+h-42),white,4)
def townuv(t):
    return (18+t%2*842,15+t//2*215) if t<12 else (804,1644+(t-12)*201)
for t in range(len(towns)):
    x,y=townuv(t)
    paint(x,y,807,196,t)
def diamond(x,y):
    p=[(x,y-180),(x+180,y),(x,y+180),(x-180,y)]
    draw.polygon(p,white)
    draw.line(p+[p[0]],dark,16,joint="curve")
def ellipse(x,y,r,c):draw.ellipse((x-r,y-r,x+r,y+r),c)
def speed(x,y,limit):
    ellipse(x,y,167,red)
    ellipse(x,y,133,white)
    string(x,y,str(limit),230,dark,numbers,230)
def warning(x,y,arrow):
    polygon=[(x,y-173),(x+179,y+135),(x-179,y+135)]
    draw.polygon(polygon,red)
    draw.polygon([(x,y-115),(x+128,y+105),(x-128,y+105)],white)
    if arrow:
        points=[(-31,81),(-31,36),(-29,21),(-16,7),(27,7)]
        draw.line([(x+i*arrow,y+j) for i,j in points],dark,23,joint='curve')
        draw.polygon([(x+arrow*i,y+j) for i,j in [(56,7),(13,-28),(13,42)]],dark)
    else:
        draw.polygon([(x-12,y-43),(x+12,y-43),(x+6,y+45),(x-6,y+45)],dark)
        ellipse(x,y+72,12,dark)
for k in range(5):
    x=190+k*379
    if k<2:speed(x,1497,40 if k==0 else 70)
    else:warning(x,1497,[-1,1,0][k-2])
for k in range(2):
    x=184+k*356
    rect(x-163,1688,x+163,2008,17,dark)
    rect(x-154,1697,x+154,1999,15,white)
    rect(x-144,1707,x+144,1989,10,dark)
    draw.polygon([(x+i*(2*k-1),1848+j) for i,j in ((-103,-127),(-9,-127),(107,0),(-9,127),(-103,127),(9,0))],yellow)
tile.save(models/'Signs.png')

iron=(123,132,133)
back=(126,135,134)
metal=(.51,.64,0,.62)
bare=(.62,.65,0,.81)
plate=(.42,.09,.007,.76)
def plain(m,first=0):
    for i in range(first,len(m.v)):
        p,n,uv,c,f=m.v[i];m.v[i]=p,n,(.923,.961),c,f
def pole(m,y,h,lod):
    if lod==0:
        m.rod((6,y,-12),(6,y,4),11,(123,117,95),(.9,0,0,.8),8)
        m.rod((6,y,3),(6,y,13),5,iron,metal,9)
    m.rod((6,y,-68),(6,y,h),4,(177,181,173),metal,[11,7,4][lod])
def rounded(w,h,r):
    return [(cx+r*cos(a),cy+r*sin(a)) for cx,cy,u in ((w*.5-r,h*.5-r,0),(r-w*.5,h*.5-r,1),(r-w*.5,r-h*.5,2),(w*.5-r,r-h*.5,3)) for a in np.linspace(u*pi*.5,(u+1)*pi*.5,5)]
def panel(m,outline,mid,width,height,uv,lod):
    # Front -X. UV origin top left. The steel backing carries a folded return.
    front=[V(0,x,y+mid) for x,y in outline]
    rear=[v+X*1.52 for v in front]
    x,y,w,h=uv
    if lod!=2:
        for i in range(len(front)):
            m.face([front[i-1],front[i],rear[i],rear[i-1]],iron,bare)
    m.face(rear,back,metal,n=X,uv=[(.93,.92)]*len(front))
    if lod==0:
        for s in (-1,1):
            m.box((2.3,0,mid+s*height*.22),(2.38,width*(.49 if len(outline)==3 else .79),4),iron,metal)
            for d in (-1,1):
                yc=d*min(47.,width*.18)
                m.rod((-.43,yc,mid+s*height*.21),(.13,yc,mid+s*height*.21),.89,(179,183,176),metal,6)
    plain(m)
    m.face(front,(247,246,240),plate,n=-X,uv=[((x+w*(.5+a/width))/N,(y+h*(.5-b/height))/N) for a,b in outline])
for i in range(21):
    for lod in range(3):
        m=Mesh()
        if i<11 or i>=18:
            t=i-7 if i>=18 else i
            for d in [-1,1]:pole(m,52*d,219,lod)
            outline=rounded(193,47,3) if lod==0 else [(-96,-23),(96,-23),(96,23),(-96,23)]
            panel(m,outline,200,193,47,(*townuv(t),807,196),lod)
        elif i<16:
            k=i-11
            pole(m,0,216,lod)
            if k<2:
                outline=[(36*cos(a),36*sin(a)) for a in np.arange([36,19,10][lod])*tau/[36,19,10][lod]]
            else:
                outline=[(0,37.28),(-38.6,-29.12),(38.6,-29.12)]
            panel(m,outline,198,72,72,(23+379*k,1497-167,334,334),lod)
        else:
            pole(m,0,151,lod)
            outline=rounded(70,69,3.8) if lod==0 else [(-35,-34),(35,-34),(35,34),(-35,34)]
            panel(m,outline,133,70,69,(21+356*(i-16),1688,326,320),lod)
        m.save('Sign%d'%i,lod)
for lod in range(3):
    m=Mesh()
    plastic=(.43,.017,.0,.79)
    m.box((0,0,8),(10,13,136),(205,201,188),plastic)
    m.box((0,0,91),(10.1,13.1,31),(42,45,43),plastic)
    m.box((0,0,112),(10,13,11),(219,214,199),plastic)
    if lod<2:
        m.box((-5.27,0,91),(.53,7,15),(227,91,36),(.21,.02,.08,.23))
        m.box((5.27,0,91),(.53,7,15),(233,225,172),(.21,.02,.08,.23))
        m.box((0,0,1.3),(16,19,5),(100,99,94),bare)
    plain(m)
    m.save('SignPost',lod)

