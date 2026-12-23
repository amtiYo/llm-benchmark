"""Offline build. Run with the local project Python environment."""
from strides import SURFACES,foot,swim
from cargo import MOVES
from breath import breath,pain
from gear import all_gear
import check,prone,bluewater

def build():
    check.source_audit()
    for name in SURFACES:
        for i in range(6):foot(name,i)
    for action,variants in MOVES+((swim,4),(breath,4),(pain,4)):
        for i in range(variants):action(i)
    all_gear()
    prone.build()
    bluewater.build()
    check.verify()
    check.test_motion()
    check.low_motion()
    check.swimming()

if __name__=='__main__':build()
