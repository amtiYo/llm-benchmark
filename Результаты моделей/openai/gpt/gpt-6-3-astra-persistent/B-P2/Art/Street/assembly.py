"""Combine the front bays with footprints for each family business."""
from canopy import *
def build(trade,level,exteriorOnly=False):
    g=Shop(trade,level)
    exterior(g)
    if not exteriorOnly:
        from fitout import install
        install(g)
    return g
