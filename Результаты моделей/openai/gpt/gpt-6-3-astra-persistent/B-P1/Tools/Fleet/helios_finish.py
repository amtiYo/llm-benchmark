"""Deck drains, compressions in the paint and spray following the plating."""

from dataclasses import replace
from math import cos, sin, tau

from drydock import X, Y, Z, add, coord, move, scale, unit
from helios_detail import (
    alloy, amber, aqua, bronze, charcoal, deckgray, dusk, gray, glow, lit, metal, nickel, oxide,
    saffron, seal, skid, slate, teal, tracks, walk,
)
from helios_layout import DECK, SIDES, UPPER


def spray(d,p,a,b,tone):
    """Vertex-graded damp patch on horizontal plating, with wet specular core."""
    rng = d.rng
    n = 19 if a>0.53 else 11
    u,v = p[:2]
    wet = replace(tone.shade(0.784),rough=0.178,metal=0.419)
    slip = replace(tone.shade(0.701),rough=0.259,metal=0.298)
    mid = d.vert(p,Z,wet,p[:2])
    left, right = [],[]
    phi = rng.uniform(-0.2,0.2)
    front = (cos(phi),sin(phi),0.)
    starboard = (-sin(phi),cos(phi),0.)
    for j in range(n):
        t = tau*j/n
        r = 0.912+0.172*sin(3.*t+u)+0.053*cos(7.*t-v)+rng.uniform(-0.134,0.147)
        pt = coord(p, front, a*r*cos(t), starboard, b*r*sin(t))
        q = rng.uniform(0.649,0.876)
        inner = coord(p, front, q*a*r*cos(t), starboard, q*b*r*sin(t))
        left.append(d.vert(inner,Z,slip,inner[:2]))
        right.append(d.vert(pt,Z,tone,pt[:2]))
    for j in range(n):
        k = (j+1)%n
        d.tri(mid,left[j],left[k])
        d.tri(left[j],right[j],right[k])
        d.tri(left[j],right[k],left[k])
    if a>0.63:
        for i in range(3):
            x = rng.uniform(-0.747,0.746)
            q = coord(p,front,a*x,starboard,b*(1.189+0.334*i))
            d.mark(move(q,Z,0.001),starboard,front,rng.uniform(0.014,0.076),
                   rng.uniform(0.046,0.357),slip,0.006)


def inspection(d,x,y,z):
    p = x,y,z
    for lift,w,h,hue in ((0.004,1.352,1.653,tracks),(0.006,1.276,1.577,alloy),
                         (0.008,1.234,1.533,gray),(0.01,1.173,1.414,skid)):
        d.mark(move(p,Z,lift),Y,X,w,h,hue,0.152)
    for s in SIDES:
        d.mark(add(p,(0.412*s,0.,0.013)),Y,X,0.849,0.093,dusk,0.029)
        d.mark(add(p,(0.412*s,0.,0.015)),Y,X,0.469,0.031,metal)
        for k in SIDES:
            q = add(p,(0.658*s,0.449*k,0.013))
            d.dot(q,Y,X,0.053,charcoal,7)
            d.mark(move(q,Z,0.001),Y,X,0.016,0.065,nickel)
    d.grate((x,y,z+0.013),Y,X,0.871,0.547,6,tracks,gray)
    for i in range(3):
        d.mark((x+0.251*i-0.251,y-0.504,z+0.014),Y,X,0.053,0.132,
               bronze if i else saffron)


def traces(d, x0, x1, y, base, n, substrate=slate):
    """Pale scratch groups from pulling cargo over a painted threshold."""
    for _ in range(n):
        a,b = d.rng.uniform(x0,x1),y+d.rng.uniform(-0.073,0.073)
        h = d.rng.uniform(0.031,0.285)
        q = d.rng.uniform(0.017,0.054)
        d.plate((a,b,base+d.rng.uniform(0.001,0.003)),Y,X,
                [(-q,-h), (q*0.237,-h*0.668), (q,h), (-q*0.701,h*0.481)],
                substrate.shade(d.rng.uniform(0.87,1.39)))


def topside(d):
    if not d.hi:
        return
    for s in SIDES:
        for x in (-17.291, 27.424):
            y = s*(5.68 if x<0. else 10.221)
            inspection(d,x,y,DECK)
        for x in (-42.673,-27.88,-16.264,1.713,11.754,23.427,34.424):
            spray(d, (x,14.802*s,DECK+0.006), d.rng.uniform(0.64,1.387),
                  d.rng.uniform(0.197,0.403), deckgray)
        # Abrasion at the two long exterior gangways and the bollard feet.
        traces(d,-22.341,22.352,s*12.628,DECK+0.009,31,slate)
        traces(d,-21.481,24.151,s*14.311,DECK+0.009,24,slate)
        for x in (-22.113, -10.965, 0.783, 17.846, 31.32):
            for i in range(3):
                px,py = x+d.rng.uniform(-0.352,0.37),s*14.933
                d.plate((px,py,DECK+0.005),Y,X,
                        [(-0.352*s,-0.009),(0.,-0.039),(0.068*s,0.03),(-0.296*s,0.033)],
                        oxide if i == 1 else metal)
    for x,y,a,b,hue in ((-38.363,3.719,1.09,0.248,deckgray),(-22.899,-9.596,1.088,0.299,deckgray),
                        (30.492,-4.439,1.464,0.321,deckgray), (33.013,4.542,0.914,0.252,deckgray),
                        (20.812,1.679,1.267,0.201,slate), (-11.017,-1.934,1.066,0.369,slate),
                        (-41.587,7.618,0.514,0.307,skid)):
        spray(d,(x,y,DECK+0.0113),a,b,hue)


def drains(d):
    if not d.hi:
        return
    for x in (-10.998,18.632):
        for s in SIDES:
            y = s*1.669
            d.mark((x,y,DECK+0.016),Y,X,3.175,0.328,metal,0.044)
            d.mark((x,y,DECK+0.019),Y,X,3.098,0.271,seal,0.038)
            for i in range(21):
                u = y+(i-10)*0.1466
                d.mark((x,u,DECK+0.021),Y,X,0.061,0.263,gray)
            d.mark((x,y,DECK+0.022),Y,X,3.079,0.028,nickel)
            dx = x+0.51 if x>0. else x-0.51
            for k in range(4):
                d.mark((dx,y+s*(k-1.5)*0.084,DECK+0.018),Y,X,0.033,0.587,tracks)
        for z in SIDES:
            traces(d,x-1.,x+1.01,3.419*z,DECK+0.013,7,slate)
    # Rain pools below the wheelhouse eaves, mainly on the upper edge
    # of each walking strip. Leave the centre of both landings dry.
    for s in SIDES:
        for x in (-7.764, -0.317, 4.879, 13.152):
            spray(d,(x,8.029*s,UPPER+0.007),0.957,0.227,skid)
        inspection(d,0.088,5.271*s,UPPER)
        traces(d,-8.156,3.874,1.397*s,UPPER+0.01,12,slate)
    spray(d,(-3.088,3.881,UPPER+0.006),0.837,0.334,walk)
    spray(d,(16.412,0.326,UPPER+0.005),0.417,0.713,walk)


def underpass(d):
    if not d.near:
        return
    # Recessed green-lit markers on the low side of each diagonal rib.
    # These are readable on the approach from both ends of the passage.
    for x in (-47.35,-40.05,-30.95,-21.88,-12.81,-3.72,5.35,14.42,23.49,32.56,37.94):
        for s in SIDES:
            for t in SIDES:
                p = (x+t*0.206,6.418*s,3.503)
                v = unit((0.,-1.879*s,2.162))
                u = (0.,-v[2]*t,v[1]*t)
                # The lamps sit along the centre of the rib.
                d.mark(p,u,v,0.184,1.008,aqua if x>0. else glow,0.019 if d.hi else 0.)
                if d.hi:
                    for k in SIDES:
                        q = move(p,v,k*0.632)
                        d.mark(q,u,v,0.364,0.208,metal)
                        d.mark(move(q,X,t*0.003),u,v,0.197,0.114,
                               lit if k > 0 else amber)
                    d.bolt(move(p,u,0.145),scale(X,t),0.042,gray)
    for x in (-42.51, 33.447):
        for s in SIDES:
            for t in SIDES:
                q = x+1.219*t
                d.mark((q,5.217*s,4.817),X,Y,0.711,0.153,teal)
