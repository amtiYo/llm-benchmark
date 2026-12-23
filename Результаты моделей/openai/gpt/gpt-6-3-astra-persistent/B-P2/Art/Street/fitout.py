"""Retail fixture layout. The rear stair and both return paths stay clear."""
from carpentry import *
from corners import corner
def install(g):
    wiring(g)
    if g.key=='Forno':
        from oven import bakery
        bakery(g)
    elif g.key=='Cesta':
        from market import market
        market(g)
    elif g.key=='Cala':
        from fishery import monger
        monger(g)
    elif g.key=='Berto':
        from toolroom import hardware
        hardware(g)
    elif g.key=='Levante':
        from bookshop import bookshop
        bookshop(g)
    elif g.key=='Sole':
        from gelato import gelato
        gelato(g)
    else:raise KeyError(g.key)
    corner(g)
