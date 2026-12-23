"""Libreria Levante. Local titles, a turning postcard carousel and a reading desk."""
from carpentry import *
PAGES=orig('paper',.84,0,.47)
INK=paint('2b3c42',.52,.04,.16,'cloth')
PUBLISH=[NAVY,IVORY,BLACK,CYAN,NAVY,RED,SAND,RED]
def cover(i):return cut(printed('spine'),(i%4)*128+2,1,123,253) if (i%8)>=4 else cut(printed('LevanteStock'),(i%4)*128+3,1,121,139)
def book(L,p,i,width=18.,tall=27.,thick=4.1,pitch=0.,yaw=0.):
    with L.at(p,angles=(0,pitch,yaw)):
        jacket=PUBLISH[i%8]
        L.box(Z*tall*.5,(thick,width,tall),jacket)
        L.skin((thick*.5+.11,0.,tall*.5),width-.41,tall-.27,cover(i))
        if L.hi:
            L.skin((0.,-width*.5-.07,tall*.5),thick*.76,tall-.8,PAGES,-Y)
            L.skin((0.,0.,tall+.14),width*.91,thick*.73,PAGES,Z,X)
            for z in [3.,tall-4.]:L.skin((0.,width*.5+.14,z),thick*.79,.94,BRASS,Y)
def stack(L,p,k,w=19.,h=26.,n=4):
    with L.at(p):
        if L.hi:
            for j in range(n):book(L,(h*.5,0,j*4.+2.11),k+j%2,w,h,4.,-90.,L.r.uniform(-7.,6.))
        else:
            L.box(Z*n*2.,(h,w,n*4.),PAGES)
            L.plate((0.,0.,n*4.+.16),w,h,cover(k))
def paper(L,p,key='news',n=5):
    L.box(v(p)+Z*(n*.51),(51.,36.,n),PAGES)
    L.skin(v(p)+Z*(n+0.13),36.,51.,key,Z,-X)
    if L.hi:
        for i in [-1,1]:
            L.box(v(p)+Y*10.*i+Z*(n*.5),(52.,1.31,n+.38),ROPE)
def archive(L,p,w,h,yaw=0):
    depth=43.
    levels=int((h-6.)/34.)
    with L.at(p,angles=(0,0,yaw)):
        shelf(L,O,w,depth,h,0,levels,wood(L,.51),wood(L,.74),False,False,True)
        rows=spread(9.,h-4,levels+1)
        if L.far:
            for j in range(2):
                L.skin((depth*.5+.16,0.,h*(.25+.49*j)),w-7.,h*.46,'LevanteGoods')
            return
        for z in [13.,h-7.]:
            L.box((0.,0,z),(47.,w+5.,8.),L.primary)
        for j,(z,t) in enumerate(zip(rows[:-1],rows[1:])):
            u=.5*(z+t)
            width=w-9.
            # Recessed book spines with a disordered front row of jacket displays.
            for n in range(2):
                crop=cut('LevanteGoods',11+L.r.uniform(0,245),170*((j+n)%3)+3,732.,159.)
                L.box((0.,(n-.5)*width*.5,u),(31.,width*.5,t-z-6.),fade(L.primary,.74))
                L.skin((15.91,(n-.5)*width*.5,u),width*.5,t-z-5.,crop)
            if L.hi:
                for i,y in enumerate(spread(-w*.5+22.,w*.5-22.,int(w/53))):
                    if (i+2*j)%5==0:continue
                    k=(i+j*3+(1 if w>185 else 0))%8
                    height=min(t-z-6.,L.r.uniform(19.,34.))
                    book(L,(21.,y,z+2.),k,17.,height,3.8,-5.,L.r.uniform(-7.,7.))
                    if (i+j)%3==1:
                        for m in (-1,1):
                            c=[L.primary,L.secondary,BRASS][(k+m)%3]
                            L.box((14.,y+11.*m,u-2.),(13.,4.7,height*.94),c)
                L.skin((22.01,0.,z+1.),w*.7,2.4,BRASS)
        if L.mid:
            L.box((0.,0.,h+2.01),(52.,w+9.,6.41),wood(L,.66),L.pick(1.47,0,0))
            L.sign((24.,0.,h-1.),w-8.,16.,motto(L),fill=L.primary,edge=2.)
            for y in [-w*.5,w*.5]:
                L.box((20.,y,h*.5),(11.,11.,h+1.),L.primary)
                if L.hi:L.box((25.41,y,h*.5),(2.14,3.1,h-2.),BRASS)
def banker(L,p):
    with L.at(p):
        L.cap(O,12.,3.,BRASS)
        L.cap(Z*3.,6.,3.71,COPPER)
        L.bar(Z*4.,Z*37.,1.71,BRASS)
        L.pipe([(0.,0.,31.),(0.,-17.,36.),(0.,-18.,47.),(0.,0.,47.),(0.,18.,47.),(0.,17.,36.),(0.,0.,31.)],
               1.16,BRASS,6)
        a=np.linspace(0,pi,11)
        y=np.linspace(-16.,16.,11)
        radius=10.-1.4*(y/16.)**8
        q=xyz(np.cos(a)*radius[:,None],y[:,None],44.+radius[:,None]*np.sin(a))
        L.panel(q,L.primary,Z,IVORY)
        L.box((0.,0.,44.),(16.,32.,2.),AMBER,.61)
        for s in (-1,1):
            L.face(q[0 if s<0 else -1],L.primary,Y*s)
            L.pin((0.,s*15.,47.),2.71,3.6,BRASS,s*Y)
def papers(L,p,w,h,yaw=0):
    with L.at(p,angles=(0,0,yaw)):
        L.collider(Z*h*.5,(44.,w,h))
        L.box((-20.,0.,h*.5),(5.,w,h),wood(L,.71),L.pick(1.18,0,0))
        for s in [-1,1]:L.box((0,s*(w*.5-1.6),h*.5),(41.,4.,h),L.primary)
        tiers=max(2,int(h/47))
        for i,z in enumerate(spread(8.,h-49.,tiers)):
            L.box((0.,0.,z),(43.,w,6.),wood(L,.91))
            count=max(1,int((w-6)/38.))
            for j,y in enumerate(spread(-w*.5+22,w*.5-22,count)):
                with L.at((5.,y,z+3.1),angles=(0.,-14.+L.r.uniform(-3.,3.),L.r.uniform(-5.,5.))):
                    key='news' if (j+i)%2==0 else 'daily'
                    L.box((1.,0.,23.),(11.,33.,46.),PAGES)
                    L.skin((6.61,0.,23.),33.,45.,key)
                if L.hi:
                    L.box((19.,y,z+7.),(6.,37.,13.41),wood(L,.89))
                    L.skin((22.41,y,z+7.),19.1,7.77,price(L,j))
            if L.mid:L.bar((18.,-w*.5,z+25.),(18.,w*.5,z+25.),1.79,BRASS,True)
        L.sign((0.,0.,h-1.),w-7.,13.,motto(L),fill=L.primary,edge=1.77)
def carousel(L,p):
    with L.at(p):
        L.collider((0.,0.,84.),(61.,61.,169.))
        L.pin(O,31.,6.,LEAD,Z,L.pick(17,9,6))
        L.bar(Z*3.,Z*162.,3.74,BRASS)
        if L.far:
            L.pin(Z*29.,31.,126.,L.primary,Z,6)
            return
        for j,z in enumerate(spread(31.,138.,4)):
            L.pin(Z*z,31.71,4.,L.primary,Z,6)
            L.latheRing(Z*(z+12.),31.9,1.3,BRASS,L.pick(14,7,5))
            for i in range(6):
                with L.at(Z*(z+4.),angles=(0,0,31+i*60.)):
                    book(L,(23.,0.,0.),i+j,19.,23.,6.41,-11.)
        L.cap(Z*146.,6.,14.,L.primary)
        L.sign((0.,0.,173.),61.,21.,'Title',X,L.primary,7.,1.7,.06,True)
def marquee(L):
    with L.at((-199.,199.,0.),angles=(0,0,180)):
        cabinet(L,O,279.,73.,77.,0,L.primary,TIMBER,'slats')
        if L.mid:
            L.box((-6.,0.,98.),(31.,274.,41.),wood(L,.61))
            for y in spread(-114.,114.,6):
                k=int((y+349.)/33.)%8
                stack(L,(21.,y,77.4),k,n=(k%3)+2)
                if L.hi:stack(L,(-31.,y,77.4),k+2,n=3)
                book(L,(-3.,y,119.),k+4,18.,29.,4.,-11.)
                L.box((-11.,y,128.),(4.17,11.,17.),BRASS)
                if k%2==0:card(L,(35.,y+13.,77.),k)
            L.box((-6.,0.,114.),(37.,281.,8.17),L.primary)
            L.sign((12.,0.,103.),216.,21.,motto(L),fill=L.primary)
        else:L.box(Z*102.,(39.,277.,44.),wood(L))
def bookshop(g):
    L=g.piece('Editions')
    marquee(L)
    L=g.piece('Stacks')
    archive(L,(-407.,24.,0.),364.,207.,0)
    L=g.piece('Desk')
    with L.at((-166.,-407.,0.),angles=(0,0,180)):
        cabinet(L,O,234.,111.,86.,0,wood(L,.64),wood(L,.91),'drawers')
        terminal(L,(0.,0.,86.))
        if L.mid:
            banker(L,(-11.,81.,86.))
            stack(L,(0.,-54.,86.),1,n=3)
            if L.hi:
                stack(L,(21.,-87.,86.),3,n=5)
                stack(L,(17.,71.,86.),4,n=1)
                L.plate((26.,31.,86.44),16.,23.,'receipt',-8.)
                for i in [0,1,2]:L.bar((-34.,-87.+4*i,87.),(-47.,-94.+4*i,87.),.61,L.secondary,True)
    g.light('Desk',(-141.,-487.,134.),213.,True)
    L=g.piece('Map')
    with L.at((-174.,610.,0.),angles=(0,0,-90)):
        L.fixed((-29.,0.,109.),(9.1,211.,213.),wood(L,.61),1.41)
        L.sign((-21.,0.,139.),202.,124.,'Mural',fill=BRASS,edge=3.)
        cabinet(L,O,212.,63.,61.,0.,L.primary,wood(L),'planks',False)
        if L.mid:
            for j,y in enumerate([-76.,-27.,29.,77.]):stack(L,(0.,y,61.),j+3,n=2+j%3)
    L=g.piece('Newspapers',parent='BayA')
    papers(L,(-48.,-473.,0.),193.,141.,180.)
    L=g.piece('Archive',parent='BayD')
    archive(L,(-47.,311.,0.),331.,177.,180.)
    L=g.piece('Pavement')
    papers(L,(57.,-493.,-13.),174.,108.,-4.)
    L=g.piece('Stand')
    carousel(L,(66.,369.,-13.))
    L=g.piece('Bundles')
    L.collider((-404.,-223.,43.),(53.,77.,86.))
    parcel(L,(-404.,-223.,0.),(53.,77.,43.),2)
    if L.mid:
        for j in range(4):paper(L,(-404.,-223.+j,43.+j*9.),'daily' if j%2 else 'news',9)
    g.lootAt(-382.,-352.,1.)
    g.lootAt(-116.,-3.,1.)
    g.lootAt(-398.,397.,1.)
