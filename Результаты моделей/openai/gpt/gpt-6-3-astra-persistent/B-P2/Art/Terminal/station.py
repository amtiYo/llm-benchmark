"""Station assembly."""
from platforms import *
from envelope import envelope
from arches import structure
from marquee import entrance
from traffic import traffic
from passengers import ticketoffice
from levante import coffee
from fixtures import finish
from planting import planters

def build(level):
    g=Station(level)
    platforms(g)
    structure(g)
    envelope(g)
    entrance(g)
    traffic(g)
    ticketoffice(g)
    coffee(g)
    finish(g)
    planters(g)
    g.loot=[
        (-1029,-72,0),(328,654,0),(411,820,DECK),
        (1139,-629,0),(-1322,981,0),(86,-442,0),
        (1824,242,0),(664,-675,0),(-998,1396,DECK),
        (1011,521,DECK),(1533,94,DECK),(-356,-562,DECK),
        (-1221,1736,0),(966,-765,DECK)]
    return g
