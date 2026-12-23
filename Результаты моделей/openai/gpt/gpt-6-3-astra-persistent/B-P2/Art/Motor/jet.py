"""Generate the close, damaged and distant hulls of the Lucerna 13."""
from jet_core import *
from jet_hull import hull
from jet_drive import fixed
from jet_bridge import bridge
from jet_pit import cabin
def build(full,damaged=False):
    m=start('Hit' if damaged else '' if full else 'Low')
    hull(full,damaged)
    fixed(full)
    bridge(full,damaged)
    if full:cabin()
    finish(m,25 if full else 15,53.,.49)
if __name__=='__main__':
    if '--low' not in sys.argv:build(True)
    if '--full' not in sys.argv and '--hit' not in sys.argv:build(False)
    if '--full' not in sys.argv and '--low' not in sys.argv:build(True,True)
