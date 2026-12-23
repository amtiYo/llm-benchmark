"""Assemble the modular fort at each level of detail."""
from vaults import *
from crown import buildCrown
from outfit import dress
def build(level):
    g=Fort(level)
    shell(g)
    buildCrown(g)
    dress(g)
    g.loot=[
        (569,-452,0),(-763,510,0),(-567,1165,432),
        (547,-1160,0),(-646,1271,0),(635,1214,432),
        (-163,-1221,432),(486,-1053,432),(591,339,432),
        (-735,-1140,0),(-342,474,0),(581,1031,0)]
    return g
