"""Build the moored ferry and write its gameplay descriptors."""
from ferry_core import *
from ferry_hull import hull
from ferry_garage import garage
from ferry_promenade import promenade
from ferry_saloon import saloon
from ferry_bridge import bridge
import sys

LOOT=(
    (1414.,-672.,CAR),(2620.,704.,CAR),(2655.,-642.,CAR),
    (4715.,-675.,CAR),(7074.,634.,CAR),
    (1390.,674.,PROM),(2092.,127.,PROM),(2425.,-720.,PROM),
    (3460.,-101.,PROM),(4190.,123.,PROM),(5175.,92.,PROM),
    (6270.,-344.,PROM),(6811.,643.,PROM),(7830.,-143.,PROM),(8461.,.0,PROM),
    (2880.,454.,SUN),(3742.,-114.,SUN),(4705.,-253.,SUN),
    (5111.,98.,SUN),(5708.,-194.,SUN),(5937.,133.,SUN))
def build(full=True,temp=False):
    ship=Vessel(full,WORK if temp else DEST)
    hull(ship)
    garage(ship)
    promenade(ship)
    saloon(ship)
    bridge(ship)
    ship.save(LOOT)
if __name__=='__main__':
    if '--low' not in sys.argv:build(True,'--temp' in sys.argv)
    if '--full' not in sys.argv:build(False,'--temp' in sys.argv)
