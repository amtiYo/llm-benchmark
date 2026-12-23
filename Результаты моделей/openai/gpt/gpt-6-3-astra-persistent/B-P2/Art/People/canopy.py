"""Steerable cargo-rated, 11-cell parafoil with outboard droop and line groups."""
from tailor import *

def chute(low=False):
    L=Loom('ManChute',low)
    cells=11
    # y normalized span, t % chord measured aft from the inlet.
    def foil(y,t,top):
        q=y*(pi*.305)
        # Each sealed rib pulls a scallop into the ripstop surface.
        cell=np.abs(np.sin((y+1)*pi*cells*.5))**.81
        chord=295-47*y**2
        x=147.5-t*chord-41*y**2+cell*3.1*np.cos(pi*t)
        camber=29*np.sin(pi*t)+t*7-13*np.exp(-t*14)
        thick=14.1*np.sin((.12+.88*t)*pi)**.62
        lift=(31.6*np.sqrt(np.maximum(0,1-t))*(1-.16*y**2)+thick+cell*10.4*(1-.72*t))
        h=-.21*lift+camber+(lift if top else 0)
        if top:h+=5.1*np.exp(-4.6*t)
        else:h-=cell*4.3*(1-.41*t)
        localY=375*np.sin(q)/sin(pi*.305)+np.sin(q)*h
        z=533-454*(1-np.cos(q))+np.cos(q)*h
        return np.stack([x,localY,z],axis=-1)
    def panels(i,t0,t1,top,m,nt=8,ny=None):
        left,right=i/cells*2-1,(i+1)/cells*2-1
        y,t=np.meshgrid(np.linspace(left,right,ny or L.lod(5,3)),np.linspace(t0,t1,nt))
        p=foil(y,t,top)
        shade=1-.12*(1-np.abs(np.sin((y+1)*pi*cells*.5))**.39)
        if not top:shade*=.84
        if t0==0:shade*=.76+.24*soft(t/.12)
        L.grid(p,m,flip=not top,shade=shade)
        return p
    lead=mat('pad',.79)
    main=mat('gear',.85)
    cream=mat('c2b9a2',rough=.79,grain=.49)
    muted=mat('jersey',.79)
    seal=mat('pad',.7)
    for i in range(cells):
        accent=i in (1,9)
        color=muted if i in (0,10,5) else main
        for top in [True,False]:
            if low:
                p=panels(i,0,1,top,cream if accent else color,5)
                continue
            d=panels(i,0,.074,top,lead,3)
            p=panels(i,.074,.83,top,cream if accent else color,8)
            k=panels(i,.83,.914,top,muted,2)
            q=panels(i,.914,1,top,seal,2)
            if top:
                L.tube(d[0],.54,mat('pad'),n=4,caps=False)
                L.tube(q[-1],.35,seal,n=4,caps=False)
        # Dark inlet and structural rib separating adjacent cells.
        y,t=np.meshgrid(np.linspace(i/cells*2-1,(i+1)/cells*2-1,L.lod(5,3)),[0,.05])
        top=foil(y[0],t[0],True);bottom=foil(y[0],t[0],False)
        inward=v([-10,0,1])
        L.grid(np.stack([bottom+inward,top+inward]),mat('191c1b'))
        if not low:
            L.grid(np.stack([bottom,bottom+inward]),mat('pad',.7))
            L.grid(np.stack([top+inward,top]),mat('pad',.52))
            L.tube(bottom,.44,plastic,4,caps=False)
        for k in ([i,i+1] if i==cells-1 else [i]):
            if low and k not in (0,cells):continue
            u=np.linspace(0,1,L.lod(13,5))
            yy=np.full_like(u,k/cells*2-1)
            upper=foil(yy,u,True)
            lower=foil(yy,u,False)
            rim=np.stack([lower,upper])
            L.grid(rim,mat('pad',.86),flip=k==0)
            if not low:
                L.tube(upper,.43,'web',n=3,caps=False)
                L.tube(lower,.39,seal,n=3,caps=False)
                L.rod(upper[0],lower[0],.63,'pad',n=5,caps=False)
            if k in (0,cells):
                # Outboard endplate and stabilizing keel.
                mid=lower[len(lower)//2]*v((1,.95,1))-v([21,0,33])
                skirt=np.stack([np.broadcast_to(mid,lower.shape),lower])
                N=(1 if k else -1)*unit(np.cross(deriv(skirt,0),deriv(skirt,1)))
                N[0]=N[1]
                L.grid(skirt,lead,N=N)
    # Harness risers attach at the shoulders, spread to brake toggles, and
    # then fan out into two-stage A/B and C/D suspension line cascades.
    for sign in (-1,1):
        for j in (0,1):
            X=17.64-j*8.23
            base=v([7.21-j*8,sign*11.88,44.76])
            head=v([X,sign*36.46,111.26])
            L.band([base,(base+head)*.5,head],3.71,'band',cross=(1,0,0),thick=.59)
            if not low:
                L.tube([base,head],.33,rubber,n=4,caps=False)
                L.block(head,(3.91,2.4,4.76),iron,.17,angles=(-sign*15,4,0))
            chord=.21+j*.54
            for k in range(3):
                y1=(4*k+1)/cells*sign;y2=(4*k+3)/cells*sign
                a=foil(y1,chord,False);b=foil(y2,chord,False)
                fork=blend(head,(a+b)*.5,.57)
                if low:
                    L.rod(head,b,.53,iron,n=3,caps=False)
                    continue
                L.rod(head,fork,.27,iron,n=3,caps=False)
                for p in (a,b):
                    L.rod(fork,p,.19,'pad',n=3,caps=False)
                    L.tube([p,blend(p,fork,.045)],v([.86,.24]),'band',n=4,caps=False)
        if not low:
            handle=v([20,sign*37.43,97])
            brake=v([7,sign*64,197])
            L.tube([handle,brake,foil(sign*.72,.966,False)],.21,'mold',n=4,caps=False)
            L.tube([brake,foil(sign*.91,.963,False)],.19,'mold',n=4,caps=False)
            L.tube([handle+v([-6,0,-1]),handle+v([3,.36*sign,-1.3]),handle+v([3,3.8*sign,6]),
                    handle+v([-4,3.8*sign,6])],.58,mat('a57939'),n=5,closed=True)
    return L

if __name__=='__main__':
    chute().write()
    chute(True).write()
